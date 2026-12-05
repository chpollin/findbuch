# How the Findbuch model is developed

The model follows SAMOD, the Simplified Agile Methodology for Ontology Development (Peroni, 2017). Each iteration of SAMOD takes a motivating scenario, informal competency questions with their expected outcome, a glossary of terms, a small model, exemplar data and SPARQL queries. A model test, a data test and a query test must pass before the small model is merged into the whole and the whole is refactored.

## Where each part lives

- The motivating scenarios are in [scenarios.md](scenarios.md), one for each invented case of the worked example.
- The competency questions are in [requirements.md](requirements.md), each as a user story with its question. Their expected outcomes are the expected rows in `tests/check_questions.py`.
- The glossary is [glossary.md](glossary.md). Labels, definitions and scope notes in the ttl files are canonical, and the glossary repeats them.
- The model is `core.ttl` with its shapes in `core-shapes.ttl`, and the extensions `holdings.ttl` and `relations.ttl`, which carry their own shapes.
- The exemplar data are `example/example.ttl`.
- The SPARQL queries are in `tests/check_questions.py`.

## The three tests

Each test is a script that exits with 0 only if all its checks pass. The scripts declare their dependencies as inline metadata and need `rdflib`, and the first also `pyshacl`.

    python -X utf8 tests/check_example.py
    python -X utf8 tests/check_questions.py
    python -X utf8 tests/check_context.py

- The model test is the first step of `check_example.py`. The schema and shape files must parse, and the worked example must conform to the shapes with inference `none` and the schema files loaded into the data graph.
- The data test is the rest of `check_example.py`. Each planted error is applied to a fresh copy of the example and counts as caught only if the shape named for it reports a violation. Each correct variation must conform.
- The query test is `check_questions.py`. Each competency question runs as a query over the example and must return exactly its expected rows.

`check_context.py` checks the delivery format and belongs to none of the three. It converts the example to JSON-LD with [findbuch.context.jsonld](findbuch.context.jsonld), parses the result back and requires the same graph, and it requires a term for every class and property the ttl files declare.

The counts of planted errors, accepted variations and answered questions are printed by the scripts.

## Deviations from SAMOD

- The model test runs without a reasoner. The model is an application profile with no logical axioms, so a reasoner would have nothing to test. Validation uses SHACL without inference.
- The data test goes beyond conformance of the example. Planted wrong data must be rejected by the shape meant to catch them, and correct variations must be accepted.
- LLM agents fill the role of the ontology engineer. A researcher corrected the drafts at the points that determined the shape of the model.
- The review by people with archival or library subject knowledge is open. No such person has validated the scenarios, the questions or the model.

## What the tests show

The tests show that the model answers its own competency questions on the worked example, that the shapes reject the planted errors for the intended reason and accept the correct variations, and that the JSON-LD context carries the example without loss. They do not show that the questions are the right ones, that the scenarios describe real sources faithfully or that the model fits the material of a real case. Those judgements belong to the review by people with subject knowledge.

## Adding a scenario

A case that meets a pattern the scenarios do not cover runs one iteration.

1. Write the scenario in plain language with invented names, and the example it rests on.
2. State the user story and the competency question in `requirements.md`, and the expected rows.
3. Add new terms to the glossary from their definitions in the ttl files.
4. Model the smallest change. A case answers what it can with its own value lists and leaves the core and the extensions unchanged. What it cannot answer that way is a change to this template.
5. Add the exemplar data to `example/example.ttl`, the query and its expected rows to `tests/check_questions.py`, and planted errors and correct variations to `tests/check_example.py`.
6. Run the tests. Once they pass, merge the change, refactor the whole and run all tests again.
