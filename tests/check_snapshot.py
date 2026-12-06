# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib==7.6.0"]
# ///
"""Check tools/freeze_snapshot.py, the manifest, its verification and the snapshot node, on an invented register.

Data flow: each check writes a small invented register into a temporary folder, freezes it or writes its
manifest, changes one thing and expects the refusal knowledge/procedure/freeze.md names for it, or expects the
snapshot node the build adds. Nothing outside the temporary folder is read or written.

Refusals covered: a changed byte, a missing file, a file the manifest does not list, a path listed twice, a path
outside the folder, an absolute path, a manifest whose checksum differs from the recorded one, and a manifest that
would change after freezing.

Usage: python -X utf8 tests/check_snapshot.py. The exit code is 0 only if every check passes.
"""

import json
import subprocess
import sys
import tempfile
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import rdflib
from rdflib import RDF, XSD, Graph, Namespace, URIRef
from rdflib.namespace import DCTERMS

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from freeze_snapshot import (  # noqa: E402
    MANIFEST,
    ManifestError,
    freeze,
    frozen_time,
    sha256,
    snapshot_graph,
    verify,
    write_manifest,
)

FB = Namespace("https://chpollin.github.io/findbuch#")
EX = Namespace("https://example.org/case/")
NOW = datetime(2026, 1, 25, 12, 0, 0, tzinfo=UTC)
# An invented register, written in reverse order so that the manifest order cannot follow the order of writing.
REGISTER = {
    "records.ttl": "ex:r1 a findbuch:Record .\n",
    "case-lists.ttl": "ex:objectKindList a skos:ConceptScheme .\n",
    "acquisitions/catalogue/export.csv": "id;title\n1;Brief\n",
}


def _register(folder: Path) -> Path:
    register = folder / "register"
    for name in reversed(REGISTER):
        path = register / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(REGISTER[name].encode("utf-8"))
    return register


def _frozen(folder: Path) -> tuple[Path, str]:
    return freeze(_register(folder), folder / "snapshots", NOW)


def _refused(folder: Path, checksum: str, fragment: str) -> None:
    try:
        verify(folder, checksum)
    except ManifestError as error:
        assert any(fragment in p for p in error.problems), error.problems
        return
    raise AssertionError(f"no refusal, expected one naming {fragment!r}")


def _rewrite(snapshot: Path, change: Callable[[list[dict]], None]) -> str:
    """Change the entries of the manifest and return the checksum of the changed manifest."""
    manifest = snapshot / MANIFEST
    entries = json.loads(manifest.read_bytes())["files"]
    change(entries)
    data = (json.dumps({"files": entries}, indent=2, ensure_ascii=False) + "\n").encode(
        "utf-8"
    )
    manifest.write_bytes(data)
    return sha256(data)


def manifest_lists_every_file_in_a_stable_order() -> None:
    with tempfile.TemporaryDirectory() as folder:
        snapshot, checksum = _frozen(Path(folder))
        assert snapshot.name == "2026-01-25T120000Z", snapshot.name
        entries = json.loads((snapshot / MANIFEST).read_bytes())["files"]
        assert [e["path"] for e in entries] == sorted(REGISTER), entries
        for entry in entries:
            content = REGISTER[entry["path"]].encode("utf-8")
            assert entry["bytes"] == len(content) and entry["sha256"] == sha256(
                content
            ), entry
        assert sha256((snapshot / MANIFEST).read_bytes()) == checksum
        assert write_manifest(snapshot) == checksum, (
            "writing the manifest again changed it"
        )
        assert b"\r\n" not in (snapshot / MANIFEST).read_bytes()


def intact_snapshot_verifies() -> None:
    with tempfile.TemporaryDirectory() as folder:
        snapshot, checksum = _frozen(Path(folder))
        assert len(verify(snapshot, checksum)) == len(REGISTER)
        assert len(verify(snapshot, f"sha256:{checksum.upper()}")) == len(REGISTER)


def changed_byte_is_refused() -> None:
    with tempfile.TemporaryDirectory() as folder:
        snapshot, checksum = _frozen(Path(folder))
        path = snapshot / "records.ttl"
        data = bytearray(path.read_bytes())
        data[0] ^= 1
        path.write_bytes(bytes(data))
        _refused(snapshot, checksum, "records.ttl: byte count or checksum differs")


def missing_file_is_refused() -> None:
    with tempfile.TemporaryDirectory() as folder:
        snapshot, checksum = _frozen(Path(folder))
        (snapshot / "case-lists.ttl").unlink()
        _refused(snapshot, checksum, "case-lists.ttl: listed and missing")


def extra_file_is_refused() -> None:
    with tempfile.TemporaryDirectory() as folder:
        snapshot, checksum = _frozen(Path(folder))
        (snapshot / "acquisitions" / "catalogue" / "later.csv").write_bytes(b"id\n2\n")
        _refused(
            snapshot,
            checksum,
            "acquisitions/catalogue/later.csv: in the folder and not in the manifest",
        )


