# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib", "pyshacl"]
# ///
"""Validate the test fixture against the shapes and prove what the shapes catch and accept.

Data flow: the model files and tests/fixtures/example.ttl form the data graph, the shape files the shapes graph.
Validation runs with inference "none", so class targets and sh:class follow rdfs:subClassOf in the data
graph and no rdfs:range can turn a node into an instance of a class. The example must conform.

Two groups of variations follow, each applied to a fresh copy of the example.
- PLANTED errors must be rejected by the named shape with a violation whose focus node is the node the
  entry names, so that an error caught for the wrong reason or at the wrong node counts as missed.
- ACCEPTED variations are correct data. They must conform.

A variation is a Python function or a patch of Turtle to add and a SPARQL update to run first. Patches keep
the probe datasets of the review of draft 0.4 readable in the form they were written.

Usage: python tests/check_example.py. The exit code is 0 only if the example conforms, every planted
error is caught by its shape at its node and every accepted variation conforms.
"""

import sys
from collections.abc import Callable
from pathlib import Path

from pyshacl import validate
from rdflib import RDF, RDFS, XSD, BNode, Graph, Literal, Namespace
from rdflib.term import Node

ROOT = Path(__file__).resolve().parent.parent
FB = Namespace("https://example.org/findbuch/")
EX = Namespace("https://example.org/musterland/")
AUTH = Namespace("https://example.org/authority/")
DCT = Namespace("http://purl.org/dc/terms/")
SH = Namespace("http://www.w3.org/ns/shacl#")
SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")
SCHEMA = Namespace("https://schema.org/")

DATA_FILES = (
    "model/core.ttl",
    "model/holdings.ttl",
    "model/relations.ttl",
    "tests/fixtures/example.ttl",
)
SHAPE_FILES = ("model/core-shapes.ttl", "model/holdings.ttl", "model/relations.ttl")
CONFIRMED = FB["status-confirmed"]

PREFIXES = {
    "findbuch": FB,
    "musterland": EX,
    "auth": AUTH,
    "skos": SKOS,
    "schema": SCHEMA,
    "rdfs": RDFS,
    "dcterms": DCT,
    "xsd": XSD,
    "prov": Namespace("http://www.w3.org/ns/prov#"),
}
TURTLE_HEAD = "".join(f"@prefix {p}: <{ns}> .\n" for p, ns in PREFIXES.items())
SPARQL_HEAD = "".join(f"PREFIX {p}: <{ns}>\n" for p, ns in PREFIXES.items())

# Claim tails for patches: the survey or the source asserts, the agent produced, status proposal.
SURVEY = "findbuch:assertedBy findbuch:asserter-survey ; findbuch:producedBy musterland:agent ; findbuch:status findbuch:status-proposal ; findbuch:inSnapshot musterland:snap"
SOURCE = "findbuch:assertedBy findbuch:asserter-source ; findbuch:producedBy musterland:agent ; findbuch:status findbuch:status-proposal ; findbuch:inSnapshot musterland:snap"

Mutation = Callable[[Graph], object]


def _patch(add: str = "", update: str = "") -> Mutation:
    """Return a mutation that runs a SPARQL update and then adds Turtle, both with the prefixes above."""

    def mutate(g: Graph) -> None:
        if update:
            g.update(SPARQL_HEAD + update)
        if add:
            g.parse(data=TURTLE_HEAD + add, format="turtle")

    return mutate


def _record(node: str, source: str, place: str, extra: str = "") -> str:
    return f'{node} a findbuch:Record ; findbuch:inSource {source} ; findbuch:wording "x" ; findbuch:evidence {place} ; {extra} {SOURCE} .'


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


def _validate(data: Graph, shapes: Graph) -> tuple[bool, set[tuple[str, Node]], str]:
    """Validate and return the named shape and focus node of every top-level violation.

    Results nested under sh:detail, as from sh:node, are left out, since their focus is the value
    and not the node the shape was applied to.
    """
    ok, report, text = validate(
        data, shacl_graph=shapes, inference="none", advanced=True
    )
    found = set()
    for result in report.objects(None, SH.result):
        if report.value(result, SH.resultSeverity) != SH.Violation:
            continue
        shape = _owner(shapes, report.value(result, SH.sourceShape))
        found.add((str(shape).rsplit("#", 1)[-1], report.value(result, SH.focusNode)))
    return ok, found, text


def _decision(g: Graph, name: str, target: Node, verdict: Node, when: str) -> None:
    node = EX[name]
    kind = XSD.dateTime if "T" in when else XSD.date
    g.add((node, RDF.type, FB.Decision))
    g.add((node, FB.decides, target))
    g.add((node, FB.verdict, verdict))
    g.add((node, FB.producedBy, EX.expert))
    g.add((node, FB.decidedOn, Literal(when, datatype=kind)))


def _confirm_name_rule_by_person(g: Graph) -> None:
    _decision(g, "dec-rule", EX.nameRule, CONFIRMED, "2026-02-01")
    g.set((EX.nameRule, FB.status, CONFIRMED))


def _parser_confirms_name_match(g: Graph) -> None:
    g.set((EX["st-match"], FB.producedBy, EX.parser))
    g.add((EX["st-match"], FB.byRule, EX.nameRule))
    g.set((EX["st-match"], FB.status, CONFIRMED))


