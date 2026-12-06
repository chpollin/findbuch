# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib==7.6.0"]
# ///
"""Run the competency questions of knowledge/specification.md over the test fixture.

Data flow: each question is a SPARQL query in model/questions/qNN.rq, which a case can run over its own graph. A
query names no node of a case. Where a question asks about one person, holding, record or period, the query names
it as a parameter variable and declares it in its header with a line "# Parameter ?name: ...", and a query without
parameters says "# Parameters: none.". This check binds each parameter to a value of the fixture with
initBindings. model/core.ttl and tests/fixtures/example.ttl are parsed into one graph, each query runs once per
binding, and the rows of each run are compared with the expected rows kept here, as a multiset, so that a duplicate
row counts. A query file therefore shows no content of the fixture. No inference runs, so every query names the
classes the example states or follows rdfs:subClassOf in the model.

A misnamed binding is silently ignored by SPARQL and returns unfiltered rows. So every bound variable must be
declared in the header and occur in the query, every declared parameter must be bound by some run, and every
bound run must return other rows than the same query run unbound.

Cells keep what tells values apart. An IRI is written with the prefix the graph binds, or in full in angle brackets
where none is bound. A literal is written with its language tag or datatype, a plain string as its text, an unbound
cell as "None".

Every class and property the model declares must be touched by a question, named in its query, or by a
user story, named in the section on epics and user stories of knowledge/specification.md, so that no term
stands in the model without a use that motivates it.

Usage: python tests/check_questions.py. The exit code is 0 only if every query file has expected rows, every
question returns exactly its expected rows in every run, every binding passes the checks above and every term is
touched.
"""

import re
import sys
from collections import Counter
from pathlib import Path

import rdflib
from rdflib import RDF, RDFS, Graph, Literal, Namespace, URIRef
from rdflib.namespace import NamespaceManager
from rdflib.term import Node

# Times keep their written form, so a decision time reads as written, with Z.
rdflib.NORMALIZE_LITERALS = False

ROOT = Path(__file__).resolve().parent.parent
MODEL_FILE = ROOT / "model/core.ttl"
EXAMPLE_FILE = ROOT / "tests/fixtures/example.ttl"
QUERIES = ROOT / "model" / "questions"
SPECIFICATION = ROOT / "knowledge" / "specification.md"
STORIES = "## Epics and user stories"
OWN = "https://chpollin.github.io/findbuch#"
EX = Namespace("https://example.org/case/")
PARAMETER = re.compile(r"^# Parameter \?(\w+):", re.MULTILINE)
NO_PARAMETERS = "# Parameters: none."

# Bindings of the parameter variables of a question, one query run per binding. A question without an entry
# here takes no parameter and runs once.
BINDINGS: dict[int, list[dict[str, Node]]] = {
    1: [{"person": EX.mustermund}],
    2: [{"holding": EX["r-estate"]}],
    3: [{"record": EX["r-estate"]}, {"record": EX["r-letter-portal"]}],
    4: [{"record": EX["r-estate"]}, {"record": EX["r-estate-ed"]}],
    13: [{"holder": EX.archive}],
    14: [{"from": Literal(1890), "to": Literal(1900)}, {"to": Literal(1900)}],
}

