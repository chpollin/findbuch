# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib==7.6.0", "pyshacl==0.31.0"]
# ///
"""Validate a case graph against the shapes of the Findbuch model, whole or in partitions, and group the results.

Regime: a single-file script of the reference building block in tools/. A case copies it into its scripts/ or
imports validate() from it.

Data flow: Turtle, JSON-LD or N-Triples files of the built graph -> one data graph with model/core.ttl loaded
into it -> pyshacl with model/core-shapes.ttl, inference "none" -> every top-level result -> groups by node
shape, path, constraint component, severity and the message the shape declares -> a JSON report and a short
list on standard output. Validation runs without inference and with the model in the data graph, so that class
targets and sh:class follow rdfs:subClassOf and no rdfs:range makes a node an instance of a class
(knowledge/model-method.md). rdflib.NORMALIZE_LITERALS is switched off before every parse and every validation,
since rdflib would write the zone Z of an xsd:dateTime as +00:00, which the shapes reject, and pyshacl switches
normalisation back on after each run.

The command reports results and does not judge them. Whether a result is a gap in the data, a fault of the
mapping or a fault of the model is the judgement of the case, which records it in its own documents.

Partitions. A large graph can take too long to validate in one run. With --partition-size the nodes of the graph
are cut into parts, every node the focus of exactly one part, and the parts are validated in parallel processes.
The focus nodes are every subject of the data graph and every object of findbuch:entity, since every target of
the shapes is one of them. A part holds a skeleton shared by all parts, the triples of its own nodes, the full
triples of every node they point to, and what the cross-node constraints read in the incoming direction, and only
results whose focus is one of its own nodes are kept. pyshacl evaluates a SPARQL constraint over the whole part,
so a part holds no more than the constraints need. What each constraint of draft 0.9.1 reads beyond its focus node:
- Value lists (fbs:*ValueShape via sh:node) follow skos:inScheme and findbuch:extends over two hops, and closed
  lists and levels follow skos:broader. The skeleton holds every term of the model and every concept and scheme in full.
- sh:class and fbs:DomainShape follow rdfs:subClassOf, and fbs:RecordShape and fbs:DerivedClaimShape read
  rdfs:subPropertyOf findbuch:field. The skeleton holds every rdfs:subClassOf, rdfs:subPropertyOf,
  rdfs:domain and rdfs:range triple and every triple about a term of the findbuch: namespace.
- fbs:DecisionShape compares every decision with any snapshot, and fbs:SnapshotShape counts the snapshots of
  the graph. The skeleton holds every snapshot node in full.
- fbs:RecordShape follows findbuch:within over many hops to find a cycle. A part holds the chain of
  findbuch:within from each of its own records.
- fbs:StatusShape reads the decisions that point at its focus node, their verdict, time and producer, and
  whether the producer is a person. A part holds every decision on its own nodes in full and the triples of
  their producers. This is the incoming direction a partition built from outgoing triples alone would miss.
- fbs:SourceShape reads the reaches and gaps that point at a source with findbuch:inSource. A part holding a
  source holds the type, source, kind of gap and what each such reach or gap names.
- fbs:LocalNodeShape targets the objects of findbuch:entity. A part holds the findbuch:entity triples that point
  at its own nodes, so that a local node is a target there.
- The last constraint of fbs:LinkShape compares a confirmed link of the kind same text with every confirmed
  link of the kind same thing that links all its records. A part holding a link holds the kind, status and
  records of every link that shares a record with it, and of every link when the link names no record.
- Every other constraint reads its focus node and the nodes it points to, which a part holds in full.
A partition is correct only for the shapes it was worked out for. A changed shapes file needs this list checked
again, and tests/check_validate.py compares whole and partitioned results on the fixture with planted errors.

Usage:
    python -X utf8 tools/validate_graph.py build/graph.ttl --out build/validation.json
    python -X utf8 tools/validate_graph.py build/graph.ttl --partition-size 500 --workers 8
The exit code is 0 if the graph conforms, 1 if it has results and 2 if it could not be validated.
"""

import argparse
import json
import os
import sys
from collections.abc import Iterable
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import rdflib
from pyshacl import validate as pyshacl_validate
from rdflib import RDF, RDFS, BNode, Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import SH, SKOS
from rdflib.term import Node

