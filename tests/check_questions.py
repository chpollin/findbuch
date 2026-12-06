# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib"]
# ///
"""Run the competency questions of knowledge/specification.md as SPARQL queries over the test fixture.

Data flow: model/core.ttl and tests/fixtures/example.ttl are parsed into one graph, each question runs as a
query, and its rows, shortened to local names, are compared with the expected rows. No inference runs,
so every query names the classes the example states or follows rdfs:subClassOf in the model.

Every class and property the model declares must be touched by a question, named in its query, or by a
user story, named in the section on epics and user stories of knowledge/specification.md, so that no term
stands in the model without a use that motivates it.

Usage: python tests/check_questions.py. The exit code is 0 only if every question returns exactly its
expected rows and every term is touched.
"""

import re
import sys
from pathlib import Path

from rdflib import RDF, RDFS, Graph, URIRef

ROOT = Path(__file__).resolve().parent.parent
MODEL_FILE = "model/core.ttl"
FILES = (MODEL_FILE, "tests/fixtures/example.ttl")
SPECIFICATION = ROOT / "knowledge" / "specification.md"
STORIES = "## Epics and user stories"
OWN = "https://example.org/findbuch/"
EXAMPLE_IRI = "https://example.org/"
PREFIXES = """
PREFIX findbuch: <https://example.org/findbuch/>
PREFIX ex: <https://example.org/case/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
"""
CC_BY_NC_SA = "https://creativecommons.org/licenses/by-nc-sa/4.0/"
DCT_EXTENT = "http://purl.org/dc/terms/extent"
NAME_RULE = "Select every record whose subject heading is the controlled term for Duke Mustermund."
SNAP = "sha256:0000 (invented)"

