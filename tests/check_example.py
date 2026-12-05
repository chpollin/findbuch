# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib", "pyshacl"]
# ///
"""Validate the worked example against the shapes and prove what the shapes catch and accept.

Data flow: the schema files and example/example.ttl form the data graph, the shape files the shapes graph.
Validation runs with inference "none", so class targets and sh:class follow rdfs:subClassOf in the data
graph and no rdfs:range can turn a node into an instance of a class. The example must conform.

Two groups of variations follow, each applied to a fresh copy of the example.
- PLANTED errors must be rejected, and by the named shape, so that an error caught for the wrong reason
  counts as missed.
- ACCEPTED variations are correct data that an earlier draft rejected. They must conform.

Usage: python tests/check_example.py. The exit code is 0 only if the example conforms, every planted
error is caught by its shape and every accepted variation conforms.
"""

import sys
from collections.abc import Callable
from pathlib import Path

from pyshacl import validate
from rdflib import RDF, RDFS, XSD, BNode, Graph, Literal, Namespace
from rdflib.term import Node

ROOT = Path(__file__).resolve().parent.parent
FB = Namespace("https://example.org/findbuch/core#")
FBH = Namespace("https://example.org/findbuch/holdings#")
FBR = Namespace("https://example.org/findbuch/relations#")
FBV = Namespace("https://example.org/findbuch/vocab#")
FBS = Namespace("https://example.org/findbuch/shapes#")
CV = Namespace("https://example.org/findbuch/example/vocab#")
EX = Namespace("https://example.org/findbuch/example/")
AUTH = Namespace("https://example.org/authority/")
DCT = Namespace("http://purl.org/dc/terms/")
SH = Namespace("http://www.w3.org/ns/shacl#")
SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")

DATA_FILES = (
    "schema/core.ttl",
    "schema/holdings.ttl",
    "schema/relations.ttl",
    "example/example.ttl",
)
SHAPE_FILES = ("schema/core-shapes.ttl", "schema/holdings.ttl", "schema/relations.ttl")
CONFIRMED = FBV["status-confirmed"]

Mutation = Callable[[Graph], object]


def _load() -> tuple[Graph, Graph]:
    data, shapes = Graph(), Graph()
    for name in DATA_FILES:
        data.parse(ROOT / name)
    for name in SHAPE_FILES:
        shapes.parse(ROOT / name)
    return data, shapes


def _owner(shapes: Graph, shape: Node) -> Node:
    """Climb from a blank property shape to the named node shape that holds it."""
    while isinstance(shape, BNode):
        parent = next(shapes.subjects(None, shape), None)
        if parent is None:
            break
        shape = parent
    return shape


def _validate(data: Graph, shapes: Graph) -> tuple[bool, set[str], str]:
    ok, report, text = validate(
        data, shacl_graph=shapes, inference="none", advanced=True
    )
    sources = {
        str(_owner(shapes, shape)).rsplit("#", 1)[-1]
        for shape in report.objects(None, SH.sourceShape)
    }
    return ok, sources, text


def _decision(g: Graph, name: str, target: Node, verdict: Node, day: str) -> None:
    node = EX[name]
    g.add((node, RDF.type, FB.Decision))
    g.add((node, FB.decides, target))
    g.add((node, FB.verdict, verdict))
    g.add((node, FB.producedBy, EX.expert))
    g.add((node, FB.decidedOn, Literal(day, datatype=XSD.date)))


def _confirm_name_rule_by_person(g: Graph) -> None:
    _decision(g, "dec-rule", EX.nameRule, CONFIRMED, "2026-02-01")
    g.set((EX.nameRule, FB.status, CONFIRMED))


def _rule_confirmed_by_nobody_confirms_name_match(g: Graph) -> None:
    g.set((EX.nameRule, FB.status, CONFIRMED))
    g.set((EX["st-match"], FB.producedBy, EX.parser))
    g.set((EX["st-match"], FB.status, CONFIRMED))


def _rule_confirmed_by_person_confirms_name_match(g: Graph) -> None:
    _confirm_name_rule_by_person(g)
    g.set((EX["st-match"], FB.producedBy, EX.parser))
    g.set((EX["st-match"], FB.status, CONFIRMED))


def _agent_typed_as_person_confirms_own_claim(g: Graph) -> None:
    g.add((EX.agent, RDF.type, FB.PersonProducer))
    g.add((EX.agent, FB.role, Literal("Archivist")))
    g.set((EX["st-sender"], FB.status, CONFIRMED))


def _literal_decision(g: Graph) -> None:
    node = EX["dec-bad"]
    g.add((node, RDF.type, FB.Decision))
    g.add((node, FB.decides, Literal("same2")))
    g.add((node, FB.verdict, Literal("confirmed")))
    g.add((node, FB.producedBy, EX.expert))
    g.add((node, FB.decidedOn, Literal("2026-02-01", datatype=XSD.date)))


