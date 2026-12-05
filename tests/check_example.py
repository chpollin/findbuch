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
FB = Namespace("https://example.org/findbuch/core#")
FBH = Namespace("https://example.org/findbuch/holdings#")
FBR = Namespace("https://example.org/findbuch/relations#")
FBV = Namespace("https://example.org/findbuch/vocab#")
CV = Namespace("https://example.org/findbuch/example/vocab#")
EX = Namespace("https://example.org/findbuch/example/")
AUTH = Namespace("https://example.org/authority/")
DCT = Namespace("http://purl.org/dc/terms/")
SH = Namespace("http://www.w3.org/ns/shacl#")
SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")

DATA_FILES = (
    "model/core.ttl",
    "model/holdings.ttl",
    "model/relations.ttl",
    "tests/fixtures/example.ttl",
)
SHAPE_FILES = ("model/core-shapes.ttl", "model/holdings.ttl", "model/relations.ttl")
CONFIRMED = FBV["status-confirmed"]

PREFIXES = {
    "fb": FB,
    "fbh": FBH,
    "fbr": FBR,
    "fbv": FBV,
    "cv": CV,
    "ex": EX,
    "auth": AUTH,
    "skos": SKOS,
    "dcterms": DCT,
    "xsd": XSD,
    "prov": Namespace("http://www.w3.org/ns/prov#"),
}
TURTLE_HEAD = "".join(f"@prefix {p}: <{ns}> .\n" for p, ns in PREFIXES.items())
SPARQL_HEAD = "".join(f"PREFIX {p}: <{ns}>\n" for p, ns in PREFIXES.items())

# Claim tails for patches: the survey or the source asserts, the agent produced, status proposal.
SURVEY = "fb:assertedBy fbv:asserter-survey ; fb:producedBy ex:agent ; fb:status fbv:status-proposal ; fb:inSnapshot ex:snap"
SOURCE = "fb:assertedBy fbv:asserter-source ; fb:producedBy ex:agent ; fb:status fbv:status-proposal ; fb:inSnapshot ex:snap"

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
    return f'{node} a fb:Record ; fb:inSource {source} ; fb:wording "x" ; fb:evidence {place} ; {extra} {SOURCE} .'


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
    _decision(g, "dec-agent", EX.same1, FBV["status-rejected"], "2026-02-01")
    g.set((EX["dec-agent"], FB.producedBy, EX.agent))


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


def _case_scheme_value(g: Graph, scheme: str, extends: Node, concept: str) -> None:
    g.add((CV[scheme], RDF.type, SKOS.ConceptScheme))
    g.add((CV[scheme], FB.extends, extends))
    g.add((CV[concept], RDF.type, SKOS.Concept))
    g.add((CV[concept], SKOS.inScheme, CV[scheme]))


def _level_from_case_scheme(g: Graph) -> None:
    _case_scheme_value(g, "level", FBV.level, "level-fascicle")
    g.set((EX["r-cv"], FBH.level, CV["level-fascicle"]))


def _evidence_type_from_case_scheme(g: Graph) -> None:
    _case_scheme_value(g, "evidenceType", FBV.evidenceType, "evidence-colophon")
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