def duplicate_entry_is_refused() -> None:
    with tempfile.TemporaryDirectory() as folder:
        snapshot, _ = _frozen(Path(folder))
        checksum = _rewrite(snapshot, lambda entries: entries.append(dict(entries[0])))
        _refused(snapshot, checksum, "listed twice")


def path_outside_the_folder_is_refused() -> None:
    with tempfile.TemporaryDirectory() as folder:
        snapshot, _ = _frozen(Path(folder))
        outside = snapshot.parent / "outside.txt"
        outside.write_bytes(b"x")
        entry = {"path": "../outside.txt", "bytes": 1, "sha256": sha256(b"x")}
        checksum = _rewrite(snapshot, lambda entries: entries.append(entry))
        _refused(snapshot, checksum, "leads outside the folder")


def absolute_path_is_refused() -> None:
    with tempfile.TemporaryDirectory() as folder:
        snapshot, _ = _frozen(Path(folder))
        target = (snapshot / "records.ttl").resolve().as_posix()
        checksum = _rewrite(
            snapshot,
            lambda entries: entries.__setitem__(0, {**entries[0], "path": target}),
        )
        _refused(snapshot, checksum, "leads outside the folder")


def changed_manifest_is_refused() -> None:
    with tempfile.TemporaryDirectory() as folder:
        snapshot, checksum = _frozen(Path(folder))
        _rewrite(snapshot, lambda entries: entries.pop())
        _refused(snapshot, checksum, "so the manifest changed")


def manifest_is_never_rewritten() -> None:
    with tempfile.TemporaryDirectory() as folder:
        snapshot, _ = _frozen(Path(folder))
        (snapshot / "records.ttl").write_bytes(b"changed\n")
        try:
            write_manifest(snapshot)
        except ManifestError as error:
            assert "changed after freezing" in str(error), error
            return
        raise AssertionError("a manifest was rewritten after freezing")


def snapshot_is_never_frozen_twice_under_one_name() -> None:
    with tempfile.TemporaryDirectory() as folder:
        _frozen(Path(folder))
        try:
            freeze(Path(folder) / "register", Path(folder) / "snapshots", NOW)
        except ManifestError as error:
            assert "never changed" in str(error), error
            return
        raise AssertionError("a second snapshot overwrote the first")


def snapshot_node_carries_checksum_and_time() -> None:
    rdflib.NORMALIZE_LITERALS = True
    graph = snapshot_graph(EX.snap, "ABC123", frozen_time("2026-01-25T120000Z"))
    assert set(graph.subjects()) == {EX.snap}
    assert (EX.snap, RDF.type, FB.Snapshot) in graph
    assert str(graph.value(EX.snap, FB.checksum)) == "sha256:abc123"
    created = graph.value(EX.snap, DCTERMS.created)
    assert (
        str(created) == "2026-01-25T12:00:00Z" and created.datatype == XSD.dateTime
    ), repr(created)
    for bad in ("2026-01-25T12:00Z", "2026-01-25 120000Z"):
        try:
            frozen_time(bad)
        except ManifestError:
            continue
        raise AssertionError(f"{bad!r} was read as a snapshot id")


def command_line_writes_the_node_of_a_verified_snapshot() -> None:
    with tempfile.TemporaryDirectory() as folder:
        snapshot, checksum = _frozen(Path(folder))
        out = Path(folder) / "snapshot.ttl"
        tool = str(ROOT / "tools" / "freeze_snapshot.py")
        node = "https://example.org/case/snap"
        run = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                tool,
                "node",
                str(snapshot),
                checksum,
                "--node",
                node,
                "--out",
                str(out),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        assert run.returncode == 0, run.stderr
        rdflib.NORMALIZE_LITERALS = False
        graph = Graph().parse(out)
        assert str(graph.value(URIRef(node), DCTERMS.created)) == "2026-01-25T12:00:00Z"
        (snapshot / "records.ttl").write_bytes(b"changed\n")
        run = subprocess.run(
            [sys.executable, "-X", "utf8", tool, "verify", str(snapshot), checksum],
            capture_output=True,
            text=True,
            check=False,
        )
        assert run.returncode == 1 and "records.ttl" in run.stderr, run.stderr


CHECKS: list[Callable[[], None]] = [
    manifest_lists_every_file_in_a_stable_order,
    intact_snapshot_verifies,
    changed_byte_is_refused,
    missing_file_is_refused,
    extra_file_is_refused,
    duplicate_entry_is_refused,
    path_outside_the_folder_is_refused,
    absolute_path_is_refused,
    changed_manifest_is_refused,
    manifest_is_never_rewritten,
    snapshot_is_never_frozen_twice_under_one_name,
    snapshot_node_carries_checksum_and_time,
    command_line_writes_the_node_of_a_verified_snapshot,
]


def main() -> int:
    failed = 0
    for check in CHECKS:
        name = check.__name__.replace("_", " ")
        try:
            check()
        except AssertionError as error:
            failed += 1
            print(f"FAIL  {name}: {error}")
            continue
        print(f"ok    {name}")
    print(f"snapshot checks passed {len(CHECKS) - failed} of {len(CHECKS)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
