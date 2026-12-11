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
updated: 2026-12-11
language: en
version: "0.4.0"
model-version: "0.9.1"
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

- The motivating scenarios and the glossary are merged in [model.md](model.md), one section per pattern with its terms. Labels, definitions and scope notes in `model/core.ttl` are canonical, in English and in German, and the documents quote the English text. The German text stands only in the model, since the documents are English, and the specification page shows both.
- The competency questions are the user stories of [specification.md](specification.md). Their expected outcomes are the expected rows in `tests/check_questions.py`, and every class and property is named by a question or a user story.
- The model is the one vocabulary file `model/core.ttl` with its shapes in `model/core-shapes.ttl`. Its terms group into a core every case needs and building blocks a case adds.
- The exemplar data are `tests/fixtures/example.ttl`, whose cases are summarised in [tests/README.md](../tests/README.md#the-fixture).
- The SPARQL queries are in `model/questions/`, one file per question, with the parameters each takes in its header and without expected rows, so that a case can run them on its own graph.

## The three tests

Each test is a script that exits with 0 only if all its checks pass, and [tests/README.md](../tests/README.md) gives the commands.

- The model test is the first step of `check_example.py`. The model file must parse, and the fixture must conform to the shapes with inference none and the model files loaded into the data graph.
- The data test is the rest of `check_example.py`. Each planted error is applied to a fresh copy of the fixture and counts as caught only if the shape named for it reports a violation whose focus node is the node the entry names and whose message contains the fragment the entry names, so that an error caught for another reason counts as missed. Each correct variation must conform. The node an entry names shows the pattern it tests. Last, every class and property must be used by the fixture or by an accepted variation, since the data of a planted error are wrong, and an abstract class counts as used through its subclasses.
- The query test is `check_questions.py`. Each competency question runs as its query file over the fixture, once without parameters and once for each set of parameters the check binds, and each run must return exactly its expected rows, with repeated rows counted. A parameter the check binds must be declared in the header of the query and occur in its body, and a bound run must return other rows than the unbound one, so that a misnamed parameter, which SPARQL ignores, cannot pass. Every class and property must be named in a query or a user story.

`check_context.py` checks the delivery format and belongs to none of the three. `check_snippets.py` and `check_definitions.py` keep the model documents in step with the model files, and `check_definitions.py` also tests the naming rule that every class and property has an English and a German label and a definition and is named in the model documents, and that every class, property, list and value has `rdfs:isDefinedBy`. It requires a German definition and scope note beside every English one and checks the short labels, as [model.md](model.md#how-the-model-is-built) defines them. `check_spec.py` checks that the specification page gives every term exactly one target and publishes nothing but the model files. The counts of planted errors, accepted variations and answered questions are printed by the scripts.

## Deviations from SAMOD

- The model test runs without a reasoner. The model is an application profile with no axioms beyond domain, range, subclass and sub-property statements, so a reasoner would have little to test, and validation uses SHACL without inference.
- The data test goes beyond conformance of the exemplar data. Planted wrong data must be rejected by the shape meant to catch them, at the node they change, and correct variations must be accepted. Several planted errors and variations come from independent reviews, which probed the shapes with wrong datasets that passed and correct ones that were rejected.
- LLM agents fill the role of the ontology engineer. A researcher corrected the drafts at the points that determined the shape of the model.
- No person with archival or library subject knowledge has validated the scenarios, the questions or the model, and no such review is planned.

## What the tests show

The tests show that the model answers its own competency questions on the fixture, that the shapes reject the planted errors for the intended reason at the intended node and accept the correct variations, and that the JSON-LD context carries the fixture without loss. They do not show that the questions are the right ones, that the scenarios describe real sources faithfully or that the model fits the material of a real case. Those judgements belong to the review by people with subject knowledge.

## Limits of the rules

The shapes catch typical errors of agents, such as a missing place of evidence, a value from the wrong list, a status no person gave or a record that carries an interpretation. They do not make data trustworthy, and they deliberately leave these points to the procedure and to people.

- That a derived quote really occurs in its record. The shapes check that a derived claim names a field its record has and repeats the words it read. A substring test would reject legitimate normalisations, such as a span across a line break, and pass a quote copied from the wrong record, so the person who confirms the claim compares it with the record.
- That a place of evidence is exact. The shapes check that the place of evidence of a record lies in the source of the record and that every place has a locator and a day of reading, and only opening the source shows whether the locator leads to the entry.
- That a producer typed as a person is a person. The shapes reject a person node that carries the LLM name or a checksum, or is typed as an LLM agent or rule program, and the procedure must ensure that only a person is recorded as a person, since every status follows from the decisions of persons.
- That a time is in UTC. The shapes accept the time of a decision or snapshot only as an `xsd:dateTime` with the zone Z and without fractions of a second, and they cannot see whether a day of reading is the UTC day. The order of two decisions is the order of their written values, which is their order in time because every value has the same form. rdflib writes the zone Z as +00:00 when it normalises literals, so every check and every build that validates such a graph with rdflib switches literal normalisation off, as [checks.md](procedure/checks.md) describes.
- That a field of the case is a field. A record accepts the Dublin Core fields the model names and every property declared directly as `rdfs:subPropertyOf findbuch:field`. Without inference a sub-property of such a sub-property is rejected, and a case declares each of its fields directly.
- That a source without a reach was really not looked at. A source needs a reach or, in its place, a gap not checked that names nothing, and the shapes cannot tell whether the agent looked at the source and left the reach out.
- That a graph describes one snapshot. The shapes allow one snapshot node per graph and check its checksum and time, and whether the entries of the graph were built from that snapshot is shown only by the manifest check of the build.
- That a reading is right. The shapes check that a reading names its producer, what it read and the answer, and the question where an LLM agent read, and that an outcome comes from its closed list. The person who decides judges whether the answer is right, whether the claim follows from it and whether an outcome is warranted.
- That a quote is the words of the source. A value the survey composed from several fields, such as an identifier joined with a label, is never a quote, and no shape can tell it from words the source wrote.
- That a status is computed and not written. The shapes check that the status in the graph is the one the decisions and rules give, and the build must take every status from that computation and none from the register.
- That the questions are the right ones, which only people with subject knowledge can judge.

The evidence behind the model has limits of its own.

- The fixture, the expected answers, the shapes and the planted errors were written by the same agents.
- The reviews and the trial runs in the stranger role used LLMs of the same family and share its blind spots.
- Both reference cases belong to one researcher and were surveyed before the model existed, so model and cases were fitted to each other.
- Drafts 0.5 to 0.9.1 were written within two days.

Some apparent errors are no errors under the definitions of draft 0.9.1 and are therefore not checked. A graph describes one snapshot, and its statuses follow from the decisions it holds, so a claim that stood as proposal in an earlier graph and stands confirmed in a later one is consistent.

## Versions and publication

The ontology header of `model/core.ttl` states the version and the prior version, and the shapes graph states its version too. The maintainer decided the permanent address. The namespace is the hash namespace `https://chpollin.github.io/findbuch#`, bound to the maintainer's GitHub account, and the ontology is the same address without the hash. A redirect service such as w3id.org can be put in front of it later without changing a term. Each term resolves to its section of the specification page, which `tools/build_spec.py` builds from the model files and a GitHub Actions workflow publishes from main, with the model files beside it. The shapes have the namespace `https://chpollin.github.io/findbuch/shapes#`. A draft has no release tag and no version address, and its prior version is `core.ttl` at the last commit of the draft before. The first release, 1.0, gets a tag and a version address at that tag.

While the model is an unpublished draft, a renamed term is renamed in place, and [CHANGELOG.md](../CHANGELOG.md) lists every rename. Once the model is published at its permanent address, a renamed term stays in the vocabulary, marked with `owl:deprecated`, and its definition names the term that replaces it, so that data written against an earlier version still resolve.

One decision of the maintainer is open and stays with the draft, the creator as an address instead of words. The maintainer decided on 11 December 2026 that the model is fully bilingual for interfaces, so every definition and scope note stands in German beside the English text.

## Adding a scenario

A change to the model runs one iteration. A case that meets a pattern the model does not cover changes nothing here, writes the scenario and the question into its own specification and proposes the change, as [the procedure overview](procedure/overview.md#when-a-source-shows-a-pattern-the-model-does-not-cover) describes.

1. Write the scenario in plain language with invented names, and the exemplar data it rests on.
2. State the user story and the competency question in [specification.md](specification.md), and the expected rows.
3. Explain new terms in [model.md](model.md), quoting their definitions and scope notes from `model/core.ttl`, with a Turtle snippet. Name the closest term of an established vocabulary in [model-alignment.md](model-alignment.md).
4. Model the smallest change. A case answers what it can with its own value lists, each extending a core scheme, and leaves the model unchanged. What it cannot answer that way is a change to the model.
5. Add the exemplar data to `tests/fixtures/example.ttl`, the query to `model/questions/`, its expected rows to `tests/check_questions.py`, and planted errors and correct variations to `tests/check_example.py`.
6. Run the tests. Once they pass, merge the change, refactor the whole and run all tests again.

## Sources

Peroni, 2017, DOI 10.1007/978-3-319-54627-8_5.
