# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Download the files of one source into the register, one request at a time and under fixed rules of restraint.

Regime: a single-file script of the reference building block in tools/, standard library only. A case runs it,
imports its functions or copies it into its scripts/. It follows knowledge/procedure/sources.md, section
"Download under fixed rules", and every download of a case goes through it.

Data flow: a plan file (JSON) -> the source profile knowledge/case/sources/<source_id>.md must exist ->
robots.txt of each host, read once per run and kept under the time of reading -> each request in the order of
the plan -> register/acquisitions/<source_id>/<file> -> acquisition-log.json beside the files, rewritten after
every request.

The plan:
    {"source_id": "catalogue", "contact": "https://example.org/project", "delay_seconds": 5,
     "max_requests": 2, "requests": [{"url": "https://example.org/export.zip", "file": "export.zip"}]}

Rules, each a deliberate decision of the procedure and none of them switchable from the command line:
- No download without a source profile, which states route, rights and the volume the source allows.
  max_requests is the plan's own statement of that volume, and the check role compares it with the profile.
- The client names itself as a program with a contact address.
- robots.txt is read before the first request to a host. A path it disallows is not requested. A missing
  robots.txt allows. One that is refused (401, 403, 429, 451), redirected or failing closes the host for the
  run, which is stricter than RFC 9309, because a refusal of the first request is taken as a refusal. Only its
  first mebibyte is read, and a longer one is noted.
- One request at a time, with a pause of at least delay_seconds after the end of every response before the
  next request to the same host, also across runs, read from the log. The largest crawl delay robots.txt states
  for any client extends the pause, and one that cannot be read closes the host. The pause has a floor that a
  plan cannot lower.
- A file that exists is kept and not requested again.
- A refusal, a server error or a failed connection closes the host for the rest of the run. Nothing is retried
  and nothing is worked around. A redirect is recorded with its target and not followed, since the target was
  neither profiled nor checked against its robots.txt.
- The target file is opened before the request, so that no request is spent on a file that cannot be written.
- More requests than max_requests, a file path outside the source folder or with characters a file system
  refuses, and a response larger than the limit are refused.

Usage:
    python -X utf8 tools/acquire_source.py PLAN.json
    python -X utf8 tools/acquire_source.py PLAN.json --case PATH --dry-run
