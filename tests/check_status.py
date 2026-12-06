# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib==7.6.0"]
# ///
"""Check tools/compute_status.py against the status rule of the model on the test fixture and variations of it.

Data flow: tests/fixtures/example.ttl, whose statuses follow from its decisions and rules as the model defines
them, is parsed, its statuses are removed, and compute_status() must give every one of them back. Each further
check changes a fresh copy of the fixture without statuses and expects a status or a refusal. The last check runs
the command line on the fixture written as JSON-LD.

The paths covered: the verdict of the latest decision of a person, confirmed by rule for a dating a rule program
derived under confirmed rules, proposal under a doubted rule and for a rule nobody decided, a decision of an LLM
agent that counts for nothing, a tie of two decisions at the same time that is refused and a later decision that
settles it, and the refusals of a status in the input, a decision after the snapshot, a graph with decisions
and no snapshot, a graph with two snapshots and a decision time not written in UTC with Z.

Usage: python -X utf8 tests/check_status.py. The exit code is 0 only if every check passes.
"""

import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path

import rdflib
from rdflib import RDF, XSD, Graph, Literal, Namespace
from rdflib.namespace import DCTERMS

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from compute_status import StatusError, compute_status  # noqa: E402

rdflib.NORMALIZE_LITERALS = False
FB = Namespace("https://chpollin.github.io/findbuch#")
EX = Namespace("https://example.org/case/")
FIXTURE = ROOT / "tests" / "fixtures" / "example.ttl"
MODEL = Graph().parse(ROOT / "model" / "core.ttl")
CONFIRMED = FB["status-confirmed"]
DOUBTED = FB["status-doubted"]
REJECTED = FB["status-rejected"]
PROPOSAL = FB["status-proposal"]
BY_RULE = FB["status-confirmedByRule"]
# Before the snapshot of the fixture was frozen and after every decision it holds.
LATER = "2026-01-24T09:00:00Z"


def _fixture() -> tuple[Graph, dict]:
    """The fixture without statuses, and the statuses it had."""
    rdflib.NORMALIZE_LITERALS = False
    graph = Graph().parse(FIXTURE)
    statuses = dict(graph.subject_objects(FB.status))
    graph.remove((None, FB.status, None))
    return graph, statuses


def _decision(
    graph: Graph, name: str, target, verdict, when: str, producer=EX.expert
) -> None:
    node = EX[name]
    graph.add((node, RDF.type, FB.Decision))
    graph.add((node, FB.decides, target))
    graph.add((node, FB.verdict, verdict))
    graph.add((node, FB.producedBy, producer))
    graph.add(
        (node, FB.decidedOn, Literal(when, datatype=XSD.dateTime, normalize=False))
    )


def _status(graph: Graph, node) -> object:
    compute_status(graph, MODEL)
    return graph.value(node, FB.status)


def _refused(graph: Graph, fragment: str) -> None:
    """Expect a refusal naming the fragment, and a graph left unchanged."""
    before = set(graph)
    try:
        compute_status(graph, MODEL)
    except StatusError as error:
        assert any(fragment in p for p in error.problems), error.problems
        assert set(graph) == before, "a refused graph was changed"
        return
    raise AssertionError(f"no refusal, expected one naming {fragment!r}")


def fixture_statuses_return() -> None:
    graph, expected = _fixture()
    compute_status(graph, MODEL)
    found = dict(graph.subject_objects(FB.status))
    assert found == expected, sorted(set(found.items()) ^ set(expected.items()))
    assert (
        BY_RULE in found.values()
        and DOUBTED in found.values()
        and REJECTED in found.values()
    )


def dating_under_confirmed_rules_is_confirmed_by_rule() -> None:
    graph, _ = _fixture()
    assert _status(graph, EX["d-work"]) == BY_RULE


def dating_under_a_doubted_rule_stays_a_proposal() -> None:
    graph, _ = _fixture()
    graph.add((EX["d-work"], FB.byRule, EX.nameRule))
    assert _status(graph, EX["d-work"]) == PROPOSAL


def dating_of_an_llm_agent_is_never_confirmed_by_rule() -> None:
    graph, _ = _fixture()
    graph.set((EX["d-work"], FB.producedBy, EX.agent))
    assert _status(graph, EX["d-work"]) == PROPOSAL


def rule_nobody_decided_is_a_proposal() -> None:
    graph, _ = _fixture()
    assert _status(graph, EX.headingRule) == PROPOSAL


