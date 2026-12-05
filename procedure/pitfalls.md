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

This list collects failure patterns that occurred in the two reference cases, says for each why it went unnoticed, and points to the rule of the procedure that prevents it.

The Charlemagne case is a survey of how European collections describe one historical person. The Styrian case is a register of letters and personal documents in the holdings of Graz and Styria. Each entry says whether the pattern is documented in the knowledge documents or code of its case, or reported only by the project's own records.

## A check confirmed the labels its own rule had produced

Restriction labels in a register were wrong, and the check of these labels passed. Wording that matched the pattern for a restriction was labelled restricted even where the source said that there was no restriction.

The check counted the labels the faulty rule had itself assigned, so rule and check agreed by construction. No negative case with a negated restriction was among the test data.

[Take expectations from outside the rule that produced the output](checks.md#take-expectations-from-outside-the-rule-that-produced-the-output) prevents it. This pattern is reported by the project's own records of the Styrian case. Its projection code removes negated restriction wording before matching, which fits the report.

## Values outside fixed lists were dropped silently

A filter on material found almost nothing, while a word search over the same register found more. Values that did not match the fixed lists of the projection were emptied without a message.

The build ran without error, and an empty field looked like a missing value in the source. Nobody compared the number of values going in with the number coming out.

[Keep evidence type, asserting party and meaning apart](graph.md#keep-evidence-type-asserting-party-and-meaning-apart) prevents it, because a build with an unknown value fails and reports the value. This pattern is reported by the project's own records of the Styrian case. Its projection code keeps a material value only when it matches a fixed pattern in full, which shows the mechanism.

## A word hit was taken for a classification

An item was classified as a fax because a note said the letter had been sent by fax. The item was a letter.

The word stood in the record, so a search for it returned the item, and the hit looked like evidence. A word hit and a material class appear the same in a result list unless the interface separates them.

[Classify only what the source classifies](survey.md#classify-only-what-the-source-classifies) prevents it. The Styrian case documents the rule that a word hit in a title does not suffice for a material classification and keeps a mention of material in a note apart from the class. The incident itself is reported by the project's own records.

## A place in a title was read as the destination

A place named in the title of a letter was recorded as its destination, while the source stated it as the place of dating.

Both roles produce a plausible place for a letter, and a map or filter shows the letter in a real town either way.

[Classify only what the source classifies](survey.md#classify-only-what-the-source-classifies) prevents it. The Styrian case's build accepts a place only together with an explicit role, and its survey notes give places in a title the role the source evidences. The incident itself is reported by the project's own records.

## A controlled identifier pointed to the wrong person

In an aggregated catalogue of personal papers, a record carried the authority number of the historical person as a mentioned person, while its description concerned a later ruler of the same name. A selection by that authority number found the record.

A link through a controlled identifier counts as the strongest kind of link, so nobody expected it to be wrong. The error lay with the cataloguer of the contributing library and was visible only by reading the description.

[Probe the reach of every selection rule](sources.md#probe-the-reach-of-every-selection-rule) prevents it, because a probe lists false hits with their reason, and [Profile every source](sources.md#profile-every-source) requires records to be read in full. This pattern is documented in the Charlemagne case, where an agent found it while reading a sample of records.

## A hidden child changed the parent total

A unit withheld from an audience was hidden in the view, and its parent's total still counted it. A reader could infer the existence of the hidden unit from the total.

The hidden unit did not appear anywhere in the view, and the check looked for the unit and its fields. The total was computed before the protection was applied.

The protection of hidden units in [Release](release.md) prevents it, by removing hidden children before anything is counted and by testing totals, search results and filters with and without a hidden child. This pattern is documented in the Styrian case's release notes, which record that an additional hidden child changed the parent total in a private build.

## The expected value of a test was wrong

A test failed, and the application was right. The expected value written into the test was wrong.

A failing test is read as an error in the application, and the expected value is rarely questioned when an agent wrote it.

[Take expectations from outside the rule that produced the output](checks.md#take-expectations-from-outside-the-rule-that-produced-the-output) prevents it, by asking first whether application or expectation is wrong and by recording the corrected expectation in a run of its own. This pattern is reported by the project's own records of the Styrian case. Its case format provides that a follow-up run with a corrected standard of comparison gets its own record, which fits the report.

## A group name was taken as reason for a parent link

Units were placed under a parent because a finding aid listed them under a group name. The source gave no parent identifier.

A group name in a list looks like a heading of a hierarchy, and the resulting tree looked orderly.

[Build the graph in layers](graph.md#build-the-graph-in-layers) prevents it, because a parent link needs evidence of the parent in the source. The Styrian case documents the rule that a documented parent identifier establishes the hierarchy and a group name alone remains a label. The incident itself is reported by the project's own records.

## Checksums differed between working tree and commit

The checksums the build recorded for snapshots matched the files in the working tree and differed from the files as committed, because git converted line endings. A fresh clone would have produced other checksums.

The checks ran on the same machine that wrote the files, where checksum and file always agreed.

[Rebuild the graph and refuse every violated invariant](checks.md#rebuild-the-graph-and-refuse-every-violated-invariant) prevents it, by fixing line endings before the first checksum and comparing each checksum with the committed file. This pattern is documented in the Charlemagne case's data model as a known limit. The Styrian case's repository fixes line endings for all text files.

## An LLM reading could not be used as evidence

An agent read candidates and classified them without saving the class per unit, so the reading had to be done again. The repeated reading saved its classes and still recorded neither model nor prompt, so the register of producers states both as not recorded.

The summary of the reading looked complete, and its loss became visible only when a decision was to cite it.

[Record every decision as a node with a registered producer](graph.md#record-every-decision-as-a-node-with-a-registered-producer) prevents it, because the build refuses an LLM decision without model name, prompt hash and raw answer. This pattern is documented in the Charlemagne case's data and model documents.

## The interface recomputed meanings from the evidence text

The interface decided the meaning of a link by testing whether the evidence text contained a certain identifier, and rewrote one relation key into another. Three different kinds of source statement then appeared as one relation.

The rules lay in interface code, outside the data that the checks covered, and the view looked consistent.

[Keep evidence type, asserting party and meaning apart](graph.md#keep-evidence-type-asserting-party-and-meaning-apart) prevents it, because the meaning is a property of each statement in the graph and the interface reads it without computing it. This pattern is documented in the Charlemagne case's data model.

## Early charts mixed subsets and counting units

The first charts of a register showed clusters of small subsets and placed counts of different units side by side, so that no chart gave an overview of the whole and no number named what it counted.

Each chart was correct for the subset it showed. The defect lay in what the set of charts as a whole suggested.

[Name the population of every selection](sources.md#name-the-population-of-every-selection) and [Record a quantity as a statement of its own](survey.md#record-a-quantity-as-a-statement-of-its-own) prevent it, by requiring a counting unit wherever a number is shown, and the views in [Explore](explore.md) start from an overview per counting unit. This pattern is documented in the Styrian case's design notes, where the researcher discarded the early plots and an overview per counting unit replaced them.

## The header named another data state than the one embedded

The header of the application named one data state while the data embedded in the build came from another.

The header was written by hand or from a separate value, and the checks compared the data with the graph without reading the header.

[Bind every technical check to a case contract](checks.md#bind-every-technical-check-to-a-case-contract) prevents it, when the label of the data state is derived from the same manifest whose hash the check compares. This pattern is reported by the project's own records of the Styrian case and could not be verified at its files.

## Roles of persons were inferred from the form of a catalogue

The roles of persons, such as sender and recipient, were inferred from how a catalogue arranged its entries and were not marked as inferred.

The arrangement of the catalogue made the inference plausible, and an inferred role looks the same as a stated one once it is in a field.

[Set the parameters of the case before the first build](graph.md#set-the-parameters-of-the-case-before-the-first-build) and [Classify only what the source classifies](survey.md#classify-only-what-the-source-classifies) prevent it, by recording roles only as far as a source states them and marking an inferred role as a proposal. This pattern is reported by the project's own records of the Styrian case and could not be verified at its files. Its release notes require an explicit decision before person roles are delivered.
