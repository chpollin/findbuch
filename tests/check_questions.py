# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib"]
# ///
"""Run the competency questions of knowledge/specification.md as SPARQL queries over the test fixture.

Data flow: the model files and tests/fixtures/example.ttl are parsed into one graph, each question runs as a
query, and its rows, shortened to local names, are compared with the expected rows. No inference runs,
so every query names the classes the example states.

Usage: python tests/check_questions.py. The exit code is 0 only if every question returns exactly its
expected rows.
"""

import sys
from pathlib import Path

from rdflib import Graph, URIRef

ROOT = Path(__file__).resolve().parent.parent
FILES = (
    "model/core.ttl",
    "model/holdings.ttl",
    "model/relations.ttl",
    "tests/fixtures/example.ttl",
)
EXAMPLE_IRI = "https://example.org/"
PREFIXES = """
PREFIX fb: <https://example.org/findbuch/core#>
PREFIX fbh: <https://example.org/findbuch/holdings#>
PREFIX fbr: <https://example.org/findbuch/relations#>
PREFIX fbv: <https://example.org/findbuch/vocab#>
PREFIX cv: <https://example.org/findbuch/example/vocab#>
PREFIX ex: <https://example.org/findbuch/example/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
"""
CC_BY_NC_SA = "https://creativecommons.org/licenses/by-nc-sa/4.0/"
DCT_EXTENT = "http://purl.org/dc/terms/extent"