# Expected rows per question, one list per run in the order of BINDINGS, compared as a multiset.
EXPECTED: dict[int, list[list[tuple[str, ...]]]] = {
    1: [
        [
            (
                "ex:r-dataset",
                "ex:role-mentioned",
                "ex:dataRepo",
                "ex:p8",
                "None",
                "findbuch:status-proposal",
            ),
            (
                "ex:r-miniature",
                "ex:role-depicted",
                "ex:imageDb",
                "ex:p6",
                "ex:assertingParty-cataloguer",
                "findbuch:status-proposal",
            ),
            (
                "ex:r-work",
                "ex:role-author",
                "ex:workIndex",
                "ex:p7",
                "ex:assertingParty-editor",
                "findbuch:status-rejected",
            ),
            (
                "ex:r-work",
                "ex:role-mentioned",
                "ex:workIndex",
                "ex:p7",
                "ex:assertingParty-editor",
                "findbuch:status-proposal",
            ),
            (
                "ex:r-work",
                "findbuch:role-subject",
                "ex:workIndex",
                "ex:p7",
                "ex:assertingParty-editor",
                "findbuch:status-proposal",
            ),
        ],
    ],
    2: [
        [
            (
                "ex:r-clipping",
                "findbuch:level-piece",
                "ex:objectKind-clipping",
                "findbuch:selectionState-considered",
                "gesperrt",
            ),
            (
                "ex:r-copy",
                "findbuch:level-piece",
                "ex:objectKind-letter",
                "findbuch:selectionState-selected",
                "None",
            ),
            (
                "ex:r-cv",
                "findbuch:level-piece",
                "ex:objectKind-cv",
                "findbuch:selectionState-selected",
                "None",
            ),
            (
                "ex:r-draft",
                "findbuch:level-piece",
                "ex:objectKind-letter",
                "findbuch:selectionState-selected",
                "None",
            ),
            (
                "ex:r-letter-cat",
                "findbuch:level-piece",
                "ex:objectKind-letter",
                "findbuch:selectionState-selected",
                "None",
            ),
        ],
    ],
    3: [
        [
            (
                "ex:r-estate",
                "ex:catalogue",
                "findbuch:sourceKind-findingAid",
                "S. 3, Zusammenfassung",
                "2026-01-08^^xsd:date",
                "sha256:1111 (invented)",
                "<https://example.org/catalogue/nl12>",
            ),
        ],
        [
            (
                "ex:r-letter-portal",
                "ex:portal",
                "findbuch:sourceKind-aggregator",
                "Objekt 0410, Felder Beschreibung und Digitalisat",
                "2026-01-10^^xsd:date",
                "None",
                "<https://example.org/portal/object/0410>",
            ),
        ],
    ],
    4: [
        [
            (
                "ex:r-estate",
                "53^^xsd:integer",
                "findbuch:unit-pieces",
                "dcterms:extent",
                "53 Schreiben",
                "None",
                "None",
            ),
        ],
        [
            (
                "ex:r-estate-ed",
                "20^^xsd:integer",
                "findbuch:unit-pieces",
                "findbuch:quote",
                "etwa 20 Briefe von Carl Muster",
                "findbuch:precision-approximate",
                "letters of Carl Muster",
            ),
        ],
    ],
    5: [
        [
            (
                "ex:catalogue",
                "ex:objectKind-letter",
                "findbuch:gapKind-absenceStated",
                "None",
                "None",
                "None",
            ),
            (
                "ex:catalogue",
                "findbuch:contentKind-facsimile",
                "findbuch:gapKind-noResult",
                "ex:r-cv",
                "None",
                "None",
            ),
            (
                "ex:imageDb",
                "ex:anna",
                "findbuch:gapKind-notChecked",
                "None",
                "None",
                "None",
            ),
            (
                "ex:imageDb",
                "ex:mustermund",
                "findbuch:gapKind-notChecked",
                "None",
                "records after md0900, which the database did not serve",
                "None",
            ),
            (
                "ex:parish",
                "None",
                "findbuch:gapKind-notChecked",
                "None",
                "None",
                "None",
            ),
            (
                "ex:portal",
                "ex:anna",
                "findbuch:gapKind-noResult",
                "None",
                "None",
                "Beispiel, Anna",
            ),
            (
                "ex:workIndex",
                "findbuch:formList",
                "findbuch:gapKind-notChecked",
                "None",
                "None",
                "None",
            ),
        ],
    ],
    6: [
        [
            (
                "findbuch:linkKind-sameText",
                "ex:r-draft",
                "ex:r-report",
                "findbuch:status-proposal",
            ),
            (
                "findbuch:linkKind-sameThing",
                "ex:r-draft",
                "ex:r-report",
                "findbuch:status-rejected",
            ),
            (
                "findbuch:linkKind-sameThing",
                "ex:r-estate",
                "ex:r-estate-ed",
                "findbuch:status-confirmed",
            ),
            (
                "findbuch:linkKind-sameThing",
                "ex:r-letter-cat",
                "ex:r-letter-ed",
                "findbuch:status-confirmed",
            ),
            (
                "findbuch:linkKind-sameThing",
                "ex:r-letter-cat",
                "ex:r-letter-portal",
                "findbuch:status-confirmed",
            ),
            (
                "findbuch:linkKind-sameThing",
                "ex:r-letter-ed",
                "ex:r-letter-portal",
                "findbuch:status-confirmed",
            ),
        ],
    ],
    7: [
        [
            (
                "ex:r-draft",
                "<https://example.org/mets/volume2.xml>",
                "findbuch:form-mets",
                "findbuch:contentKind-facsimile",
                "findbuch:portion-containing",
                "None",
            ),
            (
                "ex:r-letter-cat",
                "<https://example.org/iiif/letter17/manifest>",
                "findbuch:form-iiif",
                "findbuch:contentKind-facsimile",
                "findbuch:portion-whole",
                "<https://creativecommons.org/licenses/by-nc-sa/4.0/>",
            ),
            (
                "ex:r-letter-ed",
                "<https://example.org/edition/letter17.xml>",
                "findbuch:form-text",
                "findbuch:contentKind-transcription",
                "findbuch:portion-whole",
                "None",
            ),
        ],
    ],
    8: [
        [
            (
                "ex:catalogue",
                "ex:readAll",
                "ex:r-estate",
                "None",
                "findbuch:level-piece",
                "55^^xsd:integer",
                "54^^xsd:integer",
            ),
            (
                "ex:dataRepo",
                "ex:nameRule",
                "None",
                "None",
                "None",
                "None",
                "1^^xsd:integer",
            ),
            (
                "ex:edition",
                "ex:readAll",
                "None",
                "None",
                "findbuch:level-piece",
                "None",
                "4^^xsd:integer",
            ),
            (
                "ex:imageDb",
                "ex:nameRule",
                "None",
                "None",
                "None",
                "211000^^xsd:integer",
                "242^^xsd:integer",
            ),
            (
                "ex:imageDb",
                "ex:unitRule",
                "None",
                "None",
                "None",
                "211000^^xsd:integer",
                "242^^xsd:integer",
            ),
            (
                "ex:portal",
                "ex:nameRule",
                "None",
                "None",
                "None",
                "None",
                "2^^xsd:integer",
            ),
            (
                "ex:report",
                "ex:readAll",
                "None",
                "None",
                "None",
                "None",
                "1^^xsd:integer",
            ),
            (
                "ex:workIndex",
                "ex:nameRule",
                "None",
                "register of persons",
                "None",
                "None",
                "12^^xsd:integer",
            ),
        ],
    ],
    9: [
        [
            (
                "ex:r-work",
                "ex:mustermund",
                "ex:role-mentioned",
                "findbuch:status-proposal",
            ),
            (
                "ex:r-work",
                "ex:mustermund",
                "findbuch:role-subject",
                "findbuch:status-proposal",
            ),
        ],
    ],
    10: [
        [
            ("ex:r-dataset", "ex:mustermund", "findbuch:basis-text"),
        ],
    ],
    11: [
        [
            (
                "ex:dateRule",
                "2026-01-20T09:30:00Z^^xsd:dateTime",
                "findbuch:status-confirmed",
                "None",
                "Both rules read what the sources give correctly.",
            ),
            (
                "ex:nameRule",
                "2026-01-20T09:00:00Z^^xsd:dateTime",
                "findbuch:status-doubted",
                "None",
                "The rule misses records that use another name form.",
            ),
            (
                "ex:same1",
                "2026-01-21T09:00:00Z^^xsd:dateTime",
                "findbuch:status-rejected",
                "Do the report and the catalogue describe the same physical letter?",
                "The report describes the sent letter, the catalogue holds the draft. Same text, two carriers.",
            ),
            (
                "ex:same2",
                "2026-01-20T14:00:00Z^^xsd:dateTime",
                "findbuch:status-confirmed",
                "None",
                "All three describe letter 17 of the estate.",
            ),
            (
                "ex:st-register-author",
                "2026-01-22T08:00:00Z^^xsd:dateTime",
                "findbuch:status-rejected",
                "None",
                "The admonition is addressed to the duke and was not written by him.",
            ),
            (
                "ex:unit1",
                "2026-01-21T10:30:00Z^^xsd:dateTime",
                "findbuch:status-confirmed",
                "None",
                "The edition describes the estate the catalogue lists as NL 12.",
            ),
            (
                "ex:unitRule",
                "2026-01-20T09:30:00Z^^xsd:dateTime",
                "findbuch:status-confirmed",
                "None",
                "Both rules read what the sources give correctly.",
            ),
        ],
    ],
    12: [
        [
            (
                "ex:r-miniature",
                "ex:nameRule",
                "Select every record whose subject heading is the controlled term for Duke Mustermund.",
            ),
            (
                "ex:r-work",
                "ex:nameRule",
                "Select every record whose subject heading is the controlled term for Duke Mustermund.",
            ),
            (
                "ex:reach-data",
                "ex:nameRule",
                "Select every record whose subject heading is the controlled term for Duke Mustermund.",
            ),
            (
                "ex:reach-edition",
                "ex:readAll",
                "Take every entry of the source, read page by page.",
            ),
            (
                "ex:reach-portal",
                "ex:nameRule",
                "Select every record whose subject heading is the controlled term for Duke Mustermund.",
            ),
            (
                "ex:reach-report",
                "ex:readAll",
                "Take every entry of the source, read page by page.",
            ),
            (
                "ex:reach1",
                "ex:nameRule",
                "Select every record whose subject heading is the controlled term for Duke Mustermund.",
            ),
            (
                "ex:reach2",
                "ex:nameRule",
                "Select every record whose subject heading is the controlled term for Duke Mustermund.",
            ),
            (
                "ex:reach3",
                "ex:readAll",
                "Take every entry of the source, read page by page.",
            ),
            (
                "ex:st-depicted",
                "ex:headingRule",
                "Connect a record with the person its index term or register heading names, in the role the source gives, and where it gives none, once in each role the case allows.",
            ),
            (
                "ex:st-register-author",
                "ex:headingRule",
                "Connect a record with the person its index term or register heading names, in the role the source gives, and where it gives none, once in each role the case allows.",
            ),
            (
                "ex:st-register-mentioned",
                "ex:headingRule",
                "Connect a record with the person its index term or register heading names, in the role the source gives, and where it gives none, once in each role the case allows.",
            ),
            (
                "ex:st-register-subject",
                "ex:headingRule",
                "Connect a record with the person its index term or register heading names, in the role the source gives, and where it gives none, once in each role the case allows.",
            ),
        ],
    ],
    13: [
        [
            ("ex:r-clipping", "ex:catalogue", "None"),
            ("ex:r-copy", "ex:catalogue", "None"),
            ("ex:r-cv", "ex:catalogue", "None"),
            ("ex:r-draft", "ex:catalogue", "None"),
            ("ex:r-estate", "ex:catalogue", "Stadtarchiv Musterstadt"),
            ("ex:r-estate-portal", "ex:portal", "Stadtarchiv Musterstadt"),
            ("ex:r-letter-cat", "ex:catalogue", "None"),
            ("ex:r-letter-portal", "ex:portal", "Stadtarchiv Musterstadt, NL 12"),
        ],
    ],
    14: [
        [
            ("ex:r-copy", "None", "true^^xsd:boolean"),
            ("ex:r-draft", "None", "None"),
            ("ex:r-estate", "None", "None"),
            ("ex:r-report", "None", "None"),
        ],
        [
            ("ex:r-clipping", "None", "None"),
            ("ex:r-copy", "None", "true^^xsd:boolean"),
            ("ex:r-cv", "findbuch:precision-uncertain", "None"),
            ("ex:r-draft", "None", "None"),
            ("ex:r-estate", "None", "None"),
            ("ex:r-report", "None", "None"),
            ("ex:r-work", "findbuch:precision-approximate", "None"),
        ],
    ],
    15: [
        [
            (
                "ex:anna",
                "auth:p-400",
                "findbuch:matchKind-same",
                "findbuch:status-proposal",
                "findbuch:asserter-survey",
            ),
            (
                "ex:archive",
                "auth:b-500",
                "findbuch:matchKind-partOf",
                "findbuch:status-proposal",
                "findbuch:asserter-survey",
            ),
            (
                "ex:carl",
                "auth:p-300",
                "findbuch:matchKind-same",
                "findbuch:status-proposal",
                "findbuch:asserter-source",
            ),
            (
                "ex:mustermund",
                "auth:p-100",
                "findbuch:matchKind-same",
                "findbuch:status-proposal",
                "findbuch:asserter-survey",
            ),
            (
                "ex:mustermund",
                "auth:p-200",
                "findbuch:matchKind-same",
                "findbuch:status-proposal",
                "findbuch:asserter-survey",
            ),
        ],
    ],
    16: [
        [
            (
                "ex:r-letter-portal",
                "ex:portal",
                "ex:r-estate",
                "ex:catalogue",
                "findbuch:status-proposal",
            ),
        ],
    ],
    17: [
        [
            (
                "ex:r-estate-portal",
                "ex:portal",
                "ex:r-estate",
                "ex:catalogue",
                "findbuch:status-proposal",
            ),
        ],
    ],
    18: [
        [
            (
                "ex:r-miniature",
                "ex:reading-parse",
                "ex:parser",
                "None",
                "Split the exported entries md0001 and /werk/0001 at their field labels into identifier, description and date.",
                "None",
            ),
            (
                "ex:r-work",
                "ex:reading-parse",
                "ex:parser",
                "None",
                "Split the exported entries md0001 and /werk/0001 at their field labels into identifier, description and date.",
                "None",
            ),
            (
                "ex:rec-mustermund-100",
                "ex:reading-mustermund",
                "ex:agent",
                "Which entries of the authority file may denote the person under the register heading of this record?",
                "Two entries fit the heading 'Mustermund, Herzog', p-100 and p-200. The record gives nothing that decides between them.",
                "None",
            ),
            (
                "ex:rec-mustermund-200",
                "ex:reading-mustermund",
                "ex:agent",
                "Which entries of the authority file may denote the person under the register heading of this record?",
                "Two entries fit the heading 'Mustermund, Herzog', p-100 and p-200. The record gives nothing that decides between them.",
                "None",
            ),
            (
                "ex:st-match",
                "ex:reading-dataset",
                "ex:agent",
                "Does this record name a person of the case, directly or through a work about the person? Quote the words.",
                "It names the Vita Mustermundi, a work about Duke Mustermund. Only the name agrees.",
                "None",
            ),
        ],
    ],
    19: [
        [
            (
                "ex:q-stated",
                "findbuch:outcome-doubts",
                "Does the stated quantity agree with the records the catalogue lists under the estate?",
                "The catalogue lists 55 records under the estate, two more than the 53 writings its summary states.",
            ),
        ],
    ],
    20: [
        [
            (
                "ex:snap",
                "sha256:0000 (invented)",
                "2026-01-25T12:00:00Z^^xsd:dateTime",
                "ex:agent",
                "findbuch:LLMAgent",
                "example-model-1",
                "sha256:5555 (invented)",
                "None",
            ),
            (
                "ex:snap",
                "sha256:0000 (invented)",
                "2026-01-25T12:00:00Z^^xsd:dateTime",
                "ex:expert",
                "findbuch:PersonProducer",
                "None",
                "None",
                "Archivist, Stadtarchiv Musterstadt",
            ),
            (
                "ex:snap",
                "sha256:0000 (invented)",
                "2026-01-25T12:00:00Z^^xsd:dateTime",
                "ex:parser",
                "findbuch:RuleProgram",
                "None",
                "sha256:6666 (invented)",
                "None",
            ),
        ],
    ],
    21: [
        [
            (
                "ex:r-estate",
                "ex:levelText",
                "level as the source words it@en",
                "Nachlass",
            ),
            (
                "ex:r-letter-portal",
                "ex:holderShelfmark",
                "shelfmark of the holder@en",
                "NL 12, 2/17",
            ),
        ],
    ],
    22: [
        [
            ("ex:parish", "findbuch:sourceKind-placeholder"),
        ],
    ],
    23: [
        [
            (
                "ex:d-work",
                "findbuch:status-confirmedByRule",
                "ex:dateRule",
                "ex:r-work",
                "findbuch:status-proposal",
            ),
        ],
    ],
}


