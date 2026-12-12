# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib==7.6.0", "pyshacl==0.31.0", "jsonschema==4.25.0"]
# ///
"""Check tools/build_projection.py and model/viewer.schema.json on the fixture and its extension for the viewer.

Data flow: tests/fixtures/example.ttl and tests/fixtures/viewer-extension.ttl are read as one graph, validated against
the shapes and given their statuses again by tools/compute_status.py, which must return the statuses the files
state. build() projects the graph, and the projection must conform to the schema, equal the committed projection of
the viewer, carry every status, producer kind and kind of not-knowing the graph can hold on what the work page
draws, derive the holders FR-27 names, and derive the parties: every identity state of FR-28, the occurrences per
source that the fixture rows give, and holders counted on their own connections only. Variations show that the build
refuses an unbuilt graph, that a rejected holder connection and a link of the kind part of act as FR-27 says, that
one confirmed reconciliation identifies a node beside an open one, that a withheld source loses its words and its
records, that a withheld party loses its words everywhere and keeps its counts, and that the schema rejects planted
faults. The last check runs the command line.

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
COMMITTED = ROOT / "tests" / "fixtures" / "musterland.json"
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
    check_parties(projection)
    return projection


def _occurrences(projection: dict, key: str) -> dict[str, dict]:
    party = next((x for x in projection["parties"] if x["key"] == key), None)
    return {o["source"]: o for o in party["occurrences"]} if party else {}


def check_parties(projection: dict) -> None:
    parties = {x["key"]: x for x in projection["parties"]}
    states = [x["identity"]["state"] for x in projection["parties"]]
    for state in ("none", "open", "doubted", "confirmed", "rejectedOnly"):
        check(state in states, f"no party in the identity state {state}")
    order = ["doubted", "open", "none", "confirmed", "rejectedOnly"]
    check(
        [order.index(s) for s in states] == sorted(order.index(s) for s in states),
        "the parties do not stand in the order doubted, open, none, confirmed, rejected only",
    )
    check(
        set(parties)
        == {"anna", "archive", "carl", "family-beispiel", "library"}
        | {"museum", "musterdorf", "mustermund"},
        f"the parties are not the local nodes of the fixture: {sorted(parties)}",
    )
    # The rows of the fixture: the duke in three sources, one record of open role, two candidates the survey found.
    duke = _occurrences(projection, "mustermund")
    check(
        {s for s, o in duke.items() if o["records"]}
        == {"imageDb", "workIndex", "dataRepo"},
        "the duke does not occur in the image database, the index of works and the repository",
    )
    check(
        sum(o["roleOpen"] for o in duke.values()) == 1
        and duke["workIndex"]["roleOpen"] == 1,
        "the register entry of the duke is not the one record of open role",
    )
    check(
        duke["dataRepo"]["nameMatchOnly"] == 1,
        "the dataset is not counted as a name match alone",
    )
    check(
        parties["mustermund"]["identity"]["byStatus"] == {"proposal": 2},
        "the duke does not have two open candidates",
    )
    anna = _occurrences(projection, "anna")
    check(
        {s for s, o in anna.items() if o["records"]} == {"catalogue", "edition"},
        "Anna Beispiel does not occur in the catalogue and the edition",
    )
    check(
        anna.get("portal", {}).get("gaps") == ["empty-search"]
        and anna.get("imageDb", {}).get("gaps") == ["empty-open"],
        "the gaps that name Anna Beispiel are not in the portal and the image database",
    )
    carl = parties["carl"]
    check(
        not any(o["records"] for o in carl["occurrences"])
        and carl["identity"]["state"] == "open"
        and [c["proof"]["asserter"] for c in carl["identity"]["candidates"]]
        == ["source"],
        "Carl Muster is not a party without connection and with one reconciliation the source asserts",
    )
    check(
        carl["identity"]["candidates"][0]["sources"] == ["edition"]
        and "edition" not in _occurrences(projection, "carl"),
        "the record a reconciliation rests on created an occurrence or named no source",
    )
    # A holder counts its own connections, never those FR-27 lets a record inherit.
    check(
        _occurrences(projection, "archive")["catalogue"]["records"] == 1,
        "a holder counted records that inherit it through findbuch:within",
    )
    check(
        parties["library"]["identity"]["state"] == "confirmed"
        and parties["library"]["identity"]["byStatus"]
        == {"confirmed": 1, "proposal": 1},
        "the library is not identified by its confirmed candidate with the open one beside it",
    )
    for party in projection["parties"]:
        for o in party["occurrences"]:
            check(
                sum(o["byState"].values()) == o["records"],
                f"{party['key']} in {o['source']}: the states do not split the records",
            )
            check(
                all(r["records"] <= o["records"] for r in o["roles"])
                and o["roleOpen"] <= o["records"]
                and o["nameMatchOnly"] <= o["records"],
                f"{party['key']} in {o['source']}: an inclusive count exceeds the records",
            )
    gap_rows = {
        r["key"]: s["key"]
        for s in projection["sources"]
        for r in s["rows"]
        if r["kind"] == "gap"
    }
    for party in projection["parties"]:
        for o in party["occurrences"]:
            check(
                all(gap_rows.get(k) == o["source"] for k in o["gaps"]),
                f"{party['key']}: a gap key is no gap row of {o['source']}",
            )
    entities = {c["entity"] for r in projection["records"] for c in r["connections"]}
    check(entities <= set(parties), "a connection names a node that is no party")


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

    # A record and its scope can coexist. Reuse words from the isolated fixture.
    graph = _graph()
    scope = graph.value(EX.reach2, FB.refersTo)
    graph.add((EX.reach3, FB.refersTo, scope))

    def scope_label(data: dict) -> str:
        return next(
            row["part"]["label"]
            for source in data["sources"]
            for row in source["rows"]
            if row["key"] == "reach3"
        )

    base = scope_label(projection)
    for labels, suffix in [
        ({}, str(scope)),
        ({str(scope): "Personenregister"}, "Personenregister"),
    ]:
        result = build(graph, model=MODEL, scope_labels=labels, **ARGS)
        check(scope_label(result) == f"{base} ({suffix})", "lost record scope")
    hidden = build(graph, model=MODEL, withheld={"reach3"}, **ARGS)
    check(scope_label(hidden) == "reach3", "withheld row leaked its record scope")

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

    # One confirmed reconciliation identifies the node, the open one beside it no longer keeps it open; without the
    # confirmation the node is open again, and doubting the open one makes it doubted.
    graph = _graph()
    graph.set((EX["rec-library-a"], FB.status, FB["status-proposal"]))
    graph.remove((EX["v-dec6"], None, None))
    state = {
        x["key"]: x["identity"]["state"]
        for x in build(graph, model=MODEL, **ARGS)["parties"]
    }
    check(
        state.get("library") == "open",
        "a node with two open candidates is not open",
    )
    graph.set((EX["rec-library-b"], FB.status, FB["status-doubted"]))
    state = {
        x["key"]: x["identity"]["state"]
        for x in build(graph, model=MODEL, **ARGS)["parties"]
    }
    check(
        state.get("library") == "doubted",
        "a node with a doubted candidate is not doubted",
    )

    check_withheld_parties(projection)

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
        "a withheld party with its label": lambda p: p["parties"][0].update(
            restricted=True, search=""
        ),
        "an unknown identity state": lambda p: p["parties"][0]["identity"].update(
            state="maybe"
        ),
        "an occurrence without its split by state": lambda p: next(
            x for x in p["parties"] if x["occurrences"]
        )["occurrences"][0].pop("byState"),
    }
    for name, plant in planted.items():
        broken = copy.deepcopy(projection)
        plant(broken)
        check(bool(schema_errors(broken)), f"the schema accepts {name}")


def check_withheld_parties(projection: dict) -> None:
    """A withheld party keeps key, counts and states, and its words leave the party, the rows and the holders."""
    withheld = build(
        _graph(),
        model=MODEL,
        withheld={"anna", "archive", "v-union"},
        **ARGS,
    )
    parties = {x["key"]: x for x in withheld["parties"]}
    open_parties = {x["key"]: x for x in projection["parties"]}
    anna = parties["anna"]
    check(
        anna["restricted"] and anna["label"] is None and anna["search"] == "",
        "a withheld party kept its label or search words",
    )
    check(
        all(
            c["target"] is None and c["targetLabel"] is None
            for c in anna["identity"]["candidates"]
        ),
        "a withheld party kept the address of a candidate",
    )

    def strip(party: dict) -> dict:
        return {
            k: v
            for k, v in party.items()
            if k not in ("label", "search", "restricted", "identity")
        }

    check(
        strip(anna) == strip(open_parties["anna"])
        and anna["identity"]["state"] == open_parties["anna"]["identity"]["state"]
        and anna["identity"]["byStatus"]
        == open_parties["anna"]["identity"]["byStatus"],
        "a withheld party lost a count, a state or an occurrence",
    )
    # The words of a withheld party: its own entry, the rows about it and the holder group it names.
    rows = {r["key"]: r for s in withheld["sources"] for r in s["rows"]}
    about = [
        rows[k]
        for x in ("anna", "archive")
        for o in parties[x]["occurrences"]
        for k in o["gaps"]
    ]
    holder = next(h for h in withheld["holders"] if h["key"] == "archive")
    words = json.dumps(
        [parties["anna"], parties["archive"], about, holder], ensure_ascii=False
    ).lower()
    # Keys stay; the names and the authority addresses go.
    for word in ("beispiel", "stadtarchiv", "authority/p-400", "authority/b-500"):
        check(
            word not in words,
            f"the word {word!r} of a withheld party stayed in the projection",
        )
    check(
        rows["empty-search"]["restricted"] and rows["empty-search"]["query"] is None,
        "a row about a withheld party kept its query",
    )
    check(
        all(
            r["label"] is None
            for x in withheld["parties"]
            for o in x["occurrences"]
            if o["source"] == "v-union"
            for r in o["roles"]
        )
        and any(
            o["source"] == "v-union" and o["roles"]
            for x in withheld["parties"]
            for o in x["occurrences"]
        ),
        "an occurrence in a withheld source kept its role words",
    )
    holder = next(h for h in withheld["holders"] if h["key"] == "archive")
    check(
        holder["label"] == "archive" and "stadtarchiv" not in holder["search"],
        "the holder group of a withheld party kept its name",
    )
    check(
        not schema_errors(withheld),
        f"the withheld projection breaks the schema: {schema_errors(withheld)[:3]}",
    )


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
