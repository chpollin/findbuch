---
title: Terms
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
# Terms

The terms of the model are defined in [schema/glossary.md](../schema/glossary.md), which is canonical. The procedure uses them in that sense and does not redefine them. Where a procedure document and the glossary differ, the glossary holds, and the agent reports the difference as a data note on the template.

## Terms of the model

Source, Record, Item, Representation, Place of evidence, Snapshot, Claim, Quantity, Dating, Reconciliation, Empty result, Reach, Producer (an LLM agent with its exact model, a person by role, or a rule run), Rule and Decision belong to Findbuch Core. The claims between records are same item, same text, same unit and copy of. The holdings extension adds the level of a record and the State of description with depth and coverage. The relations extension adds the Statement with meaning, type of evidence and control of the link.

The status values are proposal, confirmed, doubted and rejected. The selection state of a record is selected or candidate. The three empty cases are not checked, searched without result and absence stated by the source.

## Terms of the procedure

These terms name parts of the work that the model does not represent.

### Findbuch

The aggregation of metadata records from many sources that a case builds. In archival usage the word names the finding aid of a single holding.

### Finding aid

A catalogue, inventory, list or database by which an institution describes what it keeps. It is one kind of source among several.

### Register

The working files in `register/` that the survey and derive roles write, as [Formats](formats.md) gives them. A snapshot freezes the register, and the graph is built from the snapshot.

### Kind of case

Regional or material-bound, or person- or subject-bound, as [Overview](overview.md#two-kinds-of-case) describes.

### Scope rule

The sentence against which the survey tests whether an entry belongs to the case, written in [Scope](scope.md).

### Selection rule

A rule by which records are selected from one source. It is a Rule of the model with the kind `selection`.

### Population

Everything a source offers in one counting unit, from which a selection rule selects. Its size is part of the Reach.

### Probe

The comparison of a selection rule's result with a second route to the same entries, listing misses and false hits.

### Known-item list

The versioned list of entries known beforehand, with the result each selection rule is expected to give for them.

### Data note

A report by one role about an error in a file another role owns, resolved by the owning role.

### Manifest

The list of every file of a snapshot with path, byte count and SHA-256.

### Case catalogue

The competency questions of the case with their concrete parameters, expected answers and places of evidence, against which checks run.

### Projection

A selection from the graph for one audience and purpose, built by positive selection as [Release](release.md) describes.

### Verification, agentic review, scholarly validation

Verification tests a result against a requirement written down in advance, best as code that can fail. Agentic review is the examination by an LLM agent against named criteria, and its findings are evidence. Scholarly validation is the judgement of a person with subject knowledge whether a result is warranted by the sources and fits the purpose.
