---
title: Pitfalls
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
# Pitfalls

These failures occurred in the two reference cases, the regional case and the person case described in [Overview](overview.md#state-of-the-procedure). Each entry says what happened, why it went unnoticed and which rule of the procedure prevents it. The agent reads this list before the survey and before the build. Each entry also says whether the failure is documented in the knowledge documents or code of its case or reported only in the case's own working records.

## A check confirmed the labels its own rule had produced

Restriction labels were wrong and their check passed, because the check counted the labels the faulty rule had assigned, and no test case contained a sentence saying that there was no restriction. [Checks](checks.md#write-the-case-catalogue-and-run-it) takes expectations from outside the rule and requires negative cases. Reported in the regional case's records.

## Values outside fixed lists were dropped silently

A material filter found almost nothing while a word search found more, because values that did not match the fixed lists were emptied without a message and the build ran without error. [Graph](graph.md#build-and-validate) makes the build fail and print every unknown value. Reported in the regional case's records, and its projection code shows the mechanism.

## A word hit was taken for a classification

A letter was classified as a fax because a note said it had been sent by fax, and in a result list a word hit and a class looked the same. [Survey](survey.md#copy-the-entry-as-the-source-gives-it) sets an object kind only where the source classifies, and [Explore](explore.md#keep-word-search-and-classification-apart) keeps the two tools apart. Reported in the regional case's records.

## A place in a title was read as the destination

A place in the title of a letter was recorded as its destination while the source gave it as the place of dating, and both roles placed the letter in a real town. [Derive](derive.md#statements-and-reconciliations-relations-extension) gives a place only the role the source states. Reported in the regional case's records.

## Roles of persons were inferred from the form of a catalogue

Sender and recipient were inferred from how a catalogue arranged its entries and were not marked as inferred, so they looked like stated roles once in a field. [Derive](derive.md#statements-and-reconciliations-relations-extension) records roles only as the source states them, and an inferred role stays a proposal with `asserted_by` set to `survey`. Reported in the regional case's records.

## A controlled identifier pointed to the wrong person

In an aggregated catalogue a record carried the authority number of the person while its description concerned a later ruler of the same name. A link by authority identifier counts as the strongest kind, so nobody expected it to be wrong, and only reading the description showed it. [Sources](sources.md#probe-the-reach-of-every-selection-rule) lists false hits with their reason and requires entries to be read in full. Documented in the person case.

## A hidden child changed the parent total

A record withheld from an audience was hidden in the view while its parent's total still counted it, because the total was computed before the protection. [Release](release.md#grant-what-is-shown) counts only after the selection and tests totals with and without a hidden child. Documented in the regional case's release notes.

## The expected value of a test was wrong

A test failed while the application was right, because an agent had written a wrong expected value and nobody questioned it. [Checks](checks.md#write-the-case-catalogue-and-run-it) asks first whether build or expectation is wrong and keeps the earlier run. Reported in the regional case's records.

## A group name was taken as a parent

Records were placed under a parent because a finding aid listed them under a group name without a parent identifier, and the resulting tree looked orderly. [Survey](survey.md#copy-the-entry-as-the-source-gives-it) sets `within` only where the source places one entry under another. Reported in the regional case's records, and its rules document the distinction.

## Checksums differed between working tree and commit

Checksums matched the files on the machine that wrote them and differed from the committed files, because git converted line endings. [Freeze](freeze.md#freeze-a-snapshot-with-a-manifest) fixes line endings before the first checksum. Documented in the person case as a known limit.

## An LLM reading could not be used as evidence

An agent classified candidates without saving the class per record, and the repeated reading recorded neither model nor prompt, which became visible only when a decision was to cite it. [Derive](derive.md#derive-by-rule-where-a-rule-suffices) keeps the raw answer per claim and the producer's model and prompt checksum. Documented in the person case.

## The interface recomputed meanings from the evidence text

The interface decided the meaning of a link by testing the evidence text, and three kinds of source statement appeared as one relation. The rules lay in interface code, outside the checks. [Explore](explore.md#show-what-the-graph-states) reads meanings from the projection and computes none. Documented in the person case.

## Early charts mixed subsets and counting units

The first charts showed small subsets and set counts of different units side by side, each correct for itself and misleading as a set. [Explore](explore.md#use-one-counting-unit-per-view) gives each view one counting unit. Documented in the regional case's design notes, where the researcher replaced the early charts by an overview per counting unit.

## The header named another data state than the one embedded

The header of the application named one data state while the embedded data came from another, because the header was written from a separate value. [Checks](checks.md#write-the-case-catalogue-and-run-it) binds each run to the snapshot and build checksums, and the label of the data state is derived from the same manifest. Reported in the regional case's records and not verified at its files.