def _proposed_same_item_names_item(g: Graph) -> None:
    node = EX["same-bad"]
    for p, o in (
        (RDF.type, FB.SameItem),
        (FB.links, EX["r-report"]),
        (FB.links, EX["r-letter-portal"]),
        (FB.item, EX["item-letter17"]),
        (FB.assertedBy, FBV["asserter-survey"]),
        (FB.producedBy, EX.agent),
        (FB.status, FBV["status-proposal"]),
        (FB.inSnapshot, EX.snap),
    ):
        g.add((node, p, o))


def _second_snapshot(g: Graph) -> None:
    g.add((EX.snap2, RDF.type, FB.Snapshot))
    g.add((EX.snap2, FB.manifestChecksum, Literal("sha256:2222 (invented)")))
    g.add((EX["q-counted"], FB.inSnapshot, EX.snap2))


def _case_scheme_value(g: Graph, scheme: str, concept: str) -> None:
    g.add((CV[scheme], RDF.type, SKOS.ConceptScheme))
    g.add((CV[concept], RDF.type, SKOS.Concept))
    g.add((CV[concept], SKOS.inScheme, CV[scheme]))


def _level_from_case_scheme(g: Graph) -> None:
    _case_scheme_value(g, "level", "level-fascicle")
    g.set((EX["r-cv"], FBH.level, CV["level-fascicle"]))


def _evidence_type_from_case_scheme(g: Graph) -> None:
    _case_scheme_value(g, "evidenceType", "evidence-colophon")
    g.set((EX["st-register"], FBR.evidenceType, CV["evidence-colophon"]))


def _reach_population_stated_by_source(g: Graph) -> None:
    g.set((EX.reach1, FB.assertedBy, FBV["asserter-source"]))
    g.add((EX.reach1, FB.evidence, EX.p6))


def _confirmed_rules_confirm_reach(g: Graph) -> None:
    _confirm_name_rule_by_person(g)
    g.set((EX.reach1, FB.status, CONFIRMED))


def _later_person_decision_doubts(g: Graph) -> None:
    _decision(g, "dec-later", EX.same1, FBV["status-doubted"], "2026-02-01")
    g.set((EX.same1, FB.status, FBV["status-doubted"]))


def _person_produces_confirmed_claim(g: Graph) -> None:
    g.set((EX["q-counted"], FB.producedBy, EX.expert))
    g.set((EX["q-counted"], FB.status, CONFIRMED))


