# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib"]
# ///
"""Run the competency questions of knowledge/specification.md over the test fixture.

Data flow: each question is a SPARQL query in model/questions/qNN.rq, which a case can run over its own graph. A
query names no node of a case. Where a question asks about one person, holding or record, the query names it as a
parameter variable, and this check binds that variable to a node of the fixture. model/core.ttl and
tests/fixtures/example.ttl are parsed into one graph, each query runs once per binding, and its rows, shortened to
local names, are compared with the expected rows kept here, so a query file shows no content of the fixture. No
inference runs, so every query names the classes the example states or follows rdfs:subClassOf in the model.

Every class and property the model declares must be touched by a question, named in its query, or by a
user story, named in the section on epics and user stories of knowledge/specification.md, so that no term
stands in the model without a use that motivates it.

Usage: python tests/check_questions.py. The exit code is 0 only if every query file has expected rows, every
question returns exactly its expected rows and every term is touched.
"""

import re
import sys
from pathlib import Path

import rdflib
from rdflib import RDF, RDFS, Graph, Namespace, URIRef
from rdflib.term import Node

# Times keep their written form, so a decision time reads as written, with Z.
rdflib.NORMALIZE_LITERALS = False

ROOT = Path(__file__).resolve().parent.parent
MODEL_FILE = "model/core.ttl"
FILES = (MODEL_FILE, "tests/fixtures/example.ttl")
QUERIES = ROOT / "model" / "questions"
SPECIFICATION = ROOT / "knowledge" / "specification.md"
STORIES = "## Epics and user stories"
OWN = "https://example.org/findbuch/"
EXAMPLE_IRI = "https://example.org/"
EX = Namespace("https://example.org/case/")
CC_BY_NC_SA = "https://creativecommons.org/licenses/by-nc-sa/4.0/"
DCT_EXTENT = "http://purl.org/dc/terms/extent"
NAME_RULE = "Select every record whose subject heading is the controlled term for Duke Mustermund."
READ_ALL = "Take every entry of the source, read page by page."
SNAP = "sha256:0000 (invented)"
FROZEN = "2026-01-25T12:00:00Z"
REGISTER_QUESTION = "Which entries of the authority file may denote the person under the register heading of this record?"
REGISTER_ANSWER = (
    "Two entries fit the heading 'Mustermund, Herzog', p-100 and p-200. "
    "The record gives nothing that decides between them."
)
PARSE_ANSWER = (
    "Split the exported entries md0001 and /werk/0001 at their field labels "
    "into identifier, description and date."
)

# Bindings of the parameter variables of a question, one query run per binding. A question without an entry
# here takes no parameter.
BINDINGS: dict[int, list[dict[str, Node]]] = {
    1: [{"person": EX.mustermund}],
    2: [{"holding": EX["r-estate"]}],
    3: [{"record": EX["r-estate"]}, {"record": EX["r-letter-portal"]}],
    4: [{"record": EX["r-estate"]}, {"record": EX["r-estate-ed"]}],
    13: [{"holder": EX.archive}],
}

