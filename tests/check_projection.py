# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib==7.6.0", "pyshacl==0.31.0", "jsonschema==4.25.0"]
# ///
"""Check tools/build_projection.py and model/viewer.schema.json on the fixture and its extension for the viewer.

Data flow: tests/fixtures/example.ttl and tests/fixtures/viewer-extension.ttl are read as one graph, validated against
the shapes and given their statuses again by tools/compute_status.py, which must return the statuses the files
state. build() projects the graph, and the projection must conform to the schema, equal the committed projection of
the viewer, carry every status, producer kind and kind of not-knowing the graph can hold on what the work page
draws, and derive the holders FR-27 names. Variations show that the build refuses an unbuilt graph, that a rejected
holder connection and a link of the kind part of act as FR-27 says, that a withheld source loses its words and its
records, and that the schema rejects planted faults. The last check runs the command line.

Usage: python -X utf8 tests/check_projection.py. The exit code is 0 only if every check passes.
"""

import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import rdflib
from rdflib import Graph, Namespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from build_projection import (  # noqa: E402
    ProjectionError,
    build,
    load_graph,
    schema_errors,
)
from compute_status import compute_status  # noqa: E402
from validate_graph import validate  # noqa: E402

rdflib.NORMALIZE_LITERALS = False
FB = Namespace("https://chpollin.github.io/findbuch#")
EX = Namespace("https://example.org/case/")
FILES = [
    ROOT / "tests" / "fixtures" / "example.ttl",
    ROOT / "tests" / "fixtures" / "viewer-extension.ttl",
]
MODEL = Graph().parse(ROOT / "model" / "core.ttl")
COMMITTED = ROOT / "viewer" / "public" / "cases" / "musterland.json"
# The arguments the committed projection was built with, which viewer/README.md names.
ARGS = {
    "case_key": "musterland",
    "title": "Musterland, Archiv und Briefe",
    "language": "de",
    "invented": True,
    "built": "2026-01-25T12:00:00Z",
}
failures: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        failures.append(message)


def _graph() -> Graph:
    return load_graph(FILES)


def check_fixture() -> None:
    graph = _graph()
    report = validate(graph, MODEL, Graph().parse(ROOT / "model" / "core-shapes.ttl"))
    check(
        report["conforms"],
        f"the fixture with its extension breaks the shapes: {report['groups']}",
    )
    stated = dict(graph.subject_objects(FB.status))
    graph.remove((None, FB.status, None))
    compute_status(graph, MODEL)
    check(
        dict(graph.subject_objects(FB.status)) == stated,
        "a status of the fixture does not follow from its decisions",
    )


def check_projection() -> dict:
    projection = build(_graph(), model=MODEL, **ARGS)
    check(
        not schema_errors(projection),
        f"the projection breaks the schema: {schema_errors(projection)[:5]}",
    )
    committed = json.loads(COMMITTED.read_text(encoding="utf-8"))
    check(
        committed == projection,
        f"{COMMITTED.relative_to(ROOT)} differs from a fresh build, rebuild it",
    )

    rows = [r for s in projection["sources"] for r in s["rows"]]
    drawn = [r for r in rows if r["proof"]["status"] != "rejected"]
    statuses = {r["proof"]["status"] for r in rows}
    for status in ("proposal", "confirmed", "doubted", "rejected"):
        check(status in statuses, f"no reach or gap with the status {status}")
    claims = [d["proof"]["status"] for r in projection["records"] for d in r["datings"]]
    check("confirmedByRule" in claims, "no dating confirmed by rule")
    for kind in ("llmAgent", "ruleProgram", "person"):
        check(
            any(r["proof"]["producerKind"] == kind for r in drawn),
            f"no drawn reach or gap produced by {kind}",
        )
    kinds = {r["notKnowing"] for r in drawn}
    for kind in (
        "absenceStated",
        "noResult",
        "notChecked",
        "partlyTaken",
        "notCounted",
        "nothingTaken",
    ):
        check(kind in kinds, f"no drawn reach or gap of the kind of not-knowing {kind}")
    check(any(r["notKnowing"] for r in projection["records"]), "no undated record")
    check(
        any(h["notKnowing"] for h in projection["holders"]), "no holder without a place"
    )
    check(any(h["place"] for h in projection["holders"]), "no holder with a place")
    groups = {s["key"]: s["holder"] for s in projection["sources"]}
    check(
        groups.get("v-union") == "_several",
        "the union list does not stand under several holders",
    )
    check(groups.get("parish") == "_none", "the placeholder source has a holder")
    check(
        groups.get("catalogue") == "archive",
        "the catalogue does not stand under the archive",
    )
    holders = {r["key"]: r["holders"] for r in projection["records"]}
    check(
        holders.get("r-draft") == ["archive"],
        "the draft does not inherit its holder through findbuch:within",
    )
    check(
        holders.get("r-letter-ed") == [],
        "a link of the kind same thing passed a holder on",
    )
    totals = {h["key"]: h["counts"]["sources"] for h in projection["holders"]}
    check(
        sum(totals.values()) == len(projection["sources"]),
        "the holder counts do not add up to the sources",
    )
    return projection