def _cell(value: object, names: NamespaceManager) -> str:
    """Write a cell with its prefix, language tag or datatype, so that unlike values stay apart."""
    if value is None:
        return "None"
    if isinstance(value, URIRef):
        return value.n3(names)
    if isinstance(value, Literal):
        if value.language:
            return f"{value}@{value.language}"
        if value.datatype:
            return f"{value}^^{value.datatype.n3(names)}"
    return str(value)


def _rows(
    graph: Graph, query: str, bindings: dict[str, Node]
) -> Counter[tuple[str, ...]]:
    names = graph.namespace_manager
    return Counter(
        tuple(_cell(cell, names) for cell in row)
        for row in graph.query(query, initBindings=bindings)
    )


def _question(query: str) -> str:
    """Return the question from the first comment line of a query file."""
    first = query.splitlines()[0]
    return first.split(". ", 1)[1] if ". " in first else first


def _queries() -> dict[int, str]:
    return {
        int(path.stem.removeprefix("q")): path.read_text(encoding="utf-8")
        for path in sorted(QUERIES.glob("q*.rq"))
    }


def _binding_errors(query: str, runs: list[dict[str, Node]]) -> list[str]:
    """Check that the header declares exactly the bound parameters and that each occurs in the query."""
    declared = set(PARAMETER.findall(query))
    bound = {name for bindings in runs for name in bindings}
    body = "\n".join(line for line in query.splitlines() if not line.startswith("#"))
    errors = []
    if not declared and NO_PARAMETERS not in query:
        errors.append(
            "the header declares no parameters and does not say that it takes none"
        )
    for name in sorted(bound - declared):
        errors.append(f"?{name} is bound but not declared in the header")
    for name in sorted(declared - bound):
        errors.append(f"?{name} is declared but never bound by this check")
    for name in sorted(bound):
        if not re.search(rf"\?{name}\b", body):
            errors.append(f"?{name} is bound but does not occur in the query")
    return errors