def _rule_confirmed_by_nobody_confirms_name_match(g: Graph) -> None:
    g.set((EX.nameRule, FB.status, CONFIRMED))
    _parser_confirms_name_match(g)


def _rule_confirmed_by_person_confirms_name_match(g: Graph) -> None:
    _confirm_name_rule_by_person(g)
    _parser_confirms_name_match(g)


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


def _agent_decides(g: Graph) -> None:
    _decision(g, "dec-agent", EX.same1, FB["status-rejected"], "2026-02-01")
    g.set((EX["dec-agent"], FB.producedBy, EX.agent))


def _proposed_same_item_names_item(g: Graph) -> None:
    node = EX["same-bad"]
    for p, o in (
        (RDF.type, FB.SameItem),
        (FB.links, EX["r-report"]),
        (FB.links, EX["r-letter-portal"]),
        (FB.item, EX["item-letter17"]),
        (FB.assertedBy, FB["asserter-survey"]),
        (FB.producedBy, EX.agent),
        (FB.status, FB["status-proposal"]),
        (FB.inSnapshot, EX.snap),
    ):
        g.add((node, p, o))


def _second_snapshot(g: Graph) -> None:
    g.add((EX.snap2, RDF.type, FB.Snapshot))
    g.add((EX.snap2, FB.manifestChecksum, Literal("sha256:2222 (invented)")))
    g.add((EX["q-counted"], FB.inSnapshot, EX.snap2))


def _case_scheme_value(g: Graph, scheme: str, extends: Node, concept: str) -> None:
    g.add((EX[scheme], RDF.type, SKOS.ConceptScheme))
    g.add((EX[scheme], FB.extends, extends))
    g.add((EX[concept], RDF.type, SKOS.Concept))
    g.add((EX[concept], SKOS.inScheme, EX[scheme]))


def _level_from_case_scheme(g: Graph) -> None:
    _case_scheme_value(g, "levelList", FB.levelList, "level-fascicle")
    g.set((EX["r-cv"], FB.level, EX["level-fascicle"]))


def _evidence_type_from_case_scheme(g: Graph) -> None:
    _case_scheme_value(
        g, "evidenceTypeList", FB.evidenceTypeList, "evidenceType-colophon"
    )
    g.set((EX["st-register"], FB.evidenceType, EX["evidenceType-colophon"]))


def _reach_population_stated_by_source(g: Graph) -> None:
    g.set((EX.reach1, FB.assertedBy, FB["asserter-source"]))
    g.add((EX.reach1, FB.evidence, EX.p6))


def _confirmed_rules_confirm_reach(g: Graph) -> None:
    _confirm_name_rule_by_person(g)
    g.set((EX.reach1, FB.status, CONFIRMED))


def _later_person_decision_doubts(g: Graph) -> None:
    _decision(g, "dec-later", EX.same1, FB["status-doubted"], "2026-02-01")
    g.set((EX.same1, FB.status, FB["status-doubted"]))


def _person_produces_confirmed_claim(g: Graph) -> None:
    g.set((EX["q-counted"], FB.producedBy, EX.expert))
    g.set((EX["q-counted"], FB.status, CONFIRMED))


# When the confirmation of same2 is withdrawn, it no longer names the item, and the item node goes.
_DROP_ITEM = (
    "DELETE WHERE { musterland:same2 findbuch:status ?s } ; DELETE WHERE { musterland:same2 findbuch:item ?i } ; "
    "DELETE WHERE { musterland:item-letter17 ?p ?o } ; "
)