The exit code is 0 only if every request of the plan ended as saved or kept.
"""

import argparse
import hashlib
import http.client
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.request
import urllib.robotparser
from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

AGENT_NAME = "findbuch-acquire"
AGENT_VERSION = "0.1"
LOG = "acquisition-log.json"
MIN_DELAY = 1.0
DEFAULT_DELAY = 5.0
DEFAULT_MAX_BYTES = 2 * 1024**3
TIMEOUT = 60
CHUNK = 1024 * 1024
REFUSALS = {401, 403, 429, 451}
LOOPBACK = {"127.0.0.1", "localhost", "::1"}
SOURCE_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")
STAMP = "%Y-%m-%dT%H:%M:%SZ"
CRAWL_DELAY = re.compile(r"^\s*crawl-delay\s*:\s*(.*?)\s*(#.*)?$", re.IGNORECASE)
# Characters and names Windows refuses or reads as a device or a data stream, refused on every system so that a
# register written on one machine can be cloned on another.
BAD_CHARACTERS = re.compile(r'[<>:"|?*\x00-\x1f]')
DEVICES = re.compile(r"^(con|prn|aux|nul|com[0-9]|lpt[0-9])(\..*)?$", re.IGNORECASE)
NETWORK_ERRORS = (
    urllib.error.URLError,
    http.client.HTTPException,
    TimeoutError,
    ConnectionError,
    ssl.SSLError,
)


class PlanError(ValueError):
    """A plan is refused before any request. Every problem is one line of the message."""

    def __init__(self, problems: list[str]) -> None:
        self.problems = problems
        super().__init__("\n".join(problems))


@dataclass(frozen=True)
class Request:
    url: str
    file: str
    max_bytes: int


@dataclass(frozen=True)
class Plan:
    source_id: str
    contact: str
    delay: float
    requests: tuple[Request, ...]

    @property
    def agent(self) -> str:
        return f"{AGENT_NAME}/{AGENT_VERSION} (+{self.contact})"


@dataclass
class Entry:
    """One line of the acquisition log, for a request made or deliberately not made."""

    url: str
    file: str
    requested: str
    outcome: str
    host: str = ""
    finished: str | None = None
    status: int | None = None
    content_type: str | None = None
    bytes: int | None = None
    sha256: str | None = None
    last_modified: str | None = None
    etag: str | None = None
    note: str | None = None


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args: object, **kwargs: object) -> None:
        return None


def _now() -> str:
    return datetime.now(UTC).strftime(STAMP)


def host_key(url: str) -> str:
    """One key per server, whatever the spelling of host and port in the url."""
    parts = urlsplit(url)
    port = parts.port or (443 if parts.scheme == "https" else 80)
    return f"{parts.scheme}://{(parts.hostname or '').lower().rstrip('.')}:{port}"


def crawl_delay(lines: list[str]) -> float | None:
    """The largest crawl delay a robots.txt states for any client, or None. Raises ValueError on an unreadable one.

    urllib.robotparser accepts whole numbers only and drops every other value without a word, which would
    shorten the pause, so the lines are read here.
    """
    stated = [
        float(match.group(1)) for line in lines if (match := CRAWL_DELAY.match(line))
    ]
    if any(value != value or value < 0 or value == float("inf") for value in stated):
        raise ValueError("crawl delay out of range")
    return max(stated, default=None)


def _url_problem(url: object) -> str | None:
    if not isinstance(url, str) or not url.isascii() or re.search(r"\s", url):
        return "the url is no text in ASCII without spaces, so write it percent-encoded"
    try:
        parts = urlsplit(url)
        _ = parts.port
    except ValueError:
        return "the url cannot be parsed"
    if not parts.hostname:
        return "the url names no host"
    if parts.scheme == "https" or (
        parts.scheme == "http" and parts.hostname in LOOPBACK
    ):
        return None
    return "the url is not https"


def _file_problem(name: object) -> str | None:
    """Refuse a path that leaves the source folder, that a file system refuses or that this script writes itself."""
    if not isinstance(name, str) or not name or "\\" in name:
        return "the file path is empty or malformed"
    pure = PurePosixPath(name)
    if pure.is_absolute() or ".." in pure.parts:
        return "the file path is absolute or leads outside the source folder"
    for part in pure.parts:
        if (
            BAD_CHARACTERS.search(part)
            or DEVICES.match(part)
            or part[-1] in ". "
            or part[0] in ". "
        ):
            return "the file path has a part that starts or ends with a dot or space, or that Windows refuses"
    lowered = pure.name.lower()
    if lowered == LOG or lowered.startswith("robots-") or lowered.endswith(".part"):
        return "the file path is reserved for the log, robots.txt or a partial download"
    return None


def read_plan(path: Path) -> Plan:
    """Read and validate a plan. Raises PlanError with every problem found."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise PlanError([f"{path} cannot be read as JSON: {error}"]) from None
    if not isinstance(raw, dict):
        raise PlanError([f"{path} is no plan object"])
    problems: list[str] = []
    source_id = raw.get("source_id")
    if not isinstance(source_id, str) or not SOURCE_ID.match(source_id):
        problems.append(
            "source_id is missing or not lower-case letters, digits and hyphens"
        )
    contact = raw.get("contact")
    if (
        not isinstance(contact, str)
        or not contact.isascii()
        or not re.match(r"^(https://|mailto:)\S+$", contact)
    ):
        problems.append("contact is missing or no https or mailto address in ASCII")
    delay = raw.get("delay_seconds", DEFAULT_DELAY)
    if (
        isinstance(delay, bool)
        or not isinstance(delay, int | float)
        or not MIN_DELAY <= delay < float("inf")
    ):
        problems.append(f"delay_seconds is below the floor of {MIN_DELAY} seconds")
    items = raw.get("requests")
    if not isinstance(items, list) or not items:
        problems.append("requests is missing or empty")
        items = []
    limit = raw.get("max_requests")
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        problems.append(
            "max_requests is missing, the volume the source profile allows for one run"
        )
    elif len(items) > limit:
        problems.append(
            f"the plan holds {len(items)} requests, max_requests is {limit}"
        )
    requests: list[Request] = []
    seen: list[str] = []
    for number, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            problems.append(f"request {number}: no object")
            continue
        url, name = item.get("url"), item.get("file")
        size = item.get("max_bytes", DEFAULT_MAX_BYTES)
        found = [p for p in (_url_problem(url), _file_problem(name)) if p]
        if isinstance(size, bool) or not isinstance(size, int) or size < 1:
            found.append("max_bytes is no positive number")
        if isinstance(name, str):
            lowered = name.lower()
            if any(
                lowered == other
                or lowered.startswith(other + "/")
                or other.startswith(lowered + "/")
                for other in seen
            ):
                found.append("the file path is used twice or lies inside another file")
        if found:
            problems += [f"request {number}: {p}" for p in found]
            continue
        seen.append(name.lower())
        requests.append(Request(url, name, size))
    if problems:
        raise PlanError(problems)
    return Plan(source_id, contact, float(delay), tuple(requests))