# When the confirmation of same2 is withdrawn, it no longer names the item, and the item node goes.
_DROP_ITEM = (
    "DELETE WHERE { ex:same2 fb:status ?s } ; DELETE WHERE { ex:same2 fb:item ?i } ; "
    "DELETE WHERE { ex:item-letter17 ?p ?o } ; "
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
            update='DELETE WHERE { ex:r-draft dcterms:date ?d } ; INSERT DATA { ex:r-draft dcterms:date "1892-05-31"^^xsd:date }'
        ),
    ),
    "record carries an interpreted link to a person": (
        "RecordShape",
        EX["r-draft"],
        _patch(update="INSERT DATA { ex:r-draft dcterms:creator ex:carl }"),
    ),
    "record carries a property of a representation": (
        "RecordShape",
        EX["r-report"],
        _patch(update='INSERT DATA { ex:r-report fb:extent "2 Blatt" }'),
    ),
    "selection state value outside its list": (
        "RecordShape",
        EX["r-clipping"],
        lambda g: g.set((EX["r-clipping"], FB.selectionState, FBV["status-proposal"])),
    ),
    "object kind taken from the meaning scheme": (
        "RecordShape",
        EX["r-cv"],
        lambda g: g.set((EX["r-cv"], FB.objectKind, CV["meaning-sender"])),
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
    "cycle in fb:within": (
        "RecordShape",
        EX["r-estate"],
        lambda g: g.add((EX["r-estate"], FB.within, EX["r-draft"])),
    ),
    "record bound to two different items": (
        "RecordShape",
        EX["r-letter-cat"],
        _patch(
            add="ex:item-b a fb:Item . ex:samex a fb:SameItem ; fb:links ex:r-letter-cat, ex:r-cv ; fb:item ex:item-b ; "
            "fb:assertedBy fbv:asserter-survey ; fb:producedBy ex:expert ; fb:status fbv:status-confirmed ; fb:inSnapshot ex:snap ."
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
        lambda g: g.set((EX["q-sheets"], FB.status, FBV["status-checked"])),
    ),
    "person who is the subject of a letter used as producer": (
        "ClaimShape",
        EX["q-counted"],
        lambda g: g.set((EX["q-counted"], FB.producedBy, EX.anna)),
    ),
    "survey-asserted claim with an asserting party": (
        "ClaimShape",
        EX["st-match"],
        lambda g: g.add((EX["st-match"], FB.assertingParty, CV["party-cataloguer"])),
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
            add="ex:qx a fb:Quantity ; fb:ofRecord ex:r-report ; fb:fromField dcterms:extent ; fb:value 3 ; "
            f"fb:countingUnit fbv:unit-sheets ; fb:precision fbv:precision-exact ; {SURVEY} ."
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
        lambda g: g.set((EX["st-sender"], FB.status, FBV["status-rejected"])),
    ),
    "agent alone doubts a claim": (
        "StatusShape",
        EX["q-counted"],
        lambda g: g.set((EX["q-counted"], FB.status, FBV["status-doubted"])),
    ),
    "unconfirmed rule confirms a claim": (
        "StatusShape",
        EX["st-depicted"],
        lambda g: g.set((EX["st-depicted"], FB.status, CONFIRMED)),
    ),
    # The run still carries fb:appliedRule from draft 0.4. It no longer counts, only fb:byRule on the claim does.
    "rule run confirms a claim under an unconfirmed rule it names": (
        "StatusShape",
        EX.qx,
        _patch(
            add="ex:run2 a fb:RuleRun ; fb:appliedRule ex:unitRule . "
            "ex:qx a fb:Quantity ; fb:ofRecord ex:r-miniature ; fb:value 1 ; fb:countingUnit cv:unit-decorations ; "
            "fb:precision fbv:precision-exact ; fb:byRule ex:nameRule ; fb:assertedBy fbv:asserter-survey ; "
            "fb:producedBy ex:run2 ; fb:status fbv:status-confirmed ; fb:inSnapshot ex:snap ."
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
            g, "dec-late", EX.same2, FBV["status-rejected"], "2026-02-01"
        ),
    ),
    "two decisions of persons with the same date disagree": (
        "StatusShape",
        EX.same2,
        lambda g: _decision(
            g, "dec-tie", EX.same2, FBV["status-doubted"], "2026-01-20"
        ),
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
            add='ex:agent2 a fb:PersonProducer ; fb:model "example-model-1" ; fb:role "archivist" . '
            "ex:qx a fb:Quantity ; fb:ofRecord ex:r-estate ; fb:value 1 ; fb:countingUnit fbv:unit-boxes ; "
            "fb:precision fbv:precision-exact ; fb:assertedBy fbv:asserter-survey ; fb:producedBy ex:agent2 ; "
            "fb:status fbv:status-confirmed ; fb:inSnapshot ex:snap ."
        ),
    ),
    "rule run typed also as LLM agent": (
        "LLMAgentShape",
        EX.parser,
        _patch(update='INSERT DATA { ex:parser a fb:LLMAgent ; fb:model "m" }'),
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
            (EX["item-letter17"], FB.transmission, FBV["transmission-original"])
        ),
    ),
    "item that no confirmed same-item claim names": (
        "ItemShape",
        EX["item-orphan"],
        _patch(add="ex:item-orphan a fb:Item ."),
    ),
    "state of description in another source than its record": (
        "DescriptionStateShape",
        EX.state1,
        lambda g: g.set((EX.state1, FB.inSource, EX.report)),
    ),
    "state of description on a record without level": (
        "DescriptionStateShape",
        EX.state1,
        lambda g: g.remove((EX["r-estate"], FBH.level, None)),
    ),
    "selection without words": (
        "DescriptionStateShape",
        EX.state1,
        lambda g: g.set((EX.state1, FBH.coverage, FBV["coverage-selection"])),
    ),
    "counting unit used as depth": (
        "DescriptionStateShape",
        EX.state1,
        lambda g: g.set((EX.state1, FBH.depth, FBV["unit-boxes"])),
    ),
    "depth shallower than the level of the holding record": (
        "DescriptionStateShape",
        EX.state1,
        lambda g: [
            g.set((EX["r-estate"], FBH.level, FBV["level-unit"])),
            g.set((EX.state1, FBH.depth, FBV["level-holding"])),
        ],
    ),
    "level taken from a closed list": (
        "LevelShape",
        EX["r-cv"],
        lambda g: g.set((EX["r-cv"], FBH.level, FBV["coverage-complete"])),
    ),
    "holding placed within a single piece": (
        "LevelShape",
        EX.rx,
        _patch(
            add=_record(
                "ex:rx",
                "ex:catalogue",
                "ex:p2",
                "fb:within ex:r-cv ; fbh:level fbv:level-holding ;",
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
        lambda g: g.set((EX["q-sheets"], FB.countingUnit, FBV["level-piece"])),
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
            add='ex:dx a fb:Dating ; fb:ofRecord ex:r-report ; fb:earliest "1925"^^xsd:gYear ; '
            f'fb:latest "1880"^^xsd:gYear ; {SURVEY} .'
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
        lambda g: g.set((EX["empty-stated"], FB.assertedBy, FBV["asserter-survey"])),
    ),
    "unchecked source with a query and a place of evidence": (
        "EmptyResultShape",
        EX["empty-open"],
        _patch(
            update='INSERT DATA { ex:empty-open fb:query "Beispiel" ; fb:evidence ex:p6 }'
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
        lambda g: g.set((EX["st-sender"], FBR.meaning, FBV["asserter-source"])),
    ),
    "counting unit used as meaning": (
        "StatementShape",
        EX["st-sender"],
        lambda g: g.set((EX["st-sender"], FBR.meaning, FBV["unit-pieces"])),
    ),
    "statement with a name instead of a node": (
        "StatementShape",
        EX["st-sender"],
        lambda g: g.set((EX["st-sender"], FB.entity, Literal("Anna Beispiel"))),
    ),
    "statement without evidence type": (
        "StatementShape",
        EX["st-match"],
        lambda g: g.remove((EX["st-match"], FBR.evidenceType, None)),
    ),
    "authority link control on a survey-asserted statement": (
        "StatementShape",
        EX["st-match"],
        lambda g: g.set((EX["st-match"], FBR.linkControl, FBV["link-authority"])),
    ),
    "records confirmed both as one item and as one text": (
        "SameTextShape",
        EX.textx,
        _patch(
            add="ex:textx a fb:SameText ; fb:links ex:r-letter-cat, ex:r-letter-ed ; "
            "fb:assertedBy fbv:asserter-survey ; fb:producedBy ex:expert ; "
            "fb:status fbv:status-confirmed ; fb:inSnapshot ex:snap ."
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
        lambda g: g.add((EX["reading-mustermund"], FB.status, FBV["status-proposal"])),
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
        (EX["rep-iiif"], FB.contentKind, FBV["content-transcription"])
    ),
    "one digitised volume as representation of three records": _patch(
        add="ex:repv a fb:Representation ; fb:ofRecord ex:r-draft, ex:r-cv, ex:r-letter-cat ; fb:form fbv:form-iiif ; "
        "fb:contentKind fbv:content-facsimile ; fb:portion fbv:portion-containing ; "
        f"fb:address <https://example.org/iiif/vol2> ; fb:rights fbv:rights-notStated ; {SURVEY} ."
    ),
    "claim in two snapshots": _second_snapshot,
    "reach whose population the source states": _reach_population_stated_by_source,
    "reach of a source read in full without rule": _patch(
        add='ex:reachx a fb:Reach ; fb:inSource ex:catalogue ; fb:query "Read the whole catalogue by hand." ; '
        "fb:countingUnit fbv:unit-records ; fb:populationState fbv:population-measured ; "
        f"fb:population 55 ; fb:selected 55 ; {SURVEY} ."
    ),
    "survey-asserted statement without place of evidence": lambda g: g.remove(
        (EX["st-match"], FB.evidence, None)
    ),
    "level from a case scheme": _level_from_case_scheme,
    "evidence type from a case scheme": _evidence_type_from_case_scheme,
    "source kind from a case scheme": _patch(
        add="cv:sourceKind a skos:ConceptScheme ; fb:extends fbv:sourceKind . "
        "cv:source-dealer a skos:Concept ; skos:inScheme cv:sourceKind . "
        'ex:dealer a fb:Source ; fb:sourceKind cv:source-dealer ; dcterms:title "Auktionskatalog 12" .'
    ),
    "source with two kinds": _patch(
        add="ex:calendar a fb:Source ; fb:sourceKind fbv:source-edition, fbv:source-findingAid ; "
        'dcterms:title "Urkundenregesten" .'
    ),
    "rule run whose rules are all confirmed confirms a claim": _confirmed_rules_confirm_reach,
    "later decision of a person changes the status": _later_person_decision_doubts,
    "person corrects a decision on the same day, with times": _patch(
        update=_DROP_ITEM
        + 'DELETE WHERE { ex:dec1 fb:decidedOn ?t } ; INSERT DATA { ex:dec1 fb:decidedOn "2026-01-20T10:00:00"^^xsd:dateTime . '
        "ex:same2 fb:status fbv:status-doubted }",
        add="ex:decfix a fb:Decision ; fb:decides ex:same2 ; fb:verdict fbv:status-doubted ; fb:producedBy ex:expert ; "
        'fb:decidedOn "2026-01-20T15:00:00"^^xsd:dateTime .',
    ),
    "later decision of a person returns a claim to proposal": _patch(
        update=_DROP_ITEM + "INSERT DATA { ex:same2 fb:status fbv:status-proposal }",
        add="ex:decback a fb:Decision ; fb:decides ex:same2 ; fb:verdict fbv:status-proposal ; fb:producedBy ex:expert ; "
        'fb:decidedOn "2026-03-01"^^xsd:date .',
    ),
    "claim produced and confirmed by a person": _person_produces_confirmed_claim,
    "two authority files for one person as two reconciliations": _patch(
        add=f"ex:recx a fb:Reconciliation ; fb:ofRecord ex:r-letter-ed ; fb:entity ex:anna ; fb:candidate auth:gnd-1 ; {SURVEY} . "
        f"ex:recy a fb:Reconciliation ; fb:ofRecord ex:r-letter-ed ; fb:entity ex:anna ; fb:candidate auth:viaf-1 ; {SURVEY} ."
    ),
    "reconciliation with one candidate proposed by an agent": _patch(
        add=f"ex:recx a fb:Reconciliation ; fb:ofRecord ex:r-work ; fb:entity ex:mustermund ; fb:candidate auth:p-100 ; {SURVEY} ."
    ),
    "record with only its entry text": _patch(
        add=_record("ex:rx", "ex:catalogue", "ex:p11")
    ),
    "entry listed under two sections of a bibliography": _patch(
        add=_record("ex:sec1", "ex:workIndex", "ex:p7")
        + " "
        + _record("ex:sec2", "ex:workIndex", "ex:p7")
        + " "
        + _record("ex:rx", "ex:workIndex", "ex:p7", "fb:within ex:sec1, ex:sec2 ;")
    ),
    "record with two landing pages": _patch(
        update="INSERT DATA { ex:r-letter-portal fb:landingPage <https://example.org/portal/permalink/0410> }"
    ),
    "record with two holder texts": _patch(
        update='INSERT DATA { ex:r-report fb:holderText "Stadtarchiv Musterstadt" }'
    ),
    "dating with only a latest date": _patch(
        add=f'ex:dx a fb:Dating ; fb:ofRecord ex:r-cv ; fb:latest "1899"^^xsd:gYear ; {SURVEY} .'
    ),
    "dating of a circa date as a span": _patch(
        add='ex:dx a fb:Dating ; fb:ofRecord ex:r-cv ; fb:earliest "1885"^^xsd:gYear ; '
        f'fb:latest "1895"^^xsd:gYear ; {SURVEY} .'
    ),
    "later handwritten copy": _patch(
        add=_record(
            "ex:rx",
            "ex:catalogue",
            "ex:p11",
            "fb:transmission fbv:transmission-laterCopy ;",
        )
    ),
    "holding described in two sources with different hierarchies": _patch(
        add=_record("ex:h2", "ex:portal", "ex:p9", "fbh:level fbv:level-part ;")
        + " "
        + _record(
            "ex:h2c",
            "ex:portal",
            "ex:p9",
            "fb:within ex:h2 ; fbh:level fbv:level-unit ;",
        )
        + " ex:sameH a fb:SameUnit ; fb:links ex:r-estate, ex:h2 ; "
        "fb:assertedBy fbv:asserter-survey ; fb:producedBy ex:expert ; fb:status fbv:status-confirmed ; fb:inSnapshot ex:snap ."
    ),
    "aggregator record as copy of a catalogue record": _patch(
        add=f"ex:copyx a fb:CopyOf ; fb:copy ex:r-letter-portal ; fb:original ex:r-letter-cat ; {SURVEY} ."
    ),
    "same letter listed twice in one catalogue": _patch(
        add=_record("ex:dup", "ex:catalogue", "ex:p11", "fb:within ex:r-estate ;")
        + f" ex:samed a fb:SameItem ; fb:links ex:dup, ex:r-letter-cat ; {SURVEY} ."
    ),
    "claim resting on two readings": _patch(
        add="ex:readingx a fb:Reading ; fb:producedBy ex:agent ; fb:readingOf ex:p8 ; "
        'fb:question "Under which heading does the dataset list this record?" ; '
        'fb:answer "Under the heading of the work, not under a person." . '
        "ex:st-match fb:basedOn ex:readingx ."
    ),
    "reading with a raw answer": lambda g: g.add(
        (
            EX["reading-mustermund"],
            FB.rawAnswer,
            Literal('{"candidates": ["p-100", "p-200"], "decisive": null}'),
        )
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
