---
title: Derive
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
# Derive

In this step the agent of the derive role reads the frozen captured layer and writes the derived layer, meaning quantities, datings, states of description, statements, reconciliations, representations and the claims that relate records to each other. Each claim is a proposal that points back to the record and the field it came from. The files are given in [Formats](formats.md#derived-claims). After this step the build runs again from [Freeze](freeze.md).

## Read from a snapshot and register yourself

1. Register your session in `register/producers.csv` with the session role `derive`, as [Survey](survey.md#register-yourself-as-producer) describes.
2. Read the records from the latest snapshot, after checking its manifest as [Freeze](freeze.md) describes, so that every claim refers to a record that no longer changes. Write the snapshot id into the journal entry of the run.
3. Write only the derived files. An error you find in a record goes to the survey role as a data note.

## Point every claim to its record and field

A claim that cannot be traced to the words it was read from cannot be checked or decided.

1. Give each claim its `record_id`, the column it was read from in `from_field`, and the exact span of that column in `wording`, unchanged.
2. Set `asserted_by` to `source` when the source itself states the claim, for instance a count in its extent field or an authority identifier in its register. Set it to `survey` when the case concluded, counted or matched it.
3. Never paraphrase the source in `wording`, and never fill a missing part. A claim that lacks a part stays without it and gets a data note.

## Derive by rule where a rule suffices

Where a rule or a mapping can read a field, write the rule into `register/rules.csv` with the kind `derivation`, implement it in `scripts/` and let a rule run produce the claims. A rule can be inspected, tested and run again, and the researcher decides it once for all its claims.

1. Register the rule run as a producer with the rules it applied.
2. Give each claim the `rule_id` that produced it.
3. When the researcher doubts a rule, keep applying it, implement the proposed alternative beside it, and print the counts of both readings without writing the register. Put the decision as a question that a yes answers for the alternative, with one worked record and the counts. In the person case two independent readers disagreed with several rules of the build, each rule was doubted, both readings were built with their counts, and the researcher decided on the counts.
4. A rule the researcher confirms lets its rule run produce confirmed claims, except statements whose link rests on a name match, which only a person confirms.

Where an LLM must read a record, record the exact model and the prompt checksum in the producer row and keep the raw answer per claim under `register/raw/<producer_id>/<claim_id>.txt`. When repeated readings of the same record differ, write a data note for the person. In the person case image readings of museum objects differed between runs, and an earlier reading that was saved without model and prompt could not be used as evidence.

## Quantities and datings

1. Read a quantity from the field that states it, usually `extent`, into `quantities.csv`. Keep the source's form in `wording`, the number in `value`, the unit as the source names it in `counting_unit` and the precision the source gives.
2. Record a count of your own as a quantity of its own with `asserted_by` set to `survey`. A stated and a counted quantity that differ both stay. In the regional case a finding aid gave a number of documents that belonged to a separate group within a holding, and recording it as the number of letters would have been wrong.
3. Add quantities only when unit and record are the same. Never convert letters into sheets.
4. Read a dating from `date` into `datings.csv` with its earliest and latest bound. A bound stays as precise as the source, so a year stays a year, and an undated entry gets no dating.

## States of description (holdings extension)

For each pair of source and holding record, write one row to `states.csv` with the deepest level down to which the source describes the holding and its coverage. Coverage is `complete`, `selection` with the words of what the source records, or `not-stated`. A percentage needs a total in the same unit stated by a source. Two sources that describe one holding at different depths both keep their state.

## Statements and reconciliations (relations extension)

1. Write one statement per connection of a record with a person, body, place or subject in `statements.csv`. A record connected through two fields gets two statements.
2. Set the meaning from the case's list in `knowledge/data.md`. Where the source does not say in what sense it connects the record, list the candidate meanings and set `meaning_decided` to `no`.
3. Set the type of evidence (structured field, index or heading, running text) and the control of the link (`authority`, `source-term`, `name-match`). A link by name match is a lead.
4. Give a place or person in a title only the role the source states. A place in the title of a letter may be the place of dating or the destination, and the wrong role puts the letter in the wrong town.
5. Keep identifiers apart from terms. A feast, a narrative cycle, a name string, or a street or institution named after a person concerns the person and is never the person. Connect such a term to the entity by a statement with a meaning, never by a reconciliation.
6. Write a reconciliation of a local entity with an authority file into `reconciliations.csv` with every candidate entry. Set `asserted_by` to `source` when the source gives the identifier, and leave `decided` at `no` while more than one candidate remains.

## Claims between records

Records belong together only through claims in `links.csv`.

- `same-item` says that two or more records describe the same physical object. Records from different dates about one object, such as an auction entry and the catalogue of the present holder, are related this way and never merged. Only a same-item claim a person has confirmed gets an `item_id`.
- `same-text` says that records concern one text on different carriers, such as a draft and the letter sent.
- `same-unit` says that two sources describe the same holding, such as a portal and the local finding aid.
- `copy-of` says that an entry of an aggregator copies an entry of another source.

The agent proposes these claims with the evidence in `wording` and puts them before the person in groups, with the records side by side.

## Representations

Write a representation to `representations.csv` when a source evidences a digital stand-in for what a record describes, with its form, kind of content, portion shown, address, provider and rights as stated. A link to a facsimile says nothing about the reading room, and a transcription in an edition says nothing about the rights to reuse it, so each gets its own row and its own evidence.

## How the derived layer differs by kind of case

A regional or material-bound case derives mainly quantities, datings and states of description, and relates a portal's entries to the local finding aid by `same-unit` or `copy-of`. A person- or subject-bound case derives mainly statements and reconciliations, and relates records across changing custody by `same-item` and drafts to sent letters by `same-text`.

## What goes before the person

- the list of meanings and asserting parties, each with a worked record
- every doubted rule, with the counts of each reading and a worked record
- the statements with undecided meaning and the reconciliations with several candidates
- the proposed same-item, same-unit and copy-of claims, with the records side by side
- the quantities whose reference is ambiguous, and every count of the case's own that is to be published, because it is a new claim

The person decides each, and the agent records the decision as [Human decisions](human.md) describes.

## Result of this step

The derived files hold claims that each name their record, field, wording, asserting side, rule or producer and status. The raw answers of LLM readings are kept. The questions above are before the person, and the register is ready for the next snapshot.