ROOT = Path(__file__).resolve().parent.parent
MODEL_FILE = ROOT / "model" / "core.ttl"
SHAPES_FILE = ROOT / "model" / "core-shapes.ttl"
FB = Namespace("https://chpollin.github.io/findbuch#")
FORMATS = {".ttl": "turtle", ".jsonld": "json-ld", ".json": "json-ld", ".nt": "nt"}
VOCABULARY = (RDFS.subClassOf, RDFS.subPropertyOf, RDFS.domain, RDFS.range)
# What fbs:SourceShape reads of a reach or gap in a source.
COVERAGE = (
    RDF.type,
    FB.inSource,
    FB.gapKind,
    FB.ofRecord,
    FB.refersTo,
    FB.concerns,
    FB.entity,
)
LINK_COMPARISON = (FB.linkKind, FB.status, FB.links)

Triple = tuple[Node, Node, Node]


def load_graph(paths: Iterable[Path]) -> Graph:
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


def _text(node: Node | None, names: Graph) -> str:
    if node is None:
        return ""
    if isinstance(node, URIRef):
        return names.namespace_manager.normalizeUri(node)
    return node.n3()


def _path_text(path: Node | None, shapes: Graph) -> str:
    """A path written as in SPARQL, the same in every run also for the blank nodes of a complex path."""
    if not isinstance(path, BNode):
        return _text(path, shapes)
    if shapes.value(path, RDF.first) is not None:
        return "/".join(_path_text(step, shapes) for step in Collection(shapes, path))
    alternative = shapes.value(path, SH.alternativePath)
    if alternative is not None:
        return (
            "("
            + "|".join(
                _path_text(step, shapes) for step in Collection(shapes, alternative)
            )
            + ")"
        )
    for predicate, form in (
        (SH.inversePath, "^{}"),
        (SH.zeroOrOnePath, "{}?"),
        (SH.zeroOrMorePath, "{}*"),
        (SH.oneOrMorePath, "{}+"),
    ):
        inner = shapes.value(path, predicate)
        if inner is not None:
            return form.format(_path_text(inner, shapes))
    return path.n3()


def _owner(shapes: Graph, shape: Node | None) -> Node | None:
    """Climb from a blank property shape to the named node shape that holds it."""
    while isinstance(shape, BNode):
        parent = next(shapes.subjects(None, shape), None)
        if parent is None:
            break
        shape = parent
    return shape


def _results(report: Graph, shapes: Graph, own: set[Node] | None) -> list[dict]:
    """Every top-level result whose focus is one of the own nodes, or every one when own is None.

    Results nested under sh:detail, as from sh:node, are left out, since their focus is the value and not
    the node the shape was applied to, and their parent result is reported. The focus stays an RDF term, so
    that the caller writes it with the prefixes of the whole graph.
    """
    found = []
    for result in report.objects(None, SH.result):
        focus = report.value(result, SH.focusNode)
        if own is not None and focus not in own:
            continue
        source = report.value(result, SH.sourceShape)
        constraint = report.value(result, SH.sourceConstraint)
        declared = (
            shapes.value(constraint, SH.message) if constraint is not None else None
        )
        path = shapes.value(source, SH.path) if source is not None else None
        found.append(
            {
                "shape": _text(_owner(shapes, source), shapes),
                "path": _path_text(path, shapes)
                if path is not None
                else _text(report.value(result, SH.resultPath), shapes),
                "component": _text(
                    report.value(result, SH.sourceConstraintComponent), shapes
                ),
                "severity": _text(report.value(result, SH.resultSeverity), shapes),
                "message": str(declared or shapes.value(source, SH.message) or ""),
                "focus": focus,
                "text": str(report.value(result, SH.resultMessage) or ""),
            }
        )
    return found


def _validate(data: Graph, shapes: Graph, own: set[Node] | None) -> list[dict]:
    rdflib.NORMALIZE_LITERALS = False
    try:
        _conforms, report, _text_report = pyshacl_validate(
            data, shacl_graph=shapes, inference="none", advanced=True
        )
    finally:
        # pyshacl switches normalisation back on after a run, and the next parse or unpickled job needs it off.
        rdflib.NORMALIZE_LITERALS = False
    return _results(report, shapes, own)


