"""Validate the worked example against the shapes and prove that the shapes catch violations."""

import sys
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Literal, Namespace

ROOT = Path(__file__).resolve().parent.parent
FB = Namespace("https://example.org/findbuch/core#")
FBH = Namespace("https://example.org/findbuch/holdings#")
FBR = Namespace("https://example.org/findbuch/relations#")
FBV = Namespace("https://example.org/findbuch/vocab#")
EX = Namespace("https://example.org/findbuch/example/")


def load() -> tuple[Graph, Graph]:
    data = Graph()
    shapes = Graph()
    for name in ("schema/core.ttl", "schema/holdings.ttl", "schema/relations.ttl"):
        data.parse(ROOT / name)
        shapes.parse(ROOT / name)
    data.parse(ROOT / "example/example.ttl")
    shapes.parse(ROOT / "schema/core-shapes.ttl")
    return data, shapes


def conforms(data: Graph, shapes: Graph) -> tuple[bool, str]:
    ok, _, text = validate(data, shacl_graph=shapes, inference="rdfs", advanced=True)
    return ok, text


def corruptions():
    """Each corruption breaks one rule the shapes must catch."""

    def no_evidence(g):
        g.remove((EX.d1, FB.evidence, None))

    def agent_confirms_itself(g):
        g.set((EX.st2, FB.status, FBV["status-confirmed"]))

    def inferred_confirmed_without_person(g):
        g.set((EX.st3, FB.status, FBV["status-confirmed"]))

    def doubted_rule_confirms(g):
        g.set((EX.d2, FB.status, FBV["status-confirmed"]))

    def selection_without_words(g):
        g.remove((EX.s2, FBH.selection, None))

    def quantity_without_unit(g):
        g.remove((EX.q1, FB.countingUnit, None))

    def no_result_without_query(g):
        g.remove((EX.e1, FB.query, None))

    def llm_without_model(g):
        g.remove((EX.agent, FB.model, None))

    def holding_description_without_level(g):
        g.remove((EX.d2, FBH.level, None))

    def statement_without_meaning(g):
        g.remove((EX.st5, FBR.meaning, None))

    def read_statement_without_field(g):
        g.remove((EX.st1, FBR.sourceField, None))

    def measured_reach_without_population(g):
        g.remove((EX.r1, FB.population, None))

    def unmeasured_reach_with_population(g):
        g.add((EX.r2, FB.population, Literal(500)))

    def reach_without_rule(g):
        g.remove((EX.r1, FB.byRule, None))

    def unknown_status(g):
        g.set((EX.q2, FB.status, FBV["status-checked"]))

    return [v for k, v in locals().items() if callable(v)]


def main() -> int:
    data, shapes = load()
    ok, text = conforms(data, shapes)
    if not ok:
        print(text)
        return 1
    print("example conforms")
    failed = 0
    for corrupt in corruptions():
        data, shapes = load()
        corrupt(data)
        ok, _ = conforms(data, shapes)
        print(("caught    " if not ok else "NOT CAUGHT") + " " + corrupt.__name__)
        failed += ok
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
