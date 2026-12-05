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

This document states what a Findbuch is, how the procedure runs from the first question to an accepted release, and who acts at each step.

## What a Findbuch is

A Findbuch in the sense of this repository is a register of evidence about holdings. An entry states what exists, which institution keeps it, how deeply a finding aid describes it and at which place of the source that is stated. The register collects references. It copies no content and replaces no catalogue, and every entry leads back to the finding aid it was taken from.

In archival usage a Findbuch is the finding aid of a single holding. Here the word names a register across many institutions and their finding aids.

A Findbuch is worth building where material on one subject is spread over many institutions that describe it at different depth, so that a researcher today has to consult the catalogues one by one.

## What you have at the end

- a register of entries, each with its place of evidence, its producer and its status
- a frozen state of that register with checksums
- a knowledge graph built from the frozen state
- a static exploration interface that searches by fixed rules and uses no LLM at runtime
- a record of what was checked, by which kind of check, and what a subject expert accepted

## Who acts

Three kinds of actors take part, and every procedure document names which of them acts.

- LLM agents survey sources, write the register, build and check. Everything an agent produces is a proposal.
- The researcher who owns the case decides its scope, its rules and its release, and settles every question the procedure reserves for a person.
- A subject expert judges whether the entries are warranted by the sources and fit the purpose. The researcher may be that expert.

Where several agent sessions work on one case, one session writes the register and the others read it. The roles and handovers follow Research Mission Control, and a case that runs with a single agent keeps the same order of steps.

## Course of the procedure

1. [Scope](scope.md). The researcher and the agent write the scope rule of the case and the terms it needs.
2. [Sources](sources.md). The agent finds the sources and writes a profile for each, with its population and its selection rule.
3. [Survey](survey.md). The agent records entries from the sources, each with its place of evidence.
4. [Freeze](freeze.md). The register is frozen with a manifest and checksums before anything is built from it.
5. [Graph](graph.md). The agent builds the knowledge graph from the frozen state.
6. [Checks](checks.md). Verification and agentic review run before every build, and scholarly validation before a release.
7. [Release](release.md). A view is released per audience and purpose.
8. [Explore](explore.md). The exploration interface is built and accepted against research questions.

The steps repeat. A finding at a later step goes back to the step that owns it, so an error in an entry returns to the survey and is never corrected downstream. [Human decisions](human.md) lists what the person decides, [Pitfalls](pitfalls.md) the failure patterns observed so far, and [Terms](terms.md) the vocabulary.

## Relation to Promptotyping

The procedure is a profile of Promptotyping, the working practice that translates research data and their contexts into research artefacts with LLM agents on the basis of a curated knowledge base. Promptotyping supplies the knowledge documents in `knowledge/` and the iteration from exploration to implementation. This profile adds the steps specific to a register of evidence. One feature sets it apart from most Promptotyping cases: the agents produce the research data themselves by reading finding aids, which is why the rule on proposals and the checks carry so much weight here.

## State of the procedure

The procedure is drawn from several projects of one author and has not been run by a fresh agent on a new case. No person has validated it. Each document names the limits known for its step.
