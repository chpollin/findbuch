# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib==7.6.0", "pyshacl==0.31.0"]
# ///
"""Validate every Turtle and JSON-LD snippet of the model documents, case-files.md and README.md against the shapes.

Data flow: each fenced block marked turtle in knowledge/model*.md, knowledge/procedure/case-files.md
and README.md is parsed as Turtle after the prefixes in TURTLE_HEAD, which knowledge/model.md states once. Each block
marked json-ld is parsed as JSON-LD, with the context reference "../model/findbuch.context.jsonld"
replaced by the content of that file, so no network is used. The snippet graph is added to a base graph
made of the model files, the case value lists of tests/fixtures/example.ttl (every concept and concept
scheme in the case namespace) and the triples of the fixture nodes the snippet names in a marker line
directly above its fence, such as <!-- fixture: ex:catalogue ex:agent ex:snap -->. The base graph is validated with and without the
snippet, with inference "none" and the model files in the data graph, and a violation counts only if
it appears with the snippet and not without, so that the incomplete fixture nodes do not count.

The check proves that it can fail. For each snippet it removes every findbuch:producedBy triple of the
snippet's subjects and requires a new violation, since every claim, reading and decision needs one.

Usage: python tests/check_snippets.py. The exit code is 0 only if every snippet parses, adds no
violation, and fails once its producers are removed.
"""

import json
import re
import sys
from pathlib import Path

import rdflib
from pyshacl import validate
from rdflib import RDF, Graph, Namespace, URIRef
from rdflib.namespace import SH, SKOS
from rdflib.term import Node

ROOT = Path(__file__).resolve().parent.parent
DOCS = [
    *sorted((ROOT / "knowledge").glob("model*.md")),
    ROOT / "knowledge" / "procedure" / "case-files.md",
    ROOT / "README.md",
]
CONTEXT_REF = "../model/findbuch.context.jsonld"
CONTEXT = json.loads(
    (ROOT / "model" / "findbuch.context.jsonld").read_text(encoding="utf-8")
)["@context"]
MODEL_FILE = ROOT / "model/core.ttl"
SHAPES_FILE = ROOT / "model/core-shapes.ttl"
FIXTURE = ROOT / "tests" / "fixtures" / "example.ttl"
FB = Namespace("https://chpollin.github.io/findbuch#")
CASE = "https://example.org/case/"
FENCE = re.compile(
    r"(?:<!-- fixture:(?P<nodes>[^>]*)-->\n)?```(?P<lang>turtle|json-ld)\n(?P<body>.*?)\n```",
    re.DOTALL,
)
# The prefixes every Turtle snippet may use without declaring them, as knowledge/model.md states.
TURTLE_HEAD = """\
@prefix findbuch:   <https://chpollin.github.io/findbuch#> .
@prefix ex: <https://example.org/case/> .
@prefix auth:       <https://example.org/authority/> .
@prefix schema:     <https://schema.org/> .
@prefix skos:       <http://www.w3.org/2004/02/skos/core#> .
@prefix dcterms:    <http://purl.org/dc/terms/> .
@prefix rdfs:       <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:        <http://www.w3.org/2001/XMLSchema#> .
"""


def _snippets() -> list[tuple[str, list[str], str, str]]:
    """Return place, fixture node names, language and text of every snippet, in document order."""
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
                    match.group("lang"),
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


def _parse(lang: str, body: str) -> Graph:
    # rdflib would rewrite the Z of an xsd:dateTime as +00:00, which the shapes reject, and pyshacl switches
    # literal normalisation back on after each validation, so it is switched off before every parse.
    rdflib.NORMALIZE_LITERALS = False
    if lang == "turtle":
        return Graph().parse(data=TURTLE_HEAD + body, format="turtle")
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


def _base(model: Graph, fixture: Graph, nodes: list[str]) -> Graph:
    base = Graph()
    base += model
    case_lists = {
        s
        for kind in (SKOS.Concept, SKOS.ConceptScheme)
        for s in fixture.subjects(RDF.type, kind)
        if str(s).startswith(CASE)
    }
    for triple in fixture:
        if triple[0] in case_lists:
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
    # Literals keep their written form from the first parse on, the shapes included.
    rdflib.NORMALIZE_LITERALS = False
    shapes = Graph().parse(SHAPES_FILE)
    model = Graph().parse(MODEL_FILE)
    fixture = Graph().parse(FIXTURE)
    snippets = _snippets()
    failures = 0
    for place, nodes, lang, body in snippets:
        try:
            snippet = _parse(lang, body)
            base = _base(model, fixture, nodes)
        except (ValueError, SyntaxError) as error:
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
        print(f"conforms    {place} {lang} {' '.join(types)}")
    print(f"snippets conforming {len(snippets) - failures} of {len(snippets)}")
    return 0 if snippets and failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