# Each planted error breaks one rule and names the node shape and the focus node that must report it.
PLANTED: dict[str, tuple[str, Node, Mutation]] = {
    "record without place of evidence": (
        "RecordShape",
        EX["r-estate"],
        lambda g: g.remove((EX["r-estate"], FB.evidence, None)),
    ),
    "record without wording": (
        "RecordShape",
        EX["r-work"],
        lambda g: g.remove((EX["r-work"], FB.wording, None)),
    ),
    "record field as IRI instead of text": (
        "RecordShape",
        EX["r-estate"],
        lambda g: g.set((EX["r-estate"], DCT.extent, EX["fifty-three"])),
    ),
    "record field typed as a date instead of plain text": (
        "RecordShape",
        EX["r-draft"],
        _patch(
            update='DELETE WHERE { musterland:r-draft dcterms:date ?d } ; INSERT DATA { musterland:r-draft dcterms:date "1892-05-31"^^xsd:date }'
        ),
    ),
    "record carries an interpreted link to a person": (
        "RecordShape",
        EX["r-draft"],
        _patch(
            update="INSERT DATA { musterland:r-draft dcterms:creator musterland:carl }"
        ),
    ),
    "record carries a property of a representation": (
        "RecordShape",
        EX["r-report"],
        _patch(update='INSERT DATA { musterland:r-report findbuch:extent "2 Blatt" }'),
    ),
    "selection state value outside its list": (
        "RecordShape",
        EX["r-clipping"],
        lambda g: g.set((EX["r-clipping"], FB.selectionState, FB["status-proposal"])),
    ),
    "object kind taken from the meaning scheme": (
        "RecordShape",
        EX["r-cv"],
        lambda g: g.set((EX["r-cv"], FB.objectKind, EX["meaning-sender"])),
    ),
    "record cites a place of evidence in another source": (
        "RecordShape",
        EX["r-report"],
        lambda g: g.set((EX["r-report"], FB.evidence, EX.p1)),
    ),
    "record placed within a record of another source": (
        "RecordShape",
        EX["r-report"],
        lambda g: g.add((EX["r-report"], FB.within, EX["r-estate"])),
    ),
    "cycle in findbuch:within": (
        "RecordShape",
        EX["r-estate"],
        lambda g: g.add((EX["r-estate"], FB.within, EX["r-draft"])),
    ),
    "record bound to two different items": (
        "RecordShape",
        EX["r-letter-cat"],
        _patch(
            add="musterland:item-b a findbuch:Item . musterland:samex a findbuch:SameItem ; findbuch:links musterland:r-letter-cat, musterland:r-cv ; findbuch:item musterland:item-b ; "
            "findbuch:assertedBy findbuch:asserter-survey ; findbuch:producedBy musterland:expert ; findbuch:status findbuch:status-confirmed ; findbuch:inSnapshot musterland:snap ."
        ),
    ),
    "claim without asserter": (
        "ClaimShape",
        EX["q-counted"],
        lambda g: g.remove((EX["q-counted"], FB.assertedBy, None)),
    ),
    "source-asserted quantity without evidence": (
        "ClaimShape",
        EX["q-stated"],
        lambda g: g.remove((EX["q-stated"], FB.evidence, None)),
    ),
    "source-asserted reconciliation without evidence": (
        "ClaimShape",
        EX["rec-carl"],
        lambda g: g.remove((EX["rec-carl"], FB.evidence, None)),
    ),
    "unknown status": (
        "ClaimShape",
        EX["q-sheets"],
        lambda g: g.set((EX["q-sheets"], FB.status, FB["status-checked"])),
    ),
    "person who is the subject of a letter used as producer": (
        "ClaimShape",
        EX["q-counted"],
        lambda g: g.set((EX["q-counted"], FB.producedBy, EX.anna)),
    ),
    "survey-asserted claim with an asserting party": (
        "ClaimShape",
        EX["st-match"],
        lambda g: g.add(
            (EX["st-match"], FB.assertingParty, EX["assertingParty-cataloguer"])
        ),
    ),
    "claim of a rule run without rule": (
        "ClaimShape",
        EX["st-depicted"],
        lambda g: g.remove((EX["st-depicted"], FB.byRule, None)),
    ),
    "empty record wording": (
        "ClaimShape",
        EX["r-work"],
        lambda g: g.set((EX["r-work"], FB.wording, Literal(""))),
    ),
    "derived field given as text": (
        "DerivedClaimShape",
        EX["q-stated"],
        lambda g: g.set((EX["q-stated"], FB.fromField, Literal("Umfang"))),
    ),
    "derived field that is no captured field": (
        "DerivedClaimShape",
        EX["q-stated"],
        lambda g: g.set((EX["q-stated"], FB.fromField, RDF.type)),
    ),
    "derived field the record does not have": (
        "DerivedClaimShape",
        EX.qx,
        _patch(
            add="musterland:qx a findbuch:Quantity ; findbuch:ofRecord musterland:r-report ; findbuch:fromField dcterms:extent ; findbuch:value 3 ; "
            f"findbuch:countingUnit findbuch:countingUnit-sheets ; findbuch:precision findbuch:precision-exact ; {SURVEY} ."
        ),
    ),
    "source-asserted quantity evidenced in another source than its record": (
        "DerivedClaimShape",
        EX["q-stated"],
        lambda g: g.set((EX["q-stated"], FB.evidence, EX.p4)),
    ),
    "agent confirms its own claim": (
        "StatusShape",
        EX["st-sender"],
        lambda g: g.set((EX["st-sender"], FB.status, CONFIRMED)),
    ),
    "agent alone rejects a claim": (
        "StatusShape",
        EX["st-sender"],
        lambda g: g.set((EX["st-sender"], FB.status, FB["status-rejected"])),
    ),
    "agent alone doubts a claim": (
        "StatusShape",
        EX["q-counted"],
        lambda g: g.set((EX["q-counted"], FB.status, FB["status-doubted"])),
    ),
    "unconfirmed rule confirms a claim": (
        "StatusShape",
        EX["st-depicted"],
        lambda g: g.set((EX["st-depicted"], FB.status, CONFIRMED)),
    ),
    # The run still carries findbuch:appliedRule from draft 0.4. It no longer counts, only findbuch:byRule on the claim does.
    "rule run confirms a claim under an unconfirmed rule it names": (
        "StatusShape",
        EX.qx,
        _patch(
            add="musterland:run2 a findbuch:RuleRun ; findbuch:appliedRule musterland:unitRule . "
            "musterland:qx a findbuch:Quantity ; findbuch:ofRecord musterland:r-miniature ; findbuch:value 1 ; findbuch:countingUnit musterland:countingUnit-decorations ; "
            "findbuch:precision findbuch:precision-exact ; findbuch:byRule musterland:nameRule ; findbuch:assertedBy findbuch:asserter-survey ; "
            "findbuch:producedBy musterland:run2 ; findbuch:status findbuch:status-confirmed ; findbuch:inSnapshot musterland:snap ."
        ),
    ),
    "same-text claim confirmed without a person": (
        "StatusShape",
        EX.text1,
        lambda g: g.set((EX.text1, FB.status, CONFIRMED)),
    ),
    "rule set to confirmed by nobody confirms a name-match statement": (
        "StatusShape",
        EX.nameRule,
        _rule_confirmed_by_nobody_confirms_name_match,
    ),
    "later rejection by a person leaves the status confirmed": (
        "StatusShape",
        EX.same2,
        lambda g: _decision(
            g, "dec-late", EX.same2, FB["status-rejected"], "2026-02-01"
        ),
    ),
    "two decisions of persons with the same date disagree": (
        "StatusShape",
        EX.same2,
        lambda g: _decision(g, "dec-tie", EX.same2, FB["status-doubted"], "2026-01-20"),
    ),
    "rule confirmed by a person confirms a name-match statement": (
        "StatementShape",
        EX["st-match"],
        _rule_confirmed_by_person_confirms_name_match,
    ),
    "node typed both LLM agent and person confirms its own claim": (
        "PersonShape",
        EX.agent,
        _agent_typed_as_person_confirms_own_claim,
    ),
    "person node that carries the model of an LLM agent": (
        "PersonShape",
        EX.agent2,
        _patch(
            add='musterland:agent2 a findbuch:PersonProducer ; findbuch:model "example-model-1" ; findbuch:role "archivist" . '
            "musterland:qx a findbuch:Quantity ; findbuch:ofRecord musterland:r-estate ; findbuch:value 1 ; findbuch:countingUnit findbuch:countingUnit-boxes ; "
            "findbuch:precision findbuch:precision-exact ; findbuch:assertedBy findbuch:asserter-survey ; findbuch:producedBy musterland:agent2 ; "
            "findbuch:status findbuch:status-confirmed ; findbuch:inSnapshot musterland:snap ."
        ),
    ),
    "rule run typed also as LLM agent": (
        "LLMAgentShape",
        EX.parser,
        _patch(
            update='INSERT DATA { musterland:parser a findbuch:LLMAgent ; findbuch:model "m" }'
        ),
    ),
    "llm agent without model": (
        "LLMAgentShape",
        EX.agent,
        lambda g: g.remove((EX.agent, FB.model, None)),
    ),
    "decision with literal strings as target and verdict": (
        "DecisionShape",
        EX["dec-bad"],
        _literal_decision,
    ),
    "decision by an LLM agent": (
        "DecisionShape",
        EX["dec-agent"],
        _agent_decides,
    ),
    "same-item claim with status proposal names an item": (
        "SameItemShape",
        EX["same-bad"],
        _proposed_same_item_names_item,
    ),
    "same-item claim with one record": (
        "SameItemShape",
        EX.same1,
        lambda g: g.remove((EX.same1, FB.links, EX["r-draft"])),
    ),
    "same-text claim names an item": (
        "SameTextShape",
        EX.text1,
        lambda g: g.add((EX.text1, FB.item, EX["item-letter17"])),
    ),
    "same-unit claim links two records of one source": (
        "SameUnitShape",
        EX.unit1,
        lambda g: g.add((EX.unit1, FB.links, EX["r-draft"])),
    ),
    "same-unit claim names an item": (
        "SameUnitShape",
        EX.unit1,
        lambda g: g.add((EX.unit1, FB.item, EX["item-letter17"])),
    ),
    "copy claim with copy and original in one source": (
        "CopyOfShape",
        EX.copy1,
        lambda g: g.set((EX.copy1, FB.original, EX["r-letter-portal"])),
    ),
    "copy claim with two originals": (
        "CopyOfShape",
        EX.copy1,
        lambda g: g.add((EX.copy1, FB.original, EX["r-letter-cat"])),
    ),
    "item with a label": (
        "ItemShape",
        EX["item-letter17"],
        lambda g: g.add((EX["item-letter17"], RDFS.label, Literal("Letter 17"))),
    ),
    "statement about an item": (
        "ItemShape",
        EX["item-letter17"],
        lambda g: g.add(
            (EX["item-letter17"], FB.transmission, FB["transmission-original"])
        ),
    ),
    "item that no confirmed same-item claim names": (
        "ItemShape",
        EX["item-orphan"],
        _patch(add="musterland:item-orphan a findbuch:Item ."),
    ),
    "state of description in another source than its record": (
        "DescriptionStateShape",
        EX.state1,
        lambda g: g.set((EX.state1, FB.inSource, EX.report)),
    ),
    "state of description on a record without level": (
        "DescriptionStateShape",
        EX.state1,
        lambda g: g.remove((EX["r-estate"], FB.level, None)),
    ),
    "selection without words": (
        "DescriptionStateShape",
        EX.state1,
        lambda g: g.set((EX.state1, FB.coverage, FB["coverage-selection"])),
    ),
    "counting unit used as depth": (
        "DescriptionStateShape",
        EX.state1,
        lambda g: g.set((EX.state1, FB.depth, FB["countingUnit-boxes"])),
    ),
    "depth shallower than the level of the holding record": (
        "DescriptionStateShape",
        EX.state1,
        lambda g: [
            g.set((EX["r-estate"], FB.level, FB["level-unit"])),
            g.set((EX.state1, FB.depth, FB["level-holding"])),
        ],
    ),
    "level taken from a closed list": (
        "LevelShape",
        EX["r-cv"],
        lambda g: g.set((EX["r-cv"], FB.level, FB["coverage-complete"])),
    ),
    "holding placed within a single piece": (
        "LevelShape",
        EX.rx,
        _patch(
            add=_record(
                "musterland:rx",
                "musterland:catalogue",
                "musterland:p2",
                "findbuch:within musterland:r-cv ; findbuch:level findbuch:level-holding ;",
            )
        ),
    ),
    "source without kind": (
        "SourceShape",
        EX.report,
        lambda g: g.remove((EX.report, FB.sourceKind, None)),
    ),
    "source without title": (
        "SourceShape",
        EX.report,
        lambda g: g.remove((EX.report, DCT.title, None)),
    ),
    "empty source title": (
        "SourceShape",
        EX.workIndex,
        lambda g: g.set((EX.workIndex, DCT.title, Literal(""))),
    ),
    "representation without rights": (
        "RepresentationShape",
        EX["rep-iiif"],
        lambda g: g.remove((EX["rep-iiif"], FB.rights, None)),
    ),
    "representation without portion": (
        "RepresentationShape",
        EX["rep-volume"],
        lambda g: g.remove((EX["rep-volume"], FB.portion, None)),
    ),
    "status concept given as rights": (
        "RepresentationShape",
        EX["rep-text"],
        lambda g: g.set((EX["rep-text"], FB.rights, CONFIRMED)),
    ),
    "quantity without unit": (
        "QuantityShape",
        EX["q-sheets"],
        lambda g: g.remove((EX["q-sheets"], FB.countingUnit, None)),
    ),
    "status value used as counting unit": (
        "QuantityShape",
        EX["q-sheets"],
        lambda g: g.set((EX["q-sheets"], FB.countingUnit, CONFIRMED)),
    ),
    "level used as counting unit": (
        "QuantityShape",
        EX["q-sheets"],
        lambda g: g.set((EX["q-sheets"], FB.countingUnit, FB["level-piece"])),
    ),
    "negative quantity": (
        "QuantityShape",
        EX["q-counted"],
        lambda g: g.set((EX["q-counted"], FB.value, Literal(-5))),
    ),
    "dating without bounds": (
        "DatingShape",
        EX["d-estate"],
        lambda g: [
            g.remove((EX["d-estate"], FB.earliest, None)),
            g.remove((EX["d-estate"], FB.latest, None)),
        ],
    ),
    "dating given as a plain string": (
        "DatingShape",
        EX["d-estate"],
        lambda g: g.set((EX["d-estate"], FB.earliest, Literal("1880"))),
    ),
    "dating with earliest after latest": (
        "DatingShape",
        EX.dx,
        _patch(
            add='musterland:dx a findbuch:Dating ; findbuch:ofRecord musterland:r-report ; findbuch:earliest "1925"^^xsd:gYear ; '
            f'findbuch:latest "1880"^^xsd:gYear ; {SURVEY} .'
        ),
    ),
    "reconciliation with a name instead of a node": (
        "ReconciliationShape",
        EX["rec-anna"],
        lambda g: g.set((EX["rec-anna"], FB.entity, Literal("Anna Beispiel"))),
    ),
    "search without result lacks its query": (
        "EmptyResultShape",
        EX["empty-search"],
        lambda g: g.remove((EX["empty-search"], FB.query, None)),
    ),
    "stated absence asserted by the survey": (
        "EmptyResultShape",
        EX["empty-stated"],
        lambda g: g.set((EX["empty-stated"], FB.assertedBy, FB["asserter-survey"])),
    ),
    "unchecked source with a query and a place of evidence": (
        "EmptyResultShape",
        EX["empty-open"],
        _patch(
            update='INSERT DATA { musterland:empty-open findbuch:query "Beispiel" ; findbuch:evidence musterland:p6 }'
        ),
    ),
    "measured reach without population": (
        "ReachShape",
        EX.reach1,
        lambda g: g.remove((EX.reach1, FB.population, None)),
    ),
    "unmeasured reach with population": (
        "ReachShape",
        EX.reach2,
        lambda g: g.add((EX.reach2, FB.population, Literal(500))),
    ),
    "reach without rule and without words on how the source was read": (
        "ReachShape",
        EX.reach3,
        lambda g: g.remove((EX.reach3, FB.query, None)),
    ),
    "selected greater than population": (
        "ReachShape",
        EX.reach1,
        lambda g: g.set((EX.reach1, FB.selected, Literal(300000))),
    ),
    "negative counts in a reach": (
        "ReachShape",
        EX.reach1,
        lambda g: [
            g.set((EX.reach1, FB.selected, Literal(-5))),
            g.set((EX.reach1, FB.population, Literal(-1))),
        ],
    ),
    "known items found greater than expected": (
        "ReachShape",
        EX.reach1,
        lambda g: g.set((EX.reach1, FB.knownItemsFound, Literal(4))),
    ),
    "known items found without known items expected": (
        "ReachShape",
        EX.reach1,
        lambda g: g.remove((EX.reach1, FB.knownItemsExpected, None)),
    ),
    "asserter value used as meaning": (
        "StatementShape",
        EX["st-sender"],
        lambda g: g.set((EX["st-sender"], FB.meaning, FB["asserter-source"])),
    ),
    "counting unit used as meaning": (
        "StatementShape",
        EX["st-sender"],
        lambda g: g.set((EX["st-sender"], FB.meaning, FB["countingUnit-pieces"])),
    ),
    "statement with a name instead of a node": (
        "StatementShape",
        EX["st-sender"],
        lambda g: g.set((EX["st-sender"], FB.entity, Literal("Anna Beispiel"))),
    ),
    "statement without evidence type": (
        "StatementShape",
        EX["st-match"],
        lambda g: g.remove((EX["st-match"], FB.evidenceType, None)),
    ),
    "authority link control on a survey-asserted statement": (
        "StatementShape",
        EX["st-match"],
        lambda g: g.set((EX["st-match"], FB.linkControl, FB["linkControl-authority"])),
    ),
    "records confirmed both as one item and as one text": (
        "SameTextShape",
        EX.textx,
        _patch(
            add="musterland:textx a findbuch:SameText ; findbuch:links musterland:r-letter-cat, musterland:r-letter-ed ; "
            "findbuch:assertedBy findbuch:asserter-survey ; findbuch:producedBy musterland:expert ; "
            "findbuch:status findbuch:status-confirmed ; findbuch:inSnapshot musterland:snap ."
        ),
    ),
    "reading produced by a person": (
        "ReadingShape",
        EX["reading-dataset"],
        lambda g: g.set((EX["reading-dataset"], FB.producedBy, EX.expert)),
    ),
    "reading without question": (
        "ReadingShape",
        EX["reading-dataset"],
        lambda g: g.remove((EX["reading-dataset"], FB.question, None)),
    ),
    "reading carrying a status": (
        "ReadingShape",
        EX["reading-mustermund"],
        lambda g: g.add((EX["reading-mustermund"], FB.status, FB["status-proposal"])),
    ),
    "reading of a source as a whole": (
        "ReadingShape",
        EX["reading-stated"],
        lambda g: g.set((EX["reading-stated"], FB.readingOf, EX.catalogue)),
    ),
    "reading outcome from the status list": (
        "ReadingShape",
        EX["reading-stated"],
        lambda g: g.set((EX["reading-stated"], FB.outcome, FB["status-doubted"])),
    ),
    "reading with two outcomes": (
        "ReadingShape",
        EX["reading-stated"],
        lambda g: g.add((EX["reading-stated"], FB.outcome, FB["outcome-agrees"])),
    ),
    "outcome on a claim": (
        "OutcomeShape",
        EX["q-stated"],
        lambda g: g.add((EX["q-stated"], FB.outcome, FB["outcome-doubts"])),
    ),
    "outcome value used as a status": (
        "ClaimShape",
        EX["q-stated"],
        lambda g: g.set((EX["q-stated"], FB.status, FB["outcome-doubts"])),
    ),
    "outcome value used as the verdict of a decision": (
        "DecisionShape",
        EX.dec1,
        lambda g: g.set((EX.dec1, FB.verdict, FB["outcome-agrees"])),
    ),
    "search term as text": (
        "EmptyResultShape",
        EX["empty-search"],
        lambda g: g.set(
            (EX["empty-search"], FB.searchedFor, Literal("Beispiel, Anna"))
        ),
    ),
    "local node without label": (
        "LocalNodeShape",
        EX.carl,
        lambda g: g.remove((EX.carl, SCHEMA.name, None)),
    ),
    "local node without type": (
        "LocalNodeShape",
        EX.archive,
        lambda g: g.remove((EX.archive, RDF.type, None)),
    ),
    "local node typed with a class of the model": (
        "LocalNodeShape",
        EX.anna,
        lambda g: g.add((EX.anna, RDF.type, FB.Person)),
    ),
    "intermediate node of a statement without type": (
        "ViaShape",
        EX.vita,
        lambda g: g.remove((EX.vita, RDF.type, None)),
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
    "rights as an IRI and in the provider's words": lambda g: g.add(
        (EX["rep-iiif"], FB.rights, Literal("CC BY-NC-SA laut Portal"))
    ),
    "several content kinds on one representation": lambda g: g.add(
        (EX["rep-iiif"], FB.contentKind, FB["contentKind-transcription"])
    ),
    "one digitised volume as representation of three records": _patch(
        add="musterland:repv a findbuch:Representation ; findbuch:ofRecord musterland:r-draft, musterland:r-cv, musterland:r-letter-cat ; findbuch:form findbuch:form-iiif ; "
        "findbuch:contentKind findbuch:contentKind-facsimile ; findbuch:portion findbuch:portion-containing ; "
        f"findbuch:address <https://example.org/iiif/vol2> ; findbuch:rights findbuch:rights-notStated ; {SURVEY} ."
    ),
    "claim in two snapshots": _second_snapshot,
    "reach whose population the source states": _reach_population_stated_by_source,
    "reach of a source read in full without rule": _patch(
        add='musterland:reachx a findbuch:Reach ; findbuch:inSource musterland:catalogue ; findbuch:query "Read the whole catalogue by hand." ; '
        "findbuch:countingUnit findbuch:countingUnit-records ; findbuch:populationState findbuch:populationState-measured ; "
        f"findbuch:population 55 ; findbuch:selected 55 ; {SURVEY} ."
    ),
    "survey-asserted statement without place of evidence": lambda g: g.remove(
        (EX["st-match"], FB.evidence, None)
    ),
    "level from a case scheme": _level_from_case_scheme,
    "evidence type from a case scheme": _evidence_type_from_case_scheme,
    "source kind from a case scheme": _patch(
        add="musterland:sourceKindList a skos:ConceptScheme ; findbuch:extends findbuch:sourceKindList . "
        "musterland:sourceKind-dealer a skos:Concept ; skos:inScheme musterland:sourceKindList . "
        'musterland:dealer a findbuch:Source ; findbuch:sourceKind musterland:sourceKind-dealer ; dcterms:title "Auktionskatalog 12" .'
    ),
    "source with two kinds": _patch(
        add="musterland:calendar a findbuch:Source ; findbuch:sourceKind findbuch:sourceKind-edition, findbuch:sourceKind-findingAid ; "
        'dcterms:title "Urkundenregesten" .'
    ),
    "rule run whose rules are all confirmed confirms a claim": _confirmed_rules_confirm_reach,
    "later decision of a person changes the status": _later_person_decision_doubts,
    "person corrects a decision on the same day, with times": _patch(
        update=_DROP_ITEM
        + 'DELETE WHERE { musterland:dec1 findbuch:decidedOn ?t } ; INSERT DATA { musterland:dec1 findbuch:decidedOn "2026-01-20T10:00:00"^^xsd:dateTime . '
        "musterland:same2 findbuch:status findbuch:status-doubted }",
        add="musterland:decfix a findbuch:Decision ; findbuch:decides musterland:same2 ; findbuch:verdict findbuch:status-doubted ; findbuch:producedBy musterland:expert ; "
        'findbuch:decidedOn "2026-01-20T15:00:00"^^xsd:dateTime .',
    ),
    "later decision of a person returns a claim to proposal": _patch(
        update=_DROP_ITEM
        + "INSERT DATA { musterland:same2 findbuch:status findbuch:status-proposal }",
        add="musterland:decback a findbuch:Decision ; findbuch:decides musterland:same2 ; findbuch:verdict findbuch:status-proposal ; findbuch:producedBy musterland:expert ; "
        'findbuch:decidedOn "2026-03-01"^^xsd:date .',
    ),
    "claim produced and confirmed by a person": _person_produces_confirmed_claim,
    "two authority files for one person as two reconciliations": _patch(
        add=f"musterland:recx a findbuch:Reconciliation ; findbuch:ofRecord musterland:r-letter-ed ; findbuch:entity musterland:anna ; findbuch:candidate auth:gnd-1 ; {SURVEY} . "
        f"musterland:recy a findbuch:Reconciliation ; findbuch:ofRecord musterland:r-letter-ed ; findbuch:entity musterland:anna ; findbuch:candidate auth:viaf-1 ; {SURVEY} ."
    ),
    "reconciliation with one candidate proposed by an agent": _patch(
        add=f"musterland:recx a findbuch:Reconciliation ; findbuch:ofRecord musterland:r-work ; findbuch:entity musterland:mustermund ; findbuch:candidate auth:p-100 ; {SURVEY} ."
    ),
    "record with only its entry text": _patch(
        add=_record("musterland:rx", "musterland:catalogue", "musterland:p11")
    ),
    "entry listed under two sections of a bibliography": _patch(
        add=_record("musterland:sec1", "musterland:workIndex", "musterland:p7")
        + " "
        + _record("musterland:sec2", "musterland:workIndex", "musterland:p7")
        + " "
        + _record(
            "musterland:rx",
            "musterland:workIndex",
            "musterland:p7",
            "findbuch:within musterland:sec1, musterland:sec2 ;",
        )
    ),
    "record with two landing pages": _patch(
        update="INSERT DATA { musterland:r-letter-portal findbuch:landingPage <https://example.org/portal/permalink/0410> }"
    ),
    "record with two holder texts": _patch(
        update='INSERT DATA { musterland:r-report findbuch:holderText "Stadtarchiv Musterstadt" }'
    ),
    "dating with only a latest date": _patch(
        add=f'musterland:dx a findbuch:Dating ; findbuch:ofRecord musterland:r-cv ; findbuch:latest "1899"^^xsd:gYear ; {SURVEY} .'
    ),
    "dating of a circa date as a span": _patch(
        add='musterland:dx a findbuch:Dating ; findbuch:ofRecord musterland:r-cv ; findbuch:earliest "1885"^^xsd:gYear ; '
        f'findbuch:latest "1895"^^xsd:gYear ; {SURVEY} .'
    ),
    "later handwritten copy": _patch(
        add=_record(
            "musterland:rx",
            "musterland:catalogue",
            "musterland:p11",
            "findbuch:transmission findbuch:transmission-laterCopy ;",
        )
    ),
    "holding described in two sources with different hierarchies": _patch(
        add=_record(
            "musterland:h2",
            "musterland:portal",
            "musterland:p9",
            "findbuch:level findbuch:level-part ;",
        )
        + " "
        + _record(
            "musterland:h2c",
            "musterland:portal",
            "musterland:p9",
            "findbuch:within musterland:h2 ; findbuch:level findbuch:level-unit ;",
        )
        + " musterland:sameH a findbuch:SameUnit ; findbuch:links musterland:r-estate, musterland:h2 ; "
        "findbuch:assertedBy findbuch:asserter-survey ; findbuch:producedBy musterland:expert ; findbuch:status findbuch:status-confirmed ; findbuch:inSnapshot musterland:snap ."
    ),
    "aggregator record as copy of a catalogue record": _patch(
        add=f"musterland:copyx a findbuch:CopyOf ; findbuch:copy musterland:r-letter-portal ; findbuch:original musterland:r-letter-cat ; {SURVEY} ."
    ),
    "same letter listed twice in one catalogue": _patch(
        add=_record(
            "musterland:dup",
            "musterland:catalogue",
            "musterland:p11",
            "findbuch:within musterland:r-estate ;",
        )
        + f" musterland:samed a findbuch:SameItem ; findbuch:links musterland:dup, musterland:r-letter-cat ; {SURVEY} ."
    ),
    "claim resting on two readings": _patch(
        add="musterland:readingx a findbuch:Reading ; findbuch:producedBy musterland:agent ; findbuch:readingOf musterland:p8 ; "
        'findbuch:question "Under which heading does the dataset list this record?" ; '
        'findbuch:answer "Under the heading of the work, not under a person." . '
        "musterland:st-match findbuch:basedOn musterland:readingx ."
    ),
    "reading with a raw answer": lambda g: g.add(
        (
            EX["reading-mustermund"],
            FB.rawAnswer,
            Literal('{"candidates": ["p-100", "p-200"], "decisive": null}'),
        )
    ),
    "reading that contradicts a dating": _patch(
        add="musterland:readingc a findbuch:Reading ; findbuch:producedBy musterland:agent ; findbuch:readingOf musterland:d-clipping ; "
        'findbuch:question "Does the dating agree with what the clipping reports?" ; '
        'findbuch:answer "The clipping reports a lecture of 1902, which lies after the latest year of the dating." ; '
        "findbuch:outcome findbuch:outcome-contradicts ."
    ),
    "reading of a claim without outcome": _patch(
        add="musterland:readingn a findbuch:Reading ; findbuch:producedBy musterland:agent ; findbuch:readingOf musterland:st-register ; "
        'findbuch:question "Which meanings does the register heading allow?" ; '
        'findbuch:answer "Author, subject or mentioned. The register does not say which." .'
    ),
    "contradicting reading leaves a confirmed claim confirmed": _patch(
        add="musterland:readingk a findbuch:Reading ; findbuch:producedBy musterland:agent ; findbuch:readingOf musterland:same2 ; "
        'findbuch:question "Do the three records describe the same letter?" ; '
        'findbuch:answer "The portal record gives only the year, so it may describe another letter of 1921." ; '
        "findbuch:outcome findbuch:outcome-contradicts ."
    ),
    "record resting on the reading of its capture": _patch(
        add="musterland:readingr a findbuch:Reading ; findbuch:producedBy musterland:parser ; findbuch:readingOf musterland:p12 ; "
        'findbuch:question "Split the entry at its first full stop into identifier and text." ; '
        'findbuch:answer "Identifier 2/2, text Lebenslauf, selbstverfasst, Fotokopie." . '
        "musterland:r-cv findbuch:basedOn musterland:readingr ."
    ),
    "subject node as a SKOS concept with a label": _patch(
        add='musterland:subject-music a skos:Concept ; skos:prefLabel "Musik"@de . '
        "musterland:st-subject a findbuch:Statement ; findbuch:ofRecord musterland:r-clipping ; findbuch:entity musterland:subject-music ; "
        "findbuch:meaning musterland:meaning-subject ; findbuch:evidenceType findbuch:evidenceType-text ; "
        f"findbuch:linkControl findbuch:linkControl-nameMatch ; {SURVEY} ."
    ),
    "place node with an RDFS label": _patch(
        add='musterland:musterstadt a schema:Place ; rdfs:label "Musterstadt" . '
        f"musterland:recp a findbuch:Reconciliation ; findbuch:entity musterland:musterstadt ; findbuch:candidate auth:g-1 ; {SURVEY} ."
    ),
}


def _check_planted() -> int:
    missed = 0
    for name, (shape, focus, mutate) in PLANTED.items():
        data, shapes = _load()
        mutate(data)
        ok, found, _ = _validate(data, shapes)
        if not ok and (shape, focus) in found:
            print(f"caught      {name}")
            continue
        missed += 1
        reported = sorted(f"{s} at {str(n).rsplit('/', 1)[-1]}" for s, n in found)
        print(
            f"NOT CAUGHT  {name} (expected {shape} at {focus}, reported {reported or 'nothing'})"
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
