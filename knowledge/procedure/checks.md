---
title: Checks
project:
  name: Findbuch
  repository: findbuch-template
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-05
updated: 2026-12-06
language: en
version: "0.1.1"
generated-with: Claude Code (Claude Opus 5.5)
related: [overview, case-files, human-decisions, graph, freeze]
---
# Checks

The agent of the check role establishes what the build does, whether the records say what the sources say, and what remains for a person to judge. It records every run as a check run with the snapshot and build it ran on, and of the register it writes only data notes.

## Keep the kinds of checking apart

A passed test says that the build meets a requirement someone wrote down. A review by a second agent session adds evidence and no confirmation, because a session on the same LLM shares the blind spots of the first. In the person case LLM readings of museum images agreed with the museum mostly where the accompanying titles named the person, which measured how far the reader followed the titles.

1. Classify each check before running it as verification, agentic review, stranger use or scholarly validation.
2. For verification, name the requirement and the code that tests it.
3. For agentic review and stranger use, name the criteria, the exact model and what the session was given and not given.
4. For scholarly validation, prepare the material as [Human decisions](human-decisions.md#what-a-subject-expert-checks) describes. Only the person's judgement is recorded as validation.
5. State in every report which kinds were run and which were not, and never call a result validated on the basis of verification or review.

## Check records at their places of evidence

1. Draw a sample of records by a rule stated in advance, across sources, levels and producers, and write the rule into the case journal.
2. Open each place of evidence and compare every captured field with the source, and the level with what the place shows.
3. For derived claims in the sample, compare the quote with the record and the claim with the quote.
4. Report opening the address and reading the source as two separate results.
5. Write each deviation as a data note to the role that owns the entry.

## Make the build refuse what breaks the model

1. Run the build in a check mode that rebuilds the graph from the snapshot and compares it with `build/`.
2. For each failure condition of [Graph](graph.md#build-and-validate) and each rule of [Freeze](freeze.md), keep a test that breaks exactly that condition on a copy and expects the refusal. A check that has never failed may be unable to fail. `tests/check_status.py` and `tests/check_snapshot.py` are such tests for the reference code in `tools/`, and a case that adapts a copy of that code keeps their tests beside it in `scripts/`, on its own invented entries.
3. Build twice from fresh copies of the same snapshot and compare the outputs byte by byte, the graph in sorted form as [Graph](graph.md#build-and-validate) describes.
4. Read the model files from the state of the model the case has vendored or pinned, never from a working tree of the template, so that a check tests the case against the model it was built for and a change in the template cannot pass or break it unnoticed.
5. Switch off literal normalisation in rdflib, `rdflib.NORMALIZE_LITERALS = False`, before every parse and validation. rdflib otherwise writes the zone Z of an `xsd:dateTime` as +00:00, which the shapes reject, and pyshacl switches normalisation back on after each validation it runs, so a check that validates more than once sets it again each time. `tools/validate_graph.py` does so, and the report it writes groups the results for the case to classify, in its own words, as a gap in the data, a fault of the mapping or a fault of the model.

## Write the case catalogue and run it

The case catalogue turns the competency questions of the case specification into expected answers.

1. For each competency question, write one or more entries with a concrete parameter, such as one person, holding, period or institution, the expected record or claim ids, the answer in words and the places of evidence that support it. Where the question is one of the model's, bind the parameters its header declares without editing `model/`, as [model/README.md](../../model/README.md#binding-the-parameters-of-a-question) describes.
2. Take the expected answer from outside the rule under test, from the source itself, an independently written query or the researcher, never from the output of the same rule. In the regional case a check of access restrictions passed while the labels were wrong, because it counted the labels the faulty rule had assigned, including wording that stated there was no restriction.
3. Include negative cases whose wording resembles the pattern under test.
4. Mark every expected answer an agent set as a proposal. As long as agents set the expectations, a passed case measures agreement between agents.
5. Run each entry on a named snapshot and build. Compare found and expected ids with repeated ids counted and record missing, additional and duplicate ids apart, because equal counts can hide exchanged hits.
6. Block every entry whose snapshot or build checksum differs from the one named, and leave an entry without its own run at not run. The label of the data state in any view is derived from the same manifest.
7. When an entry fails, establish first whether the build or the expectation is wrong, record which, and keep the earlier run.

## Use the result as a stranger

A session of the stranger role receives the address of the delivered views and the user stories of the case, and nothing else, and never starts from the context of the survey, derive or build sessions. It tries each story, records as a check run what it found, where it had to guess and where it gave up, and writes each guess as a data note.

## Decisions and limits

The researcher decides which requirements count as fixed for the case, who validates, and every change of an expected answer, which is recorded before the next run. The subject expert judges the case catalogue first. Verification tests only what was written down, and a wrong requirement passes its test. Separate sessions on one LLM prevent a session from confirming itself and do not replace a person.
