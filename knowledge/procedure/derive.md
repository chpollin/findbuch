---
title: Derive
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
related: [overview, case-files, survey, freeze, human-decisions, ../model, ../model-holdings, ../model-relations]
---
# Derive

The agent of the derive role reads the frozen captured layer and writes the derived layer, meaning quantities, datings, states of description, statements, reconciliations, representations and the claims that relate records to each other. Each claim is a proposal that points back to the record and the field it came from, and its fields are those of its class in the model documents. After this step the build runs again from [Freeze](freeze.md).

## Start from a snapshot

1. Write your producer entry with the session role derive, as [Survey](survey.md#register-yourself-as-producer) describes.
2. Read the records from the latest snapshot after verifying its manifest, so that every claim refers to a record that no longer changes, and write the snapshot id into the case journal.
3. Write only derived claims, readings and entities. An error you find in a record goes to the survey role as a data note.

## Point every claim to its record and field

A claim that cannot be traced to the words it was read from cannot be checked or decided.

1. Give each claim its record, the captured field it was read from and the exact span of that field as its wording, unchanged.
2. Mark a claim as asserted by the source when the source itself states it, for instance a count in its extent field or an authority identifier in its register, and as asserted by the survey when the case concluded, counted or matched it.
3. Never paraphrase the source in the wording, and never fill a missing part. A claim that lacks a part stays without it and gets a data note.

## Derive by rule where a rule suffices

Where a rule or a mapping can read a field, write it as a derivation rule, implement it in `scripts/` and let a rule run produce the claims. A rule can be inspected, tested and run again, and the researcher decides it once for all its claims.

1. Register the rule run as a producer with the rules it applied, and give each claim the rules that produced it.
2. When the researcher doubts a rule, keep applying it, implement the proposed alternative beside it, and print the counts of both readings without writing the register. Put the decision as a question that a yes answers for the alternative, with one worked record and the counts. In the person case two independent readers disagreed with several rules of the build, both readings of each doubted rule were built with their counts, and the researcher decided on the counts.
3. A rule the researcher confirms lets its rule run produce confirmed claims, except statements whose link rests on a name match, which only a person confirms.

Where an LLM must read a record, record each reading with the exact model and prompt checksum of its producer, the question put and the answer given, as [model.md](../model.md#readings-behind-a-proposal) shows, and let the claim name the readings it rests on. Keep the unparsed output as the raw answer of the reading or under `register/raw/<producer_id>/<claim_id>.txt`. When repeated readings of the same record differ, write a data note for the person. In the person case image readings of museum objects differed between runs, and an earlier reading saved without model and prompt could not be used as evidence.

## Quantities and datings

1. Read a quantity from the field that states it, usually the extent. Keep the source's form in the wording, the number as value, the unit as the source names it and the precision the source gives.
2. Record a count of your own as a quantity of its own asserted by the survey. A stated and a counted quantity that differ both stay. In the regional case a finding aid gave a number of documents that belonged to a separate group within a holding, and recording it as the number of letters would have been wrong.
3. Add quantities only when unit and record are the same, and never convert letters into sheets.
4. Read a dating from the date field with its earliest and latest bound. A bound stays as precise as the source, so a year stays a year, and an undated entry gets no dating.

## States of description (holdings extension)

For each pair of source and holding record, write one state of description with the deepest level down to which the source describes the holding and its coverage, complete, a selection with the words of what the source records, or not stated. A percentage needs a total in the same unit stated by a source. Two sources that describe one holding at different depths both keep their state.

## Statements and reconciliations (relations extension)

1. Write one statement per connection of a record with a person, body, place or subject. A record connected through two fields gets two statements.
2. Take the meaning from the case list. Where the source does not say in what sense it connects the record, give all candidate meanings, which leaves the statement open.
3. Give the type of evidence and the control of the link. A link by name match is a lead.
4. Give a place or person in a title only the role the source states. A place in the title of a letter may be the place of dating or the destination, and the wrong role puts the letter in the wrong town. A role inferred from how a catalogue arranges its entries stays a proposal asserted by the survey.
5. Keep identifiers apart from terms. A feast, a narrative cycle, a name string, or a street or institution named after a person concerns the person and is never the person. Connect such a term to the entity by a statement with a meaning, never by a reconciliation.
6. Write a reconciliation of a local entity with an authority file with every candidate entry. It is asserted by the source when the source gives the identifier, and it stays open while more than one candidate remains.

## Claims between records

Records belong together only through claims, as [model.md](../model.md#records-that-belong-together) describes. Records from different dates about one object, such as an auction entry and the catalogue of the present holder, are related by a same-item claim and never merged, and only a same-item claim a person has confirmed names an item. Drafts and sent letters are related by a same-text claim, two sources that describe one holding by a same-unit claim, and an aggregator's copy of another source's entry by a copy claim. The agent proposes these claims with the evidence in the wording and puts them before the person in groups, with the records side by side.

## Representations

Record a representation when a source evidences a digital stand-in for what a record describes, with its form, kind of content, portion shown, address, provider and rights as stated. A link to a facsimile says nothing about the reading room, and a transcription in an edition says nothing about the rights to reuse it, so each gets its own entry and its own evidence.

## By kind of case

A regional or material-bound case derives mainly quantities, datings and states of description, and relates a portal's entries to the local finding aid by same-unit or copy claims. A person- or subject-bound case derives mainly statements and reconciliations, and relates records across changing custody by same-item claims and drafts to sent letters by same-text claims.

## What goes before the person

- the case lists of meanings and asserting parties, each with a worked record
- every doubted rule, with the counts of each reading and a worked record
- the open statements and the reconciliations with several candidates
- the proposed same-item, same-unit and copy claims, with the records side by side
- the quantities whose reference is ambiguous, and every count of the case's own that is to be published, because it is a new claim

The person decides each, and the agent records the decision as [Human decisions](human-decisions.md) describes.