def person_decision_sets_the_status_of_a_rule() -> None:
    graph, _ = _fixture()
    assert _status(graph, EX.nameRule) == DOUBTED


def latest_decision_of_a_person_wins() -> None:
    graph, _ = _fixture()
    _decision(graph, "dec-late", EX.same2, REJECTED, LATER)
    assert _status(graph, EX.same2) == REJECTED


def decision_of_an_agent_counts_for_nothing() -> None:
    graph, _ = _fixture()
    _decision(graph, "dec-agent", EX["st-sender"], CONFIRMED, LATER, EX.agent)
    assert _status(graph, EX["st-sender"]) == PROPOSAL


def tie_is_refused() -> None:
    graph, _ = _fixture()
    _decision(graph, "dec-tie", EX.same2, DOUBTED, "2026-01-20T14:00:00Z")
    _refused(graph, "disagree")


def later_decision_settles_a_tie() -> None:
    graph, _ = _fixture()
    _decision(graph, "dec-tie", EX.same2, DOUBTED, "2026-01-20T14:00:00Z")
    _decision(graph, "dec-settle", EX.same2, DOUBTED, LATER)
    assert _status(graph, EX.same2) == DOUBTED


def status_in_the_input_is_refused() -> None:
    graph, _ = _fixture()
    graph.add((EX["r-estate"], FB.status, PROPOSAL))
    _refused(graph, "already carries findbuch:status")


def decision_after_the_snapshot_is_refused() -> None:
    graph, _ = _fixture()
    graph.set(
        (
            EX.dec5,
            FB.decidedOn,
            Literal("2026-01-26T10:30:00Z", datatype=XSD.dateTime, normalize=False),
        )
    )
    _refused(graph, "after the snapshot was frozen")


def decisions_without_a_snapshot_are_refused() -> None:
    graph, _ = _fixture()
    graph.remove((EX.snap, None, None))
    _refused(graph, "names no snapshot")


def two_snapshots_are_refused() -> None:
    graph, _ = _fixture()
    graph.add((EX.snap2, RDF.type, FB.Snapshot))
    graph.add(
        (
            EX.snap2,
            DCTERMS.created,
            Literal("2026-02-01T12:00:00Z", datatype=XSD.dateTime, normalize=False),
        )
    )
    _refused(graph, "2 snapshots")


def decision_time_not_in_utc_with_z_is_refused() -> None:
    graph, _ = _fixture()
    graph.set(
        (
            EX.dec5,
            FB.decidedOn,
            Literal(
                "2026-01-21T10:30:00+00:00", datatype=XSD.dateTime, normalize=False
            ),
        )
    )
    _refused(graph, "yyyy-mm-ddThh:mm:ssZ")


def command_line_reads_json_ld_and_writes_turtle() -> None:
    graph, expected = _fixture()
    with tempfile.TemporaryDirectory() as folder:
        source, out = Path(folder) / "register.jsonld", Path(folder) / "graph.ttl"
        graph.serialize(source, format="json-ld", encoding="utf-8")
        run = subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                str(ROOT / "tools" / "compute_status.py"),
                str(source),
                "--out",
                str(out),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        assert run.returncode == 0, run.stderr
        rdflib.NORMALIZE_LITERALS = False
        built = Graph().parse(out)
    assert dict(built.subject_objects(FB.status)) == expected
    created = str(built.value(EX.snap, DCTERMS.created))
    assert created == "2026-01-25T12:00:00Z", (
        f"the time of the snapshot was rewritten as {created}"
    )


CHECKS: list[Callable[[], None]] = [
    fixture_statuses_return,
    dating_under_confirmed_rules_is_confirmed_by_rule,
    dating_under_a_doubted_rule_stays_a_proposal,
    dating_of_an_llm_agent_is_never_confirmed_by_rule,
    rule_nobody_decided_is_a_proposal,
    person_decision_sets_the_status_of_a_rule,
    latest_decision_of_a_person_wins,
    decision_of_an_agent_counts_for_nothing,
    tie_is_refused,
    later_decision_settles_a_tie,
    status_in_the_input_is_refused,
    decision_after_the_snapshot_is_refused,
    decisions_without_a_snapshot_are_refused,
    two_snapshots_are_refused,
    decision_time_not_in_utc_with_z_is_refused,
    command_line_reads_json_ld_and_writes_turtle,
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
    print(f"status checks passed {len(CHECKS) - failed} of {len(CHECKS)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
