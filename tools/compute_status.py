# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib==7.6.0"]
# ///
"""Compute findbuch:status on every record, claim and rule of a graph, as draft 0.9.1 of the model defines it.

Regime: a single-file script of the reference building block in tools/. A case copies it into its scripts/ or
imports compute_status() from it. It reads nothing of a case beyond the graph it is given.

Data flow: Turtle or JSON-LD files of the register, together with the snapshot node the build adds
(tools/freeze_snapshot.py writes it) -> one rdflib graph -> compute_status() writes the status of every
record, claim and rule -> the graph as Turtle or JSON-LD.

The rule, from knowledge/model.md (Decision, Status) and fbs:StatusShape in model/core-shapes.ttl.
- The status is the verdict of the latest decision of a person on the node. A person is a producer typed
  findbuch:PersonProducer, and a decision of any other producer does not count, as in the shapes.
- Without such a decision, a findbuch:Quantity or findbuch:Dating that a rule program produced, naming at least
  one rule with findbuch:byRule, all of whose rules are confirmed, is confirmed by rule.
- Everything else is a proposal. A rule never takes the route by rule, so rules are settled first and the
  route by rule reads their computed status.

The function refuses, and writes nothing, when
- a findbuch:status already stands in the input, since only the build sets a status (knowledge/procedure/graph.md),
- two decisions of persons on one node at the same time disagree and no later decision of a person on that node
  settles them,
- a decision is dated after the time the snapshot was frozen, or the graph holds decisions and no snapshot, or
  more than one snapshot,
- a decision of a person has not exactly one verdict among confirmed, doubted and rejected, or not exactly one
  time written in UTC as yyyy-mm-ddThh:mm:ssZ. Times of that form order as their strings do, which the ordering
  relies on, as the shapes do.
Every refusal is collected and reported together with the node it concerns, so no problem hides behind the first.

rdflib.NORMALIZE_LITERALS is switched off before every parse, since rdflib would otherwise write the zone Z of an
xsd:dateTime as +00:00, which the shapes reject.

Usage:
    python -X utf8 tools/compute_status.py snapshots/2026-12-05T103015Z/*.ttl build/snapshot.ttl --out build/graph.ttl
The output format follows the suffix of --out, .ttl for Turtle and .jsonld for JSON-LD. The exit code is 0 only
if every status could be computed. A refusal prints every problem and writes nothing.
"""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

import rdflib
from rdflib import RDF, RDFS, Graph, Namespace
from rdflib.namespace import DCTERMS
from rdflib.term import Node

ROOT = Path(__file__).resolve().parent.parent
MODEL_FILE = ROOT / "model" / "core.ttl"
FB = Namespace("https://chpollin.github.io/findbuch#")
PROPOSAL = FB["status-proposal"]
CONFIRMED = FB["status-confirmed"]
BY_RULE = FB["status-confirmedByRule"]
VERDICTS = frozenset({CONFIRMED, FB["status-doubted"], FB["status-rejected"]})
UTC = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")
FORMATS = {".ttl": "turtle", ".jsonld": "json-ld", ".json": "json-ld", ".nt": "nt"}


class StatusError(ValueError):
    """The graph cannot be given statuses. Every problem is one line of the message."""

    def __init__(self, problems: list[str]) -> None:
        self.problems = problems
        super().__init__("\n".join(problems))


def load_graph(paths: list[Path]) -> Graph:
    """Parse Turtle, JSON-LD or N-Triples files into one graph, keeping every literal as written."""
    graph = Graph()
    for path in paths:
        fmt = FORMATS.get(path.suffix.lower())
        if fmt is None:
            raise ValueError(
                f"{path} has no known suffix, expected one of {sorted(FORMATS)}"
            )
        rdflib.NORMALIZE_LITERALS = False
        graph.parse(path, format=fmt)
    return graph


def _claim_classes(model: Graph) -> set[Node]:
    return {FB.Claim, *model.transitive_subjects(RDFS.subClassOf, FB.Claim)}


def _person_decisions(
    graph: Graph, problems: list[str]
) -> dict[Node, list[tuple[str, Node]]]:
    """Return, for every decided node, the (time, verdict) of each decision of a person on it."""
    persons = set(graph.subjects(RDF.type, FB.PersonProducer))
    on: dict[Node, list[tuple[str, Node]]] = {}
    for decision in sorted(set(graph.subjects(FB.decides, None))):
        if not any(p in persons for p in graph.objects(decision, FB.producedBy)):
            continue
        verdicts = list(graph.objects(decision, FB.verdict))
        times = [str(t) for t in graph.objects(decision, FB.decidedOn)]
        if len(verdicts) != 1 or verdicts[0] not in VERDICTS:
            problems.append(
                f"{decision}: a decision needs exactly one verdict among confirmed, doubted and rejected, "
                f"found {sorted(map(str, verdicts)) or 'none'}"
            )
            continue
        if len(times) != 1 or not UTC.match(times[0]):
            problems.append(
                f"{decision}: a decision needs exactly one time in UTC written as yyyy-mm-ddThh:mm:ssZ, "
                f"found {times or 'none'}"
            )
            continue
        for target in graph.objects(decision, FB.decides):
            on.setdefault(target, []).append((times[0], verdicts[0]))
    return on


