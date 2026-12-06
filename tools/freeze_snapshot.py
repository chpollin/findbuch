# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib==7.6.0"]
# ///
"""Freeze the register as a snapshot with a manifest, verify a snapshot, and write its findbuch:Snapshot node.

Regime: a single-file script of the reference building block in tools/. A case copies it into its scripts/ or
imports its functions. It follows knowledge/procedure/freeze.md.

Data flow:
- freeze: register/ -> a copy in snapshots/<snapshot_id>/, named by the UTC time of freezing to the second such as
  2026-12-05T103015Z -> manifest.json in that folder -> the SHA-256 of the manifest, which the case records in
  knowledge/case/data.md, apart from the snapshot.
- manifest: any folder -> manifest.json in it.
- verify: a folder and the manifest checksum taken from knowledge/case/data.md -> exit 0 or every refusal.
- node: a verified folder -> the snapshot node as Turtle, with the manifest checksum as findbuch:checksum and the
  time in the folder name as dcterms:created, in UTC with Z and to the second.

The manifest is manifest.json in the folder it describes. It lists every other file as path, byte count and
SHA-256, sorted by path, with paths relative to the folder and written with forward slashes, and it is written
as UTF-8 with line feeds, so that the same folder always gives the same manifest bytes and the same checksum.
Files are hashed as their bytes. A text file hashes the same on every clone only because .gitattributes fixes
line feeds.

verify refuses, collecting every problem: a manifest whose checksum differs from the expected one, a listed file
that is missing, a file whose byte count or checksum differs, a path listed twice, a path that is absolute or
leads outside the folder, and a file in the folder that the manifest does not list.

Usage:
    python -X utf8 tools/freeze_snapshot.py freeze register snapshots
    python -X utf8 tools/freeze_snapshot.py manifest FOLDER
    python -X utf8 tools/freeze_snapshot.py verify snapshots/2026-12-05T103015Z SHA256
    python -X utf8 tools/freeze_snapshot.py node snapshots/2026-12-05T103015Z SHA256 \
        --node https://example.invalid/case/snapshot-2026-12-05T103015Z --out build/snapshot.ttl
The exit code is 0 only if the step succeeded.
"""

import argparse
import hashlib
import json
import re
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

import rdflib
from rdflib import RDF, XSD, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS

MANIFEST = "manifest.json"
FB = Namespace("https://chpollin.github.io/findbuch#")
SNAPSHOT_ID = re.compile(
    r"^([0-9]{4}-[0-9]{2}-[0-9]{2})T([0-9]{2})([0-9]{2})([0-9]{2})Z$"
)
UTC_TIME = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")


class ManifestError(ValueError):
    """A snapshot is refused. Every problem is one line of the message."""

    def __init__(self, problems: list[str]) -> None:
        self.problems = problems
        super().__init__("\n".join(problems))


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _files(folder: Path) -> list[str]:
    """Every file below the folder except the manifest, as sorted relative paths with forward slashes."""
    return sorted(
        path.relative_to(folder).as_posix()
        for path in folder.rglob("*")
        if path.is_file() and path.relative_to(folder).as_posix() != MANIFEST
    )


def manifest_bytes(folder: Path) -> bytes:
    """The manifest of a folder in its one stable serialisation."""
    entries = []
    for name in _files(folder):
        content = (folder / name).read_bytes()
        entries.append({"path": name, "bytes": len(content), "sha256": sha256(content)})
    text = json.dumps({"files": entries}, indent=2, ensure_ascii=False) + "\n"
    return text.encode("utf-8")


def write_manifest(folder: Path) -> str:
    """Write manifest.json into the folder and return its SHA-256.

    An existing manifest is never changed. If it differs from the one the folder gives now, the folder changed
    after it was frozen, and the step stops.
    """
    data = manifest_bytes(folder)
    target = folder / MANIFEST
    if target.exists():
        if target.read_bytes() != data:
            raise ManifestError(
                [
                    f"{target} exists and differs from the files of the folder, which changed after freezing"
                ]
            )
        return sha256(data)
    temporary = folder / f".{MANIFEST}.tmp"
    temporary.write_bytes(data)
    temporary.replace(target)
    return sha256(data)


def _inside(folder: Path, name: object) -> Path | None:
    """Return the file a manifest path names, or None if the path is malformed or leads outside the folder."""
    if not isinstance(name, str) or not name or "\\" in name:
        return None
    pure = PurePosixPath(name)
    if pure.is_absolute() or ".." in pure.parts or re.match(r"^[A-Za-z]:", name):
        return None
    path = (folder / pure).resolve()
    return path if path.is_relative_to(folder.resolve()) else None


