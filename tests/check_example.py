# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib", "pyshacl"]
# ///
"""Validate the test fixture against the shapes and prove what the shapes catch and accept.

Data flow: model/core.ttl and tests/fixtures/example.ttl form the data graph, model/core-shapes.ttl the shapes
graph. Validation runs with inference "none", so class targets and sh:class follow rdfs:subClassOf in the
data graph and no rdfs:range can turn a node into an instance of a class. The example must conform.

Two groups of variations follow, each applied to a fresh copy of the example.
- PLANTED errors must be rejected by the named shape with a violation whose focus node is the node the
  entry names, so that an error caught for the wrong reason or at the wrong node counts as missed.
- ACCEPTED variations are correct data. They must conform.

A variation is a Python function or a patch of Turtle to add and a SPARQL update to run first.

Last, every class and property the model declares must be used by the example or by one of the variations,
so that no term stands in the model without data that shows it.

Usage: python tests/check_example.py. The exit code is 0 only if the example conforms, every planted
error is caught by its shape at its node, every accepted variation conforms and every term is used.
"""

import sys
from collections.abc import Callable
from pathlib import Path

from pyshacl import validate
from rdflib import RDF, RDFS, XSD, BNode, Graph, Literal, Namespace
from rdflib.term import Node

ROOT = Path(__file__).resolve().parent.parent
FB = Namespace("https://example.org/findbuch/")
EX = Namespace("https://example.org/case/")
AUTH = Namespace("https://example.org/authority/")
DCT = Namespace("http://purl.org/dc/terms/")
SH = Namespace("http://www.w3.org/ns/shacl#")
SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")
SCHEMA = Namespace("https://schema.org/")

MODEL_FILE = "model/core.ttl"
DATA_FILES = (MODEL_FILE, "tests/fixtures/example.ttl")
SHAPE_FILES = ("model/core-shapes.ttl",)
CONFIRMED = FB["status-confirmed"]