def skeleton(data: Graph) -> set[Triple]:
    """The triples every part needs, because shapes follow them across nodes or over the whole graph."""
    out: set[Triple] = set()
    for predicate in VOCABULARY:
        out.update(data.triples((None, predicate, None)))
    whole = (
        set(data.subjects(SKOS.inScheme, None))
        | set(data.subjects(RDF.type, SKOS.Concept))
        | set(data.subjects(RDF.type, SKOS.ConceptScheme))
        | set(data.subjects(FB.extends, None))
        | set(data.subjects(RDF.type, FB.Snapshot))
        | {s for s in data.subjects() if str(s).startswith(str(FB))}
    )
    for node in whole:
        out.update(data.triples((node, None, None)))
    return out


def focus_nodes(data: Graph) -> list[Node]:
    """Every node that can be the focus of a shape, in a stable order."""
    nodes = set(data.subjects()) | set(data.objects(None, FB.entity))
    return sorted(nodes, key=lambda n: (type(n).__name__, str(n)))


def _carry_outgoing(data: Graph, node: Node, out: set[Triple]) -> None:
    """The triples of the node and the full triples of every node it points to."""
    for triple in data.triples((node, None, None)):
        out.add(triple)
        target = triple[2]
        if not isinstance(target, Literal):
            out.update(data.triples((target, None, None)))
    # The cycle check of fbs:RecordShape follows findbuch:within over any number of hops.
    seen = {node}
    chain = [node]
    while chain:
        for triple in data.triples((chain.pop(), FB.within, None)):
            out.add(triple)
            if triple[2] not in seen:
                seen.add(triple[2])
                chain.append(triple[2])


def _carry_incoming(data: Graph, node: Node, out: set[Triple]) -> None:
    """What the cross-node constraints read of the nodes that point at this node."""
    out.update(data.triples((None, FB.entity, node)))
    for decision in data.subjects(FB.decides, node):
        out.update(data.triples((decision, None, None)))
        for producer in data.objects(decision, FB.producedBy):
            out.update(data.triples((producer, None, None)))
    for claim in data.subjects(FB.inSource, node):
        if (claim, RDF.type, FB.Reach) in data or (claim, RDF.type, FB.Gap) in data:
            for predicate in COVERAGE:
                out.update(data.triples((claim, predicate, None)))
    if (node, RDF.type, FB.Link) in data:
        records = list(data.objects(node, FB.links))
        links = (
            {link for record in records for link in data.subjects(FB.links, record)}
            if records
            else set(data.subjects(FB.linkKind, None))
        )
        for link in links:
            for predicate in LINK_COMPARISON:
                out.update(data.triples((link, predicate, None)))


def partition(data: Graph, own: list[Node], base: set[Triple]) -> list[Triple]:
    """The triples of one part, for the given own nodes."""
    out = set(base)
    for node in own:
        _carry_outgoing(data, node, out)
        _carry_incoming(data, node, out)
    return list(out)


_SHAPES: Graph | None = None


def _start_worker(shapes_file: str) -> None:
    """Parse the shapes once per process and keep literals as written while jobs are unpickled."""
    global _SHAPES
    rdflib.NORMALIZE_LITERALS = False
    _SHAPES = Graph().parse(shapes_file)


def _validate_part(
    job: tuple[list[Triple], list[Node], list[tuple[str, str]]],
    shapes: Graph | None = None,
) -> list[dict]:
    """Validate one part and keep the results whose focus is one of its own nodes.

    The triples arrive pickled, which keeps the labels of blank nodes, so a blank focus node is recognised. The
    part binds the prefixes of the whole graph, since pyshacl writes them into the text of a result.
    """
    triples, own, prefixes = job
    shapes = shapes if shapes is not None else _SHAPES
    if shapes is None:
        raise RuntimeError("a worker validates a part before its shapes were parsed")
    data = Graph()
    for prefix, namespace in prefixes:
        data.bind(prefix, namespace, override=True, replace=True)
    for triple in triples:
        data.add(triple)
    return _validate(data, shapes, set(own))