# Number, question, query, expected rows. IRIs of the example namespaces appear as local names,
# other IRIs in full, unbound cells as "None".
QUESTIONS = [
    (
        1,
        "Which records concern Duke Mustermund, in which meaning, in which source, at which place of evidence, asserted by which party?",
        """SELECT ?record ?meaning ?source ?place ?party WHERE {
             ?s a findbuch:Statement ; findbuch:entity ex:mustermund ; findbuch:ofRecord ?record ; findbuch:meaning ?meaning .
             ?meaning skos:inScheme/findbuch:extends findbuch:meaningList .
             ?record findbuch:inSource ?source .
             OPTIONAL { ?s findbuch:evidence ?place } OPTIONAL { ?s findbuch:assertingParty ?party } }""",
        {
            (
                "r-miniature",
                "meaning-depicted",
                "imageDb",
                "p6",
                "assertingParty-cataloguer",
            ),
            ("r-work", "meaning-author", "workIndex", "p7", "assertingParty-editor"),
            ("r-work", "meaning-subject", "workIndex", "p7", "assertingParty-editor"),
            ("r-work", "meaning-mentioned", "workIndex", "p7", "assertingParty-editor"),
            ("r-dataset", "meaning-mentioned", "dataRepo", "p8", "None"),
        },
    ),
    (
        2,
        "Which records does the catalogue place under the estate, at which level, of which kind, selected or candidate, "
        "in which form of transmission and with which access?",
        """SELECT ?record ?level ?kind ?state ?transmission ?access WHERE {
             ?record findbuch:within ex:r-estate ; findbuch:inSource ex:catalogue ; findbuch:level ?level ;
                     findbuch:objectKind ?kind ; findbuch:selectionState ?state .
             OPTIONAL { ?record findbuch:transmission ?transmission } OPTIONAL { ?record findbuch:access ?access } }""",
        {
            (
                "r-draft",
                "level-piece",
                "objectKind-letter",
                "selectionState-selected",
                "transmission-draft",
                "None",
            ),
            (
                "r-cv",
                "level-piece",
                "objectKind-cv",
                "selectionState-selected",
                "transmission-reproduction",
                "None",
            ),
            (
                "r-copy",
                "level-piece",
                "objectKind-letter",
                "selectionState-selected",
                "transmission-laterCopy",
                "None",
            ),
            (
                "r-letter-cat",
                "level-piece",
                "objectKind-letter",
                "selectionState-selected",
                "transmission-original",
                "None",
            ),
            (
                "r-clipping",
                "level-piece",
                "objectKind-clipping",
                "selectionState-candidate",
                "None",
                "access-restricted",
            ),
        },
    ),
    (
        3,
        "Where does the entry of the estate and of the portal letter stand, in which kind of source, at which locator, "
        "read on which day, from which file, and at which landing page?",
        """SELECT ?record ?source ?kind ?locator ?day ?checksum ?page WHERE {
             VALUES ?record { ex:r-estate ex:r-letter-portal }
             ?record findbuch:inSource ?source ; findbuch:evidence ?place . ?source a findbuch:Source .
             ?place a findbuch:PlaceOfEvidence ; findbuch:locator ?locator ; findbuch:readOn ?day .
             OPTIONAL { ?source findbuch:sourceKind ?kind } OPTIONAL { ?place findbuch:checksum ?checksum }
             OPTIONAL { ?record findbuch:landingPage ?page } }""",
        {
            (
                "r-estate",
                "catalogue",
                "sourceKind-findingAid",
                "S. 3, Zusammenfassung",
                "2026-01-08",
                "sha256:1111 (invented)",
                "nl12",
            ),
            (
                "r-letter-portal",
                "portal",
                "sourceKind-aggregator",
                "Objekt 0410, Felder Beschreibung und Digitalisat",
                "2026-01-10",
                "None",
                "0410",
            ),
        },
    ),
    (
        4,
        "Which quantities are derived from the records of the estate in the catalogue and the edition, in which unit, from which "
        "field and words, asserted by whom, how precise, and for which part?",
        """SELECT ?record ?value ?unit ?field ?quote ?asserter ?precision ?part WHERE {
             VALUES ?record { ex:r-estate ex:r-estate-ed }
             ?q a findbuch:Quantity ; findbuch:ofRecord ?record ; findbuch:value ?value ; findbuch:countingUnit ?unit ; findbuch:assertedBy ?asserter .
             OPTIONAL { ?q findbuch:fromField ?field } OPTIONAL { ?q findbuch:quote ?quote }
             OPTIONAL { ?q findbuch:precision ?precision } OPTIONAL { ?q findbuch:refersTo ?part } }""",
        {
            (
                "r-estate",
                "53",
                "countingUnit-pieces",
                DCT_EXTENT,
                "53 Schreiben",
                "asserter-source",
                "None",
                "None",
            ),
            (
                "r-estate",
                "55",
                "countingUnit-records",
                "None",
                "None",
                "asserter-survey",
                "precision-exact",
                "None",
            ),
            (
                "r-estate-ed",
                "20",
                "countingUnit-pieces",
                "quote",
                "etwa 20 Briefe von Carl Muster",
                "asserter-source",
                "precision-approximate",
                "letters of Carl Muster",
            ),
        },
    ),
    (
        5,
        "For Anna Beispiel, for letters and for facsimiles, which sources or records were not checked, searched without result, "
        "or state an absence?",
        """SELECT ?source ?what ?case ?record WHERE {
             ?e a findbuch:EmptyResult ; findbuch:inSource ?source ; findbuch:emptyCase ?case ; findbuch:searchedFor ?what .
             FILTER (?what IN (ex:anna, ex:objectKind-letter, findbuch:contentKind-facsimile))
             OPTIONAL { ?e findbuch:ofRecord ?record } OPTIONAL { ?e findbuch:query ?query } }""",
        {
            ("portal", "anna", "emptyCase-noResult", "None"),
            ("imageDb", "anna", "emptyCase-notChecked", "None"),
            ("catalogue", "objectKind-letter", "emptyCase-absenceStated", "None"),
            ("workIndex", "contentKind-facsimile", "emptyCase-notChecked", "None"),
            ("catalogue", "contentKind-facsimile", "emptyCase-noResult", "r-cv"),
        },
    ),
    (
        6,
        "Which records are linked as one object or as one text, with which status?",
        """SELECT ?kind ?a ?b ?status WHERE {
             ?s a findbuch:Link ; findbuch:linkKind ?kind ; findbuch:links ?a, ?b ; findbuch:status ?status .
             FILTER (?kind IN (findbuch:linkKind-sameObject, findbuch:linkKind-sameText)) FILTER (STR(?a) < STR(?b)) }""",
        {
            ("linkKind-sameObject", "r-draft", "r-report", "status-rejected"),
            ("linkKind-sameText", "r-draft", "r-report", "status-proposal"),
            ("linkKind-sameObject", "r-letter-cat", "r-letter-ed", "status-confirmed"),
            (
                "linkKind-sameObject",
                "r-letter-cat",
                "r-letter-portal",
                "status-confirmed",
            ),
            (
                "linkKind-sameObject",
                "r-letter-ed",
                "r-letter-portal",
                "status-confirmed",
            ),
        },
    ),
    (
        7,
        "Which records have a representation, at which address, in which form, content, portion and rights?",
        """SELECT ?record ?address ?form ?content ?portion ?rights WHERE {
             ?r a findbuch:Representation ; findbuch:ofRecord ?record ; findbuch:address ?address ; findbuch:form ?form ;
                findbuch:contentKind ?content ; findbuch:portion ?portion ; findbuch:rights ?rights }""",
        {
            (
                "r-letter-cat",
                "manifest",
                "form-iiif",
                "contentKind-facsimile",
                "portion-whole",
                CC_BY_NC_SA,
            ),
            (
                "r-letter-ed",
                "letter17.xml",
                "form-text",
                "contentKind-transcription",
                "portion-whole",
                "rights-notStated",
            ),
            (
                "r-draft",
                "volume2.xml",
                "form-mets",
                "contentKind-facsimile",
                "portion-containing",
                "rights-notStated",
            ),
        },
    ),
    (
        8,
        "How much of each source did the survey take, by which rule or reading, in which section, and where is the total not measured?",
        """SELECT ?source ?rule ?reading ?section ?population ?selected WHERE {
             ?r a findbuch:Reach ; findbuch:inSource ?source ; findbuch:selected ?selected .
             OPTIONAL { ?r findbuch:byRule ?rule } OPTIONAL { ?r findbuch:query ?reading }
             OPTIONAL { ?r findbuch:evidence/findbuch:locator ?section }
             OPTIONAL { ?r findbuch:population ?population } }""",
        {
            ("imageDb", "nameRule", "None", "None", "211000", "242"),
            ("imageDb", "unitRule", "None", "None", "211000", "242"),
            (
                "workIndex",
                "nameRule",
                "None",
                "Personenregister, Mustermund",
                "None",
                "12",
            ),
            (
                "catalogue",
                "None",
                "Read the whole catalogue page by page.",
                "None",
                "55",
                "54",
            ),
        },
    ),
    (
        9,
        "Which statements have an open meaning, that is several candidate meanings, and what are they?",
        """SELECT ?record ?meaning WHERE {
             ?s a findbuch:Statement ; findbuch:ofRecord ?record ; findbuch:meaning ?meaning .
             { SELECT ?s WHERE { ?s findbuch:meaning ?any } GROUP BY ?s HAVING (COUNT(?any) > 1) } }""",
        {
            ("r-work", "meaning-author"),
            ("r-work", "meaning-subject"),
            ("r-work", "meaning-mentioned"),
        },
    ),
    (
        10,
        "Which statements did the survey conclude from a name match alone, from which type of evidence?",
        """SELECT ?record ?entity ?type WHERE {
             ?s a findbuch:Statement ; findbuch:assertedBy findbuch:asserter-survey ; findbuch:linkControl findbuch:linkControl-nameMatch ;
                findbuch:ofRecord ?record ; findbuch:entity ?entity ; findbuch:evidenceType ?type }""",
        {("r-dataset", "mustermund", "evidenceType-text")},
    ),
    (
        11,
        "Which records, claims and rules has a person decided, when, with which verdict, question and answer?",
        """SELECT ?target ?when ?verdict ?question ?answer WHERE {
             ?d a findbuch:Decision ; findbuch:decides ?target ; findbuch:verdict ?verdict ; findbuch:decidedOn ?when ;
                findbuch:producedBy ?p . ?p a findbuch:PersonProducer .
             OPTIONAL { ?d findbuch:question ?question } OPTIONAL { ?d findbuch:answer ?answer } }""",
        {
            (
                "same2",
                "2026-01-20",
                "status-confirmed",
                "None",
                "All three describe letter 17 of the estate.",
            ),
            (
                "nameRule",
                "2026-01-20",
                "status-proposal",
                "None",
                "The rule misses records that use another name form.",
            ),
            (
                "unitRule",
                "2026-01-20",
                "status-confirmed",
                "None",
                "The counting rule reads the units of the database correctly.",
            ),
            (
                "same1",
                "2026-01-21",
                "status-rejected",
                "Do the report and the catalogue describe the same physical letter?",
                "The report describes the sent letter, the catalogue holds the draft. Same text, two carriers.",
            ),
            (
                "unit1",
                "2026-01-21T10:30:00",
                "status-confirmed",
                "None",
                "The edition describes the estate the catalogue lists as NL 12.",
            ),
        },
    ),
    (
        12,
        "Which records and claims name with findbuch:byRule a rule that is not confirmed, and what does the rule say?",
        """SELECT ?claim ?rule ?text WHERE {
             ?claim findbuch:byRule ?rule . ?rule a findbuch:Rule ; findbuch:status ?status ; findbuch:ruleText ?text .
             FILTER (?status != findbuch:status-confirmed) }""",
        {
            (entry, "nameRule", NAME_RULE)
            for entry in (
                "r-miniature",
                "r-work",
                "st-depicted",
                "st-register",
                "reach1",
                "reach2",
            )
        },
    ),
    (
        13,
        "Which records hold material of the Stadtarchiv Musterstadt according to the captured holder text?",
        """SELECT ?record ?source ?holder WHERE {
             ?record a findbuch:Record ; findbuch:inSource ?source ; findbuch:holderText ?holder .
             FILTER (CONTAINS(LCASE(STR(?holder)), "stadtarchiv musterstadt")) }""",
        {
            ("r-estate", "catalogue", "Stadtarchiv Musterstadt"),
            ("r-estate-portal", "portal", "Stadtarchiv Musterstadt"),
            ("r-letter-portal", "portal", "Stadtarchiv Musterstadt, NL 12"),
        },
    ),
    (
        14,
        "Which records are dated within 1890 to 1900, and within the open span until 1900, as far as their datings show it?",
        # A bound of the span is met only by a known bound of the dating, so a dating with only a latest
        # date lies within a span open at its start and never within a closed one.
        """SELECT ?start ?end ?record WHERE {
             VALUES (?start ?end) { (1890 1900) (UNDEF 1900) }
             ?d a findbuch:Dating ; findbuch:ofRecord ?record .
             OPTIONAL { ?d findbuch:earliest ?earliest } OPTIONAL { ?d findbuch:latest ?latest }
             BIND (xsd:integer(SUBSTR(STR(?earliest), 1, 4)) AS ?from)
             BIND (xsd:integer(SUBSTR(STR(?latest), 1, 4)) AS ?to)
             FILTER ((!BOUND(?start) || (BOUND(?from) && ?from >= ?start))
                     && (!BOUND(?end) || (BOUND(?to) && ?to <= ?end))) }""",
        {
            ("1890", "1900", "r-report"),
            ("1890", "1900", "r-draft"),
            ("None", "1900", "r-report"),
            ("None", "1900", "r-draft"),
            ("None", "1900", "r-clipping"),
        },
    ),
    (
        15,
        "Which local persons are reconciled with which authority entries, who asserts it, and which matches are open?",
        """SELECT ?entity ?candidate ?state ?asserter WHERE {
             ?r a findbuch:Reconciliation ; findbuch:entity ?entity ; findbuch:candidate ?candidate ; findbuch:assertedBy ?asserter .
             { SELECT ?r (IF(COUNT(?any) > 1, "open", "match") AS ?state) WHERE { ?r findbuch:candidate ?any } GROUP BY ?r } }""",
        {
            ("mustermund", "p-100", "open", "asserter-survey"),
            ("mustermund", "p-200", "open", "asserter-survey"),
            ("carl", "p-300", "match", "asserter-source"),
            ("anna", "p-400", "match", "asserter-survey"),
        },
    ),
    (
        16,
        "Which records in different sources are linked as one unit of description, with which status?",
        """SELECT ?a ?sourceA ?b ?sourceB ?status WHERE {
             ?s a findbuch:Link ; findbuch:linkKind findbuch:linkKind-sameUnit ; findbuch:links ?a, ?b ; findbuch:status ?status .
             FILTER (STR(?a) < STR(?b)) ?a findbuch:inSource ?sourceA . ?b findbuch:inSource ?sourceB }""",
        {("r-estate", "catalogue", "r-estate-ed", "edition", "status-confirmed")},
    ),
    (
        17,
        "Which records pass on the entry of a record in another source, and are therefore no independent witnesses?",
        """SELECT ?copy ?copySource ?original ?originalSource ?status WHERE {
             ?c a findbuch:Link ; findbuch:linkKind findbuch:linkKind-copy ; findbuch:links ?copy ; findbuch:original ?original ;
                findbuch:status ?status . FILTER (?copy != ?original)
             ?copy findbuch:inSource ?copySource . ?original findbuch:inSource ?originalSource }""",
        {("r-estate-portal", "portal", "r-estate", "catalogue", "status-proposal")},
    ),
    (
        18,
        "For a claim, which readings does it rest on, by which agent, with which question, answer and raw answer?",
        """SELECT ?claim ?reading ?agent ?question ?answer ?raw WHERE {
             ?claim findbuch:basedOn ?reading .
             ?reading findbuch:producedBy ?agent ; findbuch:question ?question ; findbuch:answer ?answer .
             OPTIONAL { ?reading findbuch:rawAnswer ?raw } }""",
        {
            (
                "rec-mustermund",
                "reading-mustermund",
                "agent",
                "Which entries of the authority file may denote the person under the register heading of this record?",
                "Two entries fit the heading 'Mustermund, Herzog', p-100 and p-200. The record gives nothing that decides between them.",
                "None",
            ),
            (
                "st-match",
                "reading-dataset",
                "agent",
                "Does this record name a person of the case, directly or through a work about the person? Quote the words.",
                "It names the Vita Mustermundi, a work about Duke Mustermund. Only the name agrees.",
                "None",
            ),
        },
    ),
    (
        19,
        "Which claims have a reading that doubts or contradicts them, with which outcome, question and answer?",
        # The class pattern keeps readings of a record or a place of evidence out.
        """SELECT ?claim ?outcome ?question ?answer WHERE {
             ?reading a findbuch:Reading ; findbuch:readingOf ?claim ; findbuch:outcome ?outcome ;
                      findbuch:question ?question ; findbuch:answer ?answer .
             FILTER (?outcome IN (findbuch:outcome-doubts, findbuch:outcome-contradicts))
             ?claim a ?class . ?class rdfs:subClassOf findbuch:Claim }""",
        {
            (
                "q-stated",
                "outcome-doubts",
                "Does the stated quantity agree with the records the catalogue lists under the estate?",
                "The catalogue lists 55 records under the estate, two more than the 53 writings its summary states.",
            ),
        },
    ),
    (
        20,
        "Who produced the entries of a snapshot, of which kind, with which model, prompt or role?",
        """SELECT DISTINCT ?snapshot ?checksum ?producer ?kind ?model ?prompt ?role WHERE {
             ?snapshot a findbuch:Snapshot ; findbuch:manifestChecksum ?checksum .
             ?entry findbuch:inSnapshot ?snapshot ; findbuch:producedBy ?producer .
             ?producer a ?kind . ?kind rdfs:subClassOf findbuch:Producer .
             FILTER (?kind IN (findbuch:LLMAgent, findbuch:RuleRun, findbuch:PersonProducer))
             OPTIONAL { ?producer findbuch:model ?model } OPTIONAL { ?producer findbuch:promptChecksum ?prompt }
             OPTIONAL { ?producer findbuch:role ?role } }""",
        {
            (
                "snap",
                SNAP,
                "agent",
                "LLMAgent",
                "example-model-1",
                "sha256:5555 (invented)",
                "None",
            ),
            ("snap", SNAP, "parser", "RuleRun", "None", "None", "None"),
            (
                "snap",
                SNAP,
                "expert",
                "PersonProducer",
                "None",
                "None",
                "Archivist, Stadtarchiv Musterstadt",
            ),
        },
    ),
]


