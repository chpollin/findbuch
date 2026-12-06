---
title: How the Findbuch model is developed
project:
  name: Findbuch
  repository: findbuch-template
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-05
updated: 2026-12-05
language: en
version: "0.1.0"
generated-with: Claude Code (Claude Opus 5.5)
template:
  name: Domain knowledge template
  version: "0.3"
  url: https://dhcraft.org/Promptotyping/templates/domain-knowledge.md
related: [model, specification, project]
---
# How the Findbuch model is developed

The model follows SAMOD, the Simplified Agile Methodology for Ontology Development (Peroni, 2017). Each iteration takes a motivating scenario, informal competency questions with their expected outcome, a glossary of terms, a small model, exemplar data and SPARQL queries, and a model test, a data test and a query test must pass before the small model is merged into the whole and the whole is refactored. This document says where each part lives in this repository, how the tests run, where the work deviates from SAMOD and where the rules of the model end.

## Where each part lives

- The motivating scenarios and the glossary are merged in [model.md](model.md), one section per pattern with its terms. Labels, definitions and scope notes in `model/core.ttl` are canonical, and the documents quote them.
- The competency questions are the user stories of [specification.md](specification.md). Their expected outcomes are the expected rows in `tests/check_questions.py`, and every class and property is named by a question or a user story.
- The model is the one vocabulary file `model/core.ttl` with its shapes in `model/core-shapes.ttl`. Its terms group into a core every case needs and building blocks a case adds.
- The exemplar data are `tests/fixtures/example.ttl`, whose cases are summarised in [tests/README.md](../tests/README.md#the-fixture).
- The SPARQL queries are in `tests/check_questions.py`.

## The three tests

Each test is a script that exits with 0 only if all its checks pass, and [tests/README.md](../tests/README.md) gives the commands.

- The model test is the first step of `check_example.py`. The model file must parse, and the fixture must conform to the shapes with inference none and the model files loaded into the data graph.
- The data test is the rest of `check_example.py`. Each planted error is applied to a fresh copy of the fixture and counts as caught only if the shape named for it reports a violation whose focus node is the node the entry names. Each correct variation must conform. The node an entry names shows the pattern it tests. Last, every class and property must be used by the fixture or by a planted error or accepted variation, and an abstract class counts as used through its subclasses.
- The query test is `check_questions.py`. Each competency question runs as a query over the fixture and must return exactly its expected rows, and every class and property must be named in a query or a user story.

`check_context.py` checks the delivery format and belongs to none of the three. `check_snippets.py` and `check_definitions.py` keep the model documents in step with the model files, and `check_definitions.py` also tests the naming rule and that every class and property has a label, a definition and `rdfs:isDefinedBy` and is named in the model documents. The counts of planted errors, accepted variations and answered questions are printed by the scripts.

## Deviations from SAMOD

- The model test runs without a reasoner. The model is an application profile with no logical axioms beyond its subclass and sub-property relations, so a reasoner would have little to test, and validation uses SHACL without inference.
- The data test goes beyond conformance of the exemplar data. Planted wrong data must be rejected by the shape meant to catch them, at the node they change, and correct variations must be accepted. Several planted errors and variations come from an independent review of draft 0.4, which probed the shapes with wrong datasets that passed and correct ones that were rejected.
- LLM agents fill the role of the ontology engineer. A researcher corrected the drafts at the points that determined the shape of the model.
- The review by people with archival or library subject knowledge is open. No such person has validated the scenarios, the questions or the model.

## What the tests show

The tests show that the model answers its own competency questions on the fixture, that the shapes reject the planted errors for the intended reason at the intended node and accept the correct variations, and that the JSON-LD context carries the fixture without loss. They do not show that the questions are the right ones, that the scenarios describe real sources faithfully or that the model fits the material of a real case. Those judgements belong to the review by people with subject knowledge.

## Limits of the rules

The shapes catch typical errors of agents, such as a missing place of evidence, a value from the wrong list, a status no person gave or a record that carries an interpretation. They do not make data trustworthy, and they deliberately leave these points to the procedure and to people.

- That a derived quote really occurs in its record. The shapes check that a derived claim names a field its record has and repeats the words it read. A substring test would reject legitimate normalisations, such as a span across a line break, and pass a quote copied from the wrong record, so the person who confirms the claim compares it with the record.
- That a place of evidence is exact. The shapes check that the place of evidence of a record lies in the source of the record and that every place has a locator and a day of reading, and only opening the source shows whether the locator leads to the entry.
- That a producer typed as a person is a person. The shapes reject a person node that carries the model or prompt checksum of an LLM agent or is typed as an agent or rule run, and the procedure must ensure that only a person is recorded as a person, since every status rule trusts persons.
- That a reading is right. The shapes check that a reading names its producer, what it read, the question and the answer, and that an outcome comes from its closed list. The person who decides judges whether the answer is right, whether the claim follows from it and whether an outcome is warranted.
- That the questions are the right ones, which is the open review by people with subject knowledge.

Some apparent errors are no errors under the definitions of draft 0.7 and are therefore not checked. The status of an entry is its current status, so a claim that stands confirmed in a snapshot whose decisions came later is consistent, and the earlier status follows from the dated decisions.

## Adding a scenario

A change to the model runs one iteration. A case that meets a pattern the model does not cover changes nothing here, writes the scenario and the question into its own specification and proposes the change, as [the procedure overview](procedure/overview.md#when-a-source-shows-a-pattern-the-model-does-not-cover) describes.

1. Write the scenario in plain language with invented names, and the exemplar data it rests on.
2. State the user story and the competency question in [specification.md](specification.md), and the expected rows.
3. Explain new terms in [model.md](model.md), quoting their definitions and scope notes from `model/core.ttl`, with a Turtle snippet. Name the closest term of an established vocabulary in [model-alignment.md](model-alignment.md).
4. Model the smallest change. A case answers what it can with its own value lists, each extending a core scheme, and leaves the model unchanged. What it cannot answer that way is a change to the model.
5. Add the exemplar data to `tests/fixtures/example.ttl`, the query and its expected rows to `tests/check_questions.py`, and planted errors and correct variations to `tests/check_example.py`.
6. Run the tests. Once they pass, merge the change, refactor the whole and run all tests again.

## Sources

Peroni, 2017, DOI 10.1007/978-3-319-54627-8_5.
