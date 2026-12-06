# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib==7.6.0", "pyshacl==0.31.0"]
# ///
"""Validate the test fixture against the shapes and prove what the shapes catch and accept.

Data flow: model/core.ttl and tests/fixtures/example.ttl form the data graph, model/core-shapes.ttl the shapes
graph. Validation runs with inference "none", so class targets and sh:class follow rdfs:subClassOf in the
data graph and no rdfs:range can turn a node into an instance of a class. The example must conform.

Two groups of variations follow, each applied to a fresh copy of the example.
- PLANTED errors must be rejected by the named shape with a violation whose focus node is the node the
  entry names and whose message contains the fragment the entry names, so that an error caught by another
  constraint, for the wrong reason or at the wrong node counts as missed.
- ACCEPTED variations are correct data. They must conform.

A variation is a Python function or a patch of Turtle to add and a SPARQL update to run first.

Last, every class and property the model declares must be used by the example or by an accepted variation,
so that no term stands in the model without correct data that shows it. A planted error does not count,
since its data are wrong. An abstract class counts as used through its subclasses, and an abstract property
such as findbuch:field through its sub-properties.

Literals keep their written form (rdflib.NORMALIZE_LITERALS off, set again before each variation, since pyshacl
switches it back on after a validation), because the shapes check that a time is written in UTC with Z and rdflib
would otherwise rewrite Z as +00:00.

Speed: the files are parsed once per worker process, each variation validates one copy of the example once,
and the variations run in parallel across processes. Every variation is still validated on its own.

Usage: python tests/check_example.py. The exit code is 0 only if the example conforms, every planted
error is caught by its constraint at its node, every accepted variation conforms and every term is used.
"""

import sys
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path

import rdflib
from pyshacl import validate
from rdflib import RDF, RDFS, XSD, BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS as DCT
from rdflib.namespace import PROV, SDO, SH, SKOS
from rdflib.term import Node

rdflib.NORMALIZE_LITERALS = False

ROOT = Path(__file__).resolve().parent.parent
FB = Namespace("https://chpollin.github.io/findbuch#")
EX = Namespace("https://example.org/case/")
AUTH = Namespace("https://example.org/authority/")

MODEL_FILE = ROOT / "model/core.ttl"
EXAMPLE_FILE = ROOT / "tests/fixtures/example.ttl"
SHAPES_FILE = ROOT / "model/core-shapes.ttl"
CONFIRMED = FB["status-confirmed"]
BY_RULE = FB["status-confirmedByRule"]
PROPOSAL = FB["status-proposal"]

PREFIXES = {
    "findbuch": FB,
    "ex": EX,
    "auth": AUTH,
    "skos": SKOS,
    "schema": SDO,
    "rdfs": RDFS,
    "dcterms": DCT,
    "xsd": XSD,
    "prov": PROV,
    "rico": Namespace("https://www.ica.org/standards/RiC/ontology#"),
}
TURTLE_HEAD = "".join(f"@prefix {p}: <{ns}> .\n" for p, ns in PREFIXES.items())
SPARQL_HEAD = "".join(f"PREFIX {p}: <{ns}>\n" for p, ns in PREFIXES.items())

# Tails for patches. Every entry has a producer and a status, and a claim also its asserter.
ENTRY = "findbuch:producedBy ex:agent ; findbuch:status findbuch:status-proposal"
SURVEY = f"findbuch:assertedBy findbuch:asserter-survey ; {ENTRY}"
SOURCE = f"findbuch:assertedBy findbuch:asserter-source ; {ENTRY}"
# A source added by a variation states that the survey did not check it at all.
UNCHECKED = "findbuch:gapKind findbuch:gapKind-notChecked"
# A decision added by a variation lies before the snapshot was frozen, after every decision of the example.
LATER = "2026-01-24T09:00:00Z"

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


def _owner(shapes: Graph, shape: Node) -> Node:
    """Climb from a blank property shape to the named node shape that holds it."""
    while isinstance(shape, BNode):
        parent = next(shapes.subjects(None, shape), None)
        if parent is None:
            break
        shape = parent
    return shape


