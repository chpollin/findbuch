# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib==7.6.0"]
# ///
"""Check that the model documents quote the model files exactly and explain every class and value list.

Data flow: the model files are parsed into one graph, and knowledge/model*.md are read as text. A term
entry in a document is a line that starts with a compact IRI in backticks, such as `findbuch:Record`, and the
blockquote directly below it, if any, is its quoted definition. A value is a list item that starts with
its compact IRI in backticks.

Nine conditions must hold.
- Every class and property of the findbuch: namespace has an English rdfs:label and a skos:definition, and
  every class, property, scheme and value of the namespace has rdfs:isDefinedBy naming the ontology.
- Every class and property has a German rdfs:label, and every scheme and value a German skos:prefLabel.
- Every class of the findbuch: namespace has a term entry whose blockquote equals its skos:definition, and
  the documents contain its English scope notes word for word.
- Every property of the findbuch: namespace is named in the model documents, so that no term is defined
  without being reachable from them.
- Every concept scheme has a term entry whose blockquote equals its skos:definition.
- Every concept of a scheme has a list item that contains its English label, its definition if it has
  one, and its scope notes.
- Every term entry and list item names a class, scheme or concept the model declares.
- No term has two term entries or two list items, since the check would read only one of them.
- Every name follows the naming rule, so that no two kinds of term can share a name. A class is UpperCamel
  and a property lowerCamel, neither with a hyphen nor ending in List. A scheme is its stem followed by
  List, and a value is the stem of its scheme, a hyphen and a name.

Usage: python tests/check_definitions.py. The exit code is 0 only if all nine conditions hold.
"""

import re
import sys
from collections.abc import Callable, Iterable
from pathlib import Path

from rdflib import RDF, RDFS, Graph, URIRef
from rdflib.namespace import SKOS

ROOT = Path(__file__).resolve().parent.parent
DOCS = sorted((ROOT / "knowledge").glob("model*.md"))
MODEL_FILE = ROOT / "model/core.ttl"
ONTOLOGY = URIRef("https://chpollin.github.io/findbuch")
OWN = "findbuch:"
TERM = re.compile(r"^`(findbuch:[A-Za-z-]+)`")
ITEM = re.compile(r"^- `(findbuch:[A-Za-z-]+)`(.*)$")
CLASS_NAME = re.compile(r"^findbuch:[A-Z][A-Za-z]*$")
PROPERTY_NAME = re.compile(r"^findbuch:[a-z][A-Za-z]*$")
SCHEME_NAME = re.compile(r"^findbuch:(?P<stem>[a-z][A-Za-z]*)List$")
VALUE_NAME = re.compile(r"^findbuch:(?P<stem>[a-z][A-Za-z]*)-[A-Za-z]+$")


def _entries() -> tuple[
    dict[str, tuple[str, str | None]], dict[str, tuple[str, str]], list[str]
]:
    """Return term entries with their quoted definitions, list items with their text, and duplicates."""
    terms: dict[str, tuple[str, str | None]] = {}
    items: dict[str, tuple[str, str]] = {}
    duplicates: list[str] = []
    for doc in DOCS:
        lines = doc.read_text(encoding="utf-8").splitlines()
        for number, line in enumerate(lines):
            place = f"{doc.relative_to(ROOT).as_posix()}:{number + 1}"
            if match := ITEM.match(line):
                if match.group(1) in items:
                    duplicates.append(
                        f"{place} {match.group(1)} is listed again, first at {items[match.group(1)][0]}"
                    )
                items[match.group(1)] = (place, match.group(2))
            elif match := TERM.match(line):
                if match.group(1) in terms:
                    duplicates.append(
                        f"{place} {match.group(1)} has a second term entry, first at {terms[match.group(1)][0]}"
                    )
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
    return terms, items, duplicates


def _english(graph: Graph, node: URIRef, prop: URIRef) -> list[str]:
    return [
        str(o)
        for o in graph.objects(node, prop)
        if getattr(o, "language", None) in (None, "en")
    ]


def _german(graph: Graph, node: URIRef, prop: URIRef) -> list[str]:
    return [
        str(o)
        for o in graph.objects(node, prop)
        if getattr(o, "language", None) == "de"
    ]