def check_variations(projection: dict) -> None:
    unbuilt = _graph()
    unbuilt.remove((None, FB.status, None))
    try:
        build(unbuilt, model=MODEL, **ARGS)
        failures.append("the build projected a graph without statuses")
    except ProjectionError as error:
        check(
            "compute_status" in str(error),
            "the refusal of an unbuilt graph does not name the step to run",
        )

    # Without its own holder connection, the portal letter takes the holder of the estate through the part-of link.
    graph = _graph()
    graph.remove((EX["st-holder-portal"], None, None))
    found = {
        r["key"]: r["holders"] for r in build(graph, model=MODEL, **ARGS)["records"]
    }
    check(
        found.get("r-letter-portal") == ["archive"],
        "a link of the kind part of passed no holder on",
    )

    # A rejected holder connection derives no holder, so the report stands without one.
    graph = _graph()
    graph.set((EX["st-holder-report"], FB.status, FB["status-rejected"]))
    groups = {
        s["key"]: s["holder"] for s in build(graph, model=MODEL, **ARGS)["sources"]
    }
    check(
        groups.get("report") == "_none", "a rejected holder connection derived a holder"
    )

    withheld = build(
        _graph(), model=MODEL, withheld={"catalogue", "empty-search"}, **ARGS
    )
    source = next(s for s in withheld["sources"] if s["key"] == "catalogue")
    check(
        source["title"] is None and source["restricted"],
        "a withheld source kept its title",
    )
    check(
        all(r["source"] != "catalogue" for r in withheld["records"]),
        "a withheld source kept its records",
    )
    check(
        all(
            r["restricted"]
            and r["query"] is None
            and (r["part"] is None or r["part"]["label"] == r["key"])
            for r in source["rows"]
        ),
        "a row of a withheld source kept the words that name its records",
    )
    gap = next(
        r for s in withheld["sources"] for r in s["rows"] if r["key"] == "empty-search"
    )
    check(
        gap["query"] is None and gap["part"]["label"] == "empty-search",
        "a withheld row kept its words",
    )

    planted = {
        "an unknown status": lambda p: p["sources"][0]["rows"][0]["proof"].update(
            status="maybe"
        ),
        "a gap with a count": lambda p: next(
            r for s in p["sources"] for r in s["rows"] if r["kind"] == "gap"
        ).update(taken=3),
        "a reach without a unit": lambda p: next(
            r for s in p["sources"] for r in s["rows"] if r["kind"] == "reach"
        ).update(unit=None),
        "a kind of not-knowing outside the list": lambda p: p["sources"][0]["rows"][
            0
        ].update(notKnowing="unknown"),
        "an address that is no web address": lambda p: p["sources"][0].update(
            address="javascript:alert(1)"
        ),
        "another contract": lambda p: p.update(contract="findbuch-viewer/9"),
    }
    for name, plant in planted.items():
        broken = copy.deepcopy(projection)
        plant(broken)
        check(bool(schema_errors(broken)), f"the schema accepts {name}")


def check_command() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "case.json"
        run = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(ROOT / "tools" / "build_projection.py"),
                *map(str, FILES),
                "--case",
                "musterland",
                "--title",
                ARGS["title"],
                "--language",
                "de",
                "--invented",
                "--built",
                ARGS["built"],
                "--out",
                str(out),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        check(run.returncode == 0, f"the command failed: {run.stderr}")
        if run.returncode == 0:
            check(
                out.read_text(encoding="utf-8")
                == COMMITTED.read_text(encoding="utf-8"),
                "the command wrote another file",
            )
        bad = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(ROOT / "tools" / "build_projection.py"),
                *map(str, FILES),
                "--case",
                "musterland",
                "--title",
                "x",
                "--language",
                "de",
                "--count-unit",
                "nothing",
                "--out",
                str(out),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        check(
            bad.returncode == 1,
            "the command accepted a count unit the model does not have",
        )


def main() -> int:
    check_fixture()
    projection = check_projection()
    check_variations(projection)
    check_command()
    for failure in failures:
        print(f"FAIL {failure}")
    print(f"check_projection: {len(failures)} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