# Expected rows per question. IRIs of the example namespaces appear as local names, other IRIs in full,
# unbound cells as "None".
EXPECTED: dict[int, set[tuple[str, ...]]] = {
    1: {
        (
            "r-miniature",
            "role-depicted",
            "imageDb",
            "p6",
            "assertingParty-cataloguer",
            "status-proposal",
        ),
        (
            "r-work",
            "role-author",
            "workIndex",
            "p7",
            "assertingParty-editor",
            "status-rejected",
        ),
        (
            "r-work",
            "role-subject",
            "workIndex",
            "p7",
            "assertingParty-editor",
            "status-proposal",
        ),
        (
            "r-work",
            "role-mentioned",
            "workIndex",
            "p7",
            "assertingParty-editor",
            "status-proposal",
        ),
        ("r-dataset", "role-mentioned", "dataRepo", "p8", "None", "status-proposal"),
    },
    2: {
        (
            "r-draft",
            "level-piece",
            "objectKind-letter",
            "selectionState-selected",
            "None",
        ),
        ("r-cv", "level-piece", "objectKind-cv", "selectionState-selected", "None"),
        (
            "r-copy",
            "level-piece",
            "objectKind-letter",
            "selectionState-selected",
            "None",
        ),
        (
            "r-letter-cat",
            "level-piece",
            "objectKind-letter",
            "selectionState-selected",
            "None",
        ),
        (
            "r-clipping",
            "level-piece",
            "objectKind-clipping",
            "selectionState-considered",
            "gesperrt",
        ),
    },
    3: {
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
    4: {
        ("r-estate", "53", "unit-pieces", DCT_EXTENT, "53 Schreiben", "None", "None"),
        (
            "r-estate-ed",
            "20",
            "unit-pieces",
            "quote",
            "etwa 20 Briefe von Carl Muster",
            "precision-approximate",
            "letters of Carl Muster",
        ),
    },
    5: {
        ("portal", "anna", "gapKind-noResult", "None", "None", "Beispiel, Anna"),
        ("imageDb", "anna", "gapKind-notChecked", "None", "None", "None"),
        (
            "imageDb",
            "mustermund",
            "gapKind-notChecked",
            "None",
            "records after md0900, which the database did not serve",
            "None",
        ),
        (
            "catalogue",
            "objectKind-letter",
            "gapKind-absenceStated",
            "None",
            "None",
            "None",
        ),
        ("workIndex", "formList", "gapKind-notChecked", "None", "None", "None"),
        (
            "catalogue",
            "contentKind-facsimile",
            "gapKind-noResult",
            "r-cv",
            "None",
            "Looked for an image link on the catalogue page of 2/2.",
        ),
        ("parish", "None", "gapKind-notChecked", "None", "None", "None"),
    },
    6: {
        ("linkKind-sameThing", "r-draft", "r-report", "status-rejected"),
        ("linkKind-sameText", "r-draft", "r-report", "status-proposal"),
        ("linkKind-sameThing", "r-letter-cat", "r-letter-ed", "status-confirmed"),
        ("linkKind-sameThing", "r-letter-cat", "r-letter-portal", "status-confirmed"),
        ("linkKind-sameThing", "r-letter-ed", "r-letter-portal", "status-confirmed"),
        ("linkKind-sameThing", "r-estate", "r-estate-ed", "status-confirmed"),
    },
    7: {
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
            "None",
        ),
        (
            "r-draft",
            "volume2.xml",
            "form-mets",
            "contentKind-facsimile",
            "portion-containing",
            "None",
        ),
    },
    8: {
        ("imageDb", "nameRule", "None", "None", "None", "211000", "242"),
        ("imageDb", "unitRule", "None", "None", "None", "211000", "242"),
        ("workIndex", "nameRule", "None", "register of persons", "None", "None", "12"),
        ("catalogue", "readAll", "r-estate", "None", "level-piece", "55", "54"),
        ("report", "readAll", "None", "None", "None", "None", "1"),
        ("edition", "readAll", "None", "None", "level-piece", "None", "3"),
        ("dataRepo", "nameRule", "None", "None", "None", "None", "1"),
        ("portal", "nameRule", "None", "None", "None", "None", "2"),
    },
    9: {
        ("r-work", "mustermund", "role-subject", "status-proposal"),
        ("r-work", "mustermund", "role-mentioned", "status-proposal"),
    },
    10: {("r-dataset", "mustermund", "basis-text")},
    11: {
        (
            "same2",
            "2026-01-20T14:00:00Z",
            "status-confirmed",
            "None",
            "All three describe letter 17 of the estate.",
        ),
        (
            "nameRule",
            "2026-01-20T09:00:00Z",
            "status-doubted",
            "None",
            "The rule misses records that use another name form.",
        ),
        (
            "unitRule",
            "2026-01-20T09:30:00Z",
            "status-confirmed",
            "None",
            "Both rules read what the sources give correctly.",
        ),
        (
            "dateRule",
            "2026-01-20T09:30:00Z",
            "status-confirmed",
            "None",
            "Both rules read what the sources give correctly.",
        ),
        (
            "same1",
            "2026-01-21T09:00:00Z",
            "status-rejected",
            "Do the report and the catalogue describe the same physical letter?",
            "The report describes the sent letter, the catalogue holds the draft. Same text, two carriers.",
        ),
        (
            "unit1",
            "2026-01-21T10:30:00Z",
            "status-confirmed",
            "None",
            "The edition describes the estate the catalogue lists as NL 12.",
        ),
        (
            "st-register-author",
            "2026-01-22T08:00:00Z",
            "status-rejected",
            "None",
            "The admonition is addressed to the duke and was not written by him.",
        ),
    },
    12: {
        *(
            (entry, "nameRule", NAME_RULE)
            for entry in (
                "r-miniature",
                "r-work",
                "st-depicted",
                "st-register-author",
                "st-register-subject",
                "st-register-mentioned",
                "reach1",
                "reach2",
                "reach-data",
                "reach-portal",
            )
        ),
        *(
            (entry, "readAll", READ_ALL)
            for entry in ("reach3", "reach-report", "reach-edition")
        ),
    },
    13: {
        ("r-estate", "catalogue", "Stadtarchiv Musterstadt"),
        ("r-draft", "catalogue", "None"),
        ("r-cv", "catalogue", "None"),
        ("r-copy", "catalogue", "None"),
        ("r-clipping", "catalogue", "None"),
        ("r-letter-cat", "catalogue", "None"),
        ("r-letter-portal", "portal", "Stadtarchiv Musterstadt, NL 12"),
        ("r-estate-portal", "portal", "Stadtarchiv Musterstadt"),
    },
    14: {
        ("1890", "1900", "r-estate", "None", "None"),
        ("1890", "1900", "r-report", "None", "None"),
        ("1890", "1900", "r-draft", "None", "None"),
        ("1890", "1900", "r-copy", "None", "true"),
        ("None", "1900", "r-estate", "None", "None"),
        ("None", "1900", "r-report", "None", "None"),
        ("None", "1900", "r-draft", "None", "None"),
        ("None", "1900", "r-copy", "None", "true"),
        ("None", "1900", "r-clipping", "None", "None"),
        ("None", "1900", "r-cv", "precision-uncertain", "None"),
        ("None", "1900", "r-work", "precision-approximate", "None"),
    },
    15: {
        ("mustermund", "p-100", "matchKind-same", "status-proposal", "asserter-survey"),
        ("mustermund", "p-200", "matchKind-same", "status-proposal", "asserter-survey"),
        ("carl", "p-300", "matchKind-same", "status-proposal", "asserter-source"),
        ("anna", "p-400", "matchKind-same", "status-proposal", "asserter-survey"),
        ("archive", "b-500", "matchKind-partOf", "status-proposal", "asserter-survey"),
    },
    16: {("r-letter-portal", "portal", "r-estate", "catalogue", "status-proposal")},
    17: {("r-estate-portal", "portal", "r-estate", "catalogue", "status-proposal")},
    18: {
        *(
            (
                reconciliation,
                "reading-mustermund",
                "agent",
                REGISTER_QUESTION,
                REGISTER_ANSWER,
                "None",
            )
            for reconciliation in ("rec-mustermund-100", "rec-mustermund-200")
        ),
        (
            "st-match",
            "reading-dataset",
            "agent",
            "Does this record name a person of the case, directly or through a work about the person? Quote the words.",
            "It names the Vita Mustermundi, a work about Duke Mustermund. Only the name agrees.",
            "None",
        ),
        *(
            (record, "reading-parse", "parser", "None", PARSE_ANSWER, "None")
            for record in ("r-miniature", "r-work")
        ),
    },
    19: {
        (
            "q-stated",
            "outcome-doubts",
            "Does the stated quantity agree with the records the catalogue lists under the estate?",
            "The catalogue lists 55 records under the estate, two more than the 53 writings its summary states.",
        ),
    },
    20: {
        (
            "snap",
            SNAP,
            FROZEN,
            "agent",
            "LLMAgent",
            "example-model-1",
            "sha256:5555 (invented)",
            "None",
        ),
        (
            "snap",
            SNAP,
            FROZEN,
            "parser",
            "RuleProgram",
            "None",
            "sha256:6666 (invented)",
            "None",
        ),
        (
            "snap",
            SNAP,
            FROZEN,
            "expert",
            "PersonProducer",
            "None",
            "None",
            "Archivist, Stadtarchiv Musterstadt",
        ),
    },
    21: {
        (
            "r-letter-portal",
            "holderShelfmark",
            "shelfmark of the holder",
            "NL 12, 2/17",
        ),
        ("r-estate", "levelText", "level as the source words it", "Nachlass"),
    },
    22: {("parish", "sourceKind-placeholder")},
    23: {("d-work", "status-confirmedByRule", "dateRule")},
}