def group(results: list[dict]) -> list[dict]:
    """Group results by shape, path, component, severity and declared message, with a count and one example.

    The example is the result with the smallest focus node, so that it is the same however the graph was cut.
    """
    groups: dict[tuple, dict] = {}
    for result in sorted(results, key=lambda r: (r["focus"], r["text"])):
        key = tuple(
            result[k] for k in ("shape", "path", "component", "severity", "message")
        )
        entry = groups.setdefault(
            key,
            {
                **{
                    k: result[k]
                    for k in ("shape", "path", "component", "severity", "message")
                },
                "count": 0,
                "example_focus": result["focus"],
                "example_text": result["text"],
            },
        )
        entry["count"] += 1
    return sorted(
        groups.values(),
        key=lambda e: (-e["count"], e["shape"], e["path"], e["message"]),
    )


def validate(
    case: Graph,
    model: Graph,
    shapes: Graph,
    partition_size: int | None = None,
    workers: int = 1,
    shapes_file: Path = SHAPES_FILE,
) -> dict:
    """Validate the case graph with the model in the data graph and return the grouped report."""
    results, parts = collect(case, model, shapes, partition_size, workers, shapes_file)
    return {
        "conforms": not results,
        "parts": parts,
        "results": len(results),
        "groups": group(results),
    }


def collect(
    case: Graph,
    model: Graph,
    shapes: Graph,
    partition_size: int | None = None,
    workers: int = 1,
    shapes_file: Path = SHAPES_FILE,
) -> tuple[list[dict], int]:
    """Return every result, its focus written with the prefixes of the graph, and the number of parts.

    Without a partition size the graph is validated in one run. With one, it is cut into parts of that many
    focus nodes, validated in workers processes. A single worker validates the parts in this process.
    """
    data = Graph()
    for prefix, namespace in [*model.namespaces(), *case.namespaces()]:
        data.bind(prefix, namespace, override=False)
    data += model
    data += case
    if partition_size is None:
        results = _validate(data, shapes, None)
        parts = 1
    else:
        base = skeleton(data)
        nodes = focus_nodes(data)
        chunks = [
            nodes[i : i + partition_size] for i in range(0, len(nodes), partition_size)
        ]
        prefixes = [(prefix, str(namespace)) for prefix, namespace in data.namespaces()]
        jobs = ((partition(data, chunk, base), chunk, prefixes) for chunk in chunks)
        results = []
        if workers > 1:
            with ProcessPoolExecutor(
                max_workers=workers,
                initializer=_start_worker,
                initargs=(str(shapes_file),),
            ) as pool:
                for found in pool.map(_validate_part, jobs):
                    results += found
        else:
            for job in jobs:
                results += _validate_part(job, shapes)
        parts = len(chunks)
    rdflib.NORMALIZE_LITERALS = False
    for result in results:
        result["focus"] = _text(result["focus"], data)
    return results, parts


def summary(report: dict) -> str:
    lines = [
        f"{'conforms' if report['conforms'] else 'does not conform'}, {report['results']} results "
        f"in {len(report['groups'])} groups, {report['parts']} parts"
    ]
    for entry in report["groups"]:
        what = entry["message"] or entry["example_text"]
        lines.append(
            f"{entry['count']:>7}  {entry['shape']}  {entry['path'] or '-'}  {entry['component']}  "
            f"{what[:110]}  e.g. {entry['example_focus']}"
        )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument(
        "inputs",
        nargs="+",
        type=Path,
        help="Turtle, JSON-LD or N-Triples files of the graph",
    )
    parser.add_argument("--out", type=Path, help="JSON report to write")
    parser.add_argument(
        "--partition-size", type=int, help="validate in parts of this many focus nodes"
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=os.cpu_count() or 1,
        help="parallel processes for parts",
    )
    parser.add_argument(
        "--model",
        type=Path,
        default=MODEL_FILE,
        help="the vocabulary file of the model",
    )
    parser.add_argument(
        "--shapes", type=Path, default=SHAPES_FILE, help="the shapes file of the model"
    )
    args = parser.parse_args()
    if args.partition_size is not None and args.partition_size < 1:
        parser.error("--partition-size must be at least 1")
    try:
        case = load_graph(args.inputs)
        model = load_graph([args.model])
        shapes = load_graph([args.shapes])
    except (OSError, ValueError) as error:
        print(f"FAIL  {error}", file=sys.stderr)
        return 2
    report = validate(
        case, model, shapes, args.partition_size, args.workers, args.shapes
    )
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
            newline="\n",
        )
    print(summary(report))
    return 0 if report["conforms"] else 1


if __name__ == "__main__":
    sys.exit(main())