def verify(folder: Path, expected: str) -> list[dict]:
    """Verify a folder against its manifest and the expected manifest checksum, and return the manifest entries.

    Raises ManifestError with every problem found.
    """
    target = folder / MANIFEST
    if not target.is_file():
        raise ManifestError([f"{target} is missing"])
    data = target.read_bytes()
    if sha256(data) != expected.lower().removeprefix("sha256:"):
        raise ManifestError(
            [
                f"{target} has checksum {sha256(data)}, expected {expected}, so the manifest changed"
            ]
        )
    try:
        entries = json.loads(data)["files"]
        if not isinstance(entries, list) or not all(
            isinstance(e, dict) for e in entries
        ):
            raise TypeError
    except (ValueError, KeyError, TypeError):
        raise ManifestError([f"{target} is no manifest with a list of files"]) from None
    problems: list[str] = []
    listed: set[str] = set()
    for entry in entries:
        name = entry.get("path")
        path = _inside(folder, name)
        if path is None:
            problems.append(
                f"{name!r}: the path is malformed, absolute or leads outside the folder"
            )
            continue
        if name in listed:
            problems.append(f"{name}: listed twice")
            continue
        listed.add(name)
        if not path.is_file():
            problems.append(f"{name}: listed and missing")
            continue
        content = path.read_bytes()
        if len(content) != entry.get("bytes") or sha256(content) != entry.get("sha256"):
            problems.append(f"{name}: byte count or checksum differs from the manifest")
    problems += [
        f"{name}: in the folder and not in the manifest"
        for name in _files(folder)
        if name not in listed
    ]
    if problems:
        raise ManifestError(problems)
    return entries


def frozen_time(snapshot_id: str) -> str:
    """The time of freezing as an xsd:dateTime value, from a snapshot id such as 2026-12-05T103015Z."""
    match = SNAPSHOT_ID.match(snapshot_id)
    if match is None:
        raise ManifestError(
            [f"{snapshot_id!r} is no snapshot id of the form yyyy-mm-ddThhmmssZ"]
        )
    day, hour, minute, second = match.groups()
    return f"{day}T{hour}:{minute}:{second}Z"


def snapshot_graph(node: URIRef, manifest_sha: str, frozen: str) -> Graph:
    """The one snapshot node the build adds to the graph, and nothing else."""
    if not UTC_TIME.match(frozen):
        raise ManifestError(
            [f"{frozen!r} is no time in UTC written as yyyy-mm-ddThh:mm:ssZ"]
        )
    rdflib.NORMALIZE_LITERALS = False
    graph = Graph()
    graph.bind("findbuch", FB)
    graph.bind("dcterms", DCTERMS)
    graph.add((node, RDF.type, FB.Snapshot))
    graph.add(
        (
            node,
            FB.checksum,
            Literal(f"sha256:{manifest_sha.lower().removeprefix('sha256:')}"),
        )
    )
    graph.add(
        (node, DCTERMS.created, Literal(frozen, datatype=XSD.dateTime, normalize=False))
    )
    return graph


def freeze(
    register: Path, snapshots: Path, now: datetime | None = None
) -> tuple[Path, str]:
    """Copy the register into a new snapshot folder named by the UTC time, write its manifest and verify it.

    The copy is made in a temporary folder beside its target and moved into place only after it verified, so
    an interrupted run leaves no folder that looks like a snapshot.
    """
    stamp = (now or datetime.now(UTC)).strftime("%Y-%m-%dT%H%M%SZ")
    target = snapshots / stamp
    if target.exists():
        raise ManifestError([f"{target} exists, and a snapshot is never changed"])
    temporary = snapshots / f".{stamp}.tmp"
    shutil.copytree(register, temporary)
    checksum = write_manifest(temporary)
    verify(temporary, checksum)
    temporary.rename(target)
    return target, checksum


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    steps = parser.add_subparsers(dest="step", required=True)
    step = steps.add_parser(
        "freeze", help="copy the register into a new snapshot with its manifest"
    )
    step.add_argument("register", type=Path)
    step.add_argument("snapshots", type=Path)
    step = steps.add_parser("manifest", help="write the manifest of a folder")
    step.add_argument("folder", type=Path)
    step = steps.add_parser("verify", help="verify a folder against its manifest")
    step.add_argument("folder", type=Path)
    step.add_argument(
        "sha256", help="the manifest checksum recorded in knowledge/case/data.md"
    )
    step = steps.add_parser(
        "node", help="verify a snapshot and write its findbuch:Snapshot node"
    )
    step.add_argument("folder", type=Path)
    step.add_argument(
        "sha256", help="the manifest checksum recorded in knowledge/case/data.md"
    )
    step.add_argument(
        "--node",
        required=True,
        help="the IRI of the snapshot node in the case namespace",
    )
    step.add_argument(
        "--frozen", help="the time of freezing, by default read from the folder name"
    )
    step.add_argument(
        "--out", type=Path, help="Turtle file to write, by default standard output"
    )
    args = parser.parse_args()
    try:
        if args.step == "freeze":
            target, checksum = freeze(args.register, args.snapshots)
            print(f"froze {target} with manifest checksum {checksum}")
        elif args.step == "manifest":
            print(
                f"wrote {args.folder / MANIFEST} with checksum {write_manifest(args.folder)}"
            )
        elif args.step == "verify":
            entries = verify(args.folder, args.sha256)
            print(f"verified {args.folder}, {len(entries)} files as listed")
        else:
            verify(args.folder, args.sha256)
            frozen = args.frozen or frozen_time(args.folder.resolve().name)
            turtle = snapshot_graph(URIRef(args.node), args.sha256, frozen).serialize(
                format="turtle"
            )
            if args.out:
                args.out.parent.mkdir(parents=True, exist_ok=True)
                args.out.write_text(turtle, encoding="utf-8", newline="\n")
                print(f"wrote {args.out}")
            else:
                sys.stdout.write(turtle)
    except ManifestError as error:
        for problem in error.problems:
            print(f"REFUSED  {problem}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