PREFIXES = {
    "findbuch": FB,
    "ex": EX,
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

# Tails for patches. Every entry has a producer, a status and a snapshot, and a claim also its asserter.
ENTRY = "findbuch:producedBy ex:agent ; findbuch:status findbuch:status-proposal ; findbuch:inSnapshot ex:snap"
SURVEY = f"findbuch:assertedBy findbuch:asserter-survey ; {ENTRY}"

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
    return f'{node} a findbuch:Record ; findbuch:inSource {source} ; findbuch:quote "x" ; findbuch:evidence {place} ; {extra} {ENTRY} .'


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


def _selection_state_from_case_scheme(g: Graph) -> None:
    _case_scheme_value(
        g, "selectionStateList", FB.selectionStateList, "selectionState-directoryOnly"
    )
    g.set((EX["r-report"], FB.selectionState, EX["selectionState-directoryOnly"]))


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


def _person_confirms_record(g: Graph) -> None:
    _decision(g, "dec-record", EX["r-cv"], CONFIRMED, "2026-02-01")
    g.set((EX["r-cv"], FB.status, CONFIRMED))


# Each planted error breaks one rule and names the node shape and the focus node that must report it.
PLANTED: dict[str, tuple[str, Node, Mutation]] = {
    "record without place of evidence": (
        "RecordShape",
        EX["r-estate"],
        lambda g: g.remove((EX["r-estate"], FB.evidence, None)),
    ),
    "record without any text of the source": (
        "RecordShape",
        EX["r-register-carl"],
        lambda g: g.remove((EX["r-register-carl"], FB.quote, None)),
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
        _patch(
            update="INSERT DATA { ex:r-report findbuch:portion findbuch:portion-whole }"
        ),
    ),
    "record says who asserts it": (
        "RecordShape",
        EX["r-estate"],
        lambda g: g.add((EX["r-estate"], FB.assertedBy, FB["asserter-source"])),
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
    "level taken from a closed list": (
        "RecordShape",
        EX["r-cv"],
        lambda g: g.set((EX["r-cv"], FB.level, FB["access-open"])),
    ),
    "record cites a place of evidence in another source": (
        "RecordShape",
        EX["r-report"],
        lambda g: g.set((EX["r-report"], FB.evidence, EX.p1)),
    ),
    "cycle in findbuch:within": (
        "RecordShape",
        EX["r-estate"],
        lambda g: g.add((EX["r-estate"], FB.within, EX["r-draft"])),
    ),
    "holding placed within a single piece": (
        "RecordShape",
        EX.rx,
        _patch(
            add=_record(
                "ex:rx",
                "ex:catalogue",
                "ex:p2",
                "findbuch:within ex:r-cv ; findbuch:level findbuch:level-holding ;",
            )
        ),
    ),
    "working note as an address": (
        "RecordShape",
        EX["r-clipping"],
        lambda g: g.set((EX["r-clipping"], SKOS.note, EX.carl)),
    ),
    "further address as text": (
        "RecordShape",
        EX["r-letter-ed"],
        lambda g: g.set(
            (EX["r-letter-ed"], RDFS.seeAlso, Literal("edition online, Nr. 17"))
        ),
    ),
    "empty record quote": (
        "EntryShape",
        EX["r-work"],
        lambda g: g.set((EX["r-work"], FB.quote, Literal(""))),
    ),
    "unknown status": (
        "EntryShape",
        EX["q-counted"],
        lambda g: g.set((EX["q-counted"], FB.status, FB["status-checked"])),
    ),
    "outcome value used as a status": (
        "EntryShape",
        EX["q-stated"],
        lambda g: g.set((EX["q-stated"], FB.status, FB["outcome-doubts"])),
    ),
    "person who is the subject of a letter used as producer": (
        "EntryShape",
        EX["q-counted"],
        lambda g: g.set((EX["q-counted"], FB.producedBy, EX.anna)),
    ),
    "claim of a rule run without rule": (
        "EntryShape",
        EX["st-depicted"],
        lambda g: g.remove((EX["st-depicted"], FB.byRule, None)),
    ),
    "record of a rule run without rule": (
        "EntryShape",
        EX["r-miniature"],
        lambda g: g.remove((EX["r-miniature"], FB.byRule, None)),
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
    "survey-asserted claim with an asserting party": (
        "ClaimShape",
        EX["st-match"],
        lambda g: g.add(
            (EX["st-match"], FB.assertingParty, EX["assertingParty-cataloguer"])
        ),
    ),
    "working note of a claim as an address": (
        "ClaimShape",
        EX.text1,
        lambda g: g.set((EX.text1, SKOS.note, EX.carl)),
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
            add='ex:qx a findbuch:Quantity ; findbuch:ofRecord ex:r-report ; findbuch:fromField dcterms:extent ; findbuch:quote "3 Blatt" ; '
            f"findbuch:value 3 ; findbuch:countingUnit findbuch:countingUnit-sheets ; {SURVEY} ."
        ),
    ),
    "derived claim names its field without quoting it": (
        "DerivedClaimShape",
        EX["d-estate"],
        lambda g: g.remove((EX["d-estate"], FB.quote, None)),
    ),
    "agent confirms its own claim": (
        "StatusShape",
        EX["st-sender"],
        lambda g: g.set((EX["st-sender"], FB.status, CONFIRMED)),
    ),
    "agent confirms its own record": (
        "StatusShape",
        EX["r-cv"],
        lambda g: g.set((EX["r-cv"], FB.status, CONFIRMED)),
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
    "link confirmed without a person": (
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
            add='ex:agent2 a findbuch:PersonProducer ; findbuch:model "example-model-1" ; findbuch:role "archivist" . '
            "ex:qx a findbuch:Quantity ; findbuch:ofRecord ex:r-estate ; findbuch:value 1 ; findbuch:countingUnit findbuch:countingUnit-boxes ; "
            "findbuch:assertedBy findbuch:asserter-survey ; findbuch:producedBy ex:agent2 ; "
            "findbuch:status findbuch:status-confirmed ; findbuch:inSnapshot ex:snap ."
        ),
    ),
    "rule run typed also as LLM agent": (
        "LLMAgentShape",
        EX.parser,
        _patch(
            update='INSERT DATA { ex:parser a findbuch:LLMAgent ; findbuch:model "m" }'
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
    "decision about a reading": (
        "DecisionShape",
        EX.dec1,
        lambda g: g.set((EX.dec1, FB.decides, EX["reading-stated"])),
    ),
    "outcome value used as the verdict of a decision": (
        "DecisionShape",
        EX.dec1,
        lambda g: g.set((EX.dec1, FB.verdict, FB["outcome-agrees"])),
    ),
    "link with one record": (
        "LinkShape",
        EX.same1,
        lambda g: g.remove((EX.same1, FB.links, EX["r-draft"])),
    ),
    "link without kind": (
        "LinkShape",
        EX.text1,
        lambda g: g.remove((EX.text1, FB.linkKind, None)),
    ),
    "kind of link taken from the status list": (
        "LinkShape",
        EX.text1,
        lambda g: g.set((EX.text1, FB.linkKind, CONFIRMED)),
    ),
    "same object link names an original": (
        "LinkShape",
        EX.same1,
        lambda g: g.add((EX.same1, FB.original, EX["r-report"])),
    ),
    "copy with three records": (
        "LinkShape",
        EX.copy1,
        lambda g: g.add((EX.copy1, FB.links, EX["r-letter-ed"])),
    ),
    "copy without original": (
        "LinkShape",
        EX.copy1,
        lambda g: g.remove((EX.copy1, FB.original, None)),
    ),
    "original of a copy is not one of its records": (
        "LinkShape",
        EX.copy1,
        lambda g: g.set((EX.copy1, FB.original, EX["r-letter-cat"])),
    ),
    "copy between two records of one source": (
        "LinkShape",
        EX.copy1,
        _patch(
            update="DELETE DATA { ex:copy1 findbuch:links ex:r-estate-portal } ; INSERT DATA { ex:copy1 findbuch:links ex:r-cv }"
        ),
    ),
    "same unit links two records of one source": (
        "LinkShape",
        EX.unit1,
        lambda g: g.add((EX.unit1, FB.links, EX["r-draft"])),
    ),
    "records confirmed both as one object and as one text": (
        "LinkShape",
        EX.textx,
        _patch(
            add="ex:textx a findbuch:Link ; findbuch:linkKind findbuch:linkKind-sameText ; findbuch:links ex:r-letter-cat, ex:r-letter-ed ; "
            "findbuch:assertedBy findbuch:asserter-survey ; findbuch:producedBy ex:expert ; "
            "findbuch:status findbuch:status-confirmed ; findbuch:inSnapshot ex:snap ."
        ),
    ),
    "source kind taken from the level list": (
        "SourceShape",
        EX.report,
        lambda g: g.set((EX.report, FB.sourceKind, FB["level-holding"])),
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
        EX["q-counted"],
        lambda g: g.remove((EX["q-counted"], FB.countingUnit, None)),
    ),
    "status value used as counting unit": (
        "QuantityShape",
        EX["q-counted"],
        lambda g: g.set((EX["q-counted"], FB.countingUnit, CONFIRMED)),
    ),
    "level used as counting unit": (
        "QuantityShape",
        EX["q-counted"],
        lambda g: g.set((EX["q-counted"], FB.countingUnit, FB["level-piece"])),
    ),
    "negative quantity": (
        "QuantityShape",
        EX["q-counted"],
        lambda g: g.set((EX["q-counted"], FB.value, Literal(-5))),
    ),
    "precision of a quantity from another list": (
        "QuantityShape",
        EX["q-ed-letters"],
        lambda g: g.set((EX["q-ed-letters"], FB.precision, FB["status-proposal"])),
    ),
    "part a quantity refers to given as an address": (
        "QuantityShape",
        EX["q-ed-letters"],
        lambda g: g.set((EX["q-ed-letters"], FB.refersTo, EX.carl)),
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
            add='ex:dx a findbuch:Dating ; findbuch:ofRecord ex:r-report ; findbuch:earliest "1925"^^xsd:gYear ; '
            f'findbuch:latest "1880"^^xsd:gYear ; {SURVEY} .'
        ),
    ),
    "precision of a dating from another list": (
        "DatingShape",
        EX["d-estate"],
        lambda g: g.add((EX["d-estate"], FB.precision, FB["level-piece"])),
    ),
    "empty words on what a dating refers to": (
        "DatingShape",
        EX["d-postmark"],
        lambda g: g.set((EX["d-postmark"], FB.refersTo, Literal(" "))),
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
            update='INSERT DATA { ex:empty-open findbuch:query "Beispiel" ; findbuch:evidence ex:p6 }'
        ),
    ),
    "search term as text": (
        "EmptyResultShape",
        EX["empty-search"],
        lambda g: g.set(
            (EX["empty-search"], FB.searchedFor, Literal("Beispiel, Anna"))
        ),
    ),
    "empty result about a record of another source": (
        "EmptyResultShape",
        EX["empty-cv"],
        lambda g: g.set((EX["empty-cv"], FB.ofRecord, EX["r-report"])),
    ),
    "empty result about two records": (
        "EmptyResultShape",
        EX["empty-cv"],
        lambda g: g.add((EX["empty-cv"], FB.ofRecord, EX["r-copy"])),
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
        lambda g: g.add((EX.anna, RDF.type, FB.PersonProducer)),
    ),
    "snapshot without manifest checksum": (
        "SnapshotShape",
        EX.snap,
        lambda g: g.remove((EX.snap, FB.manifestChecksum, None)),
    ),
}

# Correct data that the shapes must accept.
ACCEPTED: dict[str, Mutation] = {
    "quantity value as xsd:decimal": lambda g: g.set(
        (EX["q-counted"], FB.value, Literal("55.0", datatype=XSD.decimal))
    ),
    "quantity with an upper bound": lambda g: g.set(
        (EX["q-ed-letters"], FB.precision, FB["precision-upperBound"])
    ),
    "dating of a circa date with precision approximate": _patch(
        add='ex:dx a findbuch:Dating ; findbuch:ofRecord ex:r-cv ; findbuch:earliest "1890"^^xsd:gYear ; '
        f'findbuch:latest "1890"^^xsd:gYear ; findbuch:precision findbuch:precision-approximate ; {SURVEY} .'
    ),
    "rights as text": lambda g: g.set(
        (EX["rep-volume"], FB.rights, Literal("Gemeinfrei laut Portal"))
    ),
    "rights as an IRI and in the words of whoever serves it": lambda g: g.add(
        (EX["rep-iiif"], FB.rights, Literal("CC BY-NC-SA laut Portal"))
    ),
    "several content kinds on one representation": lambda g: g.add(
        (EX["rep-iiif"], FB.contentKind, FB["contentKind-transcription"])
    ),
    "one digitised volume as representation of three records": _patch(
        add="ex:repv a findbuch:Representation ; findbuch:ofRecord ex:r-draft, ex:r-cv, ex:r-letter-cat ; findbuch:form findbuch:form-iiif ; "
        "findbuch:contentKind findbuch:contentKind-facsimile ; findbuch:portion findbuch:portion-containing ; "
        f"findbuch:address <https://example.org/iiif/vol2> ; findbuch:rights findbuch:rights-notStated ; {SURVEY} ."
    ),
    "claim in two snapshots": _second_snapshot,
    "reach whose population the source states": _reach_population_stated_by_source,
    "reach of a source read in full without rule": _patch(
        add='ex:reachx a findbuch:Reach ; findbuch:inSource ex:catalogue ; findbuch:query "Read the whole catalogue by hand." ; '
        f"findbuch:countingUnit findbuch:countingUnit-records ; findbuch:population 55 ; findbuch:selected 55 ; {SURVEY} ."
    ),
    "survey-asserted statement without place of evidence": lambda g: g.remove(
        (EX["st-match"], FB.evidence, None)
    ),
    "level from a case scheme": _level_from_case_scheme,
    "evidence type from a case scheme": _evidence_type_from_case_scheme,
    "selection state from a case scheme": _selection_state_from_case_scheme,
    "source kind from a case scheme": _patch(
        add="ex:sourceKindList a skos:ConceptScheme ; findbuch:extends findbuch:sourceKindList . "
        "ex:sourceKind-dealer a skos:Concept ; skos:inScheme ex:sourceKindList . "
        'ex:dealer a findbuch:Source ; findbuch:sourceKind ex:sourceKind-dealer ; dcterms:title "Auktionskatalog 12" .'
    ),
    "source with two kinds": _patch(
        add="ex:calendar a findbuch:Source ; findbuch:sourceKind findbuch:sourceKind-edition, findbuch:sourceKind-findingAid ; "
        'dcterms:title "Urkundenregesten" .'
    ),
    "source without kind": lambda g: g.remove((EX.report, FB.sourceKind, None)),
    "rule run whose rules are all confirmed confirms a claim": _confirmed_rules_confirm_reach,
    "later decision of a person changes the status": _later_person_decision_doubts,
    "person corrects a decision on the same day, with times": _patch(
        update="DELETE WHERE { ex:same2 findbuch:status ?s } ; "
        'DELETE WHERE { ex:dec1 findbuch:decidedOn ?t } ; INSERT DATA { ex:dec1 findbuch:decidedOn "2026-01-20T10:00:00"^^xsd:dateTime . '
        "ex:same2 findbuch:status findbuch:status-doubted }",
        add="ex:decfix a findbuch:Decision ; findbuch:decides ex:same2 ; findbuch:verdict findbuch:status-doubted ; findbuch:producedBy ex:expert ; "
        'findbuch:decidedOn "2026-01-20T15:00:00"^^xsd:dateTime .',
    ),
    "later decision of a person returns a claim to proposal": _patch(
        update="DELETE WHERE { ex:same2 findbuch:status ?s } ; "
        "INSERT DATA { ex:same2 findbuch:status findbuch:status-proposal }",
        add="ex:decback a findbuch:Decision ; findbuch:decides ex:same2 ; findbuch:verdict findbuch:status-proposal ; findbuch:producedBy ex:expert ; "
        'findbuch:decidedOn "2026-03-01"^^xsd:date .',
    ),
    "claim produced and confirmed by a person": _person_produces_confirmed_claim,
    "record confirmed by the decision of a person": _person_confirms_record,
    "two authority files for one person as two reconciliations": _patch(
        add=f"ex:recx a findbuch:Reconciliation ; findbuch:ofRecord ex:r-letter-ed ; findbuch:entity ex:anna ; findbuch:candidate auth:gnd-1 ; {SURVEY} . "
        f"ex:recy a findbuch:Reconciliation ; findbuch:ofRecord ex:r-letter-ed ; findbuch:entity ex:anna ; findbuch:candidate auth:viaf-1 ; {SURVEY} ."
    ),
    "reconciliation with one candidate proposed by an agent": _patch(
        add=f"ex:recx a findbuch:Reconciliation ; findbuch:ofRecord ex:r-work ; findbuch:entity ex:mustermund ; findbuch:candidate auth:p-100 ; {SURVEY} ."
    ),
    "record with only its entry text": _patch(
        add=_record("ex:rx", "ex:catalogue", "ex:p11")
    ),
    "record with fields and no entry text": lambda g: g.remove(
        (EX["r-letter-cat"], FB.quote, None)
    ),
    "entry listed under two sections of a bibliography": _patch(
        add=_record("ex:sec1", "ex:workIndex", "ex:p7")
        + " "
        + _record("ex:sec2", "ex:workIndex", "ex:p7")
        + " "
        + _record(
            "ex:rx",
            "ex:workIndex",
            "ex:p7",
            "findbuch:within ex:sec1, ex:sec2 ;",
        )
    ),
    "record placed within a record of another source": lambda g: g.add(
        (EX["r-report"], FB.within, EX["r-estate"])
    ),
    "derived claim evidenced in another source than its record": lambda g: g.set(
        (EX["q-stated"], FB.evidence, EX.p15)
    ),
    "record with two landing pages": _patch(
        update="INSERT DATA { ex:r-letter-portal findbuch:landingPage <https://example.org/portal/permalink/0410> }"
    ),
    "record with two holder texts": _patch(
        update='INSERT DATA { ex:r-report findbuch:holderText "Stadtarchiv Musterstadt" }'
    ),
    "record with two working notes and two further addresses": _patch(
        update='INSERT DATA { ex:r-letter-ed skos:note "Check the date against the catalogue."@en , "Nachweis prüfen"@de ; '
        "rdfs:seeAlso <https://example.org/edition/pdf/17> }"
    ),
    "dating with only a latest date": _patch(
        add=f'ex:dx a findbuch:Dating ; findbuch:ofRecord ex:r-cv ; findbuch:latest "1899"^^xsd:gYear ; {SURVEY} .'
    ),
    "later handwritten copy": _patch(
        add=_record(
            "ex:rx",
            "ex:catalogue",
            "ex:p11",
            "findbuch:transmission findbuch:transmission-laterCopy ;",
        )
    ),
    "holding described in two sources with different hierarchies": _patch(
        add=_record(
            "ex:h2",
            "ex:portal",
            "ex:p9",
            "findbuch:level findbuch:level-part ;",
        )
        + " "
        + _record(
            "ex:h2c",
            "ex:portal",
            "ex:p9",
            "findbuch:within ex:h2 ; findbuch:level findbuch:level-unit ;",
        )
        + " ex:sameH a findbuch:Link ; findbuch:linkKind findbuch:linkKind-sameUnit ; findbuch:links ex:r-estate, ex:h2 ; "
        "findbuch:assertedBy findbuch:asserter-survey ; findbuch:producedBy ex:expert ; findbuch:status findbuch:status-confirmed ; findbuch:inSnapshot ex:snap ."
    ),
    "aggregator record as copy of a catalogue record": _patch(
        add="ex:copyx a findbuch:Link ; findbuch:linkKind findbuch:linkKind-copy ; findbuch:links ex:r-letter-portal, ex:r-letter-cat ; "
        f"findbuch:original ex:r-letter-cat ; {SURVEY} ."
    ),
    "same letter listed twice in one catalogue": _patch(
        add=_record(
            "ex:dup",
            "ex:catalogue",
            "ex:p11",
            "findbuch:within ex:r-estate ;",
        )
        + " ex:samed a findbuch:Link ; findbuch:linkKind findbuch:linkKind-sameObject ; findbuch:links ex:dup, ex:r-letter-cat ; "
        f"{SURVEY} ."
    ),
    "same text proposed for records proposed as one object": _patch(
        add="ex:textp a findbuch:Link ; findbuch:linkKind findbuch:linkKind-sameText ; findbuch:links ex:r-letter-cat, ex:r-letter-ed ; "
        f"{SURVEY} ."
    ),
    "not checked once per source for a form": _patch(
        add="ex:emptyx a findbuch:EmptyResult ; findbuch:inSource ex:report ; findbuch:searchedFor findbuch:form-iiif ; "
        f"findbuch:emptyCase findbuch:emptyCase-notChecked ; {SURVEY} ."
    ),
    "not checked once per source for an object kind": _patch(
        add="ex:emptyy a findbuch:EmptyResult ; findbuch:inSource ex:edition ; findbuch:searchedFor ex:objectKind-clipping ; "
        f"findbuch:emptyCase findbuch:emptyCase-notChecked ; {SURVEY} ."
    ),
    "claim resting on two readings": _patch(
        add="ex:readingx a findbuch:Reading ; findbuch:producedBy ex:agent ; findbuch:readingOf ex:p8 ; "
        'findbuch:question "Under which heading does the dataset list this record?" ; '
        'findbuch:answer "Under the heading of the work, not under a person." . '
        "ex:st-match findbuch:basedOn ex:readingx ."
    ),
    "reading with a raw answer": lambda g: g.add(
        (
            EX["reading-mustermund"],
            FB.rawAnswer,
            Literal('{"candidates": ["p-100", "p-200"], "decisive": null}'),
        )
    ),
    "reading that contradicts a dating": _patch(
        add="ex:readingc a findbuch:Reading ; findbuch:producedBy ex:agent ; findbuch:readingOf ex:d-clipping ; "
        'findbuch:question "Does the dating agree with what the clipping reports?" ; '
        'findbuch:answer "The clipping reports a lecture of 1902, which lies after the latest year of the dating." ; '
        "findbuch:outcome findbuch:outcome-contradicts ."
    ),
    "reading of a claim without outcome": _patch(
        add="ex:readingn a findbuch:Reading ; findbuch:producedBy ex:agent ; findbuch:readingOf ex:st-register ; "
        'findbuch:question "Which meanings does the register heading allow?" ; '
        'findbuch:answer "Author, subject or mentioned. The register does not say which." .'
    ),
    "contradicting reading leaves a confirmed claim confirmed": _patch(
        add="ex:readingk a findbuch:Reading ; findbuch:producedBy ex:agent ; findbuch:readingOf ex:same2 ; "
        'findbuch:question "Do the three records describe the same letter?" ; '
        'findbuch:answer "The portal record gives only the year, so it may describe another letter of 1921." ; '
        "findbuch:outcome findbuch:outcome-contradicts ."
    ),
    "record resting on the reading of its capture": _patch(
        add="ex:readingr a findbuch:Reading ; findbuch:producedBy ex:parser ; findbuch:readingOf ex:p12 ; "
        'findbuch:question "Split the entry at its first full stop into identifier and text." ; '
        'findbuch:answer "Identifier 2/2, text Lebenslauf, selbstverfasst, Fotokopie." . '
        "ex:r-cv findbuch:basedOn ex:readingr ."
    ),
    "subject node as a SKOS concept with a label": _patch(
        add='ex:subject-music a skos:Concept ; skos:prefLabel "Musik"@de . '
        "ex:st-subject a findbuch:Statement ; findbuch:ofRecord ex:r-clipping ; findbuch:entity ex:subject-music ; "
        "findbuch:meaning ex:meaning-subject ; findbuch:evidenceType findbuch:evidenceType-text ; "
        f"findbuch:linkControl findbuch:linkControl-nameMatch ; {SURVEY} ."
    ),
    "place node with an RDFS label": _patch(
        add='ex:musterstadt a schema:Place ; rdfs:label "Musterstadt" . '
        f"ex:recp a findbuch:Reconciliation ; findbuch:entity ex:musterstadt ; findbuch:candidate auth:g-1 ; {SURVEY} ."
    ),
}


def _used(data: Graph, model: Graph) -> set[Node]:
    """Return the findbuch classes used as types and the findbuch properties used as predicates in the data."""
    used: set[Node] = set()
    for s, p, o in data:
        if (s, p, o) in model:
            continue
        used.add(p)
        if p == RDF.type:
            used.add(o)
    return used


def _check_planted(model: Graph, used: set[Node]) -> int:
    missed = 0
    for name, (shape, focus, mutate) in PLANTED.items():
        data, shapes = _load()
        mutate(data)
        used |= _used(data, model)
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


def _check_accepted(model: Graph, used: set[Node]) -> int:
    rejected = 0
    for name, mutate in ACCEPTED.items():
        data, shapes = _load()
        mutate(data)
        used |= _used(data, model)
        ok, _, text = _validate(data, shapes)
        if ok:
            print(f"accepted    {name}")
            continue
        rejected += 1
        print(f"REJECTED    {name}\n{text}")
    return rejected


def _check_usage(model: Graph, used: set[Node]) -> int:
    declared = {
        s
        for kind in (RDFS.Class, RDF.Property)
        for s in model.subjects(RDF.type, kind)
        if str(s).startswith(str(FB))
    }
    # An abstract class such as findbuch:Claim is never stated as a type, so it counts as used through its subclasses.
    unused = sorted(
        str(t).removeprefix(str(FB))
        for t in declared - used
        if not any(
            s in used for s in model.transitive_subjects(RDFS.subClassOf, t) if s != t
        )
    )
    for term in unused:
        print(f"UNUSED      findbuch:{term}")
    print(
        f"terms used by the example or a variation {len(declared) - len(unused)} of {len(declared)}"
    )
    return len(unused)


def main() -> int:
    data, shapes = _load()
    model = Graph()
    model.parse(ROOT / MODEL_FILE)
    ok, _, text = _validate(data, shapes)
    if not ok:
        print(text)
        return 1
    print("example conforms")
    used = _used(data, model)
    missed = _check_planted(model, used)
    rejected = _check_accepted(model, used)
    print(
        f"planted errors caught {len(PLANTED) - missed} of {len(PLANTED)}, "
        f"correct variations accepted {len(ACCEPTED) - rejected} of {len(ACCEPTED)}"
    )
    unused = _check_usage(model, used)
    return 1 if missed or rejected or unused else 0


if __name__ == "__main__":
    sys.exit(main())
