# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib"]
# ///
"""Check that the JSON-LD context covers the model and carries the test fixture without loss.

Data flow: tests/fixtures/example.ttl is parsed, serialized as JSON-LD compacted with
model/findbuch.context.jsonld, and the JSON-LD text is parsed back. The context travels
inline in the output, so the round trip needs no network. The model files are parsed
separately to list the classes and properties the model declares.

Three conditions must hold.
- The graph parsed back is isomorphic to the graph of the example, so no triple, datatype
  or blank node is lost or changed by a coercion of the context.
- No key and no @type value of the compacted output still holds an IRI of the Findbuch
  namespaces, full or as a compact IRI such as fb:portion, so every class and property the
  example uses has a term whose coercion fits its values.
- Every class and property that core.ttl, holdings.ttl and relations.ttl declare has a term,
  including those the example does not use.

Usage: python tests/check_context.py. The exit code is 0 only if all three conditions hold.
"""

import json
import sys
from collections.abc import Iterator
from pathlib import Path

from rdflib import RDF, RDFS, Graph
from rdflib.compare import isomorphic

ROOT = Path(__file__).resolve().parent.parent
CONTEXT = ROOT / "model" / "findbuch.context.jsonld"
EXAMPLE = ROOT / "tests" / "fixtures" / "example.ttl"
SCHEMA_FILES = ("model/core.ttl", "model/holdings.ttl", "model/relations.ttl")
FULL_NAMESPACES = (
    "https://example.org/findbuch/core#",
    "https://example.org/findbuch/holdings#",
    "https://example.org/findbuch/relations#",
    "https://example.org/findbuch/vocab#",
)
# A full IRI or a compact IRI with one of our prefixes in a key or a @type value means the
# context has no term for that class or property, or its coercion did not fit the value.
OUR_NAMESPACES = (*FULL_NAMESPACES, "fb:", "fbh:", "fbr:", "fbv:")


def _uncompacted(node: object) -> Iterator[str]:
    """Yield every key and @type value that still names a class or property of our namespaces by IRI."""
    if isinstance(node, list):
        for entry in node:
            yield from _uncompacted(entry)
    elif isinstance(node, dict):
        for key, value in node.items():
            if key == "@context":
                continue
            if key.startswith(OUR_NAMESPACES):
                yield f"key {key}"
            if key == "@type":
                for kind in value if isinstance(value, list) else [value]:
                    if isinstance(kind, str) and kind.startswith(OUR_NAMESPACES):
                        yield f"@type {kind}"
            yield from _uncompacted(value)


def _term_iris(context: dict) -> set[str]:
    """Expand the IRI of every term of the context against its prefixes."""
    prefixes = {
        k: v
        for k, v in context.items()
        if isinstance(v, str) and v.endswith(("#", "/"))
    }
    iris = set()
    for term, definition in context.items():
        if term.startswith("@") or term in prefixes:
            continue
        target = definition["@id"] if isinstance(definition, dict) else definition
        prefix, _, local = target.partition(":")
        iris.add(prefixes[prefix] + local if prefix in prefixes else target)
    return iris


def _declared() -> set[str]:
    schema = Graph()
    for name in SCHEMA_FILES:
        schema.parse(ROOT / name)
    return {
        str(s)
        for kind in (RDFS.Class, RDF.Property)
        for s in schema.subjects(RDF.type, kind)
        if str(s).startswith(FULL_NAMESPACES)
    }


def main() -> int:
    context = json.loads(CONTEXT.read_text(encoding="utf-8"))["@context"]
    original = Graph().parse(EXAMPLE)
    text = original.serialize(format="json-ld", context=context, auto_compact=True)
    restored = Graph().parse(data=text, format="json-ld")

    failed = 0
    if isomorphic(original, restored):
        print(f"round trip isomorphic, {len(original)} triples")
    else:
        failed += 1
        print(
            f"ROUND TRIP DIFFERS, {len(original)} triples before, {len(restored)} after"
        )
        for triple in sorted(set(original) ^ set(restored))[:20]:
            print("  ", triple)

    leftovers = sorted(set(_uncompacted(json.loads(text))))
    if leftovers:
        failed += 1
        print("NOT COMPACTED")
        for entry in leftovers:
            print("  ", entry)
    else:
        print("every key and @type of the Findbuch namespaces is compacted to a term")

    missing = sorted(_declared() - _term_iris(context))
    if missing:
        failed += 1
        print("DECLARED BUT WITHOUT TERM")
        for iri in missing:
            print("  ", iri)
    else:
        print("every declared class and property has a term")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