# Each planted error breaks one rule and names the node shape that must catch it.
PLANTED: dict[str, tuple[str, Mutation]] = {
    "record without place of evidence": (
        "RecordShape",
        lambda g: g.remove((EX["r-estate"], FB.evidence, None)),
    ),
    "record without wording": (
        "RecordShape",
        lambda g: g.remove((EX["r-work"], FB.wording, None)),
    ),
    "record field as IRI instead of text": (
        "RecordShape",
        lambda g: g.set((EX["r-estate"], DCT.extent, EX["fifty-three"])),
    ),
    "scope value outside its list": (
        "RecordShape",
        lambda g: g.set((EX["r-clipping"], FB.scope, FBV["status-proposal"])),
    ),
    "claim without asserter": (
        "ClaimShape",
        lambda g: g.remove((EX["q-counted"], FB.assertedBy, None)),
    ),
    "source-asserted quantity without evidence": (
        "ClaimShape",
        lambda g: g.remove((EX["q-stated"], FB.evidence, None)),
    ),
    "source-asserted reconciliation without evidence": (
        "ClaimShape",
        lambda g: g.remove((EX["rec-carl"], FB.evidence, None)),
    ),
    "unknown status": (
        "ClaimShape",
        lambda g: g.set((EX["q-sheets"], FB.status, FBV["status-checked"])),
    ),
    "person who is the subject of a letter used as producer": (
        "ClaimShape",
        lambda g: g.set((EX["q-counted"], FB.producedBy, EX.anna)),
    ),
    "derived field given as text": (
        "FromFieldShape",
        lambda g: g.set((EX["q-stated"], FB.fromField, Literal("Umfang"))),
    ),
    "agent confirms its own claim": (
        "StatusShape",
        lambda g: g.set((EX["st-sender"], FB.status, CONFIRMED)),
    ),
    "agent alone rejects a claim": (
        "StatusShape",
        lambda g: g.set((EX["st-sender"], FB.status, FBV["status-rejected"])),
    ),
    "agent alone doubts a claim": (
        "StatusShape",
        lambda g: g.set((EX["q-counted"], FB.status, FBV["status-doubted"])),
    ),
    "unconfirmed rule confirms a claim": (
        "StatusShape",
        lambda g: g.set((EX["st-depicted"], FB.status, CONFIRMED)),
    ),
    "same-text claim confirmed without a person": (
        "StatusShape",
        lambda g: g.set((EX.text1, FB.status, CONFIRMED)),
    ),
    "rule set to confirmed by nobody confirms a name-match statement": (
        "StatusShape",
        _rule_confirmed_by_nobody_confirms_name_match,
    ),
    "later rejection by a person leaves the status confirmed": (
        "StatusShape",
        lambda g: _decision(
            g, "dec-late", EX.same2, FBV["status-rejected"], "2026-02-01"
        ),
    ),
    "two persons disagree on the same day": (
        "StatusShape",
        lambda g: _decision(
            g, "dec-tie", EX.same2, FBV["status-doubted"], "2026-01-20"
        ),
    ),
    "rule confirmed by a person confirms a name-match statement": (
        "StatementShape",
        _rule_confirmed_by_person_confirms_name_match,
    ),
    "node typed both LLM agent and person confirms its own claim": (
        "PersonShape",
        _agent_typed_as_person_confirms_own_claim,
    ),
    "decision with literal strings as target and verdict": (
        "DecisionShape",
        _literal_decision,
    ),
    "same-item claim with status proposal names an item": (
        "SameItemShape",
        _proposed_same_item_names_item,
    ),
    "same-item claim with one record": (
        "SameItemShape",
        lambda g: g.remove((EX.same1, FB.links, EX["r-draft"])),
    ),
    "same-text claim names an item": (
        "SameTextShape",
        lambda g: g.add((EX.text1, FB.item, EX["item-letter17"])),
    ),
    "item with a label": (
        "ItemShape",
        lambda g: g.add((EX["item-letter17"], RDFS.label, Literal("Letter 17"))),
    ),
    "statement about an item": (
        "ItemShape",
        lambda g: g.add(
            (EX["item-letter17"], FB.transmission, FBV["transmission-original"])
        ),
    ),
    "record cites a place of evidence in another source": (
        "RecordShape",
        lambda g: g.set((EX["r-report"], FB.evidence, EX.p1)),
    ),
    "record placed within a record of another source": (
        "RecordShape",
        lambda g: g.add((EX["r-report"], FB.within, EX["r-estate"])),
    ),
    "cycle in fb:within": (
        "RecordShape",
        lambda g: g.add((EX["r-estate"], FB.within, EX["r-draft"])),
    ),
    "state of description in another source than its record": (
        "DescriptionStateShape",
        lambda g: g.set((EX.state1, FB.inSource, EX.report)),
    ),
    "state of description on a record without level": (
        "DescriptionStateShape",
        lambda g: g.remove((EX["r-estate"], FBH.level, None)),
    ),
    "selection without words": (
        "DescriptionStateShape",
        lambda g: g.set((EX.state1, FBH.coverage, FBV["coverage-selection"])),
    ),
    "level taken from a closed list": (
        "LevelShape",
        lambda g: g.set((EX["r-cv"], FBH.level, FBV["coverage-complete"])),
    ),
    "source without kind": (
        "SourceShape",
        lambda g: g.remove((EX.report, FB.sourceKind, None)),
    ),
    "source without title": (
        "SourceShape",
        lambda g: g.remove((EX.report, DCT.title, None)),
    ),
    "representation without rights": (
        "RepresentationShape",
        lambda g: g.remove((EX["rep-iiif"], FB.rights, None)),
    ),
    "representation without extent": (
        "RepresentationShape",
        lambda g: g.remove((EX["rep-volume"], FB.extent, None)),
    ),
    "quantity without unit": (
        "QuantityShape",
        lambda g: g.remove((EX["q-sheets"], FB.countingUnit, None)),
    ),
    "status value used as counting unit": (
        "QuantityShape",
        lambda g: g.set((EX["q-sheets"], FB.countingUnit, CONFIRMED)),
    ),
    "negative quantity": (
        "QuantityShape",
        lambda g: g.set((EX["q-counted"], FB.value, Literal(-5))),
    ),
    "dating without bounds": (
        "DatingShape",
        lambda g: [
            g.remove((EX["d-estate"], FB.earliest, None)),
            g.remove((EX["d-estate"], FB.latest, None)),
        ],
    ),
    "dating given as a plain string": (
        "DatingShape",
        lambda g: g.set((EX["d-estate"], FB.earliest, Literal("1880"))),
    ),
    "decided reconciliation with two candidates": (
        "ReconciliationShape",
        lambda g: g.add((EX["rec-carl"], FB.candidate, AUTH["p-301"])),
    ),
    "search without result lacks its query": (
        "EmptyResultShape",
        lambda g: g.remove((EX["empty-search"], FB.query, None)),
    ),
    "stated absence asserted by the survey": (
        "EmptyResultShape",
        lambda g: g.set((EX["empty-stated"], FB.assertedBy, FBV["asserter-survey"])),
    ),
    "measured reach without population": (
        "ReachShape",
        lambda g: g.remove((EX.reach1, FB.population, None)),
    ),
    "unmeasured reach with population": (
        "ReachShape",
        lambda g: g.add((EX.reach2, FB.population, Literal(500))),
    ),
    "reach without rule": (
        "ReachShape",
        lambda g: g.remove((EX.reach1, FB.byRule, None)),
    ),
    "selected greater than population": (
        "ReachShape",
        lambda g: g.set((EX.reach1, FB.selected, Literal(300000))),
    ),
    "known items found greater than expected": (
        "ReachShape",
        lambda g: g.set((EX.reach1, FB.knownItemsFound, Literal(4))),
    ),
    "decided meaning with two values": (
        "StatementShape",
        lambda g: g.add((EX["st-sender"], FBR.meaning, CV["meaning-addressee"])),
    ),
    "undecided meaning with one value": (
        "StatementShape",
        lambda g: [
            g.remove((EX["st-register"], FBR.meaning, CV["meaning-subject"])),
            g.remove((EX["st-register"], FBR.meaning, CV["meaning-mentioned"])),
        ],
    ),
    "asserter value used as meaning": (
        "StatementShape",
        lambda g: g.set((EX["st-sender"], FBR.meaning, FBV["asserter-source"])),
    ),
    "statement without evidence type": (
        "StatementShape",
        lambda g: g.remove((EX["st-match"], FBR.evidenceType, None)),
    ),
    "llm agent without model": (
        "LLMAgentShape",
        lambda g: g.remove((EX.agent, FB.model, None)),
    ),
    "rule run without rule": (
        "RuleRunShape",
        lambda g: g.remove((EX.parser, FB.appliedRule, None)),
    ),
}

