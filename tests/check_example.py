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
so that no term stands in the model without data that shows it. An abstract class counts as used through its
subclasses, and an abstract property such as findbuch:field through its sub-properties.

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
    "rico": Namespace("https://www.ica.org/standards/RiC/ontology#"),
}
TURTLE_HEAD = "".join(f"@prefix {p}: <{ns}> .\n" for p, ns in PREFIXES.items())
SPARQL_HEAD = "".join(f"PREFIX {p}: <{ns}>\n" for p, ns in PREFIXES.items())

# Tails for patches. Every entry has a producer and a status, and a claim also its asserter.
ENTRY = "findbuch:producedBy ex:agent ; findbuch:status findbuch:status-proposal"
SURVEY = f"findbuch:assertedBy findbuch:asserter-survey ; {ENTRY}"
# A source added by a variation states that the survey did not check it.
UNCHECKED = "findbuch:gapKind findbuch:gapKind-notChecked ; findbuch:searchedFor findbuch:objectKindList"

# Everything the parser produced under the selection rule alone, which follows that rule's status.
# The open connection st-register stays a proposal, since the rule route never settles an open entry.
UNDER_NAME_RULE = ("r-miniature", "st-depicted", "r-work", "reach2")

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


def _decide(g: Graph, name: str, target: Node, verdict: Node) -> None:
    """Record a later decision of the archivist and set the status it implies."""
    _decision(g, name, target, verdict, "2026-02-01")
    g.set((target, FB.status, verdict))


def _confirm_name_rule_by_person(g: Graph) -> None:
    """The archivist confirms the selection rule, so all the parser produced under it alone becomes confirmed."""
    _decide(g, "dec-rule", EX.nameRule, CONFIRMED)
    for name in (*UNDER_NAME_RULE, "reach1"):
        g.set((EX[name], FB.status, CONFIRMED))


def _parser_confirms_name_match(g: Graph) -> None:
    g.set((EX["st-match"], FB.producedBy, EX.parser))
    g.add((EX["st-match"], FB.byRule, EX.nameRule))
    g.set((EX["st-match"], FB.status, CONFIRMED))


def _rule_confirmed_without_person(g: Graph) -> None:
    g.remove((EX.dec2, None, None))
    g.set((EX.nameRule, FB.status, CONFIRMED))


def _rule_confirmed_by_person_confirms_name_match(g: Graph) -> None:
    _confirm_name_rule_by_person(g)
    _parser_confirms_name_match(g)


def _rule_program_claim_left_proposal(g: Graph) -> None:
    _confirm_name_rule_by_person(g)
    g.set((EX["st-depicted"], FB.status, FB["status-proposal"]))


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
    g.add((node, FB.decidedOn, Literal("2026-02-01", datatype=XSD.date)))


def _agent_decides(g: Graph) -> None:
    _decision(g, "dec-agent", EX.same1, FB["status-rejected"], "2026-02-01")
    g.set((EX["dec-agent"], FB.producedBy, EX.agent))