def _naming(
    classes: Iterable[str],
    properties: Iterable[str],
    schemes: Iterable[str],
    concepts: dict[str, URIRef],
    graph: Graph,
    curie: Callable[[URIRef], str],
) -> list[str]:
    """Return a message for every name that breaks the naming rule."""
    errors = [
        f"class {c} breaks the naming rule" for c in classes if not CLASS_NAME.match(c)
    ]
    errors += [
        f"property {p} breaks the naming rule"
        for p in properties
        if not PROPERTY_NAME.match(p) or p.endswith("List")
    ]
    errors += [
        f"value list {s} breaks the naming rule"
        for s in schemes
        if not SCHEME_NAME.match(s)
    ]
    for name, node in concepts.items():
        match = VALUE_NAME.match(name)
        scheme = curie(graph.value(node, SKOS.inScheme))
        if not match or scheme != f"findbuch:{match['stem']}List":
            errors.append(f"value {name} breaks the naming rule for its list {scheme}")
    return errors


def main() -> int:
    graph = Graph().parse(MODEL_FILE)
    curie = graph.namespace_manager.normalizeUri
    terms, items, duplicates = _entries()
    errors = list(duplicates)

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

    properties = {
        curie(p): p
        for p in graph.subjects(RDF.type, RDF.Property)
        if curie(p).startswith(OWN)
    }
    documents = " ".join(
        " ".join(doc.read_text(encoding="utf-8").split()) for doc in DOCS
    )
    for name, node in sorted({**classes, **properties}.items()):
        for prop, label in (
            (RDFS.label, "rdfs:label"),
            (SKOS.definition, "skos:definition"),
        ):
            if not _english(graph, node, prop):
                errors.append(f"{name} has no English {label}")
        if (node, RDFS.isDefinedBy, ONTOLOGY) not in graph:
            errors.append(f"{name} has no rdfs:isDefinedBy naming the ontology")
    for name in sorted(properties):
        if f"`{name}`" not in documents:
            errors.append(f"property {name} is not named in the model documents")
    for name, node in sorted(classes.items()):
        definition = " ".join(_english(graph, node, SKOS.definition))
        for note in _english(graph, node, SKOS.scopeNote):
            if note not in documents:
                errors.append(
                    f"the scope note of {name} is not quoted in the model documents"
                )
        if name not in terms:
            errors.append(f"class {name} is not explained in the model documents")
        elif terms[name][1] != definition:
            errors.append(
                f"{terms[name][0]} the quotation of {name} differs from its skos:definition"
            )
    for name, node in sorted(schemes.items()):
        definition = " ".join(_english(graph, node, SKOS.definition))
        if not definition:
            errors.append(f"value list {name} has no skos:definition")
        if name not in terms:
            errors.append(f"value list {name} is not explained in the model documents")
        elif terms[name][1] != definition:
            errors.append(
                f"{terms[name][0]} the quotation of {name} differs from its skos:definition"
            )
    for name, node in sorted(concepts.items()):
        if name not in items:
            errors.append(f"value {name} is not listed in the model documents")
            continue
        place, entry = items[name]
        for expected in (
            _english(graph, node, SKOS.prefLabel)
            + _english(graph, node, SKOS.definition)
            + _english(graph, node, SKOS.scopeNote)
        ):
            if expected not in entry:
                errors.append(f"{place} the entry of {name} lacks {expected!r}")
    for name, node in sorted({**schemes, **concepts}.items()):
        if (node, RDFS.isDefinedBy, ONTOLOGY) not in graph:
            errors.append(f"{name} has no rdfs:isDefinedBy naming the ontology")
    for name, node in sorted({**classes, **properties}.items()):
        if not _german(graph, node, RDFS.label):
            errors.append(f"{name} has no German rdfs:label")
    for name, node in sorted({**schemes, **concepts}.items()):
        if not _german(graph, node, SKOS.prefLabel):
            errors.append(f"{name} has no German skos:prefLabel")
    errors += _naming(classes.keys(), properties, schemes, concepts, graph, curie)
    known = classes.keys() | schemes.keys() | concepts.keys()
    for name, (place, _) in sorted({**terms, **items}.items()):
        if name not in known:
            errors.append(
                f"{place} {name} is no class, value list or value of the model"
            )

    for error in errors:
        print(f"FAIL {error}")
    print(
        f"classes {len(classes)}, properties {len(properties)}, value lists {len(schemes)}, "
        f"values {len(concepts)}, "
        f"term entries {len(terms)}, list items {len(items)}, errors {len(errors)}"
    )
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