def _validate(
    data: Graph, shapes: Graph
) -> tuple[bool, set[tuple[str, Node, str]], str]:
    """Validate and return the named shape, focus node and message of every top-level violation.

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
        found.add(
            (
                str(shape).rsplit("#", 1)[-1],
                report.value(result, SH.focusNode),
                str(report.value(result, SH.resultMessage)),
            )
        )
    return ok, found, text


def _decision(g: Graph, name: str, target: Node, verdict: Node, when: str) -> None:
    node = EX[name]
    g.add((node, RDF.type, FB.Decision))
    g.add((node, FB.decides, target))
    g.add((node, FB.verdict, verdict))
    g.add((node, FB.producedBy, EX.expert))
    g.add((node, FB.decidedOn, Literal(when, datatype=XSD.dateTime, normalize=False)))


def _decide(g: Graph, name: str, target: Node, verdict: Node) -> None:
    """Record a later decision of the archivist and set the status it implies."""
    _decision(g, name, target, verdict, LATER)
    g.set((target, FB.status, verdict))


def _confirm_name_rule_by_person(g: Graph) -> None:
    """The archivist confirms the selection rule. Records and reaches stay proposals."""
    _decide(g, "dec-rule", EX.nameRule, CONFIRMED)


def _rule_confirmed_without_person(g: Graph) -> None:
    g.remove((EX.dec2, None, None))
    g.set((EX.nameRule, FB.status, CONFIRMED))


def _rule_confirmed_by_rule(g: Graph) -> None:
    g.remove((EX.dec2, None, None))
    g.set((EX.nameRule, FB.status, BY_RULE))


def _agent_typed_as_person_confirms_own_claim(g: Graph) -> None:
    g.add((EX.agent, RDF.type, FB.PersonProducer))
    g.add((EX.agent, FB.function, Literal("Archivist")))
    g.set((EX["st-sender"], FB.status, CONFIRMED))


def _literal_decision(g: Graph) -> None:
    node = EX["dec-bad"]
    g.add((node, RDF.type, FB.Decision))
    g.add((node, FB.decides, Literal("same2")))
    g.add((node, FB.verdict, Literal("confirmed")))
    g.add((node, FB.producedBy, EX.expert))
    g.add((node, FB.decidedOn, Literal(LATER, datatype=XSD.dateTime, normalize=False)))


def _agent_decides(g: Graph) -> None:
    _decision(g, "dec-agent", EX.same1, FB["status-rejected"], LATER)
    g.set((EX["dec-agent"], FB.producedBy, EX.agent))


def _second_snapshot(g: Graph) -> None:
    g.add((EX.snap2, RDF.type, FB.Snapshot))
    g.add((EX.snap2, FB.checksum, Literal("sha256:2222 (invented)")))
    g.add(
        (
            EX.snap2,
            DCT.created,
            Literal("2026-02-01T12:00:00Z", datatype=XSD.dateTime, normalize=False),
        )
    )


def _case_scheme_value(g: Graph, scheme: str, extends: Node, concept: str) -> None:
    g.add((EX[scheme], RDF.type, SKOS.ConceptScheme))
    g.add((EX[scheme], FB.extends, extends))
    g.add((EX[concept], RDF.type, SKOS.Concept))
    g.add((EX[concept], SKOS.inScheme, EX[scheme]))


def _level_from_case_scheme(g: Graph) -> None:
    _case_scheme_value(g, "levelList", FB.levelList, "level-fascicle")
    g.set((EX["r-cv"], FB.level, EX["level-fascicle"]))


def _basis_from_case_scheme(g: Graph) -> None:
    _case_scheme_value(g, "basisList", FB.basisList, "basis-colophon")
    g.set((EX["st-register-subject"], FB.basis, EX["basis-colophon"]))


def _selection_state_from_case_scheme(g: Graph) -> None:
    _case_scheme_value(
        g, "selectionStateList", FB.selectionStateList, "selectionState-directoryOnly"
    )
    g.set((EX["r-report"], FB.selectionState, EX["selectionState-directoryOnly"]))


def _reach_entries_stated_by_source(g: Graph) -> None:
    g.set((EX.reach1, FB.assertedBy, FB["asserter-source"]))
    g.add((EX.reach1, FB.evidence, EX.p6))


def _person_settles_the_roles(g: Graph) -> None:
    _decide(g, "dec-role", EX["st-register-subject"], CONFIRMED)
    _decide(g, "dec-other", EX["st-register-mentioned"], FB["status-rejected"])


def _person_settles_the_candidates(g: Graph) -> None:
    _decide(g, "dec-100", EX["rec-mustermund-100"], CONFIRMED)
    _decide(g, "dec-200", EX["rec-mustermund-200"], FB["status-rejected"])


def _quantity_confirmed_by_rule(g: Graph) -> None:
    g.parse(
        data=TURTLE_HEAD
        + "ex:qr a findbuch:Quantity ; findbuch:ofRecord ex:r-estate ; findbuch:fromField dcterms:extent ; "
        'findbuch:quote "53 Schreiben" ; findbuch:value 53 ; findbuch:unit findbuch:unit-pieces ; '
        "findbuch:assertedBy findbuch:asserter-source ; findbuch:producedBy ex:parser ; findbuch:byRule ex:unitRule ; "
        "findbuch:status findbuch:status-confirmedByRule .",
        format="turtle",
    )


# Each planted error breaks one rule and names the node shape, the focus node and a fragment of the message
# of the constraint that must report it.
PLANTED: dict[str, tuple[str, Node, str, Mutation]] = {
    "record without place of evidence": (
        "RecordShape",
        EX["r-estate"],
        "Less than 1 values on ex:r-estate->findbuch:evidence",
        lambda g: g.remove((EX["r-estate"], FB.evidence, None)),
    ),
    "record without any text of the source": (
        "RecordShape",
        EX["r-register-carl"],
        "sh:path findbuch:quote",
        lambda g: g.remove((EX["r-register-carl"], FB.quote, None)),
    ),
    "record field as IRI instead of text": (
        "RecordShape",
        EX["r-estate"],
        "fbs:PlainTextShape",
        lambda g: g.set((EX["r-estate"], DCT.extent, EX["fifty-three"])),
    ),
    "record field typed as a date instead of plain text": (
        "RecordShape",
        EX["r-draft"],
        "fbs:PlainTextShape",
        _patch(
            update='DELETE WHERE { ex:r-draft dcterms:date ?d } ; INSERT DATA { ex:r-draft dcterms:date "1892-05-31"^^xsd:date }'
        ),
    ),
    "access rights as a concept instead of the words of the source": (
        "RecordShape",
        EX["r-clipping"],
        "fbs:PlainTextShape",
        lambda g: g.set((EX["r-clipping"], DCT.accessRights, EX.closed)),
    ),
    "record carries an interpreted link to a person": (
        "RecordShape",
        EX["r-draft"],
        "does not name for records",
        _patch(update="INSERT DATA { ex:r-draft dcterms:creator ex:carl }"),
    ),
    "record carries a property of a representation": (
        "RecordShape",
        EX["r-report"],
        "does not name for records",
        _patch(
            update="INSERT DATA { ex:r-report findbuch:portion findbuch:portion-whole }"
        ),
    ),
    "record says who asserts it": (
        "RecordShape",
        EX["r-estate"],
        "does not name for records",
        lambda g: g.add((EX["r-estate"], FB.assertedBy, FB["asserter-source"])),
    ),
    "record carries a note for the maintainer of a vocabulary": (
        "RecordShape",
        EX["r-clipping"],
        "does not name for records",
        lambda g: g.add(
            (EX["r-clipping"], SKOS.editorialNote, Literal("Check the date."))
        ),
    ),
    "field of the case with an address as value": (
        "RecordShape",
        EX["r-letter-portal"],
        "A field of the case on a record is no plain text",
        lambda g: g.set((EX["r-letter-portal"], EX.holderShelfmark, EX["r-estate"])),
    ),
    "property of the case that is no field": (
        "RecordShape",
        EX["r-letter-portal"],
        "does not name for records",
        _patch(
            add='ex:mood rdfs:subPropertyOf dcterms:description . ex:r-letter-portal ex:mood "x" .'
        ),
    ),
    "selection state value outside its list": (
        "RecordShape",
        EX["r-clipping"],
        "fbs:SelectionStateValueShape",
        lambda g: g.set((EX["r-clipping"], FB.selectionState, PROPOSAL)),
    ),
    "object kind taken from the role scheme": (
        "RecordShape",
        EX["r-cv"],
        "fbs:ObjectKindValueShape",
        lambda g: g.set((EX["r-cv"], FB.objectKind, EX["role-depicted"])),
    ),
    "level taken from another closed list": (
        "RecordShape",
        EX["r-cv"],
        "findbuch:form-iiif not in list",
        lambda g: g.set((EX["r-cv"], FB.level, FB["form-iiif"])),
    ),
    "level from a case scheme": (
        "RecordShape",
        EX["r-cv"],
        "ex:level-fascicle not in list",
        _level_from_case_scheme,
    ),
    "record cites a place of evidence in another source": (
        "RecordShape",
        EX["r-report"],
        "place of evidence of a record lies in another source",
        lambda g: g.set((EX["r-report"], FB.evidence, EX.p1)),
    ),
    "record placed within a record of another source": (
        "RecordShape",
        EX["r-report"],
        "placed within a record of another source",
        lambda g: g.add((EX["r-report"], FB.within, EX["r-estate"])),
    ),
    "cycle in findbuch:within": (
        "RecordShape",
        EX["r-estate"],
        "returns to the record",
        lambda g: g.add((EX["r-estate"], FB.within, EX["r-draft"])),
    ),
    "holding placed within a single piece": (
        "RecordShape",
        EX.rx,
        "within a record of a narrower level",
        _patch(
            add=_record(
                "ex:rx",
                "ex:catalogue",
                "ex:p2",
                "findbuch:within ex:r-cv ; findbuch:level findbuch:level-holding ;",
            )
        ),
    ),
    "further address as text": (
        "EntryShape",
        EX["r-letter-ed"],
        "not of Node Kind sh:IRI",
        lambda g: g.set(
            (EX["r-letter-ed"], RDFS.seeAlso, Literal("edition online, Nr. 17"))
        ),
    ),
    "further address of a claim as text": (
        "EntryShape",
        EX["rec-carl"],
        "not of Node Kind sh:IRI",
        lambda g: g.set((EX["rec-carl"], RDFS.seeAlso, Literal("Register, S. 312"))),
    ),
    "working note of a record as an address": (
        "EntryShape",
        EX["r-clipping"],
        "not of Node Kind sh:Literal",
        lambda g: g.set((EX["r-clipping"], SKOS.note, EX.carl)),
    ),
    "working note of a claim as an address": (
        "EntryShape",
        EX.text1,
        "not of Node Kind sh:Literal",
        lambda g: g.set((EX.text1, SKOS.note, EX.carl)),
    ),
    "empty record quote": (
        "EntryShape",
        EX["r-work"],
        "does not match pattern",
        lambda g: g.set((EX["r-work"], FB.quote, Literal(""))),
    ),
    "unknown status": (
        "EntryShape",
        EX["q-stated"],
        "findbuch:status-checked not in list",
        lambda g: g.set((EX["q-stated"], FB.status, FB["status-checked"])),
    ),
    "outcome value used as a status": (
        "EntryShape",
        EX["q-stated"],
        "findbuch:outcome-doubts not in list",
        lambda g: g.set((EX["q-stated"], FB.status, FB["outcome-doubts"])),
    ),
    "person who is the subject of a letter used as producer": (
        "EntryShape",
        EX["q-stated"],
        "does not have class findbuch:Producer",
        lambda g: g.set((EX["q-stated"], FB.producedBy, EX.anna)),
    ),
    "claim of a rule program without rule": (
        "EntryShape",
        EX["st-depicted"],
        "sh:path findbuch:byRule",
        lambda g: g.remove((EX["st-depicted"], FB.byRule, None)),
    ),
    "record of a rule program without rule": (
        "EntryShape",
        EX["r-miniature"],
        "sh:path findbuch:byRule",
        lambda g: g.remove((EX["r-miniature"], FB.byRule, None)),
    ),
    "record resting on a place of evidence instead of a reading": (
        "EntryShape",
        EX["r-miniature"],
        "does not have class findbuch:Reading",
        lambda g: g.set((EX["r-miniature"], FB.fromReading, EX.p6)),
    ),
    "claim without asserter": (
        "ClaimShape",
        EX["q-ed-letters"],
        "Less than 1 values on ex:q-ed-letters->findbuch:assertedBy",
        lambda g: g.remove((EX["q-ed-letters"], FB.assertedBy, None)),
    ),
    "stated absence of the whole source without evidence": (
        "ClaimShape",
        EX["empty-stated"],
        "fbs:SourceEvidenceShape",
        lambda g: g.remove((EX["empty-stated"], FB.evidence, None)),
    ),
    "source-asserted reconciliation without record and evidence": (
        "ClaimShape",
        EX["rec-carl"],
        "fbs:SourceEvidenceShape",
        _patch(
            update="DELETE WHERE { ex:rec-carl findbuch:evidence ?e } ; DELETE WHERE { ex:rec-carl findbuch:ofRecord ?r } ; "
            "DELETE WHERE { ex:rec-carl findbuch:fromField ?f }"
        ),
    ),
    "survey-asserted claim with an asserting party": (
        "ClaimShape",
        EX["st-match"],
        "fbs:AssertingPartyShape",
        lambda g: g.add(
            (EX["st-match"], FB.assertingParty, EX["assertingParty-cataloguer"])
        ),
    ),
    "untyped node that names a record": (
        "TypedClaimShape",
        EX.qx,
        "does not have class findbuch:Claim",
        _patch(
            add=f"ex:qx findbuch:ofRecord ex:r-estate ; findbuch:value 3 ; findbuch:unit findbuch:unit-boxes ; {SURVEY} ."
        ),
    ),
    "untyped node that links records": (
        "TypedClaimShape",
        EX.lx,
        "does not have class findbuch:Claim",
        _patch(add=f"ex:lx findbuch:links ex:r-report, ex:r-draft ; {SURVEY} ."),
    ),
    "case value that names a core scheme": (
        "CoreValueShape",
        EX["objectKind-map"],
        "outside the findbuch: namespace names a core scheme",
        _patch(
            add="ex:objectKind-map a skos:Concept ; skos:inScheme findbuch:objectKindList ."
        ),
    ),
    "case scheme that extends two core schemes": (
        "ExtendsShape",
        EX.unitList,
        "More than 1 values on ex:unitList->findbuch:extends",
        lambda g: g.add((EX.unitList, FB.extends, FB.roleList)),
    ),
    "case scheme that extends a closed list": (
        "ExtendsShape",
        EX.statusXList,
        "findbuch:statusList not in list",
        _patch(
            add="ex:statusXList a skos:ConceptScheme ; findbuch:extends findbuch:statusList ."
        ),
    ),
    "scheme in the model namespace that extends a core scheme": (
        "ExtendsShape",
        FB.fooList,
        "A scheme in the findbuch: namespace extends",
        _patch(
            add="findbuch:fooList a skos:ConceptScheme ; findbuch:extends findbuch:unitList ."
        ),
    ),
    "field of the case in the Dublin Core namespace": (
        "CaseFieldShape",
        URIRef(f"{DCT}shelfmark"),  # outside the closed Dublin Core namespace
        "A field of the case lies in a namespace",
        _patch(add="dcterms:shelfmark rdfs:subPropertyOf findbuch:field ."),
    ),
    "field of the case in the model namespace": (
        "CaseFieldShape",
        FB.shelfmarkText,
        "A field of the case lies in a namespace",
        _patch(add="findbuch:shelfmarkText rdfs:subPropertyOf findbuch:field ."),
    ),
    "case class declared a subclass of a model class": (
        "CaseClassShape",
        EX.LetterRecord,
        "declared a subclass of a class of the model",
        _patch(add="ex:LetterRecord rdfs:subClassOf findbuch:Record ."),
    ),
    "derived field given as text": (
        "DerivedClaimShape",
        EX["q-stated"],
        "[ sh:in ( dcterms:title",
        lambda g: g.set((EX["q-stated"], FB.fromField, Literal("Umfang"))),
    ),
    "derived field that is no captured field": (
        "DerivedClaimShape",
        EX["q-stated"],
        "[ sh:in ( dcterms:title",
        lambda g: g.set((EX["q-stated"], FB.fromField, RDF.type)),
    ),
    "derived field the record does not have": (
        "DerivedClaimShape",
        EX.qx,
        "not a field of its record",
        _patch(
            add='ex:qx a findbuch:Quantity ; findbuch:ofRecord ex:r-report ; findbuch:fromField dcterms:extent ; findbuch:quote "3 Blatt" ; '
            f"findbuch:value 3 ; findbuch:unit findbuch:unit-sheets ; {SOURCE} ."
        ),
    ),
    "derived claim names its field without quoting it": (
        "DerivedClaimShape",
        EX["d-estate"],
        "sh:path findbuch:quote",
        lambda g: g.remove((EX["d-estate"], FB.quote, None)),
    ),
    "agent confirms its own claim": (
        "StatusShape",
        EX["st-sender"],
        "neither proposal nor confirmed by rule",
        lambda g: g.set((EX["st-sender"], FB.status, CONFIRMED)),
    ),
    "agent confirms its own record": (
        "StatusShape",
        EX["r-cv"],
        "neither proposal nor confirmed by rule",
        lambda g: g.set((EX["r-cv"], FB.status, CONFIRMED)),
    ),
    "agent alone rejects a claim": (
        "StatusShape",
        EX["st-sender"],
        "neither proposal nor confirmed by rule",
        lambda g: g.set((EX["st-sender"], FB.status, FB["status-rejected"])),
    ),
    "agent alone doubts a claim": (
        "StatusShape",
        EX["q-stated"],
        "neither proposal nor confirmed by rule",
        lambda g: g.set((EX["q-stated"], FB.status, FB["status-doubted"])),
    ),
    "person produces a confirmed claim without deciding it": (
        "StatusShape",
        EX["q-stated"],
        "neither proposal nor confirmed by rule",
        lambda g: [
            g.set((EX["q-stated"], FB.producedBy, EX.expert)),
            g.set((EX["q-stated"], FB.status, CONFIRMED)),
        ],
    ),
    "doubted rule confirms a claim": (
        "StatusShape",
        EX["st-depicted"],
        "neither proposal nor confirmed by rule",
        lambda g: g.set((EX["st-depicted"], FB.status, CONFIRMED)),
    ),
    "link confirmed without a person": (
        "StatusShape",
        EX.text1,
        "neither proposal nor confirmed by rule",
        lambda g: g.set((EX.text1, FB.status, CONFIRMED)),
    ),
    "rule set to confirmed without a decision of a person": (
        "StatusShape",
        EX.nameRule,
        "neither proposal nor confirmed by rule",
        _rule_confirmed_without_person,
    ),
    "rule status differs from the decision of a person": (
        "StatusShape",
        EX.nameRule,
        "differs from the verdict of the latest decision",
        lambda g: g.set((EX.nameRule, FB.status, CONFIRMED)),
    ),
    "rule confirmed by rule": (
        "RuleShape",
        EX.nameRule,
        "findbuch:status-confirmedByRule not in list",
        _rule_confirmed_by_rule,
    ),
    "connection of a rule program confirmed by rule": (
        "StatusShape",
        EX["st-depicted"],
        "neither proposal nor confirmed by rule",
        lambda g: [
            _decide(g, "dec-heading", EX.headingRule, CONFIRMED),
            g.set((EX["st-depicted"], FB.status, BY_RULE)),
        ],
    ),
    "record of a rule program confirmed by rule": (
        "StatusShape",
        EX["r-miniature"],
        "neither proposal nor confirmed by rule",
        lambda g: [
            _confirm_name_rule_by_person(g),
            g.set((EX["r-miniature"], FB.status, BY_RULE)),
        ],
    ),
    "reach of a rule program confirmed by rule": (
        "StatusShape",
        EX.reach2,
        "neither proposal nor confirmed by rule",
        lambda g: [
            _confirm_name_rule_by_person(g),
            g.set((EX.reach2, FB.status, BY_RULE)),
        ],
    ),
    "quantity of an LLM agent confirmed by rule": (
        "StatusShape",
        EX["q-stated"],
        "neither proposal nor confirmed by rule",
        lambda g: g.set((EX["q-stated"], FB.status, BY_RULE)),
    ),
    "dating under a doubted rule confirmed by rule": (
        "StatusShape",
        EX["d-work"],
        "neither proposal nor confirmed by rule",
        lambda g: g.add((EX["d-work"], FB.byRule, EX.nameRule)),
    ),
    "dating under confirmed rules left a proposal": (
        "StatusShape",
        EX["d-work"],
        "so its status is confirmed by rule",
        lambda g: g.set((EX["d-work"], FB.status, PROPOSAL)),
    ),
    "dating under confirmed rules marked as confirmed by a person": (
        "StatusShape",
        EX["d-work"],
        "so its status is confirmed by rule",
        lambda g: g.set((EX["d-work"], FB.status, CONFIRMED)),
    ),
    "later rejection by a person leaves the status confirmed": (
        "StatusShape",
        EX.same2,
        "differs from the verdict of the latest decision",
        lambda g: _decision(g, "dec-late", EX.same2, FB["status-rejected"], LATER),
    ),
    "two decisions of persons with the same time disagree": (
        "StatusShape",
        EX.same2,
        "same time disagree",
        lambda g: _decision(
            g, "dec-tie", EX.same2, FB["status-doubted"], "2026-01-20T14:00:00Z"
        ),
    ),
    "node typed both LLM agent and person confirms its own claim": (
        "PersonShape",
        EX.agent,
        "sh:class findbuch:LLMAgent",
        _agent_typed_as_person_confirms_own_claim,
    ),
    "person node that carries the LLM name of an LLM agent": (
        "PersonShape",
        EX.agent2,
        "More than 0 values on ex:agent2->findbuch:llmName",
        _patch(
            add='ex:agent2 a findbuch:PersonProducer ; findbuch:llmName "example-model-1" ; findbuch:function "archivist" .'
        ),
    ),
    "rule program typed also as LLM agent": (
        "LLMAgentShape",
        EX.parser,
        "must not conform to shape [ sh:class findbuch:RuleProgram ]",
        _patch(
            update='INSERT DATA { ex:parser a findbuch:LLMAgent ; findbuch:llmName "m" }'
        ),
    ),
    "LLM agent without LLM name": (
        "LLMAgentShape",
        EX.agent,
        "Less than 1 values on ex:agent->findbuch:llmName",
        lambda g: g.remove((EX.agent, FB.llmName, None)),
    ),
    "LLM agent without checksum of its brief": (
        "LLMAgentShape",
        EX.agent,
        "Less than 1 values on ex:agent->findbuch:checksum",
        lambda g: g.remove((EX.agent, FB.checksum, None)),
    ),
    "rule program without checksum of its version": (
        "RuleProgramShape",
        EX.parser,
        "Less than 1 values on ex:parser->findbuch:checksum",
        lambda g: g.remove((EX.parser, FB.checksum, None)),
    ),
    "decision with literal strings as target and verdict": (
        "DecisionShape",
        EX["dec-bad"],
        'Node Literal("same2") must conform',
        _literal_decision,
    ),
    "decision by an LLM agent": (
        "DecisionShape",
        EX["dec-agent"],
        "does not have class findbuch:PersonProducer",
        _agent_decides,
    ),
    "decision about a reading": (
        "DecisionShape",
        EX.dec1,
        "Node ex:reading-stated must conform",
        lambda g: g.set((EX.dec1, FB.decides, EX["reading-stated"])),
    ),
    "outcome value used as the verdict of a decision": (
        "DecisionShape",
        EX.dec1,
        "findbuch:outcome-agrees not in list",
        lambda g: g.set((EX.dec1, FB.verdict, FB["outcome-agrees"])),
    ),
    "proposal as the verdict of a decision": (
        "DecisionShape",
        EX.dec4,
        "findbuch:status-proposal not in list",
        lambda g: g.set((EX.dec4, FB.verdict, PROPOSAL)),
    ),
    "confirmed by rule as the verdict of a decision": (
        "DecisionShape",
        EX.dec4,
        "findbuch:status-confirmedByRule not in list",
        lambda g: g.set((EX.dec4, FB.verdict, BY_RULE)),
    ),
    "decision dated by a day without time": (
        "DecisionShape",
        EX.dec5,
        "fbs:UtcShape",
        lambda g: g.set(
            (EX.dec5, FB.decidedOn, Literal("2026-01-21", datatype=XSD.date))
        ),
    ),
    "decision time in UTC written with +00:00": (
        "DecisionShape",
        EX.dec5,
        "fbs:UtcShape",
        lambda g: g.set(
            (
                EX.dec5,
                FB.decidedOn,
                Literal(
                    "2026-01-21T10:30:00+00:00", datatype=XSD.dateTime, normalize=False
                ),
            )
        ),
    ),
    "decision time with an offset other than UTC": (
        "DecisionShape",
        EX.dec5,
        "fbs:UtcShape",
        lambda g: g.set(
            (
                EX.dec5,
                FB.decidedOn,
                Literal(
                    "2026-01-21T11:30:00+01:00", datatype=XSD.dateTime, normalize=False
                ),
            )
        ),
    ),
    "decision time with fractions of a second": (
        "DecisionShape",
        EX.dec5,
        "fbs:UtcShape",
        lambda g: g.set(
            (
                EX.dec5,
                FB.decidedOn,
                Literal(
                    "2026-01-21T10:30:00.5Z", datatype=XSD.dateTime, normalize=False
                ),
            )
        ),
    ),
    "decision after the snapshot was frozen": (
        "DecisionShape",
        EX.dec5,
        "after the time its snapshot was frozen",
        lambda g: g.set(
            (
                EX.dec5,
                FB.decidedOn,
                Literal("2026-01-26T10:30:00Z", datatype=XSD.dateTime, normalize=False),
            )
        ),
    ),
    "link with one record": (
        "LinkShape",
        EX.same1,
        "Less than 2 values on ex:same1->findbuch:links",
        lambda g: g.remove((EX.same1, FB.links, EX["r-draft"])),
    ),
    "link without kind": (
        "LinkShape",
        EX.text1,
        "Less than 1 values on ex:text1->findbuch:linkKind",
        lambda g: g.remove((EX.text1, FB.linkKind, None)),
    ),
    "kind of link taken from the status list": (
        "LinkShape",
        EX.text1,
        "findbuch:status-confirmed not in list",
        lambda g: g.set((EX.text1, FB.linkKind, CONFIRMED)),
    ),
    "same thing link names an original": (
        "LinkShape",
        EX.same1,
        "fbs:CopyShape",
        lambda g: g.add((EX.same1, FB.original, EX["r-report"])),
    ),
    "same thing link names a whole": (
        "LinkShape",
        EX.same1,
        "fbs:PartOfShape",
        lambda g: g.add((EX.same1, FB.whole, EX["r-report"])),
    ),
    "copy with three records": (
        "LinkShape",
        EX.copy1,
        "fbs:CopyShape",
        lambda g: g.add((EX.copy1, FB.links, EX["r-letter-ed"])),
    ),
    "copy without original": (
        "LinkShape",
        EX.copy1,
        "fbs:CopyShape",
        lambda g: g.remove((EX.copy1, FB.original, None)),
    ),
    "original of a copy is not one of its records": (
        "LinkShape",
        EX.copy1,
        "is not one of the linked records",
        lambda g: g.set((EX.copy1, FB.original, EX["r-letter-cat"])),
    ),
    "copy between two records of one source": (
        "LinkShape",
        EX.copy1,
        "A copy links two records of the same source",
        _patch(
            update="DELETE DATA { ex:copy1 findbuch:links ex:r-estate-portal } ; INSERT DATA { ex:copy1 findbuch:links ex:r-cv }"
        ),
    ),
    "part of without whole": (
        "LinkShape",
        EX.part1,
        "fbs:PartOfShape",
        lambda g: g.remove((EX.part1, FB.whole, None)),
    ),
    "whole of a part is not one of its records": (
        "LinkShape",
        EX.part1,
        "is not one of the linked records",
        lambda g: g.set((EX.part1, FB.whole, EX["r-letter-cat"])),
    ),
    "part of between two records of one source": (
        "LinkShape",
        EX.part1,
        "A part lies in the same source as its whole",
        _patch(
            update="DELETE DATA { ex:part1 findbuch:links ex:r-letter-portal } ; INSERT DATA { ex:part1 findbuch:links ex:r-cv }"
        ),
    ),
    "part of a broader level than its whole": (
        "LinkShape",
        EX.part1,
        "A part is of a broader level",
        lambda g: g.add((EX["r-letter-portal"], FB.level, FB["level-holdingGroup"])),
    ),
    "records confirmed both as one thing and as one text": (
        "LinkShape",
        EX.textx,
        "also confirmed as the same text",
        lambda g: [
            g.parse(
                data=TURTLE_HEAD
                + "ex:textx a findbuch:Link ; findbuch:linkKind findbuch:linkKind-sameText ; findbuch:links ex:r-letter-cat, ex:r-letter-ed ; "
                f"{SURVEY} .",
                format="turtle",
            ),
            _decide(g, "dec-text", EX.textx, CONFIRMED),
        ],
    ),
    "source kind taken from the level list": (
        "SourceShape",
        EX.report,
        "fbs:SourceKindValueShape",
        lambda g: g.set((EX.report, FB.sourceKind, FB["level-holding"])),
    ),
    "source without title": (
        "SourceShape",
        EX.report,
        "Less than 1 values on ex:report->dcterms:title",
        lambda g: g.remove((EX.report, DCT.title, None)),
    ),
    "empty source title": (
        "SourceShape",
        EX.workIndex,
        "does not match pattern",
        lambda g: g.set((EX.workIndex, DCT.title, Literal(""))),
    ),
    "publisher of a source as an address": (
        "SourceShape",
        EX.edition,
        "fbs:PlainTextShape",
        lambda g: g.set((EX.edition, DCT.publisher, EX.musterverlag)),
    ),
    "source without reach": (
        "SourceShape",
        EX.report,
        "has no reach and no gap not checked",
        lambda g: g.remove((EX["reach-report"], None, None)),
    ),
    "source known by name whose only gap names a part of it": (
        "SourceShape",
        EX.parish,
        "has no reach and no gap not checked",
        lambda g: g.add((EX["empty-parish"], FB.refersTo, Literal("Taufbücher"))),
    ),
    "source known by name whose only gap concerns one object kind": (
        "SourceShape",
        EX.parish,
        "has no reach and no gap not checked",
        lambda g: g.add((EX["empty-parish"], FB.concerns, EX["objectKind-letter"])),
    ),
    "source known by name whose only gap concerns one person": (
        "SourceShape",
        EX.parish,
        "has no reach and no gap not checked",
        lambda g: g.add((EX["empty-parish"], FB.entity, EX.anna)),
    ),
    "representation of unknown portion": (
        "RepresentationShape",
        EX["rep-volume"],
        "findbuch:portion-unknown not in list",
        lambda g: g.set((EX["rep-volume"], FB.portion, FB["portion-unknown"])),
    ),
    "status concept given as rights": (
        "RepresentationShape",
        EX["rep-text"],
        "sh:not [ sh:class skos:Concept ]",
        lambda g: g.set((EX["rep-text"], FB.rights, CONFIRMED)),
    ),
    "quantity without unit": (
        "QuantityShape",
        EX["q-stated"],
        "Less than 1 values on ex:q-stated->findbuch:unit",
        lambda g: g.remove((EX["q-stated"], FB.unit, None)),
    ),
    "status value used as unit": (
        "QuantityShape",
        EX["q-stated"],
        "fbs:UnitValueShape",
        lambda g: g.set((EX["q-stated"], FB.unit, CONFIRMED)),
    ),
    "level used as unit": (
        "QuantityShape",
        EX["q-stated"],
        "fbs:UnitValueShape",
        lambda g: g.set((EX["q-stated"], FB.unit, FB["level-piece"])),
    ),
    "negative quantity": (
        "QuantityShape",
        EX["q-stated"],
        'Value is not >= Literal("0"',
        lambda g: g.set((EX["q-stated"], FB.value, Literal(-5))),
    ),
    "quantity counted by the survey": (
        "QuantityShape",
        EX["q-stated"],
        "does not contain a value in the set: ['findbuch:asserter-source']",
        lambda g: g.set((EX["q-stated"], FB.assertedBy, FB["asserter-survey"])),
    ),
    "count of entries as a quantity asserted by the source": (
        "QuantityShape",
        EX["q-stated"],
        "must not conform to shape [ sh:in ( findbuch:unit-records ) ]",
        lambda g: g.set((EX["q-stated"], FB.unit, FB["unit-records"])),
    ),
    "precision of a quantity from another list": (
        "QuantityShape",
        EX["q-ed-letters"],
        "findbuch:status-proposal not in list",
        lambda g: g.set((EX["q-ed-letters"], FB.precision, PROPOSAL)),
    ),
    "quantity questioned by the source": (
        "QuantityShape",
        EX["q-ed-letters"],
        "findbuch:precision-uncertain not in list",
        lambda g: g.set((EX["q-ed-letters"], FB.precision, FB["precision-uncertain"])),
    ),
    "quantity marked with the removed precision inferred": (
        "QuantityShape",
        EX["q-ed-letters"],
        "findbuch:precision-inferred not in list",
        lambda g: g.set((EX["q-ed-letters"], FB.precision, FB["precision-inferred"])),
    ),
    "part a quantity refers to given as an address": (
        "QuantityShape",
        EX["q-ed-letters"],
        "fbs:PlainTextShape",
        lambda g: g.set((EX["q-ed-letters"], FB.refersTo, EX.carl)),
    ),
    "dating without bounds": (
        "DatingShape",
        EX["d-estate"],
        "sh:path findbuch:earliest",
        lambda g: [
            g.remove((EX["d-estate"], FB.earliest, None)),
            g.remove((EX["d-estate"], FB.latest, None)),
        ],
    ),
    "dating given as a plain string": (
        "DatingShape",
        EX["d-estate"],
        "sh:datatype xsd:gYear",
        lambda g: g.set((EX["d-estate"], FB.earliest, Literal("1880"))),
    ),
    "dating with earliest after latest": (
        "DatingShape",
        EX.dx,
        "earliest date lies after the latest date",
        _patch(
            add='ex:dx a findbuch:Dating ; findbuch:ofRecord ex:r-report ; findbuch:earliest "1925"^^xsd:gYear ; '
            f'findbuch:latest "1880"^^xsd:gYear ; {SURVEY} .'
        ),
    ),
    "precision of a dating from another list": (
        "DatingShape",
        EX["d-estate"],
        "findbuch:level-piece not in list",
        lambda g: g.add((EX["d-estate"], FB.precision, FB["level-piece"])),
    ),
    "dating with the precision of an upper bound": (
        "DatingShape",
        EX["d-clipping"],
        "findbuch:precision-upperBound not in list",
        lambda g: g.add((EX["d-clipping"], FB.precision, FB["precision-upperBound"])),
    ),
    "dating marked with the removed precision inferred": (
        "DatingShape",
        EX["d-copy"],
        "findbuch:precision-inferred not in list",
        lambda g: g.add((EX["d-copy"], FB.precision, FB["precision-inferred"])),
    ),
    "inferred by the source given as words": (
        "DatingShape",
        EX["d-copy"],
        "not Literal with datatype xsd:boolean",
        lambda g: g.set((EX["d-copy"], FB.inferredBySource, Literal("ja"))),
    ),
    "empty words on what a dating refers to": (
        "DatingShape",
        EX["d-postmark"],
        "does not match pattern",
        lambda g: g.set((EX["d-postmark"], FB.refersTo, Literal(" "))),
    ),
    "reconciliation with a name instead of a node": (
        "ReconciliationShape",
        EX["rec-anna"],
        "not of Node Kind sh:IRI",
        lambda g: g.set((EX["rec-anna"], FB.entity, Literal("Anna Beispiel"))),
    ),
    "reconciliation with two candidates": (
        "ReconciliationShape",
        EX["rec-anna"],
        "More than 1 values on ex:rec-anna->findbuch:candidate",
        lambda g: g.add((EX["rec-anna"], FB.candidate, AUTH["p-401"])),
    ),
    "reconciliation whose candidate is its own node": (
        "ReconciliationShape",
        EX["rec-anna"],
        "->findbuch:entity == ex:anna",
        lambda g: g.set((EX["rec-anna"], FB.candidate, EX.anna)),
    ),
    "reconciliation whose candidate is a record": (
        "ReconciliationShape",
        EX["rec-anna"],
        "must not conform to shape [ sh:class findbuch:Record ]",
        lambda g: g.set((EX["rec-anna"], FB.candidate, EX["r-cv"])),
    ),
    "local node as candidate without label": (
        "ReconciliationShape",
        EX.recl,
        "has no label or no type",
        _patch(
            add="ex:carl2 a schema:Person . "
            "ex:recl a findbuch:Reconciliation ; findbuch:entity ex:carl ; findbuch:candidate ex:carl2 ; "
            f"findbuch:matchKind findbuch:matchKind-same ; {SURVEY} ."
        ),
    ),
    "reconciliation without kind of match": (
        "ReconciliationShape",
        EX["rec-anna"],
        "Less than 1 values on ex:rec-anna->findbuch:matchKind",
        lambda g: g.remove((EX["rec-anna"], FB.matchKind, None)),
    ),
    "kind of match taken from the link list": (
        "ReconciliationShape",
        EX["rec-archive"],
        "findbuch:linkKind-partOf not in list",
        lambda g: g.set((EX["rec-archive"], FB.matchKind, FB["linkKind-partOf"])),
    ),
    "stated absence asserted by the survey": (
        "GapShape",
        EX["empty-stated"],
        "fbs:GapAsserterShape",
        lambda g: g.set((EX["empty-stated"], FB.assertedBy, FB["asserter-survey"])),
    ),
    "unchecked source with a query and a place of evidence": (
        "GapShape",
        EX["empty-open"],
        "fbs:NotCheckedShape",
        _patch(
            update='INSERT DATA { ex:empty-open findbuch:query "Beispiel" ; findbuch:evidence ex:p6 }'
        ),
    ),
    "what a gap concerns given as text": (
        "GapShape",
        EX["empty-forms"],
        "sh:class skos:ConceptScheme",
        lambda g: g.set((EX["empty-forms"], FB.concerns, Literal("Digitalisate"))),
    ),
    "what a gap concerns given as a local person": (
        "GapShape",
        EX["empty-forms"],
        "sh:class skos:ConceptScheme",
        lambda g: g.set((EX["empty-forms"], FB.concerns, EX.anna)),
    ),
    "search without result that names neither a concept nor a node": (
        "GapShape",
        EX["empty-search"],
        "fbs:GapAboutShape",
        lambda g: g.remove((EX["empty-search"], FB.entity, None)),
    ),
    "stated absence that names neither a concept nor a node": (
        "GapShape",
        EX["empty-stated"],
        "fbs:GapAboutShape",
        lambda g: g.remove((EX["empty-stated"], FB.concerns, None)),
    ),
    "gap about a record of another source": (
        "GapShape",
        EX["empty-cv"],
        "of a gap lies in another source",
        lambda g: g.set((EX["empty-cv"], FB.ofRecord, EX["r-report"])),
    ),
    "gap with a place of evidence in another source": (
        "GapShape",
        EX["empty-stated"],
        "of a gap lies in another source",
        lambda g: g.set((EX["empty-stated"], FB.evidence, EX.p4)),
    ),
    "gap about two records": (
        "GapShape",
        EX["empty-cv"],
        "More than 1 values on ex:empty-cv->findbuch:ofRecord",
        lambda g: g.add((EX["empty-cv"], FB.ofRecord, EX["r-copy"])),
    ),
    "reach without rule": (
        "ReachShape",
        EX.reach3,
        "Less than 1 values on ex:reach3->findbuch:byRule",
        lambda g: g.remove((EX.reach3, FB.byRule, None)),
    ),
    "entries taken exceed the entries in the source": (
        "ReachShape",
        EX.reach1,
        "->findbuch:entriesInSource <",
        lambda g: g.set((EX.reach1, FB.entriesTaken, Literal(300000))),
    ),
    "negative counts in a reach": (
        "ReachShape",
        EX.reach1,
        'Value is not >= Literal("0"',
        lambda g: [
            g.set((EX.reach1, FB.entriesTaken, Literal(-5))),
            g.set((EX.reach1, FB.entriesInSource, Literal(-1))),
        ],
    ),
    "reach about a record of another source": (
        "ReachShape",
        EX["reach-report"],
        "of a reach lies in another source",
        lambda g: g.add((EX["reach-report"], FB.ofRecord, EX["r-estate"])),
    ),
    "deepest level from another list": (
        "ReachShape",
        EX["reach-edition"],
        "findbuch:unit-pieces not in list",
        lambda g: g.set((EX["reach-edition"], FB.deepestLevel, FB["unit-pieces"])),
    ),
    "reach measured in shelf metres": (
        "ReachShape",
        EX.reach3,
        "sh:in ( findbuch:unit-shelfMetres )",
        lambda g: g.set((EX.reach3, FB.unit, FB["unit-shelfMetres"])),
    ),
    "part a reach concerns given as an address": (
        "ReachShape",
        EX.reach2,
        "fbs:PlainTextShape",
        lambda g: g.set((EX.reach2, FB.refersTo, EX.p7)),
    ),
    "asserter value used as role": (
        "ConnectionShape",
        EX["st-sender"],
        "fbs:RoleValueShape",
        lambda g: g.set((EX["st-sender"], FB.role, FB["asserter-source"])),
    ),
    "unit used as role": (
        "ConnectionShape",
        EX["st-sender"],
        "fbs:RoleValueShape",
        lambda g: g.set((EX["st-sender"], FB.role, FB["unit-pieces"])),
    ),
    "connection with two roles": (
        "ConnectionShape",
        EX["st-register-subject"],
        "More than 1 values on ex:st-register-subject->findbuch:role",
        lambda g: g.add((EX["st-register-subject"], FB.role, EX["role-mentioned"])),
    ),
    "connection without role": (
        "ConnectionShape",
        EX["st-sender"],
        "Less than 1 values on ex:st-sender->findbuch:role",
        lambda g: g.remove((EX["st-sender"], FB.role, None)),
    ),
    "connection with a name instead of a node": (
        "ConnectionShape",
        EX["st-sender"],
        "not of Node Kind sh:IRI",
        lambda g: g.set((EX["st-sender"], FB.entity, Literal("Anna Beispiel"))),
    ),
    "connection without control of identity": (
        "ConnectionShape",
        EX["st-match"],
        "Less than 1 values on ex:st-match->findbuch:identityControl",
        lambda g: g.remove((EX["st-match"], FB.identityControl, None)),
    ),
    "authority identity control on a survey-asserted connection": (
        "ConnectionShape",
        EX["st-match"],
        "findbuch:identityControl-authority",
        lambda g: g.set(
            (EX["st-match"], FB.identityControl, FB["identityControl-authority"])
        ),
    ),
    "reading produced by a person": (
        "ReadingShape",
        EX["reading-dataset"],
        "Node ex:expert must conform",
        lambda g: g.set((EX["reading-dataset"], FB.producedBy, EX.expert)),
    ),
    "reading of an LLM agent without question": (
        "ReadingShape",
        EX["reading-dataset"],
        "sh:path findbuch:question",
        lambda g: g.remove((EX["reading-dataset"], FB.question, None)),
    ),
    "reading without answer": (
        "ReadingShape",
        EX["reading-parse"],
        "Less than 1 values on ex:reading-parse->findbuch:answer",
        lambda g: g.remove((EX["reading-parse"], FB.answer, None)),
    ),
    "reading carrying a status": (
        "ReadingShape",
        EX["reading-mustermund"],
        "More than 0 values on ex:reading-mustermund->findbuch:status",
        lambda g: g.add((EX["reading-mustermund"], FB.status, PROPOSAL)),
    ),
    "reading of a source as a whole": (
        "ReadingShape",
        EX["reading-stated"],
        "Node ex:catalogue must conform",
        lambda g: g.set((EX["reading-stated"], FB.readingOf, EX.catalogue)),
    ),
    "reading outcome from the status list": (
        "ReadingShape",
        EX["reading-stated"],
        "findbuch:status-doubted not in list",
        lambda g: g.set((EX["reading-stated"], FB.outcome, FB["status-doubted"])),
    ),
    "reading with two outcomes": (
        "ReadingShape",
        EX["reading-stated"],
        "More than 1 values on ex:reading-stated->findbuch:outcome",
        lambda g: g.add((EX["reading-stated"], FB.outcome, FB["outcome-agrees"])),
    ),
    "outcome on a claim": (
        "OutcomeShape",
        EX["q-stated"],
        "does not have class findbuch:Reading",
        lambda g: g.add((EX["q-stated"], FB.outcome, FB["outcome-doubts"])),
    ),
    "local node without label": (
        "LocalNodeShape",
        EX.carl,
        "Less than 1 values on ex:carl->",
        lambda g: g.remove((EX.carl, SDO.name, None)),
    ),
    "local node without type": (
        "LocalNodeShape",
        EX.archive,
        "has no type outside the findbuch: namespace",
        lambda g: g.remove((EX.archive, RDF.type, None)),
    ),
    "local node typed with a class of the model": (
        "LocalNodeShape",
        EX.anna,
        "typed with a class of the Findbuch model",
        lambda g: g.add((EX.anna, RDF.type, FB.PersonProducer)),
    ),
    "snapshot without checksum": (
        "SnapshotShape",
        EX.snap,
        "Less than 1 values on ex:snap->findbuch:checksum",
        lambda g: g.remove((EX.snap, FB.checksum, None)),
    ),
    "snapshot without time of freezing": (
        "SnapshotShape",
        EX.snap,
        "Less than 1 values on ex:snap->dcterms:created",
        lambda g: g.remove((EX.snap, DCT.created, None)),
    ),
    "snapshot frozen at a day without time": (
        "SnapshotShape",
        EX.snap,
        "fbs:UtcShape",
        lambda g: g.set(
            (EX.snap, DCT.created, Literal("2026-01-25", datatype=XSD.date))
        ),
    ),
    "snapshot frozen at a time written with +00:00": (
        "SnapshotShape",
        EX.snap,
        "fbs:UtcShape",
        lambda g: g.set(
            (
                EX.snap,
                DCT.created,
                Literal(
                    "2026-01-25T12:00:00+00:00", datatype=XSD.dateTime, normalize=False
                ),
            )
        ),
    ),
    "graph with two snapshots": (
        "SnapshotShape",
        EX.snap,
        "names another snapshot as well",
        _second_snapshot,
    ),
    "untyped node that decides": (
        "DecisionShape",
        EX["dec-untyped"],
        "Value does not have class findbuch:Decision",
        _patch(
            add="ex:dec-untyped findbuch:decides ex:same1 ; findbuch:verdict findbuch:status-doubted ; findbuch:producedBy ex:expert ; "
            f'findbuch:decidedOn "{LATER}"^^xsd:dateTime .'
        ),
    ),
    "decision in a graph without a snapshot": (
        "DecisionShape",
        EX.dec2,
        "The graph names no snapshot",
        lambda g: g.remove((EX.snap, None, None)),
    ),
    "case class that claims to be defined by the model": (
        "CaseClassShape",
        EX.LetterRecord,
        "declared a subclass of a class of the model",
        _patch(
            add="ex:LetterRecord rdfs:subClassOf findbuch:Record ; rdfs:isDefinedBy <https://chpollin.github.io/findbuch> ."
        ),
    ),
    "field in the model namespace that claims to be defined by the model": (
        "CaseFieldShape",
        FB.shelfmarkText,
        "A field of the case lies in a namespace",
        _patch(
            add="findbuch:shelfmarkText rdfs:subPropertyOf findbuch:field ; rdfs:isDefinedBy <https://chpollin.github.io/findbuch> ."
        ),
    ),
    "field of the case in the PROV namespace": (
        "CaseFieldShape",
        URIRef(f"{PROV}shelfmark"),  # outside the closed PROV namespace
        "A field of the case lies in a namespace",
        _patch(add="prov:shelfmark rdfs:subPropertyOf findbuch:field ."),
    ),
    "field of the case in the schema.org namespace": (
        "CaseFieldShape",
        URIRef(f"{SDO}shelfmark"),  # outside the closed schema.org namespace
        "A field of the case lies in a namespace",
        _patch(add="schema:shelfmark rdfs:subPropertyOf findbuch:field ."),
    ),
    "value in two schemes": (
        "CoreValueShape",
        EX["objectKind-clipping"],
        "More than 1 values on ex:objectKind-clipping->skos:inScheme",
        lambda g: g.add((EX["objectKind-clipping"], SKOS.inScheme, EX.unitList)),
    ),
    "node typed only as a claim": (
        "AbstractClassShape",
        EX.cx,
        "typed with an abstract class of the model",
        _patch(add=f"ex:cx a findbuch:Claim ; {SURVEY} ."),
    ),
    "node typed only as a producer": (
        "AbstractClassShape",
        EX.px,
        "typed with an abstract class of the model",
        _patch(add="ex:px a findbuch:Producer ."),
    ),
    "holder text on a quantity": (
        "DomainShape",
        EX["q-stated"],
        "outside its declared domain",
        lambda g: g.add(
            (EX["q-stated"], FB.holderText, Literal("Stadtarchiv Musterstadt"))
        ),
    ),
    "gap that names one node as local node and as kind": (
        "GapShape",
        EX["empty-forms"],
        "->findbuch:concerns == findbuch:formList",
        lambda g: g.add((EX["empty-forms"], FB.entity, FB.formList)),
    ),
    "inferred by the source given as false": (
        "DatingShape",
        EX["d-copy"],
        'Literal("false" = False, datatype=xsd:boolean) not in list',
        lambda g: g.set((EX["d-copy"], FB.inferredBySource, Literal(False))),
    ),
    "dating with a year of three digits": (
        "DatingShape",
        EX["d-work"],
        "does not match pattern '^[0-9]{4}(-|$)'",
        lambda g: g.set(
            (
                EX["d-work"],
                FB.earliest,
                Literal("800", datatype=XSD.gYear, normalize=False),
            )
        ),
    ),
    "source with a reach and a gap not checked for the whole source": (
        "SourceShape",
        EX.portal,
        "has a reach and a gap not checked",
        _patch(
            add=f"ex:gp a findbuch:Gap ; findbuch:inSource ex:portal ; {UNCHECKED} ; {SURVEY} ."
        ),
    ),
    "placeholder source with a reach": (
        "SourceShape",
        EX.parish,
        "A placeholder source has a reach",
        _patch(
            add="ex:rp a findbuch:Reach ; findbuch:inSource ex:parish ; findbuch:byRule ex:readAll ; findbuch:unit findbuch:unit-records ; "
            f"findbuch:entriesTaken 0 ; {SURVEY} ."
        ),
    ),
    "licence of a source in words": (
        "SourceShape",
        EX.catalogue,
        "Value is not of Node Kind sh:IRI",
        lambda g: g.set((EX.catalogue, DCT.license, Literal("CC0 laut Impressum"))),
    ),
    "rights of a source as an address": (
        "SourceShape",
        EX.imageDb,
        "Value is not of Node Kind sh:Literal",
        lambda g: g.set((EX.imageDb, DCT.rights, URIRef("https://example.org/terms"))),
    ),
}

# Correct data that the shapes must accept.
ACCEPTED: dict[str, Mutation] = {
    "quantity value as xsd:decimal": lambda g: g.set(
        (EX["q-stated"], FB.value, Literal("53.0", datatype=XSD.decimal))
    ),
    "quantity with an upper bound": lambda g: g.set(
        (EX["q-ed-letters"], FB.precision, FB["precision-upperBound"])
    ),
    "quantity with a lower bound and one stated as exact": lambda g: [
        g.set((EX["q-ed-letters"], FB.precision, FB["precision-lowerBound"])),
        g.add((EX["q-stated"], FB.precision, FB["precision-exact"])),
    ],
    "quantity in shelf metres": _patch(
        add='ex:qm a findbuch:Quantity ; findbuch:ofRecord ex:r-estate ; findbuch:value "1.5"^^xsd:decimal ; '
        f"findbuch:unit findbuch:unit-shelfMetres ; findbuch:precision findbuch:precision-approximate ; {SOURCE} ."
    ),
    "quantity in a unit of the case": _patch(
        add="ex:qd a findbuch:Quantity ; findbuch:ofRecord ex:r-miniature ; findbuch:value 4 ; "
        f"findbuch:unit ex:unit-decorations ; {SOURCE} ."
    ),
    "source-asserted quantity that takes the place of evidence of its record": lambda g: (
        g.remove((EX["q-stated"], FB.evidence, None))
    ),
    "quantity a rule program derived under confirmed rules, confirmed by rule": _quantity_confirmed_by_rule,
    "dating of a circa date with precision approximate": _patch(
        add='ex:dx a findbuch:Dating ; findbuch:ofRecord ex:r-cv ; findbuch:earliest "1890"^^xsd:gYear ; '
        f'findbuch:latest "1890"^^xsd:gYear ; findbuch:precision findbuch:precision-approximate ; {SURVEY} .'
    ),
    "dating approximate and inferred by the source": lambda g: g.add(
        (EX["d-copy"], FB.precision, FB["precision-approximate"])
    ),
    "dating stated as exact": lambda g: g.add(
        (EX["d-draft"], FB.precision, FB["precision-exact"])
    ),
    "dating of a group as the span of its material": _patch(
        add='ex:dg a findbuch:Dating ; findbuch:ofRecord ex:r-estate-portal ; findbuch:fromField dcterms:date ; findbuch:quote "1880–1925" ; '  # noqa: RUF001 (the source writes the range with an en dash)
        'findbuch:earliest "1880"^^xsd:gYear ; findbuch:latest "1925"^^xsd:gYear ; findbuch:evidence ex:p16 ; '
        f"{SOURCE} ."
    ),
    "person doubts a dating confirmed by rule": lambda g: _decide(
        g, "dec-work", EX["d-work"], FB["status-doubted"]
    ),
    "rights as text": lambda g: g.add(
        (EX["rep-volume"], FB.rights, Literal("Gemeinfrei laut Portal"))
    ),
    "rights as an IRI and in the words of whoever serves it": lambda g: g.add(
        (EX["rep-iiif"], FB.rights, Literal("CC BY-NC-SA laut Portal"))
    ),
    "representation whose portion was not determined": lambda g: g.remove(
        (EX["rep-volume"], FB.portion, None)
    ),
    "several content kinds on one representation": lambda g: g.add(
        (EX["rep-iiif"], FB.contentKind, FB["contentKind-transcription"])
    ),
    "one digitised volume as representation of three records": _patch(
        add="ex:repv a findbuch:Representation ; findbuch:ofRecord ex:r-draft, ex:r-cv, ex:r-letter-cat ; findbuch:form findbuch:form-iiif ; "
        "findbuch:contentKind findbuch:contentKind-facsimile ; findbuch:portion findbuch:portion-containing ; "
        f"findbuch:address <https://example.org/iiif/vol2> ; {SURVEY} ."
    ),
    "reach whose entries in the source the source states": _reach_entries_stated_by_source,
    "survey-asserted connection without place of evidence": lambda g: g.remove(
        (EX["st-match"], FB.evidence, None)
    ),
    "connection without basis": lambda g: g.remove((EX["st-match"], FB.basis, None)),
    "basis from a case scheme": _basis_from_case_scheme,
    "selection state from a case scheme": _selection_state_from_case_scheme,
    "source kind from a case scheme": _patch(
        add="ex:sourceKindList a skos:ConceptScheme ; findbuch:extends findbuch:sourceKindList . "
        "ex:sourceKind-dealer a skos:Concept ; skos:inScheme ex:sourceKindList . "
        'ex:dealer a findbuch:Source ; findbuch:sourceKind ex:sourceKind-dealer ; dcterms:title "Auktionskatalog 12" . '
        f"ex:gap-dealer a findbuch:Gap ; findbuch:inSource ex:dealer ; {UNCHECKED} ; {SURVEY} ."
    ),
    "source with two kinds": _patch(
        add="ex:calendar a findbuch:Source ; findbuch:sourceKind findbuch:sourceKind-edition, findbuch:sourceKind-findingAid ; "
        'dcterms:title "Urkundenregesten" . '
        f"ex:gap-calendar a findbuch:Gap ; findbuch:inSource ex:calendar ; {UNCHECKED} ; {SURVEY} ."
    ),
    "source without kind": lambda g: g.remove((EX.report, FB.sourceKind, None)),
    "source issued on a typed date": lambda g: g.set(
        (EX.edition, DCT.issued, Literal("1998", datatype=XSD.gYear))
    ),
    "case class outside the model": _patch(
        add="ex:Letter rdfs:subClassOf schema:CreativeWork ."
    ),
    "selection rule confirmed by a person leaves records and reaches proposals": _confirm_name_rule_by_person,
    "rule program under a confirmed rule leaves a reconciliation a proposal": lambda g: [
        g.set((EX["rec-anna"], FB.producedBy, EX.parser)),
        g.add((EX["rec-anna"], FB.byRule, EX.unitRule)),
    ],
    "later decision of a person changes the status": lambda g: _decide(
        g, "dec-later", EX.same1, FB["status-doubted"]
    ),
    "person corrects a decision on the same day": _patch(
        update="DELETE WHERE { ex:same2 findbuch:status ?s } ; "
        'DELETE WHERE { ex:dec1 findbuch:decidedOn ?t } ; INSERT DATA { ex:dec1 findbuch:decidedOn "2026-01-20T10:00:00Z"^^xsd:dateTime . '
        "ex:same2 findbuch:status findbuch:status-doubted }",
        add="ex:decfix a findbuch:Decision ; findbuch:decides ex:same2 ; findbuch:verdict findbuch:status-doubted ; findbuch:producedBy ex:expert ; "
        'findbuch:decidedOn "2026-01-20T15:00:00Z"^^xsd:dateTime .',
    ),
    "decision at the time the snapshot was frozen": lambda g: g.set(
        (
            EX.dec5,
            FB.decidedOn,
            Literal("2026-01-25T12:00:00Z", datatype=XSD.dateTime, normalize=False),
        )
    ),
    "one decision rejects two connections": lambda g: [
        _decision(
            g, "dec-both", EX["st-register-subject"], FB["status-rejected"], LATER
        ),
        g.add((EX["dec-both"], FB.decides, EX["st-register-mentioned"])),
        g.set((EX["st-register-subject"], FB.status, FB["status-rejected"])),
        g.set((EX["st-register-mentioned"], FB.status, FB["status-rejected"])),
    ],
    "claim produced by a person and confirmed by her decision": lambda g: [
        g.set((EX["q-stated"], FB.producedBy, EX.expert)),
        _decide(g, "dec-own", EX["q-stated"], CONFIRMED),
    ],
    "record confirmed by the decision of a person": lambda g: _decide(
        g, "dec-record", EX["r-cv"], CONFIRMED
    ),
    "person confirms one role and rejects the other": _person_settles_the_roles,
    "person confirms one candidate and rejects the other": _person_settles_the_candidates,
    "two authority files for one person as two reconciliations": _patch(
        add="ex:recx a findbuch:Reconciliation ; findbuch:ofRecord ex:r-letter-ed ; findbuch:entity ex:anna ; findbuch:candidate auth:gnd-1 ; "
        f"findbuch:matchKind findbuch:matchKind-same ; {SURVEY} . "
        "ex:recy a findbuch:Reconciliation ; findbuch:ofRecord ex:r-letter-ed ; findbuch:entity ex:anna ; findbuch:candidate auth:viaf-1 ; "
        f"findbuch:matchKind findbuch:matchKind-same ; {SURVEY} ."
    ),
    "reconciliation with another local node as candidate": _patch(
        add='ex:carl2 a schema:Person ; schema:name "C. Muster" . '
        "ex:recl a findbuch:Reconciliation ; findbuch:entity ex:carl2 ; findbuch:candidate ex:carl ; "
        f"findbuch:matchKind findbuch:matchKind-same ; {SURVEY} ."
    ),
    "family typed with a class of another vocabulary": _patch(
        add='ex:beispiel-family a rico:Family ; rdfs:label "Familie Beispiel" . '
        "ex:st-family a findbuch:Connection ; findbuch:ofRecord ex:r-estate ; findbuch:entity ex:beispiel-family ; "
        f"findbuch:role findbuch:role-creator ; findbuch:identityControl findbuch:identityControl-nameMatch ; {SURVEY} ."
    ),
    "connection read from a field of the case": _patch(
        add='ex:st-shelf a findbuch:Connection ; findbuch:ofRecord ex:r-letter-portal ; findbuch:fromField ex:holderShelfmark ; findbuch:quote "NL 12" ; '
        "findbuch:entity ex:archive ; findbuch:role findbuch:role-holder ; findbuch:identityControl findbuch:identityControl-sourceTerm ; "
        f"findbuch:evidence ex:p9 ; {SOURCE} ."
    ),
    "holder read from the introduction of an edition": _patch(
        add='ex:st-title a findbuch:Connection ; findbuch:ofRecord ex:r-estate-ed ; findbuch:fromField findbuch:quote ; findbuch:quote "Stadtarchiv Musterstadt" ; '
        "findbuch:entity ex:archive ; findbuch:role findbuch:role-holder ; findbuch:basis findbuch:basis-text ; "
        f"findbuch:identityControl findbuch:identityControl-sourceTerm ; {SOURCE} ."
    ),
    "addressee in the role list of the core": _patch(
        add='ex:st-addressee a findbuch:Connection ; findbuch:ofRecord ex:r-letter-ed ; findbuch:fromField findbuch:quote ; findbuch:quote "Carl Muster" ; '
        "findbuch:entity ex:carl ; findbuch:role findbuch:role-addressee ; findbuch:basis findbuch:basis-text ; "
        "findbuch:identityControl findbuch:identityControl-nameMatch ; findbuch:evidence ex:p5 ; "
        f"{SOURCE} ."
    ),
    "record with only its entry text": _patch(
        add=_record("ex:rx", "ex:catalogue", "ex:p11")
    ),
    "record with fields and no entry text": lambda g: g.remove(
        (EX["r-letter-cat"], FB.quote, None)
    ),
    "record at the level of a file": _patch(
        add=_record(
            "ex:rf",
            "ex:catalogue",
            "ex:p11",
            "findbuch:within ex:r-estate ; findbuch:level findbuch:level-file ;",
        )
    ),
    "holding within a group of holdings of the same source": _patch(
        add=_record(
            "ex:rg",
            "ex:catalogue",
            "ex:p1",
            'findbuch:level findbuch:level-holdingGroup ; findbuch:holderText "Stadtarchiv Musterstadt" ;',
        )
        + " ex:r-estate findbuch:within ex:rg .",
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
    "portal entry within a portal group and part of a holding of a finding aid": _patch(
        add=_record(
            "ex:pg",
            "ex:portal",
            "ex:p16",
            'findbuch:level findbuch:level-part ; findbuch:holderText "Stadtarchiv Musterstadt" ;',
        )
        + " ex:r-letter-portal findbuch:within ex:pg .",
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
            "findbuch:within ex:h2 ; findbuch:level findbuch:level-file ;",
        )
        + " ex:sameH a findbuch:Link ; findbuch:linkKind findbuch:linkKind-sameThing ; findbuch:links ex:r-estate, ex:h2 ; "
        f"{SURVEY} ."
    ),
    "part of the same level as its whole": lambda g: g.add(
        (EX["r-letter-portal"], FB.level, FB["level-holding"])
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
        + " ex:samed a findbuch:Link ; findbuch:linkKind findbuch:linkKind-sameThing ; findbuch:links ex:dup, ex:r-letter-cat ; "
        f"{SURVEY} ."
    ),
    "same text proposed for records proposed as one thing": _patch(
        add="ex:textp a findbuch:Link ; findbuch:linkKind findbuch:linkKind-sameText ; findbuch:links ex:r-letter-cat, ex:r-letter-ed ; "
        f"{SURVEY} ."
    ),
    "not checked once per source for a form": _patch(
        add="ex:gapx a findbuch:Gap ; findbuch:inSource ex:report ; findbuch:concerns findbuch:form-iiif ; "
        f"findbuch:gapKind findbuch:gapKind-notChecked ; {SURVEY} ."
    ),
    "not checked once per source for an object kind": _patch(
        add="ex:gapy a findbuch:Gap ; findbuch:inSource ex:edition ; findbuch:concerns ex:objectKind-clipping ; "
        f"findbuch:gapKind findbuch:gapKind-notChecked ; {SURVEY} ."
    ),
    "every entry taken looked through without a digital form": _patch(
        add="ex:gapw a findbuch:Gap ; findbuch:inSource ex:report ; findbuch:concerns findbuch:formList ; "
        f'findbuch:gapKind findbuch:gapKind-noResult ; skos:note "Looked for an image link in every entry taken." ; {SURVEY} .'
    ),
    "gap that names a node and a concept": _patch(
        add="ex:gapz a findbuch:Gap ; findbuch:inSource ex:report ; findbuch:entity ex:carl ; findbuch:concerns ex:objectKind-letter ; "
        f'findbuch:gapKind findbuch:gapKind-noResult ; findbuch:query "Muster" ; {SURVEY} .'
    ),
    "claim resting on two readings": _patch(
        add="ex:readingx a findbuch:Reading ; findbuch:producedBy ex:agent ; findbuch:readingOf ex:p8 ; "
        'findbuch:question "Under which heading does the dataset list this record?" ; '
        'findbuch:answer "Under the heading of the work, not under a person." . '
        "ex:st-match findbuch:fromReading ex:readingx ."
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
        add="ex:readingn a findbuch:Reading ; findbuch:producedBy ex:agent ; findbuch:readingOf ex:st-register-subject ; "
        'findbuch:question "Which roles does the register heading allow?" ; '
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
        'findbuch:answer "Identifier 2/2, text Lebenslauf, selbstverfasst, 1878?, Fotokopie." . '
        "ex:r-cv findbuch:fromReading ex:readingr ."
    ),
    "subject node as a SKOS concept with a label": _patch(
        add='ex:subject-music a skos:Concept ; skos:prefLabel "Musik"@de . '
        "ex:st-subject a findbuch:Connection ; findbuch:ofRecord ex:r-clipping ; findbuch:entity ex:subject-music ; "
        "findbuch:role findbuch:role-subject ; findbuch:basis findbuch:basis-text ; "
        f"findbuch:identityControl findbuch:identityControl-nameMatch ; {SURVEY} ."
    ),
    "place node with an RDFS label": _patch(
        add='ex:musterstadt a schema:Place ; rdfs:label "Musterstadt" . '
        "ex:recp a findbuch:Reconciliation ; findbuch:entity ex:musterstadt ; findbuch:candidate auth:g-1 ; "
        f"findbuch:matchKind findbuch:matchKind-same ; {SURVEY} ."
    ),
    "edition letter with a holder of its own within a section of the edition": _patch(
        add="ex:st-holder-ed a findbuch:Connection ; findbuch:ofRecord ex:r-letter-ed ; findbuch:entity ex:library ; "
        "findbuch:role findbuch:role-holder ; findbuch:basis findbuch:basis-text ; "
        f"findbuch:identityControl findbuch:identityControl-nameMatch ; {SURVEY} ."
    ),
    "tie of two decisions settled by a later decision": lambda g: [
        _decision(g, "dec-tie", EX.same2, FB["status-doubted"], "2026-01-20T14:00:00Z"),
        _decide(g, "dec-settle", EX.same2, CONFIRMED),
    ],
    "dating of a year before 1000 written with four digits": _patch(
        add='ex:dy a findbuch:Dating ; findbuch:ofRecord ex:r-work ; findbuch:earliest "0800"^^xsd:gYear ; '
        f'findbuch:latest "0850"^^xsd:gYear ; {SURVEY} .'
    ),
    "search without result that records no query": lambda g: g.remove(
        (EX["empty-search"], FB.query, None)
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


@cache
def _base() -> tuple[Graph, Graph, Graph]:
    """Parse the data, shapes and model files once per process."""
    model = Graph().parse(MODEL_FILE)
    data = Graph().parse(MODEL_FILE).parse(EXAMPLE_FILE)
    shapes = Graph().parse(SHAPES_FILE)
    return data, shapes, model


def _copy(graph: Graph) -> Graph:
    copy = Graph()
    for prefix, namespace in graph.namespaces():
        copy.bind(prefix, namespace)
    copy += graph
    return copy


def _run(kind: str, name: str) -> tuple[str, bool, str, set[Node]]:
    """Apply one variation to a copy of the example, validate it once and report the result.

    Returns the kind, whether the expectation holds, the line or report to print, and the terms the data use.
    """
    # pyshacl switches literal normalisation back on after each validation, so it is switched off again here.
    rdflib.NORMALIZE_LITERALS = False
    base, shapes, model = _base()
    data = _copy(base)
    if kind == "planted":
        shape, focus, fragment, mutate = PLANTED[name]
    else:
        mutate = ACCEPTED[name]
    mutate(data)
    used = _used(data, model)
    ok, found, text = _validate(data, shapes)
    if kind == "planted":
        if any((s, n) == (shape, focus) and fragment in m for s, n, m in found):
            return kind, True, f"caught      {name}", used
        reported = sorted(
            f"{s} at {str(n).rsplit('/', 1)[-1]}: {m[:120]}" for s, n, m in found
        )
        line = (
            f"NOT CAUGHT  {name} (expected {shape} at {focus} with '{fragment}', "
            f"reported {reported or 'nothing'})"
        )
        return kind, False, line, used
    if ok:
        return kind, True, f"accepted    {name}", used
    return kind, False, f"REJECTED    {name}\n{text}", used


def _check_usage(model: Graph, used: set[Node]) -> int:
    declared = {
        s
        for kind in (RDFS.Class, RDF.Property)
        for s in model.subjects(RDF.type, kind)
        if str(s).startswith(str(FB))
    }
    # An abstract class such as findbuch:Claim is never stated as a type, and an abstract property such as
    # findbuch:field never as a predicate, so each counts as used through its subclasses or sub-properties.
    unused = sorted(
        str(t).removeprefix(str(FB))
        for t in declared - used
        if not any(
            s in used
            for link in (RDFS.subClassOf, RDFS.subPropertyOf)
            for s in model.transitive_subjects(link, t)
            if s != t
        )
    )
    for term in unused:
        print(f"UNUSED      findbuch:{term}")
    print(
        f"terms used by the example or an accepted variation {len(declared) - len(unused)} of {len(declared)}"
    )
    return len(unused)


def main() -> int:
    data, shapes, model = _base()
    ok, _, text = _validate(_copy(data), shapes)
    if not ok:
        print(text)
        return 1
    print("example conforms")
    used = _used(data, model)
    kinds = ["planted"] * len(PLANTED) + ["accepted"] * len(ACCEPTED)
    names = [*PLANTED, *ACCEPTED]
    failed = {"planted": 0, "accepted": 0}
    with ProcessPoolExecutor() as pool:
        for kind, passed, line, terms in pool.map(_run, kinds, names):
            print(line)
            if kind == "accepted":
                used |= terms
            if not passed:
                failed[kind] += 1
    print(
        f"planted errors caught {len(PLANTED) - failed['planted']} of {len(PLANTED)}, "
        f"correct variations accepted {len(ACCEPTED) - failed['accepted']} of {len(ACCEPTED)}"
    )
    unused = _check_usage(model, used)
    return 1 if failed["planted"] or failed["accepted"] or unused else 0


if __name__ == "__main__":
    sys.exit(main())