class Acquisition:
    """The state of one run: the connection handler, robots.txt and pause per host, closed hosts, the log."""

    def __init__(
        self,
        plan: Plan,
        folder: Path,
        sleep: Callable[[float], None],
        clock: Callable[[], float],
    ) -> None:
        self.plan = plan
        self.folder = folder
        self.sleep = sleep
        self.clock = clock
        self.opener = urllib.request.build_opener(_NoRedirect)
        self.robots: dict[str, urllib.robotparser.RobotFileParser] = {}
        self.pause: dict[str, float] = {}
        self.closed: dict[str, str] = {}
        self.last: dict[str, float] = {}
        self.entries: list[Entry] = []
        log = folder / LOG
        self.earlier: list[dict] = (
            json.loads(log.read_text(encoding="utf-8"))["entries"]
            if log.exists()
            else []
        )

    def _since_earlier_run(self, host: str) -> float | None:
        """Seconds since the last response from this host in an earlier run ended, by the wall clock."""
        ended = [
            entry["finished"]
            for entry in self.earlier
            if entry.get("host") == host and entry.get("finished")
        ]
        if not ended:
            return None
        last = datetime.strptime(max(ended), STAMP).replace(tzinfo=UTC)
        # The log keeps whole seconds, so one second is taken off to stay on the long side of the pause.
        return (datetime.now(UTC) - last).total_seconds() - 1.0

    def _wait(self, host: str) -> None:
        pause = self.pause.get(host, self.plan.delay)
        since = (
            self.clock() - self.last[host]
            if host in self.last
            else self._since_earlier_run(host)
        )
        if since is not None and pause - since > 0:
            self.sleep(pause - since)

    def _open(self, url: str, entry: Entry) -> http.client.HTTPResponse:
        """Wait and send one request. The caller calls _done once the response is read and closed."""
        self._wait(host_key(url))
        entry.requested = _now()
        request = urllib.request.Request(url, headers={"User-Agent": self.plan.agent})
        return self.opener.open(request, timeout=TIMEOUT)

    def _done(self, entry: Entry) -> None:
        """Start the pause at the end of the response, so that a long download does not use it up."""
        self.last[entry.host] = self.clock()
        entry.finished = _now()

    def _record(self, entry: Entry) -> Entry:
        self.entries.append(entry)
        write_log(self.folder, self.plan, self.earlier, self.entries)
        return entry

    def _close(self, host: str, entry: Entry, outcome: str, reason: str) -> None:
        self.closed[host] = reason
        entry.outcome, entry.note = outcome, reason

    def _read_robots(self, host: str, origin: str) -> None:
        """Read robots.txt of a host once, keep its bytes, and close the host if it is refused or unreadable."""
        url = f"{origin}/robots.txt"
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        name = f"robots-{re.sub(r'[^a-z0-9.-]', '_', host.split('://')[1])}-{stamp}.txt"
        entry = Entry(url, name, _now(), "robots", host)
        data = b""
        try:
            try:
                with self._open(url, entry) as response:
                    entry.status = response.status
                    data = response.read(CHUNK)
                    if response.read(1):
                        entry.note = (
                            "longer than the first mebibyte, which alone was read"
                        )
            finally:
                self._done(entry)
        except urllib.error.HTTPError as error:
            entry.status = error.code
            if 400 <= error.code < 500 and error.code not in REFUSALS:
                entry.note = "no robots.txt, so nothing is disallowed"
            else:
                outcome = "refused" if error.code in REFUSALS else "failed"
                self._close(host, entry, outcome, f"robots.txt answered {error.code}")
        except (*NETWORK_ERRORS, OSError) as error:
            self._close(host, entry, "failed", f"robots.txt could not be read: {error}")
        lines = data.decode("utf-8-sig", errors="replace").splitlines()
        if host not in self.closed:
            try:
                stated = crawl_delay(lines)
            except ValueError:
                self._close(
                    host,
                    entry,
                    "failed",
                    "robots.txt states a crawl delay that cannot be read",
                )
            else:
                self.pause[host] = max(self.plan.delay, stated or 0.0)
                parser = urllib.robotparser.RobotFileParser()
                parser.parse(lines)
                self.robots[host] = parser
        if data:
            (self.folder / name).write_bytes(data)
            entry.bytes, entry.sha256 = len(data), hashlib.sha256(data).hexdigest()
        self._record(entry)

    def fetch(self, item: Request) -> Entry:
        """Make one request of the plan, or record why it was not made."""
        target = self.folder / PurePosixPath(item.file)
        host = host_key(item.url)
        entry = Entry(item.url, item.file, _now(), "kept", host)
        if target.exists():
            content = hashlib.sha256()
            with target.open("rb") as handle:
                while chunk := handle.read(CHUNK):
                    content.update(chunk)
            entry.bytes, entry.sha256 = target.stat().st_size, content.hexdigest()
            entry.note = "the file exists and is not requested again"
            return self._record(entry)
        if host not in self.robots and host not in self.closed:
            parts = urlsplit(item.url)
            self._read_robots(host, f"{parts.scheme}://{parts.netloc}")
        entry.requested = _now()
        if host in self.closed:
            entry.outcome, entry.note = "not requested", self.closed[host]
            return self._record(entry)
        if not self.robots[host].can_fetch(AGENT_NAME, item.url):
            entry.outcome, entry.note = "disallowed", "robots.txt disallows the path"
            return self._record(entry)
        partial = target.with_name(target.name + ".part")
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            handle = partial.open("wb")
        except OSError as error:
            entry.outcome = "failed"
            entry.note = (
                f"the file cannot be written, so nothing was requested: {error}"
            )
            return self._record(entry)
        digest, size = hashlib.sha256(), 0
        try:
            try:
                with handle, self._open(item.url, entry) as response:
                    entry.status = response.status
                    entry.content_type = response.headers.get("Content-Type")
                    entry.last_modified = response.headers.get("Last-Modified")
                    entry.etag = response.headers.get("ETag")
                    while chunk := response.read(CHUNK):
                        size += len(chunk)
                        if size > item.max_bytes:
                            raise OverflowError
                        digest.update(chunk)
                        handle.write(chunk)
            finally:
                self._done(entry)
        except urllib.error.HTTPError as error:
            entry.status = error.code
            if 300 <= error.code < 400:
                entry.outcome = "redirect"
                entry.note = f"not followed, target {error.headers.get('Location')}"
            elif error.code in REFUSALS or error.code >= 500:
                outcome = "refused" if error.code in REFUSALS else "failed"
                self._close(host, entry, outcome, f"{item.url} answered {error.code}")
            else:
                entry.outcome = "missing"
        except OverflowError:
            entry.outcome = "failed"
            entry.note = f"the response is larger than {item.max_bytes} bytes"
        except NETWORK_ERRORS as error:
            self._close(host, entry, "failed", f"{item.url} failed: {error}")
        except OSError as error:
            entry.outcome, entry.note = (
                "failed",
                f"the file could not be written: {error}",
            )
        else:
            partial.replace(target)
            entry.outcome, entry.bytes, entry.sha256 = "saved", size, digest.hexdigest()
        finally:
            partial.unlink(missing_ok=True)
        return self._record(entry)


