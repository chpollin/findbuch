---
title: Checks
project:
  name: Findbuch
  repository: findbuch
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-05
updated: 2026-12-05
language: en
---
# Checks

The agent of the check role establishes what the build does, whether the records say what the sources say, and what remains for a person to judge. It records every run in `checks/runs.csv` with the snapshot and the build it ran on. Of the register it writes only data notes, which report what it finds wrong. The formats are given in [Formats](formats.md#case-catalogue).

## Keep the kinds of checking apart

A passed test says that the build meets a requirement someone wrote down. A review by a second agent session adds evidence and no confirmation, because a session on the same LLM shares the blind spots of the first. In the person case LLM readings of museum images agreed with the museum mostly where the accompanying titles named the person, which measured how far the reader followed the titles.

1. Classify each check before running it as verification, agentic review, stranger use or scholarly validation.
2. For verification, name the requirement and the code that tests it.
3. For agentic review and stranger use, name the criteria, the exact model and what the session was given and not given.
4. For scholarly validation, prepare the material as [Human decisions](human.md#what-a-subject-expert-checks) describes. Only the person's judgement is recorded as validation.
5. State in every report which kinds were run and which were not, and never call a result validated on the basis of verification or review.

## Check records at their places of evidence

1. Draw a sample of records by a rule stated in advance, across sources, levels and producers, and write the rule into the journal.
2. Open each place of evidence and compare every captured field with the source, and the level with what the place shows.
3. For derived claims in the sample, compare `wording` with the record and the claim with the wording.
4. Report opening the address and reading the source as two separate results.
5. Write each deviation as a data note to the role that owns the file.

## Make the build refuse what breaks the model

1. Run the build in a check mode that rebuilds the graph from the snapshot and compares it with `build/`.
2. For each failure condition of [Graph](graph.md#build-and-validate) and each rule of [Freeze](freeze.md), keep a test that breaks exactly that condition on a copy and expects the refusal. A check that has never failed may be unable to fail.
3. Build twice from fresh copies of the same snapshot and compare the outputs byte by byte.

## Write the case catalogue and run it

The case catalogue turns the competency questions of `knowledge/specification.md` into expected answers.

1. For each competency question, write one or more cases with a concrete parameter, such as one person, holding, period or institution, the expected record or claim ids, the answer in words and the places of evidence that support it.
2. Take the expected answer from outside the rule under test, from the source itself, an independently written query or the researcher. Never derive it from the output of the same rule. In the regional case a check of access restrictions passed while the labels were wrong, because it counted the labels the faulty rule had assigned, including wording that stated that there was no restriction.
3. Include negative cases whose wording resembles the pattern under test.
4. Mark every expected answer an agent set as a proposal. As long as agents set the expectations, a passed case measures agreement between agents.
5. Run each case on a named snapshot and build. Compare the found and the expected ids as sets, and record missing, additional and duplicate ids separately, because equal counts can hide exchanged hits.
6. Block every case whose snapshot or build checksum differs from the one named, and leave a case without its own run at `not-run`.
7. When a case fails, establish first whether the build or the expectation is wrong, record which, and keep the earlier run.

## Use the result as a stranger

A session of the stranger role receives the address of the delivered views and the user stories of `knowledge/specification.md`, and nothing else. It tries each story, records in `checks/runs.csv` what it found, where it had to guess and where it gave up, and writes each guess as a data note. The stranger session never starts from the context of the survey, derive or build sessions.

## What the person decides

The researcher decides which requirements count as fixed for the case, who validates, and every change of an expected answer, which is recorded before the next run. The subject expert judges the case catalogue first.

## Limits

Verification tests only what was written down, and a wrong requirement passes its test. Separate sessions on one LLM prevent a session from confirming itself and do not replace a person.

## Result of this step

`checks/runs.csv` holds every run with its kind, snapshot and build. The sample of records is compared at the places of evidence, the build refuses each broken condition, the case catalogue has run with results per case, and the stranger has reported where it had to guess. The case catalogue with the producers of its expected answers is before the subject expert.
