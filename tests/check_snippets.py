# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib", "pyshacl"]
# ///
"""Validate every JSON-LD snippet of the model documents against the shapes.

Data flow: each fenced block marked json-ld in knowledge/model*.md is parsed as JSON-LD, with the
context reference "../model/findbuch.context.jsonld" replaced by the content of that file, so no
network is used. The snippet graph is added to a base graph made of the model files, the case value
lists of tests/fixtures/example.ttl (every subject in the cv: namespace) and the triples of the fixture
nodes the snippet names in a marker line directly above its fence, such as
<!-- fixture: ex:catalogue ex:agent ex:snap -->. The base graph is validated with and without the
snippet, with inference "none" and the model files in the data graph, and a violation counts only if
it appears with the snippet and not without, so that the incomplete fixture nodes do not count.

The check proves that it can fail. For each snippet it removes every fb:producedBy triple of the
snippet's subjects and requires a new violation, since every claim, reading and decision needs one.

Usage: python tests/check_snippets.py. The exit code is 0 only if every snippet parses, adds no
violation, and fails once its producers are removed.
"""

import json
import re
import sys
from pathlib import Path

from pyshacl import validate
from rdflib import RDF, Graph, Namespace, URIRef
from rdflib.term import Node

ROOT = Path(__file__).resolve().parent.parent
DOCS = sorted((ROOT / "knowledge").glob("model*.md"))
CONTEXT_REF = "../model/findbuch.context.jsonld"
CONTEXT = json.loads(
    (ROOT / "model" / "findbuch.context.jsonld").read_text(encoding="utf-8")
)["@context"]
MODEL_FILES = ("model/core.ttl", "model/holdings.ttl", "model/relations.ttl")
SHAPE_FILES = ("model/core-shapes.ttl", "model/holdings.ttl", "model/relations.ttl")
FIXTURE = ROOT / "tests" / "fixtures" / "example.ttl"
FB = Namespace("https://example.org/findbuch/core#")
CV = "https://example.org/findbuch/example/vocab#"
SH = Namespace("http://www.w3.org/ns/shacl#")
FENCE = re.compile(
    r"(?:<!-- fixture:(?P<nodes>[^>]*)-->\n)?```json-ld\n(?P<body>.*?)\n```", re.DOTALL
)


def _snippets() -> list[tuple[str, list[str], str]]:
    """Return place, fixture node names and JSON text of every snippet, in document order."""
    found = []
    for doc in DOCS:
        text = doc.read_text(encoding="utf-8")
        for match in FENCE.finditer(text):
            line = text.count("\n", 0, match.start("body"))
            nodes = (match.group("nodes") or "").split()
            found.append(
                (
                    f"{doc.relative_to(ROOT).as_posix()}:{line}",
                    nodes,
                    match.group("body"),
                )
            )
    return found


def _with_context(value: object) -> object:
    """Replace the reference to the shared context by its content and refuse any other remote context."""
    if value == CONTEXT_REF:
        return CONTEXT
    if isinstance(value, str):
        raise ValueError(f"unknown context reference {value!r}")
    if isinstance(value, list):
        return [_with_context(item) for item in value]
    return value


def _parse(body: str) -> Graph:
    document = json.loads(body)
    document["@context"] = _with_context(document.get("@context"))
    graph = Graph()
    graph.parse(data=json.dumps(document), format="json-ld")
    return graph


def _violations(data: Graph, shapes: Graph) -> set[tuple[Node, str]]:
    """Return focus node and message of every violation."""
    _, report, _ = validate(data, shacl_graph=shapes, inference="none", advanced=True)
    return {
        (
            report.value(result, SH.focusNode),
            str(report.value(result, SH.resultMessage)),
        )
        for result in report.objects(None, SH.result)
        if report.value(result, SH.resultSeverity) == SH.Violation
    }


def _base(fixture: Graph, nodes: list[str]) -> Graph:
    base = Graph()
    for name in MODEL_FILES:
        base.parse(ROOT / name)
    for triple in fixture:
        if str(triple[0]).startswith(CV):
            base.add(triple)
    for name in nodes:
        node = fixture.namespace_manager.expand_curie(name)
        triples = list(fixture.triples((node, None, None)))
        if not triples:
            raise ValueError(f"fixture node {name} not found")
        for triple in triples:
            base.add(triple)
    return base


def main() -> int:
    shapes = Graph()
    for name in SHAPE_FILES:
        shapes.parse(ROOT / name)
    fixture = Graph()
    fixture.parse(FIXTURE)
    snippets = _snippets()
    failures = 0
    for place, nodes, body in snippets:
        try:
            snippet = _parse(body)
            base = _base(fixture, nodes)
        except ValueError as error:
            print(f"FAIL {place}: {error}")
            failures += 1
            continue
        subjects = {s for s in snippet.subjects() if isinstance(s, URIRef)}
        if not subjects:
            print(f"FAIL {place}: the snippet states nothing")
            failures += 1
            continue
        before = _violations(base, shapes)
        added = _violations(base + snippet, shapes) - before
        if added:
            failures += 1
            print(f"FAIL {place}: the snippet adds violations")
            for focus, message in sorted(added, key=str):
                print(f"     {focus.n3(fixture.namespace_manager)} {message}")
            continue
        broken = Graph()
        for triple in snippet:
            if not (triple[0] in subjects and triple[1] == FB.producedBy):
                broken.add(triple)
        if len(broken) == len(snippet) or not (
            _violations(base + broken, shapes) - before
        ):
            failures += 1
            print(
                f"FAIL {place}: removing the producers raises no violation, so the check cannot fail here"
            )
            continue
        types = sorted(
            {o.n3(fixture.namespace_manager) for o in snippet.objects(None, RDF.type)}
        )
        print(f"conforms    {place} {' '.join(types)}")
    print(f"snippets conforming {len(snippets) - failures} of {len(snippets)}")
    return 0 if snippets and failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
