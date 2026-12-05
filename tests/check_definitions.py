# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib"]
# ///
"""Check that the model documents quote the model files exactly and explain every class and value list.

Data flow: the model files are parsed into one graph, and knowledge/model*.md are read as text. A term
entry in a document is a line that starts with a compact IRI in backticks, such as `fb:Record`, and the
blockquote directly below it, if any, is its quoted definition. A value is a list item that starts with
its compact IRI in backticks.

Four conditions must hold.
- Every class of the fb:, fbh: and fbr: namespaces has a term entry whose blockquote equals its
  skos:definition.
- Every concept scheme of fbv: has a term entry. Its blockquote, required where the scheme has scope
  notes, equals them joined by a space.
- Every concept of an fbv: scheme has a list item that contains its English label and its scope note.
- Every term entry and list item names a class, scheme or concept the model declares.

Usage: python tests/check_definitions.py. The exit code is 0 only if all four conditions hold.
"""

import re
import sys
from pathlib import Path

from rdflib import RDF, RDFS, Graph, URIRef
from rdflib.namespace import SKOS

ROOT = Path(__file__).resolve().parent.parent
DOCS = sorted((ROOT / "knowledge").glob("model*.md"))
MODEL_FILES = ("model/core.ttl", "model/holdings.ttl", "model/relations.ttl")
OWN = ("fb:", "fbh:", "fbr:", "fbv:")
TERM = re.compile(r"^`((?:fb|fbh|fbr|fbv):[A-Za-z-]+)`")
ITEM = re.compile(r"^- `((?:fb|fbh|fbr|fbv):[A-Za-z-]+)`(.*)$")


def _entries() -> tuple[dict[str, tuple[str, str | None]], dict[str, tuple[str, str]]]:
    """Return term entries with their quoted definitions, and list items with their text."""
    terms: dict[str, tuple[str, str | None]] = {}
    items: dict[str, tuple[str, str]] = {}
    for doc in DOCS:
        lines = doc.read_text(encoding="utf-8").splitlines()
        for number, line in enumerate(lines):
            place = f"{doc.relative_to(ROOT).as_posix()}:{number + 1}"
            if match := ITEM.match(line):
                items[match.group(1)] = (place, match.group(2))
            elif match := TERM.match(line):
                rest = iter(lines[number + 1 :])
                quote = []
                following = next(rest, "")
                while following == "":
                    following = next(rest, None)
                    if following is None:
                        break
                while following is not None and following.startswith("> "):
                    quote.append(following[2:].strip())
                    following = next(rest, None)
                terms[match.group(1)] = (place, " ".join(quote) or None)
    return terms, items


def _english(graph: Graph, node: URIRef, prop: URIRef) -> list[str]:
    return [
        str(o)
        for o in graph.objects(node, prop)
        if getattr(o, "language", None) in (None, "en")
    ]


def main() -> int:
    graph = Graph()
    for name in MODEL_FILES:
        graph.parse(ROOT / name)
    curie = graph.namespace_manager.normalizeUri
    terms, items = _entries()
    errors = []

    classes = {
        curie(c): c
        for c in graph.subjects(RDF.type, RDFS.Class)
        if curie(c).startswith(OWN)
    }
    schemes = {
        curie(s): s
        for s in graph.subjects(RDF.type, SKOS.ConceptScheme)
        if curie(s).startswith(OWN)
    }
    concepts = {
        curie(c): c for s in schemes.values() for c in graph.subjects(SKOS.inScheme, s)
    }

    for name, node in sorted(classes.items()):
        definition = " ".join(_english(graph, node, SKOS.definition))
        if name not in terms:
            errors.append(f"class {name} is not explained in the model documents")
        elif terms[name][1] != definition:
            errors.append(
                f"{terms[name][0]} the quotation of {name} differs from its skos:definition"
            )
    for name, node in sorted(schemes.items()):
        notes = " ".join(_english(graph, node, SKOS.scopeNote)) or None
        if name not in terms:
            errors.append(f"value list {name} is not explained in the model documents")
        elif terms[name][1] != notes:
            errors.append(
                f"{terms[name][0]} the quotation of {name} differs from its skos:scopeNote"
            )
    for name, node in sorted(concepts.items()):
        if name not in items:
            errors.append(f"value {name} is not listed in the model documents")
            continue
        place, text = items[name]
        for expected in _english(graph, node, SKOS.prefLabel) + _english(
            graph, node, SKOS.scopeNote
        ):
            if expected not in text:
                errors.append(f"{place} the entry of {name} lacks {expected!r}")
    known = classes.keys() | schemes.keys() | concepts.keys()
    for name, (place, _) in sorted({**terms, **items}.items()):
        if name not in known:
            errors.append(
                f"{place} {name} is no class, value list or value of the model"
            )

    for error in errors:
        print(f"FAIL {error}")
    print(
        f"classes {len(classes)}, value lists {len(schemes)}, values {len(concepts)}, "
        f"term entries {len(terms)}, list items {len(items)}, errors {len(errors)}"
    )
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
