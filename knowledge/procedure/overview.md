---
title: Overview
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
# Overview

This document tells the agent what a Findbuch is, in which order the steps run, which roles the agents take and where the knowledge of a case is written.

## What a Findbuch is

A Findbuch aggregates metadata records from many sources, such as catalogues, inventories, databases, editions, bibliographies, reports, aggregators and datasets. It never holds the originals. Its unit is the metadata record, and its purpose is to let a person search what is documented where, how deeply, and how far each entry can be trusted. In archival usage a Findbuch is the finding aid of a single holding, and here the word names a register across many sources.

The work runs in two layers.

- The captured layer holds each record as its source gives it, with its text fields unchanged (title, description, identifier, extent, date, holder as worded), its source and its place of evidence. The captured layer alone gives a first searchable Findbuch.
- The derived layer holds what agents and rules read out of the records, namely quantities, datings, statements about persons and subjects, reconciliations with authority files, states of description, and claims that relate records to each other. Each derived claim points back to the record and the field it came from.

Everything an agent produces is a proposal. Only a person confirms, doubts or rejects, by a dated decision. The survey also records its own gaps, meaning sources not checked, searches without result, absences the source states, and how much of each source was taken (reach). Records are related only by claims of four kinds, same item (the same physical object, and only a confirmed claim names an item), same text (a draft and the sent letter), same unit (the same holding in two sources) and copy of (an aggregator's copy of a catalogue entry).

The terms are defined in [schema/glossary.md](../schema/glossary.md), and [Terms](terms.md) adds the few the procedure needs beyond the model.

## Two kinds of case

A case is either bound to a region or a kind of material, or bound to a person or subject. The kind decides the extension of the model, the shape of the survey and the main views, and [Scope](scope.md) settles it first.

- A regional or material-bound case asks what institutions of a region hold of a kind of material and how deeply they describe it. Its unit of orientation is the holding, the list of institutions can often be closed against a public register, and it uses the holdings extension with level, state of description, depth and coverage.
- A person- or subject-bound case asks which records connect with a person, body, place or subject, wherever they are kept. Its unit is the single record, the list of sources stays open, material may have changed hands, and it uses the relations extension with statements, meanings, types of evidence and control of the link.

A case may use both extensions. Each step names where the two kinds differ.

## Roles of the agents

Several agent sessions work on a case in separate roles, each with its own context.

- The survey role finds and profiles the sources and writes the captured layer.
- The derive role reads the frozen captured layer and writes the derived claims.
- The check role checks entries against their places of evidence, runs the checks and prepares what a person validates. Of the register it writes only data notes.
- The build role freezes snapshots, builds the graph, the release and the views.
- The stranger role uses the result as an outsider would, with the research questions and without the knowledge of the other sessions, and reports where it could not find its way.

With a single harness the roles run as separate sessions with fresh context. The check and stranger sessions never start from the context of the session whose work they check. Each role writes only the files [Formats](formats.md) assigns to it and sends everything else as a data note.

The working assumption of the method is that the knowledge structure, meaning fixed terms, the rule that agents only propose, and gaps that are marked, is what lets one person stay in control of work done by several agents. The author has observed this in the reference cases. It has not been tested against a comparison.

The persons are the researcher who owns the case and decides what [Human decisions](human.md) reserves, and a subject expert who judges whether entries are warranted by the sources. The researcher may be that expert.

## Order of the steps

1. [Scope](scope.md). Kind of case, subject, scope rule, levels, kinds and counting units.
2. [Sources](sources.md). A profile for each source with its selection rule and reach.
3. [Survey](survey.md). The captured layer, record by record, with places of evidence and empty results.
4. [Freeze](freeze.md). A snapshot with manifest and checksums.
5. [Graph](graph.md). The graph in the terms of the model, validated against its shapes.
6. [Checks](checks.md). Verification, agentic review, use by the stranger, and the preparation of scholarly validation.
7. [Release](release.md). A selection per audience and purpose.
8. [Explore](explore.md). Views and search, accepted against the research questions.
9. [Derive](derive.md). The derived layer, after which steps 4 to 8 run again.

The first pass runs steps 1 to 8 on one source and gives a searchable Findbuch of the captured layer. Later passes add sources by steps 2 to 8 and add the derived layer by step 9. A finding at a later step goes back to the role that owns the file, so an error in a record is corrected in the survey and never downstream.

[Formats](formats.md) gives every file the steps write, [Human decisions](human.md) what the person decides, [Pitfalls](pitfalls.md) the failures seen so far and [Terms](terms.md) the procedure's own terms.

## Where the knowledge of a case is written

The procedure in `procedure/` and the model in `schema/` stay unchanged in a case. What holds in the case goes into `knowledge/`.

- `knowledge/project.md`, the charter from [Scope](scope.md)
- `knowledge/specification.md`, the user stories and competency questions of the case, the decisions on scope and rules, and the scenarios of patterns the model does not cover
- `knowledge/data.md`, the layout of the register, the mapping to the model, the case's own value lists and the list of snapshots
- `knowledge/sources/`, one profile per source
- `knowledge/journal.md`, what is open and how the case reached its state

The requirements of the model itself stay in [schema/requirements.md](../schema/requirements.md). A case writes its own competency questions in its specification, and the case catalogue of [Checks](checks.md) turns them into expected answers.

## When a case meets a pattern the model does not cover

The model is developed by SAMOD, as [schema/method.md](../schema/method.md) describes, and a case takes part in that cycle. When a source shows something the model cannot record, the agent models nothing at first.

1. Write the scenario in plain language into `knowledge/specification.md`, with one record of the source as example.
2. Write the user story and the competency question it raises, with the expected answer for that record.
3. Check whether the case's own value lists answer the question, for instance a new counting unit, object kind, meaning or level. If they do, add the values to `knowledge/data.md` and continue.
4. If they do not, the model needs a change. Put the scenario and the question before the researcher as a proposal for the template, and record the records concerned as data notes until it is decided. The case does not change `schema/`.

## State of the procedure

The procedure is drawn from two reference cases of one author, a regional case on letters and personal documents in the holdings of one region and a person case on how collections in several countries describe one historical person. Every case named in the procedure appears only in invented form. LLM agents wrote the procedure, no person has validated it, and it has been tried once by a fresh agent, whose findings this version takes up.
