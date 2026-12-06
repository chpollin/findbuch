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
updated: 2026-12-06
language: en
version: "0.1.0"
generated-with: Claude Code (Claude Opus 5.5)
related: [overview, case-files, survey, freeze, human-decisions, ../model]
---
# Derive

The agent of the derive role reads the frozen captured layer and writes the derived layer, meaning quantities, datings, connections, reconciliations, representations and the links that relate records to each other. Each claim is a proposal that points back to the record and the field it came from, and its fields are those of its class in [model.md](../model.md). After this step the build runs again from [Freeze](freeze.md).

## Start from a snapshot

1. Write your producer entry with the session role derive, as [Survey](survey.md#register-yourself-as-producer) describes.
2. Read the records from the latest snapshot after verifying its manifest, so that every claim refers to a record that no longer changes, and write the snapshot id into the case journal.
3. Write only derived claims, readings and entities. An error you find in a record goes to the survey role as a data note.

## Point every claim to its record and field

A claim that cannot be traced to the words it was read from cannot be checked or decided.

1. Give each claim its record, the captured field it was read from and the exact span of that field as its quote, unchanged. A claim that names its field with `findbuch:fromField` needs the quote. Its place of evidence may lie in another source than its record, as when a portal serves images of a letter a catalogue describes.
2. Mark a claim as asserted by the source when the source itself states it, for instance a count in its extent field or an authority identifier in its register, and as asserted by the survey when the case concluded, counted or matched it.
3. Never paraphrase the source in the quote, and never fill a missing part. A claim that lacks a part stays without it and gets a data note.

## Derive by rule where a rule suffices

Where a rule or a mapping can read a field, write it as a derivation rule, implement it in `scripts/` and let a rule program produce the claims. A rule can be inspected, tested and run again, and the researcher decides it once for all its claims.

1. Register the rule program as a producer, one node per version with the checksum of that version, and give each claim the rules that produced it.
2. When the researcher doubts a rule, keep applying it, implement the proposed alternative beside it, and print the counts of both readings without writing the register. Put the decision as a question that a yes answers for the alternative, with one worked record and the counts. In the person case two independent readers disagreed with several rules of the build, both readings of each doubted rule were built with their counts, and the researcher decided on the counts.
3. An entry of a rule program is confirmed once every rule it names is confirmed, except a connection whose identity rests on a name match and an open connection or reconciliation, which only a person settles. The build computes this, and nobody writes the status by hand.

Where an LLM must read a record, record each reading with its producer, an LLM agent that names its LLM and the checksum of its prompt, the question put and the answer given, as [model.md](../model.md#readings) shows, and let the claim name the readings it rests on. Keep the unparsed output as the raw answer of the reading or under `register/raw/<producer_id>/<claim_id>.txt`. When repeated readings of the same record differ, write a data note for the person. In the person case image readings of museum objects differed between runs, and an earlier reading saved without model and prompt could not be used as evidence.

## Quantities and datings

1. Read a quantity from the field that states it, usually the extent. Keep the source's form in the quote, the number as value and the unit as the source names it. Give a precision only where the source qualifies the number, as with ca., at least or at most, and leave it out where the source gives the number without a qualifier. Where the number refers to a part of the holding, such as the letters of one writer, say so in words with `findbuch:refersTo`.
2. Record a count of your own as a quantity of its own asserted by the survey. A stated and a counted quantity that differ both stay, and two differing extent statements are two quantities. In the regional case a finding aid gave a number of documents that belonged to a separate group within a holding, and recording it as the number of letters would have been wrong.
3. Add quantities only when unit and record are the same, and never convert letters into sheets.
4. Read a dating from the date field with its earliest and latest bound. A bound stays as precise as the source, so a year stays a year, and an undated entry gets no dating. A dating may carry a precision, as approximate for a source that writes ca. and inferred for a date the source sets in square brackets, and says with `findbuch:refersTo` what it dates, such as a postmark or a print, where that differs from what the record describes.

## States of description

How deep a source describes a holding is the deepest level of its reach. How completely it describes the holding is an open scenario in the template's [journal](../journal.md). A case that needs it sends it as a data note to the survey role, which writes it in words as a `skos:editorialNote` of the holding record. A percentage needs a total in the same unit stated by a source.

## Connections and reconciliations

1. Write one connection per relation of a record with a person, family, body, place or subject. A record connected through two fields gets two connections.
2. Take the role from the core or the case list. Where the source does not say in what role it connects the entity, give all roles in question, which leaves the connection open. A holder the source states is a connection of the role holder, and the records within a holding take it from there unless they state another.
3. Give the basis and the control of identity. A connection by name match is a lead.
4. Give a place or person in a title only the role the source states. A place in the title of a letter may be the place of dating or the destination, and the wrong role puts the letter in the wrong town. A role inferred from how a catalogue arranges its entries stays a proposal asserted by the survey.
5. Keep identifiers apart from terms. A feast, a narrative cycle, a name string, or a street or institution named after a person concerns the person and is never the person. Connect such a term to the entity by a connection with a role, never by a reconciliation.
6. Write a reconciliation of a local entity with an authority file with every candidate entry. It is asserted by the source when the source gives the identifier, and it stays open while more than one candidate remains.

## Links between records

Records belong together only through links, as [model.md](../model.md#belonging-together) describes. Records from different dates about one object, such as an auction entry and the catalogue of the present holder, are related by a link of the kind same thing and never merged, and a link may name all the records of one thing at once. Two sources that describe one holding are related by a link of the kind same thing as well, drafts and sent letters by a link of the kind same text, a record that belongs under a holding another source describes by a link of the kind part of, which names the holding record as its whole, and an aggregator's copy of another source's entry by a link of the kind copy, which names the record passed on as its original. The agent proposes these links with their evidence and puts them before the person in groups, with the records side by side.

## Representations

Record a representation when a source evidences a digital stand-in for what a record describes, with its form, kind of content, portion shown, address and rights as stated. Its place of evidence may lie in the source that serves it while its record lies in another. A link to a facsimile says nothing about the reading room, and a transcription in an edition says nothing about the rights to reuse it, so each gets its own entry and its own evidence.

## By kind of case

A regional or material-bound case derives mainly quantities and datings, and relates a portal's entries to the local finding aid by links of the kind same thing, part of or copy. A person- or subject-bound case derives mainly connections and reconciliations, and relates records across changing custody by links of the kind same thing and drafts to sent letters by links of the kind same text.

## What goes before the person

- the case lists of roles and asserting parties, each with a worked record
- every doubted rule, with the counts of each reading and a worked record
- the open connections and the reconciliations with several candidates
- the proposed links of the kinds same thing, same text, part of and copy, with the records side by side
- the quantities whose reference is ambiguous, and every count of the case's own that is to be published, because it is a new claim

The person decides each, and the agent records the decision as [Human decisions](human-decisions.md) describes.