# Correct data that the shapes must accept.
ACCEPTED: dict[str, Mutation] = {
    "quantity value as xsd:decimal": lambda g: g.set(
        (EX["q-sheets"], FB.value, Literal("110.0", datatype=XSD.decimal))
    ),
    "rights as text": lambda g: g.set(
        (EX["rep-volume"], FB.rights, Literal("Gemeinfrei laut Portal"))
    ),
    "several content kinds on one representation": lambda g: g.add(
        (EX["rep-iiif"], FB.contentKind, FBV["content-transcription"])
    ),
    "claim in two snapshots": _second_snapshot,
    "reach whose population the source states": _reach_population_stated_by_source,
    "survey-asserted statement without place of evidence": lambda g: g.remove(
        (EX["st-match"], FB.evidence, None)
    ),
    "level from a case scheme": _level_from_case_scheme,
    "evidence type from a case scheme": _evidence_type_from_case_scheme,
    "rule run whose rules are all confirmed confirms a claim": _confirmed_rules_confirm_reach,
    "later decision of a person changes the status": _later_person_decision_doubts,
    "claim produced and confirmed by a person": _person_produces_confirmed_claim,
    "undecided reconciliation with one candidate": lambda g: g.remove(
        (EX["rec-leopold"], FB.candidate, AUTH["p-200"])
    ),
}


def _check_planted() -> int:
    missed = 0
    for name, (expected, mutate) in PLANTED.items():
        data, shapes = _load()
        mutate(data)
        ok, sources, _ = _validate(data, shapes)
        if not ok and expected in sources:
            print(f"caught      {name}")
            continue
        missed += 1
        print(
            f"NOT CAUGHT  {name} (expected {expected}, reported {sorted(sources) or 'nothing'})"
        )
    return missed


def _check_accepted() -> int:
    rejected = 0
    for name, mutate in ACCEPTED.items():
        data, shapes = _load()
        mutate(data)
        ok, _, text = _validate(data, shapes)
        if ok:
            print(f"accepted    {name}")
            continue
        rejected += 1
        print(f"REJECTED    {name}\n{text}")
    return rejected


def main() -> int:
    data, shapes = _load()
    ok, _, text = _validate(data, shapes)
    if not ok:
        print(text)
        return 1
    print("example conforms")
    missed = _check_planted()
    rejected = _check_accepted()
    print(
        f"planted errors caught {len(PLANTED) - missed} of {len(PLANTED)}, "
        f"correct variations accepted {len(ACCEPTED) - rejected} of {len(ACCEPTED)}"
    )
    return 1 if missed or rejected else 0


if __name__ == "__main__":
    sys.exit(main())
