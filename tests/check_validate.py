# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib==7.6.0", "pyshacl==0.31.0"]
# ///
"""Check that tools/validate_graph.py gives the same grouped results in partitions as on the whole graph.

Data flow: tests/fixtures/example.ttl, and two variants of it that carry planted errors taken from
tests/check_example.py, are validated once whole and once in partitions, and the grouped results must be equal,
with the same count of results. Every planted error must appear in the whole result at its node and with its
message, so that equality is not reached by finding nothing. The planted errors are of the kinds whose constraint
reads beyond its focus node: decisions that point at a node, a decision dated after the snapshot, two snapshots,
a chain of findbuch:within, a place of evidence and a record of another source, a value from the wrong scheme, a
field of the case, a source and its reaches and gaps, two confirmed links on the same records, and a local node
known only through the connections that point at it.

The variants are cut into parts of a single focus node, so that every node the constraints read lies in another
part than the node they check, the decision on a link included. The fixture itself is cut into parts of seven.

A last check shows why the incoming direction is carried. It validates the part of one decided link built from
outgoing triples alone and requires that it reports another result than the whole graph, and then the part as
tools/validate_graph.py builds it and requires the result of the whole graph.

Usage: python -X utf8 tests/check_validate.py. It runs the parts in parallel processes and takes a few minutes on a
machine with several cores. The exit code is 0 only if every check passes.
"""

import os
import sys
from collections.abc import Callable
from pathlib import Path

import rdflib
from rdflib import Graph, Namespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))

import check_example  # noqa: E402
from validate_graph import (  # noqa: E402
    _carry_outgoing,
    _validate_part,
    collect,
    group,
    load_graph,
    partition,
    skeleton,
)

FB = Namespace("https://chpollin.github.io/findbuch#")
EX = Namespace("https://example.org/case/")
FIXTURE = ROOT / "tests" / "fixtures" / "example.ttl"
WORKERS = os.cpu_count() or 1
# Two sets of planted errors, each applied to one copy of the fixture. Within a set no error touches the node of
# another, and the two decisions on ex:same2 stand in different sets.
VARIANTS = {
    "decisions, snapshot, links and sources": [
        "later rejection by a person leaves the status confirmed",
        "decision after the snapshot was frozen",
        "doubted rule confirms a claim",
        "records confirmed both as one thing and as one text",
        "source without reach",
    ],
    "ties, chains, schemes and local nodes": [
        "two decisions of persons with the same time disagree",
        "graph with two snapshots",
        "cycle in findbuch:within",
        "holding placed within a single piece",
        "record cites a place of evidence in another source",
        "object kind taken from the role scheme",
        "property of the case that is no field",
        "derived field the record does not have",
        "copy between two records of one source",
        "local node without label",
    ],
}


def _graphs() -> tuple[Graph, Graph]:
    model = load_graph([ROOT / "model" / "core.ttl"])
    shapes = load_graph([ROOT / "model" / "core-shapes.ttl"])
    return model, shapes


MODEL, SHAPES = _graphs()


def _case(planted: list[str]) -> Graph:
    case = load_graph([FIXTURE])
    for name in planted:
        rdflib.NORMALIZE_LITERALS = False
        check_example.PLANTED[name][3](case)
    return case


def _compare(case: Graph, size: int) -> tuple[list[dict], str]:
    """Validate whole and in parts, and return the whole results and the difference of the two groupings."""
    whole, _ = collect(case, MODEL, SHAPES)
    parted, parts = collect(case, MODEL, SHAPES, size, WORKERS)
    a, b = group(whole), group(parted)
    if a == b and len(whole) == len(parted):
        print(
            f"      {len(whole)} results in {len(a)} groups, whole and in {parts} parts alike"
        )
        return whole, ""
    only_whole = [g for g in a if g not in b]
    only_parts = [g for g in b if g not in a]
    return whole, f"only whole {only_whole}, only in parts {only_parts}"


def _present(whole: list[dict], planted: list[str], names: Graph) -> list[str]:
    missing = []
    for name in planted:
        shape, focus, fragment, _ = check_example.PLANTED[name]
        focus_text = names.namespace_manager.normalizeUri(focus)
        if not any(
            r["shape"] == f"fbs:{shape}"
            and r["focus"] == focus_text
            and fragment in r["text"]
            for r in whole
        ):
            missing.append(name)
    return missing


def fixture_alike_whole_and_in_parts() -> None:
    whole, difference = _compare(_case([]), 7)
    assert not difference, difference
    assert not whole, f"the fixture does not conform: {group(whole)}"


def _variant(label: str) -> Callable[[], None]:
    def check() -> None:
        planted = VARIANTS[label]
        case = _case(planted)
        whole, difference = _compare(case, 1)
        assert not difference, difference
        missing = _present(whole, planted, case)
        assert not missing, f"planted errors not found in the whole graph: {missing}"

    check.__name__ = f"planted {label} alike whole and in parts of one node"
    return check


def part_needs_the_decisions_that_point_at_a_node() -> None:
    """A part built from outgoing triples alone misses the decision on ex:same2, which lies in another part."""
    planted = ["later rejection by a person leaves the status confirmed"]
    case = _case(planted)
    whole, _ = collect(case, MODEL, SHAPES)
    data = Graph()
    data += MODEL
    data += case
    base = skeleton(data)
    prefixes = [(prefix, str(namespace)) for prefix, namespace in data.namespaces()]
    expected = sorted(r["text"] for r in whole if r["focus"] == "ex:same2")
    outgoing: set = set(base)
    _carry_outgoing(data, EX.same2, outgoing)
    alone = sorted(
        r["text"]
        for r in _validate_part((list(outgoing), [EX.same2], prefixes), SHAPES)
    )
    built = partition(data, [EX.same2], base)
    carried = sorted(
        r["text"] for r in _validate_part((built, [EX.same2], prefixes), SHAPES)
    )
    assert expected, "the whole graph reports nothing at ex:same2"
    assert alone != expected, (
        "a part of outgoing triples alone gave the result of the whole graph"
    )
    assert carried == expected, (
        f"the part as built gives {carried}, the whole graph {expected}"
    )
    print(f"      whole and as built: {expected}")
    print(f"      outgoing triples alone: {alone}")


CHECKS: list[Callable[[], None]] = [
    fixture_alike_whole_and_in_parts,
    *(_variant(label) for label in VARIANTS),
    part_needs_the_decisions_that_point_at_a_node,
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
    print(f"validation checks passed {len(CHECKS) - failed} of {len(CHECKS)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