def _check_snapshot(graph: Graph, problems: list[str]) -> None:
    """Refuse a decision dated after the snapshot, and a graph with decisions but no snapshot or with several."""
    snapshots = sorted(set(graph.subjects(RDF.type, FB.Snapshot)))
    decisions = sorted(set(graph.subjects(FB.decides, None)))
    if len(snapshots) > 1:
        problems.append(
            f"the graph names {len(snapshots)} snapshots, {', '.join(map(str, snapshots))}, and describes only one"
        )
        return
    if not snapshots:
        if decisions:
            problems.append(
                "the graph holds decisions and names no snapshot, so no decision can be checked against the time "
                "it was frozen"
            )
        return
    frozen = [str(t) for t in graph.objects(snapshots[0], DCTERMS.created)]
    if len(frozen) != 1 or not UTC.match(frozen[0]):
        problems.append(
            f"{snapshots[0]}: the snapshot needs exactly one dcterms:created in UTC written as "
            f"yyyy-mm-ddThh:mm:ssZ, found {frozen or 'none'}"
        )
        return
    for decision in decisions:
        for when in graph.objects(decision, FB.decidedOn):
            if str(when) > frozen[0]:
                problems.append(
                    f"{decision}: decided at {when}, after the snapshot was frozen at {frozen[0]}"
                )


def _latest(
    node: Node, decisions: list[tuple[str, Node]], problems: list[str]
) -> Node | None:
    """Return the verdict of the latest decision, or None after recording an unsettled tie."""
    last = max(when for when, _ in decisions)
    verdicts = {verdict for when, verdict in decisions if when == last}
    if len(verdicts) > 1:
        problems.append(
            f"{node}: decisions of persons at {last} disagree ({', '.join(sorted(map(str, verdicts)))}) "
            "and no later decision settles them"
        )
        return None
    return verdicts.pop()


def compute_status(graph: Graph, model: Graph | None = None) -> Counter:
    """Write findbuch:status on every record, claim and rule of the graph and return the count per status.

    The model graph gives the subclasses of findbuch:Claim. It defaults to model/core.ttl of this repository.
    Raises StatusError with every problem found, and then leaves the graph unchanged.
    """
    if model is None:
        rdflib.NORMALIZE_LITERALS = False
        model = Graph().parse(MODEL_FILE)
    problems: list[str] = [
        f"{node}: the input already carries findbuch:status {value}, and only the build sets a status"
        for node, value in sorted(graph.subject_objects(FB.status))
    ]
    _check_snapshot(graph, problems)
    decided = _person_decisions(graph, problems)
    rules = set(graph.subjects(RDF.type, FB.Rule))
    entries = set(graph.subjects(RDF.type, FB.Record))
    for cls in _claim_classes(model):
        entries |= set(graph.subjects(RDF.type, cls))
    entries -= rules
    status: dict[Node, Node] = {}
    for node in sorted(rules) + sorted(entries):
        if node in decided:
            verdict = _latest(node, decided[node], problems)
            if verdict is not None:
                status[node] = verdict
        elif node in rules:
            status[node] = PROPOSAL
        else:
            status[node] = BY_RULE if _by_rule(graph, node, status) else PROPOSAL
    if problems:
        raise StatusError(problems)
    for node, value in status.items():
        graph.add((node, FB.status, value))
    return Counter(str(value).rsplit("-", 1)[-1] for value in status.values())


def _by_rule(graph: Graph, node: Node, status: dict[Node, Node]) -> bool:
    """Whether a rule program derived this quantity or dating under rules that are all confirmed."""
    derived = (node, RDF.type, FB.Quantity) in graph or (
        node,
        RDF.type,
        FB.Dating,
    ) in graph
    by_program = any(
        (producer, RDF.type, FB.RuleProgram) in graph
        for producer in graph.objects(node, FB.producedBy)
    )
    rules = set(graph.objects(node, FB.byRule))
    return (
        derived
        and by_program
        and bool(rules)
        and all(status.get(rule) == CONFIRMED for rule in rules)
    )


def write_graph(graph: Graph, out: Path) -> None:
    """Write the graph next to its target first and move it into place, so a failed run leaves no finished file."""
    fmt = FORMATS.get(out.suffix.lower())
    if fmt is None:
        raise ValueError(
            f"{out} has no known suffix, expected one of {sorted(FORMATS)}"
        )
    graph.bind("findbuch", FB)
    out.parent.mkdir(parents=True, exist_ok=True)
    temporary = out.with_name(f".{out.name}.tmp")
    graph.serialize(temporary, format=fmt, encoding="utf-8")
    temporary.replace(out)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument(
        "inputs", nargs="+", type=Path, help="Turtle, JSON-LD or N-Triples files"
    )
    parser.add_argument(
        "--out", type=Path, required=True, help="output file, .ttl or .jsonld"
    )
    parser.add_argument(
        "--model",
        type=Path,
        default=MODEL_FILE,
        help="the vocabulary file of the model",
    )
    args = parser.parse_args()
    try:
        graph = load_graph(args.inputs)
        rdflib.NORMALIZE_LITERALS = False
        tally = compute_status(graph, Graph().parse(args.model))
    except StatusError as error:
        for problem in error.problems:
            print(f"REFUSED  {problem}", file=sys.stderr)
        print(f"{len(error.problems)} problems, nothing written", file=sys.stderr)
        return 1
    write_graph(graph, args.out)
    counts = ", ".join(f"{name} {n}" for name, n in sorted(tally.items()))
    print(f"wrote {args.out} with statuses: {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