def _check(graph: Graph, number: int, query: str) -> list[str]:
    """Run one question per binding and return what fails."""
    runs = BINDINGS.get(number, [{}])
    errors = _binding_errors(query, [run for run in runs if run])
    unbound = _rows(graph, query, {}) if BINDINGS.get(number) else None
    for bindings, expected in zip(runs, EXPECTED[number], strict=True):
        rows = _rows(graph, query, bindings)
        label = ", ".join(
            f"?{k}={_cell(v, graph.namespace_manager)}" for k, v in bindings.items()
        )
        if unbound is not None and rows == unbound:
            errors.append(
                f"the run with {label} returns the same rows as the unbound run"
            )
        want = Counter(expected)
        if rows != want:
            errors.append(
                f"run {label or 'without parameters'}\n"
                f"   missing: {sorted((want - rows).elements())}\n"
                f"   unexpected: {sorted((rows - want).elements())}"
            )
    return errors


def main() -> int:
    graph = Graph().parse(MODEL_FILE).parse(EXAMPLE_FILE)
    queries = _queries()
    numbers = sorted(queries.keys() | EXPECTED.keys())
    failed = 0
    for number in numbers:
        if number not in queries or number not in EXPECTED:
            failed += 1
            print(
                f"FAILED   {number:>2}. a query file or its expected rows are missing"
            )
            continue
        if len(BINDINGS.get(number, [{}])) != len(EXPECTED[number]):
            failed += 1
            print(
                f"FAILED   {number:>2}. the expected rows do not match the runs one by one"
            )
            continue
        query = queries[number]
        errors = _check(graph, number, query)
        failed += bool(errors)
        print(
            f"{'answered' if not errors else 'FAILED  '} {number:>2}. {_question(query)}"
        )
        for error in errors:
            print(f"   {error}")
    print(f"questions answered {len(numbers) - failed} of {len(numbers)}")
    untouched = _untouched(queries)
    return 1 if failed or untouched else 0


def _untouched(queries: dict[int, str]) -> int:
    """Print and count the classes and properties that no question and no user story names."""
    model = Graph().parse(MODEL_FILE)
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