def _cell(value: object) -> str:
    """Shorten an IRI of the example namespaces to its local name. Other IRIs and literals stay as text."""
    text = str(value)
    if isinstance(value, URIRef) and text.startswith(EXAMPLE_IRI):
        return text.rsplit("#", 1)[-1].rsplit("/", 1)[-1]
    return text


def main() -> int:
    graph = Graph()
    for name in FILES:
        graph.parse(ROOT / name)
    failed = 0
    for number, question, query, expected in QUESTIONS:
        rows = {
            tuple(_cell(cell) for cell in row) for row in graph.query(PREFIXES + query)
        }
        ok = rows == expected
        failed += not ok
        print(f"{'answered' if ok else 'FAILED  '} {number:>2}. {question}")
        if not ok:
            print("   missing:", sorted(expected - rows))
            print("   unexpected:", sorted(rows - expected))
    print(f"questions answered {len(QUESTIONS) - failed} of {len(QUESTIONS)}")
    untouched = _untouched()
    return 1 if failed or untouched else 0


def _untouched() -> int:
    """Print and count the classes and properties that no question and no user story names."""
    model = Graph()
    model.parse(ROOT / MODEL_FILE)
    spec = SPECIFICATION.read_text(encoding="utf-8")
    text = " ".join(query for _, _, query, _ in QUESTIONS) + spec[spec.index(STORIES) :]
    terms = sorted(
        str(s).removeprefix(OWN)
        for kind in (RDFS.Class, RDF.Property)
        for s in model.subjects(RDF.type, kind)
        if str(s).startswith(OWN)
    )
    missing = [
        term
        for term in terms
        if not re.search(rf"findbuch:{re.escape(term)}(?![\w-])", text)
    ]
    for term in missing:
        print(f"UNTOUCHED findbuch:{term}")
    print(
        f"terms touched by a question or user story {len(terms) - len(missing)} of {len(terms)}"
    )
    return len(missing)


if __name__ == "__main__":
    sys.exit(main())