def write_log(
    folder: Path, plan: Plan, earlier: list[dict], entries: list[Entry]
) -> None:
    """Rewrite the log with the entries of earlier runs and of this one, through a temporary file."""
    lines = earlier + [asdict(entry) | {"agent": plan.agent} for entry in entries]
    text = json.dumps(
        {"source_id": plan.source_id, "entries": lines}, indent=2, ensure_ascii=False
    )
    temporary = folder / f".{LOG}.tmp"
    temporary.write_text(text + "\n", encoding="utf-8", newline="\n")
    temporary.replace(folder / LOG)


def acquire(
    plan: Plan,
    case: Path,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
) -> list[Entry]:
    """Run a plan in a case folder and return the log entries of this run, robots.txt requests included."""
    profile = case / "knowledge" / "case" / "sources" / f"{plan.source_id}.md"
    if not profile.is_file():
        raise PlanError(
            [f"{profile} is missing, and no source is downloaded without its profile"]
        )
    folder = case / "register" / "acquisitions" / plan.source_id
    folder.mkdir(parents=True, exist_ok=True)
    outside = [
        f"{item.file}: the file path leads outside the source folder"
        for item in plan.requests
        if not (folder / PurePosixPath(item.file))
        .resolve()
        .is_relative_to(folder.resolve())
    ]
    if outside:
        raise PlanError(outside)
    run = Acquisition(plan, folder, sleep, clock)
    for item in plan.requests:
        run.fetch(item)
    return run.entries


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("plan", type=Path)
    parser.add_argument(
        "--case",
        type=Path,
        default=Path(),
        help="the case folder, by default the current one",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="validate the plan and list its requests, without any request",
    )
    args = parser.parse_args()
    try:
        plan = read_plan(args.plan)
        if args.dry_run:
            print(f"agent {plan.agent}, pause {plan.delay} s")
            for item in plan.requests:
                print(f"would request {item.url} -> {item.file}")
            return 0
        entries = acquire(plan, args.case)
    except PlanError as error:
        for problem in error.problems:
            print(f"REFUSED  {problem}", file=sys.stderr)
        return 1
    wanted = [entry for entry in entries if not entry.file.startswith("robots-")]
    for entry in wanted:
        print(
            f"{entry.outcome:14} {entry.url}"
            + (f"  ({entry.note})" if entry.note else "")
        )
    done = sum(entry.outcome in {"saved", "kept"} for entry in wanted)
    print(f"{done} of {len(plan.requests)} requests saved or kept")
    return 0 if done == len(plan.requests) else 1


if __name__ == "__main__":
    sys.exit(main())