# Number, question, query, expected rows. IRIs of the example namespaces appear as local names,
# other IRIs in full, unbound cells as "None".
QUESTIONS = [
    (
        1,
        "Which records concern Duke Mustermund, in which meaning, in which source, at which place of evidence?",
        """SELECT ?record ?meaning ?source ?place WHERE {
             ?s a fbr:Statement ; fb:entity ex:mustermund ; fb:ofRecord ?record ; fbr:meaning ?meaning .
             ?record fb:inSource ?source .
             OPTIONAL { ?s fb:evidence ?place } }""",
        {
            ("r-miniature", "meaning-depicted", "imageDb", "p6"),
            ("r-work", "meaning-author", "workIndex", "p7"),
            ("r-work", "meaning-subject", "workIndex", "p7"),
            ("r-work", "meaning-mentioned", "workIndex", "p7"),
            ("r-dataset", "meaning-mentioned", "dataRepo", "p8"),
        },
    ),
    (
        2,
        "Which records does the catalogue place under the estate, at which level, of which kind, selected or candidate?",
        """SELECT ?record ?level ?kind ?state WHERE {
             ?record fb:within ex:r-estate ; fbh:level ?level ; fb:objectKind ?kind ; fb:selectionState ?state }""",
        {
            ("r-draft", "level-piece", "kind-letter", "selectionState-selected"),
            ("r-cv", "level-piece", "kind-cv", "selectionState-selected"),
            ("r-copy", "level-piece", "kind-letter", "selectionState-selected"),
            ("r-letter-cat", "level-piece", "kind-letter", "selectionState-selected"),
            ("r-clipping", "level-piece", "kind-clipping", "selectionState-candidate"),
        },
    ),
    (
        3,
        "Down to which level and with what coverage does each source describe the estate?",
        """SELECT ?source ?depth ?coverage WHERE {
             ?state a fbh:DescriptionState ; fb:ofRecord ex:r-estate ; fb:inSource ?source ;
                    fbh:depth ?depth ; fbh:coverage ?coverage }""",
        {("catalogue", "level-piece", "coverage-complete")},
    ),
    (
        4,
        "Which quantities are derived from the estate record, in which unit, from which field, asserted by whom?",
        """SELECT ?value ?unit ?field ?asserter WHERE {
             ?q a fb:Quantity ; fb:ofRecord ex:r-estate ; fb:value ?value ; fb:countingUnit ?unit ; fb:assertedBy ?asserter .
             OPTIONAL { ?q fb:fromField ?field } }""",
        {
            ("53", "unit-pieces", DCT_EXTENT, "asserter-source"),
            ("55", "unit-records", "None", "asserter-survey"),
            ("110", "unit-sheets", "None", "asserter-survey"),
        },
    ),
    (
        5,
        "For Anna Beispiel and for letters, which sources were not checked, searched without result, or state an absence?",
        """SELECT ?source ?case WHERE {
             ?e a fb:EmptyResult ; fb:inSource ?source ; fb:emptyCase ?case ; fb:searchedFor ?what .
             FILTER (?what IN (ex:anna, cv:kind-letter)) }""",
        {
            ("portal", "empty-noResult"),
            ("imageDb", "empty-notChecked"),
            ("catalogue", "empty-absenceStated"),
        },
    ),
    (
        6,
        "Which records are claimed to describe the same item or to carry the same text, with which status and item?",
        """SELECT ?kind ?a ?b ?status ?item WHERE {
             ?s a ?kind ; fb:links ?a, ?b ; fb:status ?status .
             FILTER (?kind IN (fb:SameItem, fb:SameText)) FILTER (STR(?a) < STR(?b))
             OPTIONAL { ?s fb:item ?item } }""",
        {
            ("SameItem", "r-draft", "r-report", "status-rejected", "None"),
            ("SameText", "r-draft", "r-report", "status-proposal", "None"),
            (
                "SameItem",
                "r-letter-cat",
                "r-letter-ed",
                "status-confirmed",
                "item-letter17",
            ),
            (
                "SameItem",
                "r-letter-cat",
                "r-letter-portal",
                "status-confirmed",
                "item-letter17",
            ),
            (
                "SameItem",
                "r-letter-ed",
                "r-letter-portal",
                "status-confirmed",
                "item-letter17",
            ),
        },
    ),
    (
        7,
        "Which records have a representation, in which form, content, portion and rights?",
        """SELECT ?record ?form ?content ?portion ?rights WHERE {
             ?r a fb:Representation ; fb:ofRecord ?record ; fb:form ?form ; fb:contentKind ?content ;
                fb:portion ?portion ; fb:rights ?rights }""",
        {
            (
                "r-letter-cat",
                "form-iiif",
                "content-facsimile",
                "portion-whole",
                CC_BY_NC_SA,
            ),
            (
                "r-letter-ed",
                "form-text",
                "content-transcription",
                "portion-whole",
                "rights-notStated",
            ),
            (
                "r-draft",
                "form-mets",
                "content-facsimile",
                "portion-containing",
                "rights-notStated",
            ),
        },
    ),
    (
        8,
        "How much of each source did the survey take, by which rule or reading, and where is the total not measured?",
        """SELECT ?source ?rule ?reading ?state ?population ?selected WHERE {
             ?r a fb:Reach ; fb:inSource ?source ; fb:populationState ?state ; fb:selected ?selected .
             OPTIONAL { ?r fb:byRule ?rule } OPTIONAL { ?r fb:query ?reading }
             OPTIONAL { ?r fb:population ?population } }""",
        {
            ("imageDb", "nameRule", "None", "population-measured", "211000", "242"),
            ("imageDb", "unitRule", "None", "population-measured", "211000", "242"),
            ("workIndex", "nameRule", "None", "population-notMeasured", "None", "12"),
            (
                "catalogue",
                "None",
                "Read the whole catalogue page by page.",
                "population-measured",
                "55",
                "54",
            ),
        },
    ),
    (
        9,
        "Which statements have an open meaning, that is several candidate meanings, and what are they?",
        """SELECT ?record ?meaning WHERE {
             ?s a fbr:Statement ; fb:ofRecord ?record ; fbr:meaning ?meaning .
             { SELECT ?s WHERE { ?s fbr:meaning ?any } GROUP BY ?s HAVING (COUNT(?any) > 1) } }""",
        {
            ("r-work", "meaning-author"),
            ("r-work", "meaning-subject"),
            ("r-work", "meaning-mentioned"),
        },
    ),
    (
        10,
        "Which statements did the survey conclude from a name match alone?",
        """SELECT ?record ?entity WHERE {
             ?s a fbr:Statement ; fb:assertedBy fbv:asserter-survey ; fbr:linkControl fbv:link-nameMatch ;
                fb:ofRecord ?record ; fb:entity ?entity }""",
        {("r-dataset", "mustermund")},
    ),
    (
        11,
        "Which claims and rules has a person decided, with which verdict, answer and purpose?",
        """SELECT ?target ?verdict ?answer ?purpose WHERE {
             ?d a fb:Decision ; fb:decides ?target ; fb:verdict ?verdict ; fb:producedBy ?p . ?p a fb:PersonProducer .
             OPTIONAL { ?d fb:answer ?answer } OPTIONAL { ?d fb:purpose ?purpose } }""",
        {
            (
                "same2",
                "status-confirmed",
                "None",
                "Sample check for the first internal release.",
            ),
            (
                "nameRule",
                "status-proposal",
                "None",
                "The rule misses records that use another name form.",
            ),
            (
                "unitRule",
                "status-confirmed",
                "None",
                "Check of the counting rules before the first internal release.",
            ),
            (
                "same1",
                "status-rejected",
                "The report describes the sent letter, the catalogue holds the draft. Same text, two carriers.",
                "None",
            ),
            (
                "unit1",
                "status-confirmed",
                "None",
                "Check of the holding records before the first internal release.",
            ),
        },
    ),
    (
        12,
        "Which claims name with fb:byRule a rule that is not confirmed?",
        """SELECT ?claim ?rule WHERE {
             ?claim fb:byRule ?rule . ?rule fb:status ?status . FILTER (?status != fbv:status-confirmed) }""",
        {
            ("r-miniature", "nameRule"),
            ("r-work", "nameRule"),
            ("st-depicted", "nameRule"),
            ("st-register", "nameRule"),
            ("reach1", "nameRule"),
            ("reach2", "nameRule"),
        },
    ),
    (
        13,
        "Which records hold material of the Stadtarchiv Musterstadt according to the captured holder text?",
        """SELECT ?record ?source ?holder WHERE {
             ?record a fb:Record ; fb:inSource ?source ; fb:holderText ?holder .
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
             ?d a fb:Dating ; fb:ofRecord ?record .
             OPTIONAL { ?d fb:earliest ?earliest } OPTIONAL { ?d fb:latest ?latest }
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
             ?r a fb:Reconciliation ; fb:entity ?entity ; fb:candidate ?candidate ; fb:assertedBy ?asserter .
             { SELECT ?r (IF(COUNT(?any) > 1, "open", "match") AS ?state) WHERE { ?r fb:candidate ?any } GROUP BY ?r } }""",
        {
            ("mustermund", "p-100", "open", "asserter-survey"),
            ("mustermund", "p-200", "open", "asserter-survey"),
            ("carl", "p-300", "match", "asserter-source"),
            ("anna", "p-400", "match", "asserter-survey"),
        },
    ),
    (
        16,
        "Which records in different sources are claimed to describe the same unit of description, with which status?",
        """SELECT ?a ?sourceA ?b ?sourceB ?status WHERE {
             ?s a fb:SameUnit ; fb:links ?a, ?b ; fb:status ?status . FILTER (STR(?a) < STR(?b))
             ?a fb:inSource ?sourceA . ?b fb:inSource ?sourceB }""",
        {("r-estate", "catalogue", "r-estate-ed", "edition", "status-confirmed")},
    ),
    (
        17,
        "Which records pass on the entry of a record in another source, and are therefore no independent witnesses?",
        """SELECT ?copy ?copySource ?original ?originalSource ?status WHERE {
             ?c a fb:CopyOf ; fb:copy ?copy ; fb:original ?original ; fb:status ?status .
             ?copy fb:inSource ?copySource . ?original fb:inSource ?originalSource }""",
        {("r-estate-portal", "portal", "r-estate", "catalogue", "status-proposal")},
    ),
    (
        18,
        "For a claim, which readings does it rest on, by which agent, with which question and answer?",
        """SELECT ?claim ?reading ?agent ?question ?answer WHERE {
             ?claim fb:basedOn ?reading .
             ?reading fb:producedBy ?agent ; fb:question ?question ; fb:answer ?answer }""",
        {
            (
                "rec-mustermund",
                "reading-mustermund",
                "agent",
                "Which entries of the authority file may denote the person under the register heading of this record?",
                "Two entries fit the heading 'Mustermund, Herzog', p-100 and p-200. The record gives nothing that decides between them.",
            ),
            (
                "st-match",
                "reading-dataset",
                "agent",
                "Does this record name a person of the case, directly or through a work about the person? Quote the words.",
                "It names the Vita Mustermundi, a work about Duke Mustermund. Only the name agrees.",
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
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
