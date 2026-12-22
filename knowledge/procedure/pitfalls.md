---
title: Pitfalls
project:
  name: Findbuch
  repository: findbuch-template
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-05
updated: 2026-12-22
language: en
version: "0.1.1"
generated-with: Claude Code (Claude Opus 5.5)
related: [overview, survey, derive, graph, checks, release, explore]
---
# Pitfalls

These failures occurred in the two reference cases described in [project.md](../project.md#state). The agent reads this list before the survey and before the build. Each entry names the failure, the step whose rule prevents it, and where the failure is evidenced.

- A check confirmed the restriction labels its own faulty rule had produced, prevented in [Checks](checks.md#write-the-case-catalogue-and-run-it). Regional case, working records.
- Values outside fixed lists were dropped silently, prevented in [Graph](graph.md#build-and-validate). Regional case, working records and projection code.
- A word hit was taken for a classification, a letter sent by fax for a fax, prevented in [Survey](survey.md#copy-the-entry-as-the-source-gives-it) and [Explore](explore.md#word-search-and-classification-apart). Regional case, working records.
- A place in a title was read as the destination while the source gave the place of dating, prevented in [Derive](derive.md#connections-and-reconciliations). Regional case, working records.
- Roles of persons were inferred from the arrangement of a catalogue and looked like stated roles, prevented in [Derive](derive.md#connections-and-reconciliations). Regional case, working records.
- An authority number in an aggregated catalogue pointed to a later ruler of the same name, prevented in [Sources](sources.md#probe-every-selection-rule). Person case, documented.
- A hidden child changed the total of its parent, prevented in [Release](release.md#grant-what-is-shown). Regional case, release notes.
- An agent wrote a wrong expected value, and a test failed while the application was right, prevented in [Checks](checks.md#write-the-case-catalogue-and-run-it). Regional case, working records.
- A group name was taken as a parent and gave an orderly tree, prevented in [Survey](survey.md#copy-the-entry-as-the-source-gives-it). Regional case, working records and rules.
- Checksums differed between working tree and commit because git converted line endings, prevented in [Freeze](freeze.md#freeze-a-snapshot-with-a-manifest). Person case, documented as a known limit.
- An LLM reading recorded neither LLM nor brief and could not be used as evidence, prevented in [Derive](derive.md#derive-by-rule-where-a-rule-suffices). Person case, documented.
- The interface recomputed roles from the evidence text and merged three kinds of source statement into one relation, prevented in [Explore](explore.md#show-what-the-graph-states). Person case, documented.
- Early charts mixed subsets and units, prevented in [Explore](explore.md#one-unit-per-view). Regional case, design notes.
- The header of the application named another data state than the one embedded, prevented in [Checks](checks.md#write-the-case-catalogue-and-run-it). Regional case, working records, not verified at its files.
- Validating the whole case graph with pyshacl in one run was too slow, prevented by validating in partitions as [Graph](graph.md#build-and-validate) describes. Regional case, build of the whole register.
- A value composed from an identifier and a label was written as the quote of a claim and looked like words of the source, prevented in [Derive](derive.md#point-every-claim-to-its-record-and-field). A quote repeats the words of the source unchanged, and no shape can tell a composed value from them. Person case, export of the register.
- A holding described as a whole appeared among the hits like a fully recorded one, and the singular of a word did not find its plural with umlaut, prevented in [Explore](explore.md#probe-the-search-with-the-researchers-words). Regional case, probe of the local search.

A register surveyed before the model existed lacks values the model requires, such as the name of the LLM of an agent or the day a place of evidence was read. The graph built from it shows these as data gaps that cannot be filled later, and its validation reports them. This is intended, since inventing the value would hide that it was never recorded. The case lists these gaps in `knowledge/case/data.md` and does not count them as failures of the build.