def _second_snapshot(g: Graph) -> None:
    g.add((EX.snap2, RDF.type, FB.Snapshot))
    g.add((EX.snap2, FB.checksum, Literal("sha256:2222 (invented)")))
    g.add(
        (
            EX.snap2,
            DCT.created,
            Literal("2026-02-01T12:00:00Z", datatype=XSD.dateTime),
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
    g.set((EX["st-register"], FB.basis, EX["basis-colophon"]))


def _selection_state_from_case_scheme(g: Graph) -> None:
    _case_scheme_value(
        g, "selectionStateList", FB.selectionStateList, "selectionState-directoryOnly"
    )
    g.set((EX["r-report"], FB.selectionState, EX["selectionState-directoryOnly"]))


def _reach_entries_stated_by_source(g: Graph) -> None:
    g.set((EX.reach1, FB.assertedBy, FB["asserter-source"]))
    g.add((EX.reach1, FB.evidence, EX.p6))


def _confirmed_connection_with_two_roles(g: Graph) -> None:
    _decide(g, "dec-roles", EX["st-register"], CONFIRMED)


def _confirmed_reconciliation_with_two_candidates(g: Graph) -> None:
    _decide(g, "dec-cands", EX["rec-mustermund"], CONFIRMED)


def _confirmed_connection_with_one_role(g: Graph) -> None:
    g.remove((EX["st-register"], FB.role, EX["role-author"]))
    g.remove((EX["st-register"], FB.role, EX["role-mentioned"]))
    _decide(g, "dec-role", EX["st-register"], CONFIRMED)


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
    "access rights as a concept instead of the words of the source": (
        "RecordShape",
        EX["r-clipping"],
        lambda g: g.set((EX["r-clipping"], DCT.accessRights, EX.closed)),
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
    "field of the case with an address as value": (
        "RecordShape",
        EX["r-letter-portal"],
        lambda g: g.set((EX["r-letter-portal"], EX.formerShelfmark, EX["r-estate"])),
    ),
    "property of the case that is no field": (
        "RecordShape",
        EX["r-letter-portal"],
        _patch(
            add='ex:mood rdfs:subPropertyOf dcterms:description . ex:r-letter-portal ex:mood "x" .'
        ),
    ),
    "selection state value outside its list": (
        "RecordShape",
        EX["r-clipping"],
        lambda g: g.set((EX["r-clipping"], FB.selectionState, FB["status-proposal"])),
    ),
    "object kind taken from the role scheme": (
        "RecordShape",
        EX["r-cv"],
        lambda g: g.set((EX["r-cv"], FB.objectKind, EX["role-depicted"])),
    ),
    "level taken from another closed list": (
        "RecordShape",
        EX["r-cv"],
        lambda g: g.set((EX["r-cv"], FB.level, FB["form-iiif"])),
    ),
    "level from a case scheme": (
        "RecordShape",
        EX["r-cv"],
        _level_from_case_scheme,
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
    "further address as text": (
        "RecordShape",
        EX["r-letter-ed"],
        lambda g: g.set(
            (EX["r-letter-ed"], RDFS.seeAlso, Literal("edition online, Nr. 17"))
        ),
    ),
    "working note of a record as an address": (
        "EntryShape",
        EX["r-clipping"],
        lambda g: g.set((EX["r-clipping"], SKOS.editorialNote, EX.carl)),
    ),
    "working note of a claim as an address": (
        "EntryShape",
        EX.text1,
        lambda g: g.set((EX.text1, SKOS.editorialNote, EX.carl)),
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
    "claim of a rule program without rule": (
        "EntryShape",
        EX["st-depicted"],
        lambda g: g.remove((EX["st-depicted"], FB.byRule, None)),
    ),
    "record of a rule program without rule": (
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
    "untyped node that names a record": (
        "TypedClaimShape",
        EX.qx,
        _patch(
            add=f"ex:qx findbuch:ofRecord ex:r-estate ; findbuch:value 3 ; findbuch:unit findbuch:unit-boxes ; {SURVEY} ."
        ),
    ),
    "untyped node that links records": (
        "TypedClaimShape",
        EX.lx,
        _patch(add=f"ex:lx findbuch:links ex:r-report, ex:r-draft ; {SURVEY} ."),
    ),
    "case value that names a core scheme": (
        "CoreValueShape",
        EX["objectKind-map"],
        _patch(
            add="ex:objectKind-map a skos:Concept ; skos:inScheme findbuch:objectKindList ."
        ),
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
            f"findbuch:value 3 ; findbuch:unit findbuch:unit-sheets ; {SURVEY} ."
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
    "person produces a confirmed claim without deciding it": (
        "StatusShape",
        EX["q-counted"],
        lambda g: [
            g.set((EX["q-counted"], FB.producedBy, EX.expert)),
            g.set((EX["q-counted"], FB.status, CONFIRMED)),
        ],
    ),
    "doubted rule confirms a claim": (
        "StatusShape",
        EX["st-depicted"],
        lambda g: g.set((EX["st-depicted"], FB.status, CONFIRMED)),
    ),
    "link confirmed without a person": (
        "StatusShape",
        EX.text1,
        lambda g: g.set((EX.text1, FB.status, CONFIRMED)),
    ),
    "rule set to confirmed without a decision of a person": (
        "StatusShape",
        EX.nameRule,
        _rule_confirmed_without_person,
    ),
    "rule status differs from the decision of a person": (
        "StatusShape",
        EX.nameRule,
        lambda g: g.set((EX.nameRule, FB.status, CONFIRMED)),
    ),
    "rule confirmed by a person confirms a name-match connection": (
        "StatusShape",
        EX["st-match"],
        _rule_confirmed_by_person_confirms_name_match,
    ),
    "rule confirmed by a person confirms an open connection": (
        "StatusShape",
        EX["st-register"],
        lambda g: [
            _confirm_name_rule_by_person(g),
            g.set((EX["st-register"], FB.status, CONFIRMED)),
        ],
    ),
    "claim of a rule program stays proposal when all its rules are confirmed": (
        "StatusShape",
        EX["st-depicted"],
        _rule_program_claim_left_proposal,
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
    "node typed both LLM agent and person confirms its own claim": (
        "PersonShape",
        EX.agent,
        _agent_typed_as_person_confirms_own_claim,
    ),
    "person node that carries the LLM name of an LLM agent": (
        "PersonShape",
        EX.agent2,
        _patch(
            add='ex:agent2 a findbuch:PersonProducer ; findbuch:llmName "example-model-1" ; findbuch:function "archivist" .'
        ),
    ),
    "rule program typed also as LLM agent": (
        "LLMAgentShape",
        EX.parser,
        _patch(
            update='INSERT DATA { ex:parser a findbuch:LLMAgent ; findbuch:llmName "m" }'
        ),
    ),
    "LLM agent without LLM name": (
        "LLMAgentShape",
        EX.agent,
        lambda g: g.remove((EX.agent, FB.llmName, None)),
    ),
    "LLM agent without checksum of its prompt": (
        "LLMAgentShape",
        EX.agent,
        lambda g: g.remove((EX.agent, FB.checksum, None)),
    ),
    "rule program without checksum of its version": (
        "RuleProgramShape",
        EX.parser,
        lambda g: g.remove((EX.parser, FB.checksum, None)),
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
    "proposal as the verdict of a decision": (
        "DecisionShape",
        EX.dec4,
        lambda g: g.set((EX.dec4, FB.verdict, FB["status-proposal"])),
    ),
    "decision time with an offset other than UTC": (
        "DecisionShape",
        EX.dec5,
        lambda g: g.set(
            (
                EX.dec5,
                FB.decidedOn,
                Literal("2026-01-21T11:30:00+01:00", datatype=XSD.dateTime),
            )
        ),
    ),
    "decision time with fractions of a second": (
        "DecisionShape",
        EX.dec5,
        lambda g: g.set(
            (
                EX.dec5,
                FB.decidedOn,
                Literal("2026-01-21T10:30:00.5Z", datatype=XSD.dateTime),
            )
        ),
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
    "same thing link names an original": (
        "LinkShape",
        EX.same1,
        lambda g: g.add((EX.same1, FB.original, EX["r-report"])),
    ),
    "same thing link names a whole": (
        "LinkShape",
        EX.same1,
        lambda g: g.add((EX.same1, FB.whole, EX["r-report"])),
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
    "part of without whole": (
        "LinkShape",
        EX.part1,
        lambda g: g.remove((EX.part1, FB.whole, None)),
    ),
    "whole of a part is not one of its records": (
        "LinkShape",
        EX.part1,
        lambda g: g.set((EX.part1, FB.whole, EX["r-letter-cat"])),
    ),
    "part of between two records of one source": (
        "LinkShape",
        EX.part1,
        _patch(
            update="DELETE DATA { ex:part1 findbuch:links ex:r-letter-portal } ; INSERT DATA { ex:part1 findbuch:links ex:r-cv }"
        ),
    ),
    "records confirmed both as one thing and as one text": (
        "LinkShape",
        EX.textx,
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
    "source without reach": (
        "SourceShape",
        EX.report,
        lambda g: g.remove((EX["reach-report"], None, None)),
    ),
    "source known by name whose only gap names a part of it": (
        "SourceShape",
        EX.parish,
        lambda g: g.add((EX["empty-parish"], FB.refersTo, Literal("Taufbücher"))),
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
        lambda g: g.remove((EX["q-counted"], FB.unit, None)),
    ),
    "status value used as unit": (
        "QuantityShape",
        EX["q-counted"],
        lambda g: g.set((EX["q-counted"], FB.unit, CONFIRMED)),
    ),
    "level used as unit": (
        "QuantityShape",
        EX["q-counted"],
        lambda g: g.set((EX["q-counted"], FB.unit, FB["level-piece"])),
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
    "quantity marked as inferred": (
        "QuantityShape",
        EX["q-ed-letters"],
        lambda g: g.set((EX["q-ed-letters"], FB.precision, FB["precision-inferred"])),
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
    "dating with the precision of an upper bound": (
        "DatingShape",
        EX["d-clipping"],
        lambda g: g.add((EX["d-clipping"], FB.precision, FB["precision-upperBound"])),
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
    "confirmed reconciliation with two candidates": (
        "ReconciliationShape",
        EX["rec-mustermund"],
        _confirmed_reconciliation_with_two_candidates,
    ),
    "search without result lacks its query": (
        "GapShape",
        EX["empty-search"],
        lambda g: g.remove((EX["empty-search"], FB.query, None)),
    ),
    "stated absence asserted by the survey": (
        "GapShape",
        EX["empty-stated"],
        lambda g: g.set((EX["empty-stated"], FB.assertedBy, FB["asserter-survey"])),
    ),
    "unchecked source with a query and a place of evidence": (
        "GapShape",
        EX["empty-open"],
        _patch(
            update='INSERT DATA { ex:empty-open findbuch:query "Beispiel" ; findbuch:evidence ex:p6 }'
        ),
    ),
    "searched for given as text": (
        "GapShape",
        EX["empty-forms"],
        lambda g: g.set((EX["empty-forms"], FB.searchedFor, Literal("Digitalisate"))),
    ),
    "searched for given as a local person": (
        "GapShape",
        EX["empty-forms"],
        lambda g: g.set((EX["empty-forms"], FB.searchedFor, EX.anna)),
    ),
    "gap that names neither a concept nor a node": (
        "GapShape",
        EX["empty-search"],
        lambda g: g.remove((EX["empty-search"], FB.entity, None)),
    ),
    "gap about a record of another source": (
        "GapShape",
        EX["empty-cv"],
        lambda g: g.set((EX["empty-cv"], FB.ofRecord, EX["r-report"])),
    ),
    "gap with a place of evidence in another source": (
        "GapShape",
        EX["empty-stated"],
        lambda g: g.set((EX["empty-stated"], FB.evidence, EX.p4)),
    ),
    "gap about two records": (
        "GapShape",
        EX["empty-cv"],
        lambda g: g.add((EX["empty-cv"], FB.ofRecord, EX["r-copy"])),
    ),
    "reach without rule": (
        "ReachShape",
        EX.reach3,
        lambda g: g.remove((EX.reach3, FB.byRule, None)),
    ),
    "entries taken exceed the entries in the source": (
        "ReachShape",
        EX.reach1,
        lambda g: g.set((EX.reach1, FB.entriesTaken, Literal(300000))),
    ),
    "negative counts in a reach": (
        "ReachShape",
        EX.reach1,
        lambda g: [
            g.set((EX.reach1, FB.entriesTaken, Literal(-5))),
            g.set((EX.reach1, FB.entriesInSource, Literal(-1))),
        ],
    ),
    "reach about a record of another source": (
        "ReachShape",
        EX["reach-report"],
        lambda g: g.add((EX["reach-report"], FB.ofRecord, EX["r-estate"])),
    ),
    "deepest level from another list": (
        "ReachShape",
        EX["reach-edition"],
        lambda g: g.set((EX["reach-edition"], FB.deepestLevel, FB["unit-pieces"])),
    ),
    "asserter value used as role": (
        "ConnectionShape",
        EX["st-sender"],
        lambda g: g.set((EX["st-sender"], FB.role, FB["asserter-source"])),
    ),
    "unit used as role": (
        "ConnectionShape",
        EX["st-sender"],
        lambda g: g.set((EX["st-sender"], FB.role, FB["unit-pieces"])),
    ),
    "connection with a name instead of a node": (
        "ConnectionShape",
        EX["st-sender"],
        lambda g: g.set((EX["st-sender"], FB.entity, Literal("Anna Beispiel"))),
    ),
    "connection without control of identity": (
        "ConnectionShape",
        EX["st-match"],
        lambda g: g.remove((EX["st-match"], FB.identityControl, None)),
    ),
    "authority identity control on a survey-asserted connection": (
        "ConnectionShape",
        EX["st-match"],
        lambda g: g.set(
            (EX["st-match"], FB.identityControl, FB["identityControl-authority"])
        ),
    ),
    "confirmed connection with two roles": (
        "ConnectionShape",
        EX["st-register"],
        _confirmed_connection_with_two_roles,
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
    "snapshot without checksum": (
        "SnapshotShape",
        EX.snap,
        lambda g: g.remove((EX.snap, FB.checksum, None)),
    ),
    "snapshot without time of freezing": (
        "SnapshotShape",
        EX.snap,
        lambda g: g.remove((EX.snap, DCT.created, None)),
    ),
    "snapshot frozen at a day without time": (
        "SnapshotShape",
        EX.snap,
        lambda g: g.set(
            (EX.snap, DCT.created, Literal("2026-01-25", datatype=XSD.date))
        ),
    ),
    "graph with two snapshots": (
        "SnapshotShape",
        EX.snap,
        _second_snapshot,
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
    "quantity in shelf metres": _patch(
        add='ex:qm a findbuch:Quantity ; findbuch:ofRecord ex:r-estate ; findbuch:value "1.5"^^xsd:decimal ; '
        f"findbuch:unit findbuch:unit-shelfMetres ; findbuch:precision findbuch:precision-approximate ; {SURVEY} ."
    ),
    "dating of a circa date with precision approximate": _patch(
        add='ex:dx a findbuch:Dating ; findbuch:ofRecord ex:r-cv ; findbuch:earliest "1890"^^xsd:gYear ; '
        f'findbuch:latest "1890"^^xsd:gYear ; findbuch:precision findbuch:precision-approximate ; {SURVEY} .'
    ),
    "dating of a group as the span of its material": _patch(
        add='ex:dg a findbuch:Dating ; findbuch:ofRecord ex:r-estate-portal ; findbuch:fromField dcterms:date ; findbuch:quote "1880–1925" ; '
        'findbuch:earliest "1880"^^xsd:gYear ; findbuch:latest "1925"^^xsd:gYear ; findbuch:evidence ex:p16 ; '
        "findbuch:assertedBy findbuch:asserter-source ; findbuch:producedBy ex:agent ; findbuch:status findbuch:status-proposal ."
    ),
    "rights as text": lambda g: g.add(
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
    "rule program whose rules are all confirmed confirms its claims": _confirm_name_rule_by_person,
    "rule program under a confirmed rule leaves an open reconciliation a proposal": lambda g: [
        g.set((EX["rec-mustermund"], FB.producedBy, EX.parser)),
        g.add((EX["rec-mustermund"], FB.byRule, EX.unitRule)),
    ],
    "later decision of a person changes the status": lambda g: _decide(
        g, "dec-later", EX.same1, FB["status-doubted"]
    ),
    "person corrects a decision on the same day, with times": _patch(
        update="DELETE WHERE { ex:same2 findbuch:status ?s } ; "
        'DELETE WHERE { ex:dec1 findbuch:decidedOn ?t } ; INSERT DATA { ex:dec1 findbuch:decidedOn "2026-01-20T10:00:00Z"^^xsd:dateTime . '
        "ex:same2 findbuch:status findbuch:status-doubted }",
        add="ex:decfix a findbuch:Decision ; findbuch:decides ex:same2 ; findbuch:verdict findbuch:status-doubted ; findbuch:producedBy ex:expert ; "
        'findbuch:decidedOn "2026-01-20T15:00:00+00:00"^^xsd:dateTime .',
    ),
    "claim produced by a person and confirmed by her decision": lambda g: [
        g.set((EX["q-counted"], FB.producedBy, EX.expert)),
        _decide(g, "dec-own", EX["q-counted"], CONFIRMED),
    ],
    "record confirmed by the decision of a person": lambda g: _decide(
        g, "dec-record", EX["r-cv"], CONFIRMED
    ),
    "confirmed connection with one role": _confirmed_connection_with_one_role,
    "two authority files for one person as two reconciliations": _patch(
        add=f"ex:recx a findbuch:Reconciliation ; findbuch:ofRecord ex:r-letter-ed ; findbuch:entity ex:anna ; findbuch:candidate auth:gnd-1 ; {SURVEY} . "
        f"ex:recy a findbuch:Reconciliation ; findbuch:ofRecord ex:r-letter-ed ; findbuch:entity ex:anna ; findbuch:candidate auth:viaf-1 ; {SURVEY} ."
    ),
    "reconciliation with one candidate proposed by an agent": _patch(
        add=f"ex:recx a findbuch:Reconciliation ; findbuch:ofRecord ex:r-work ; findbuch:entity ex:mustermund ; findbuch:candidate auth:p-100 ; {SURVEY} ."
    ),
    "reconciliation with another local node as candidate": _patch(
        add='ex:carl2 a schema:Person ; schema:name "C. Muster" . '
        f"ex:recl a findbuch:Reconciliation ; findbuch:entity ex:carl2 ; findbuch:candidate ex:carl ; {SURVEY} ."
    ),
    "family typed with a class of another vocabulary": _patch(
        add='ex:beispiel-family a rico:Family ; rdfs:label "Familie Beispiel" . '
        "ex:st-family a findbuch:Connection ; findbuch:ofRecord ex:r-estate ; findbuch:entity ex:beispiel-family ; "
        f"findbuch:role findbuch:role-creator ; findbuch:identityControl findbuch:identityControl-nameMatch ; {SURVEY} ."
    ),
    "connection read from a field of the case": _patch(
        add='ex:st-shelf a findbuch:Connection ; findbuch:ofRecord ex:r-letter-portal ; findbuch:fromField ex:formerShelfmark ; findbuch:quote "NL 12" ; '
        "findbuch:entity ex:archive ; findbuch:role findbuch:role-holder ; findbuch:identityControl findbuch:identityControl-sourceTerm ; "
        "findbuch:evidence ex:p9 ; findbuch:assertedBy findbuch:asserter-source ; findbuch:producedBy ex:agent ; findbuch:status findbuch:status-proposal ."
    ),
    "addressee in the role list of the core": _patch(
        add='ex:st-addressee a findbuch:Connection ; findbuch:ofRecord ex:r-letter-ed ; findbuch:fromField findbuch:quote ; findbuch:quote "Carl Muster" ; '
        "findbuch:entity ex:carl ; findbuch:role findbuch:role-addressee ; findbuch:basis findbuch:basis-field ; "
        "findbuch:identityControl findbuch:identityControl-sourceTerm ; findbuch:evidence ex:p5 ; "
        "findbuch:assertedBy findbuch:asserter-source ; findbuch:producedBy ex:agent ; findbuch:status findbuch:status-proposal ."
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
            "findbuch:level findbuch:level-holdingGroup ;",
        )
        + " ex:r-estate findbuch:within ex:rg ."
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
        update='INSERT DATA { ex:r-letter-ed skos:editorialNote "Check the date against the catalogue."@en , "Nachweis prüfen"@de ; '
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
        add="ex:gapx a findbuch:Gap ; findbuch:inSource ex:report ; findbuch:searchedFor findbuch:form-iiif ; "
        f"findbuch:gapKind findbuch:gapKind-notChecked ; {SURVEY} ."
    ),
    "not checked once per source for an object kind": _patch(
        add="ex:gapy a findbuch:Gap ; findbuch:inSource ex:edition ; findbuch:searchedFor ex:objectKind-clipping ; "
        f"findbuch:gapKind findbuch:gapKind-notChecked ; {SURVEY} ."
    ),
    "gap that names a node and a concept": _patch(
        add="ex:gapz a findbuch:Gap ; findbuch:inSource ex:report ; findbuch:entity ex:carl ; findbuch:searchedFor ex:objectKind-letter ; "
        f'findbuch:gapKind findbuch:gapKind-noResult ; findbuch:query "Muster" ; {SURVEY} .'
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
        'findbuch:answer "Identifier 2/2, text Lebenslauf, selbstverfasst, Fotokopie." . '
        "ex:r-cv findbuch:basedOn ex:readingr ."
    ),
    "subject node as a SKOS concept with a label": _patch(
        add='ex:subject-music a skos:Concept ; skos:prefLabel "Musik"@de . '
        "ex:st-subject a findbuch:Connection ; findbuch:ofRecord ex:r-clipping ; findbuch:entity ex:subject-music ; "
        "findbuch:role findbuch:role-subject ; findbuch:basis findbuch:basis-text ; "
        f"findbuch:identityControl findbuch:identityControl-nameMatch ; {SURVEY} ."
    ),
    "place node with an RDFS label": _patch(
        add='ex:musterstadt a schema:Place ; rdfs:label "Musterstadt" . '
        f"ex:recp a findbuch:Reconciliation ; findbuch:entity ex:musterstadt ; findbuch:candidate auth:g-1 ; {SURVEY} ."
    ),
    "snapshot frozen at a time written with +00:00": lambda g: g.set(
        (
            EX.snap,
            DCT.created,
            Literal("2026-01-25T12:00:00+00:00", datatype=XSD.dateTime),
        )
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
