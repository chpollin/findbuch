# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Check tools/acquire_source.py, the rules of restraint for downloads, against a server on this machine.

Data flow: each check starts from an empty invented case in a temporary folder and a small HTTP server bound to
127.0.0.1 that counts the requests it receives. The pause is taken through an injected clock that moves only when
the script sleeps or the server says a response took long, so no check waits. Nothing outside the temporary
folder is written and no address outside this machine is requested.

Rules covered: no download without a source profile, the client name with its contact, robots.txt read once and
obeyed, also with a byte order mark, a refused, redirected or failing robots.txt closing the host, the pause
before every further request, after a long response and across runs, the crawl delay of robots.txt with a
fraction and one that cannot be read, one key per server whatever the spelling, a kept file not requested again,
a refusal and a server error closing the host, a redirect not followed, a response over the size limit, a file
that cannot be written costing no request, and the plans that are refused before any request.

Usage: python -X utf8 tests/check_acquire.py. The exit code is 0 only if every check passes.
"""

import hashlib
import json
import sys
import tempfile
import threading
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from acquire_source import (  # noqa: E402
    LOG,
    PlanError,
    acquire,
    crawl_delay,
    host_key,
    read_plan,
)

BODY = b"id;title\n1;Brief\n"
ROBOTS = b"User-agent: *\nDisallow: /private/\nCrawl-delay: 7\n"
LONG = 100.0


class _Clock:
    """A clock that moves only when the script sleeps or the server takes long, so pauses are read without waiting."""

    def __init__(self) -> None:
        self.now = 0.0
        self.pauses: list[float] = []

    def sleep(self, seconds: float) -> None:
        self.pauses.append(round(seconds, 3))
        self.now += seconds

    def clock(self) -> float:
        return self.now


class _Server(ThreadingHTTPServer):
    robots: tuple[int, bytes] = (200, ROBOTS)
    seen: list[tuple[str, str]]
    time: _Clock


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *args: object) -> None:
        return

    def do_GET(self) -> None:
        server: _Server = self.server  # type: ignore[assignment]
        server.seen.append((self.path, self.headers.get("User-Agent", "")))
        if self.path == "/robots.txt":
            status, body = server.robots
            if status == 302:
                self._redirect()
            else:
                self._send(status, body)
        elif self.path in {"/forbidden", "/throttled", "/broken"}:
            self._send(
                {"/forbidden": 403, "/throttled": 429, "/broken": 503}[self.path], b""
            )
        elif self.path == "/moved":
            self._redirect()
        elif self.path == "/gone":
            self._send(404, b"")
        elif self.path == "/slow":
            # The body arrives long after the headers, as with a large file.
            self._send(
                200,
                BODY,
                before_body=lambda: setattr(server.time, "now", server.time.now + LONG),
            )
        else:
            self._send(200, BODY)

    def _redirect(self) -> None:
        self.send_response(302)
        self.send_header("Location", "https://elsewhere.invalid/file")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _send(
        self, status: int, body: bytes, before_body: Callable[[], None] | None = None
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Content-Type", "text/csv")
        self.send_header("Last-Modified", "Mon, 25 Jan 2026 12:00:00 GMT")
        self.end_headers()
        self.wfile.flush()
        if before_body:
            before_body()
        self.wfile.write(body)


class _Case:
    def __init__(self, folder: Path, server: _Server) -> None:
        self.root = folder
        self.server = server
        self.base = f"http://127.0.0.1:{server.server_address[1]}"
        self.time = server.time
        (folder / "knowledge" / "case" / "sources").mkdir(parents=True)
        (folder / "knowledge" / "case" / "sources" / "catalogue.md").write_text(
            "## Source\n", encoding="utf-8"
        )

    def plan(self, *paths: str, **changes: object) -> Path:
        raw: dict = {
            "source_id": "catalogue",
            "contact": "https://example.org/project",
            "delay_seconds": 5,
            "max_requests": 5,
            "requests": [
                {
                    "url": self.base + path,
                    "file": path.strip("/").replace("/", "-") + ".csv",
                }
                for path in paths
            ],
        }
        raw.update(changes)
        target = self.root / "plan.json"
        target.write_text(json.dumps(raw), encoding="utf-8")
        return target

    def run(self, *paths: str, **changes: object) -> dict[str, str]:
        entries = acquire(
            read_plan(self.plan(*paths, **changes)),
            self.root,
            self.time.sleep,
            self.time.clock,
        )
        return {entry.url.removeprefix(self.base): entry.outcome for entry in entries}

    @property
    def folder(self) -> Path:
        return self.root / "register" / "acquisitions" / "catalogue"

    def log(self) -> list[dict]:
        return json.loads((self.folder / LOG).read_text(encoding="utf-8"))["entries"]

    def paths(self) -> list[str]:
        return [path for path, _ in self.server.seen]


def check_saved(case: _Case) -> None:
    assert case.run("/a") == {"/robots.txt": "robots", "/a": "saved"}
    assert (case.folder / "a.csv").read_bytes() == BODY
    entry = case.log()[-1]
    assert entry["sha256"] == hashlib.sha256(BODY).hexdigest() and entry[
        "bytes"
    ] == len(BODY)
    assert (
        entry["last_modified"]
        and entry["status"] == 200
        and entry["content_type"] == "text/csv"
    )
    assert entry["finished"] and entry["host"] == host_key(case.base)
    assert not list(case.folder.glob("*.part"))
    kept = [path.name for path in case.folder.glob("robots-*.txt")]
    assert len(kept) == 1 and (case.folder / kept[0]).read_bytes() == ROBOTS


def check_agent(case: _Case) -> None:
    case.run("/a")
    agents = {agent for _, agent in case.server.seen}
    assert agents == {"findbuch-acquire/0.1 (+https://example.org/project)"}, agents


def check_robots_once_and_obeyed(case: _Case) -> None:
    outcomes = case.run("/a", "/private/b", "/c")
    assert outcomes["/private/b"] == "disallowed" and outcomes["/c"] == "saved"
    assert case.paths() == ["/robots.txt", "/a", "/c"], case.paths()


def check_robots_with_byte_order_mark(case: _Case) -> None:
    case.server.robots = (200, b"\xef\xbb\xbf" + ROBOTS)
    assert case.run("/private/b")["/private/b"] == "disallowed"


def check_pause(case: _Case) -> None:
    """The first request to a host needs no pause, every further one waits for the crawl delay of robots.txt."""
    case.run("/a", "/c")
    assert case.time.pauses == [7.0, 7.0], case.time.pauses


def check_pause_of_plan(case: _Case) -> None:
    case.run("/a", "/c", delay_seconds=30)
    assert case.time.pauses == [30.0, 30.0], case.time.pauses


def check_pause_after_long_response(case: _Case) -> None:
    """The pause starts when the response ends. Counted from the request, a long download would use it up."""
    case.run("/slow", "/c")
    assert case.time.pauses == [7.0, 7.0], case.time.pauses


def check_pause_across_runs(case: _Case) -> None:
    case.run("/a")
    case.time.pauses.clear()
    case.run("/c")
    assert len(case.time.pauses) == 2 and case.time.pauses[0] >= 5.0, case.time.pauses


def check_crawl_delay() -> None:
    assert (
        crawl_delay(["User-agent: *", "Crawl-delay: 2.5", "crawl-delay:10 # slow"])
        == 10.0
    )
    assert crawl_delay(["Crawl-delay: 2.5"]) == 2.5
    assert crawl_delay(["User-agent: *", "Disallow:"]) is None
    for line in (
        "Crawl-delay: soon",
        "Crawl-delay:",
        "Crawl-delay: -1",
        "Crawl-delay: nan",
    ):
        try:
            crawl_delay([line])
        except ValueError:
            continue
        raise AssertionError(f"read as a delay: {line}")


def check_unreadable_crawl_delay_closes_host(case: _Case) -> None:
    case.server.robots = (200, b"User-agent: *\nCrawl-delay: soon\n")
    assert case.run("/a") == {"/robots.txt": "failed", "/a": "not requested"}


def check_host_key() -> None:
    keys = {
        host_key(url)
        for url in (
            "https://Example.org/a",
            "https://example.org:443/b",
            "https://example.org./c",
        )
    }
    assert keys == {"https://example.org:443"}, keys
    assert host_key("https://example.org:8443/a") != host_key("https://example.org/a")


def check_kept(case: _Case) -> None:
    case.run("/a")
    before = len(case.server.seen)
    assert case.run("/a") == {"/a": "kept"}
    assert len(case.server.seen) == before
    log = case.log()
    assert len(log) == 3 and log[-1]["sha256"] == hashlib.sha256(BODY).hexdigest()


def check_refusal_closes_host(case: _Case) -> None:
    for path, outcome in (
        ("/forbidden", "refused"),
        ("/throttled", "refused"),
        ("/broken", "failed"),
    ):
        case.server.seen.clear()
        outcomes = case.run(path, "/c" + path.strip("/"))
        assert (
            outcomes[path] == outcome
            and outcomes["/c" + path.strip("/")] == "not requested"
        ), outcomes
        assert case.paths()[-1] == path, case.paths()


def check_unusable_robots_closes_host(case: _Case) -> None:
    for number, (status, outcome) in enumerate(
        ((403, "refused"), (429, "refused"), (503, "failed"), (302, "failed"))
    ):
        case.server.robots = (status, b"")
        case.server.seen.clear()
        path = f"/a{number}"
        assert case.run(path) == {"/robots.txt": outcome, path: "not requested"}
        assert case.paths() == ["/robots.txt"]


def check_missing_robots_allows(case: _Case) -> None:
    case.server.robots = (404, b"")
    assert case.run("/a")["/a"] == "saved"


def check_redirect_not_followed(case: _Case) -> None:
    outcomes = case.run("/moved", "/gone", "/a")
    assert (
        outcomes["/moved"] == "redirect"
        and outcomes["/gone"] == "missing"
        and outcomes["/a"] == "saved"
    )
    assert not (case.folder / "moved.csv").exists()


def check_size_limit(case: _Case) -> None:
    plan = case.plan("/a")
    raw = json.loads(plan.read_text(encoding="utf-8"))
    raw["requests"][0]["max_bytes"] = 4
    plan.write_text(json.dumps(raw), encoding="utf-8")
    entries = acquire(read_plan(plan), case.root, case.time.sleep, case.time.clock)
    assert entries[-1].outcome == "failed" and "larger than" in (entries[-1].note or "")
    assert not list(case.folder.glob("a.csv*"))


def check_unwritable_file_costs_no_request(case: _Case) -> None:
    """A folder stands where the partial download would be written, so the file cannot be opened."""
    (case.folder / "a.csv.part").mkdir(parents=True)
    entries = acquire(
        read_plan(case.plan("/a", "/c")), case.root, case.time.sleep, case.time.clock
    )
    outcomes = {entry.url.removeprefix(case.base): entry.outcome for entry in entries}
    assert outcomes["/a"] == "failed" and outcomes["/c"] == "saved", outcomes
    assert "/a" not in case.paths()


def check_no_profile(case: _Case) -> None:
    (case.root / "knowledge" / "case" / "sources" / "catalogue.md").unlink()
    _refused(lambda: case.run("/a"), "without its profile")
    assert case.server.seen == []


def check_refused_plans(case: _Case) -> None:
    def one(url: str, file: str, **more: object) -> dict:
        return {"requests": [{"url": url, "file": file, **more}]}

    good = case.base + "/a"
    for changes, fragment in (
        ({"contact": "Mozilla/5.0"}, "contact"),
        ({"contact": None}, "contact"),
        ({"contact": "https://exämple.org"}, "contact"),
        ({"delay_seconds": 0.1}, "floor"),
        ({"delay_seconds": True}, "floor"),
        ({"max_requests": 1}, "max_requests is 1"),
        ({"max_requests": None}, "max_requests is missing"),
        ({"source_id": "../x"}, "source_id"),
        (one(good, "../a.csv"), "outside"),
        (one(good, "/a.csv"), "outside"),
        (one(good, "C:/a.csv"), "Windows refuses"),
        (one(good, "a\\b.csv"), "malformed"),
        (one(good, "a.csv:stream"), "Windows refuses"),
        (one(good, "aux.csv"), "Windows refuses"),
        (one(good, "a.csv."), "dot or space"),
        (one(good, ".hidden"), "dot or space"),
        (one(good, LOG.upper()), "reserved"),
        (one(good, "Robots-x.txt"), "reserved"),
        (one(good, "a.PART"), "reserved"),
        (one(good, "a.csv", max_bytes=0), "max_bytes"),
        (one("http://example.org/a", "a.csv"), "not https"),
        (one("file:///etc/passwd", "a.csv"), "no host"),
        (one("https://example.org/ä", "a.csv"), "ASCII"),
        (one("https://example.org:x/a", "a.csv"), "parsed"),
        (
            {
                "requests": [
                    {"url": good, "file": "a.csv"},
                    {"url": good, "file": "A.csv"},
                ]
            },
            "twice",
        ),
        (
            {"requests": [{"url": good, "file": "a"}, {"url": good, "file": "a/b"}]},
            "inside another",
        ),
    ):
        _refused(
            lambda changes=changes: read_plan(case.plan("/a", "/c", **changes)),
            fragment,
        )
    assert case.server.seen == []


def _refused(step: Callable[[], object], fragment: str) -> None:
    try:
        step()
    except PlanError as error:
        assert fragment in str(error), f"{fragment!r} not in {error}"
    else:
        raise AssertionError(f"not refused: {fragment}")


SERVED = [
    check_saved,
    check_agent,
    check_robots_once_and_obeyed,
    check_robots_with_byte_order_mark,
    check_pause,
    check_pause_of_plan,
    check_pause_after_long_response,
    check_pause_across_runs,
    check_unreadable_crawl_delay_closes_host,
    check_kept,
    check_refusal_closes_host,
    check_unusable_robots_closes_host,
    check_missing_robots_allows,
    check_redirect_not_followed,
    check_size_limit,
    check_unwritable_file_costs_no_request,
    check_no_profile,
    check_refused_plans,
]
PLAIN = [check_crawl_delay, check_host_key]


def _served(check: Callable[[_Case], None]) -> None:
    server = _Server(("127.0.0.1", 0), _Handler)
    server.seen, server.time = [], _Clock()
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with tempfile.TemporaryDirectory() as folder:
            check(_Case(Path(folder), server))
    finally:
        server.shutdown()
        server.server_close()


def main() -> int:
    steps = [(check.__name__, lambda check=check: _served(check)) for check in SERVED]
    steps += [(check.__name__, check) for check in PLAIN]
    failed = 0
    for name, step in steps:
        try:
            step()
            print(f"ok      {name}")
        except AssertionError as error:
            failed += 1
            print(f"FAILED  {name}: {error}")
    print(f"{len(steps) - failed} of {len(steps)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