def _cell(value: object) -> str:
    """Shorten an IRI of the example namespaces to its local name. Other IRIs and literals stay as text."""
    text = str(value)
    if isinstance(value, URIRef) and text.startswith(EXAMPLE_IRI):
        return text.rsplit("#", 1)[-1].rsplit("/", 1)[-1]
    return text


def _question(query: str) -> str:
    """Return the question from the first comment line of a query file."""
    first = query.splitlines()[0]
    return first.split(". ", 1)[1] if ". " in first else first


def _queries() -> dict[int, str]:
    return {
        int(path.stem.removeprefix("q")): path.read_text(encoding="utf-8")
        for path in sorted(QUERIES.glob("q*.rq"))
    }


def main() -> int:
    graph = Graph()
    for name in FILES:
        graph.parse(ROOT / name)
    queries = _queries()
    failed = 0
    for number in sorted(queries.keys() | EXPECTED.keys()):
        if number not in queries or number not in EXPECTED:
            failed += 1
            print(
                f"FAILED   {number:>2}. a query file or its expected rows are missing"
            )
            continue
        query = queries[number]
        rows = {
            tuple(_cell(cell) for cell in row)
            for bindings in BINDINGS.get(number, [{}])
            for row in graph.query(query, initBindings=bindings)
        }
        expected = EXPECTED[number]
        ok = rows == expected
        failed += not ok
        print(f"{'answered' if ok else 'FAILED  '} {number:>2}. {_question(query)}")
        if not ok:
            print("   missing:", sorted(expected - rows))
            print("   unexpected:", sorted(rows - expected))
    print(f"questions answered {len(EXPECTED) - failed} of {len(EXPECTED)}")
    untouched = _untouched(queries)
    return 1 if failed or untouched else 0


def _untouched(queries: dict[int, str]) -> int:
    """Print and count the classes and properties that no question and no user story names."""
    model = Graph()
    model.parse(ROOT / MODEL_FILE)
    spec = SPECIFICATION.read_text(encoding="utf-8")
    text = " ".join(queries.values()) + spec[spec.index(STORIES) :]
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
