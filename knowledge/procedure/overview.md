---
title: Procedure overview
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
related: [case-files, human-decisions, pitfalls, ../model]
---
# Procedure overview

This document tells the agent of a case which kind of case it works on, which roles the sessions take, in which order the steps run and what to do when a source shows something the model cannot record. The model the steps write is described in [model.md](../model.md), and the terms of the procedure are defined in [INDEX.md](../INDEX.md#terms).

## Two kinds of case

A case is either bound to a region or a kind of material, or bound to a person or subject. Every case uses the core of the model. The kind decides which building blocks the case adds, the shape of the survey and the main views, and [Scope](scope.md) settles it first.

- A regional or material-bound case asks what institutions of a region hold of a kind of material and how deeply they describe it. Its unit of orientation is the holding, its list of institutions can often be closed against a public register, and it relies on the building blocks derivation and gaps of the survey.
- A person- or subject-bound case asks which records connect with a person, body, place or subject, wherever they are kept. Its unit is the single record, its list of sources stays open, material may have changed hands, and it relies on the building block relations.

A case may add any building block it needs, and one it does not use costs it nothing. Each step names where the two kinds differ.

## Roles

Several agent sessions work on a case, each in one role and with its own context.

- The survey role finds and profiles the sources and writes the captured layer.
- The derive role reads the frozen captured layer and writes the derived claims.
- The check role checks entries at their places of evidence, runs the checks and prepares what a person validates. Of the register it writes only data notes.
- The build role freezes snapshots and builds the graph, the release and the views.
- The stranger role uses the result with the research questions alone and reports where it could not find its way.

With a single harness the roles run as separate sessions with fresh context, and the check and stranger sessions never start from the context of the session whose work they check. Where the harness offers subagents, the session starts each check or stranger session as a fresh subagent whose brief holds only its inputs, for a check the snapshot id, the sample rule and the entries or case catalogue to check, for a stranger the address of the views and the user stories, and records what the subagent reports as a check run. Each role writes only what [Case files](case-files.md#who-writes-what) assigns to it and sends everything else as a data note.

The persons are the researcher, who owns the case and decides what [Human decisions](human-decisions.md) reserves, and a subject expert, who judges whether entries are warranted by the sources. The researcher may be that expert.

## Order of the steps

1. [Scope](scope.md). Kind of case, subject, scope rule, levels, kinds, units and fields.
2. [Sources](sources.md). A profile for each source with its selection rule and reach.
3. [Survey](survey.md). The captured layer, record by record, with places of evidence, gaps and reaches.
4. [Freeze](freeze.md). A snapshot with manifest and checksums.
5. [Graph](graph.md). The graph in the terms of the model, validated against its shapes.
6. [Checks](checks.md). Verification, agentic review, stranger use and the preparation of scholarly validation.
7. [Release](release.md). A selection per audience and purpose.
8. [Explore](explore.md). Views and search, accepted against the user stories.
9. [Derive](derive.md). The derived layer, after which steps 4 to 8 run again.

The first pass runs steps 1 to 6 on one source and ends with a validated graph of its captured layer, which is what a search is built on. For Release and Explore the template ships a projection build and a general viewer, and the case writes its grant selection and its search in `scripts/`. Neither step has yet been run in a reference case on a graph in the model. Later passes add sources by steps 2 to 8 and the derived layer by step 9. A finding at a later step goes back to the role that owns the entry, so an error in a record is corrected in the survey and never downstream. [Pitfalls](pitfalls.md) lists the failures seen so far, and the agent reads it before the survey and before the build.

## When a source shows a pattern the model does not cover

The model is developed by SAMOD, as [model-method.md](../model-method.md) describes, and a case takes part in that cycle. When a source shows something the model cannot record, the agent models nothing at first.

1. Write the scenario in plain language into `knowledge/case/specification.md`, with one record of the source as example.
2. Write the user story and the competency question it raises, with the expected answer for that record.
3. Check whether the case's own value lists answer the question, for instance with a new unit, object kind, role, basis, kind of source or field. If they do, add the values to `register/case-lists.ttl` and continue.
4. If they do not, the model needs a change. Put the scenario and the question before the researcher as a proposal for the template, and keep the records concerned as data notes until it is decided. The case changes nothing in `model/` and in the template's own knowledge documents.
