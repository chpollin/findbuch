"""Run the competency questions of schema/requirements.md as queries over the worked example."""

import sys
from pathlib import Path

from rdflib import Graph

ROOT = Path(__file__).resolve().parent.parent
FILES = ("schema/core.ttl", "schema/holdings.ttl", "schema/relations.ttl", "example/example.ttl")
PREFIXES = """
PREFIX fb: <https://example.org/findbuch/core#>
PREFIX fbh: <https://example.org/findbuch/holdings#>
PREFIX fbr: <https://example.org/findbuch/relations#>
PREFIX fbv: <https://example.org/findbuch/vocab#>
PREFIX cv: <https://example.org/findbuch/example/vocab#>
PREFIX ex: <https://example.org/findbuch/example/>
"""

# Number, question, query, expected rows as local names.
QUESTIONS = [
    (
        1,
        "Which records concern Duke Leopold, in which meaning, in which source, at which place?",
        """SELECT ?record ?meaning ?source ?place WHERE {
             ?s a fbr:Statement ; fbr:concerns ex:leopold ; fb:ofRecord ?record ; fbr:meaning ?meaning ; fb:evidence ?place .
             ?record fb:inSource ?source }""",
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
        "Which records does the catalogue place under the estate, at which level, of which kind?",
        """SELECT ?record ?level ?kind WHERE {
             ?record fb:within ex:r-estate ; fbh:level ?level ; fb:objectKind ?kind }""",
        {
            ("r-draft", "level-piece", "kind-letter"),
            ("r-cv", "level-piece", "kind-cv"),
            ("r-letter-cat", "level-piece", "kind-letter"),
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
        "Which quantities are given for the estate, in which unit, asserted by whom?",
        """SELECT ?value ?unit ?asserter WHERE {
             ?q a fb:Quantity ; fb:ofRecord ex:r-estate ; fb:value ?value ; fb:countingUnit ?unit ; fb:assertedBy ?asserter }""",
        {
            ("53.0", "unit-pieces", "asserter-source"),
            ("55.0", "unit-records", "asserter-survey"),
            ("110.0", "unit-sheets", "asserter-survey"),
        },
    ),
    (
        5,
        "For Anna Beispiel and for letters: which sources were not checked, searched without result, or state an absence?",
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
        "Which records are proposed or confirmed to be about the same item?",
        """SELECT ?a ?b ?status WHERE {
             ?s a fb:SameItem ; fb:links ?a, ?b ; fb:status ?status . FILTER (STR(?a) < STR(?b)) }""",
        {
            ("r-draft", "r-report", "status-proposal"),
            ("r-letter-cat", "r-letter-ed", "status-confirmed"),
        },
    ),
    (
        7,
        "Which records have a representation, in which form, content, extent and rights?",
        """SELECT ?record ?form ?content ?extent ?rights WHERE {
             ?r a fb:Representation ; fb:ofRecord ?record ; fb:form ?form ; fb:contentKind ?content ;
                fb:extent ?extent ; fb:rights ?rights }""",
        {
            ("r-letter-cat", "form-iiif", "content-facsimile", "extent-whole", ""),
            ("r-letter-ed", "form-text", "content-transcription", "extent-whole", "rights-notStated"),
            ("r-draft", "form-mets", "content-facsimile", "extent-containing", "rights-notStated"),
        },
    ),
    (
        8,
        "How much of each source did the survey take, and where is the total not measured?",
        """SELECT ?source ?state ?population ?selected WHERE {
             ?r a fb:Reach ; fb:inSource ?source ; fb:populationState ?state ; fb:selected ?selected .
             OPTIONAL { ?r fb:population ?population } }""",
        {
            ("imageDb", "population-measured", "211000", "242"),
            ("workIndex", "population-notMeasured", "None", "12"),
        },
    ),
    (
        9,
        "Which statements have an undecided meaning, with which candidates?",
        """SELECT ?record ?meaning WHERE {
             ?s a fbr:Statement ; fbr:meaningDecided false ; fb:ofRecord ?record ; fbr:meaning ?meaning }""",
        {("r-work", "meaning-author"), ("r-work", "meaning-subject"), ("r-work", "meaning-mentioned")},
    ),
    (
        10,
        "Which statements did the survey conclude from a name match alone?",
        """SELECT ?record ?concerns WHERE {
             ?s a fbr:Statement ; fb:assertedBy fbv:asserter-survey ; fbr:linkControl fbv:link-nameMatch ;
                fb:ofRecord ?record ; fbr:concerns ?concerns }""",
        {("r-dataset", "leopold")},
    ),
    (
        11,
        "Which claims has a person confirmed, and for what purpose?",
        """SELECT ?claim ?purpose WHERE {
             ?d a fb:Decision ; fb:decides ?claim ; fb:verdict fbv:status-confirmed ; fb:purpose ?purpose ;
                fb:producedBy ?p . ?p a fb:PersonProducer }""",
        {("same2", "Sample check for the first internal release.")},
    ),
    (
        12,
        "Which claims were produced under a rule that is not confirmed?",
        """SELECT ?claim ?rule WHERE {
             ?claim fb:byRule ?rule . ?rule fb:status ?status . FILTER (?status != fbv:status-confirmed) }""",
        {("st-depicted", "nameRule"), ("reach1", "nameRule"), ("reach2", "nameRule")},
    ),
]


def local(value) -> str:
    """Shorten an IRI to its local name. Foreign IRIs outside the example become empty."""
    text = str(value)
    if text.startswith("https://example.org/findbuch/"):
        return text.rsplit("#", 1)[-1].rsplit("/", 1)[-1]
    return "" if text.startswith("http") else text


def main() -> int:
    graph = Graph()
    for name in FILES:
        graph.parse(ROOT / name)
    failed = 0
    for number, question, query, expected in QUESTIONS:
        rows = {tuple(local(cell) for cell in row) for row in graph.query(PREFIXES + query)}
        ok = rows == expected
        failed += not ok
        print(f"{'answered' if ok else 'FAILED  '} {number:>2}. {question}")
        if not ok:
            print("   missing:", sorted(expected - rows))
            print("   unexpected:", sorted(rows - expected))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
