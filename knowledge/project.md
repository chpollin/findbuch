---
title: Findbuch template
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
version: "0.2.2"
authors: [Christopher Pollin]
generated-with: Claude Code (Claude Opus 5.5)
template:
  name: Project template
  version: "0.3"
  url: https://dhcraft.org/Promptotyping/templates/project.md
related: [INDEX, specification, model, model-alignment, model-method, journal, procedure/overview]
---
# Findbuch template

This repository is a template from which LLM agents, directed by a researcher, build a Findbuch for one case, a register across many sources of what archival, library and museum material is documented where, how deeply and how reliably. It holds the model the register is written in, the procedure the agents follow and the tests that keep both consistent. A case is started from a copy of the repository and continues this knowledge base in `knowledge/case/`.

## Purpose

A researcher looking for material on a person, a holding or a region needs to know which catalogues, inventories, databases, editions, bibliographies, reports, aggregators and datasets describe it and how far each entry can be trusted. The template lets agents collect those entries at scale while one person stays in control of what counts as established. In archival usage a Findbuch is the finding aid of a single holding, and here the word names a register across many sources.

## Scope

The template covers two kinds of case, a regional or material-bound case that asks what the institutions of a region hold of a kind of material, and a person- or subject-bound case that asks which records connect with a person, body, place or subject wherever they are kept. It covers the model with its core and building blocks, the procedure from scope to views, and checks of the model on invented data. The template ships a general viewer and the build of its projection. The scripts of a case and any view of its own are written in the case.

## Decided

The researcher decided the terms, their names and the shape of the model in the course of drafts 0.7 to 0.9.1, including the claim structure, the status logic and the namespace. The wording of the individual definitions and scope notes was written by agents and has not been accepted sentence by sentence. The points below are decided in this sense.

- A Findbuch aggregates metadata records and never holds the originals.
- The work runs in two layers. The captured layer keeps each entry as its source gives it, and the derived layer holds what agents, rules and persons read out of it, each claim pointing back to its record.
- Everything an agent produces is a proposal, and only a person confirms, doubts or rejects, by a dated decision. The status of an entry is a function of the decisions, and only a quantity or dating that a rule program derived under rules a person confirmed holds without a decision on itself, as confirmed by rule, a status of its own.
- The model is an application profile with RDFS classes and properties, SKOS value lists and SHACL shapes. It states no axioms beyond domain, range, subclass and sub-property statements, assumes no reasoner and is validated without inference.
- The model is one vocabulary file and one shapes file. Its terms group into a core every case needs and building blocks a case adds, and a term stays only where a real case uses it.
- The vocabulary has one namespace, `findbuch:`, for all classes, properties and value lists, with a naming rule that keeps classes, properties, lists and values apart. Its permanent address is the hash namespace `https://chpollin.github.io/findbuch#`, and each term resolves to its section of the specification page. The shapes have the prefix `fbs:`. A case keeps its data and its own lists in one case namespace with a short prefix, such as `styria:` or `charlemagne:`.
- The model reuses established vocabularies by alignment. It keeps its own terms, states subclass axioms to PROV-O where they hold and names every other correspondence with `rdfs:seeAlso`, as [model-alignment.md](model-alignment.md) lists them. An export into established vocabularies is built from the alignment later.
- A record is a metadata record in the library sense, the described thing as one source describes it, in the manner of a provider proxy of EDM, and makes no statement about which object that is. It is no claim and does not say who asserts it. A record lies within another only in the same source. Records of different sources belong together only through a link, whose kind says whether they describe the same thing or the same text, whether one belongs under a holding the other describes, or whether one is a copy of the other.
- Reuse runs by definition where a definition truly fits, as `findbuch:within` is a sub-property of `dcterms:isPartOf`, `findbuch:decidedOn` of `dcterms:created` and `findbuch:producedBy` of `prov:wasAttributedTo`, and records and claims take working notes in `skos:note` and further addresses in `rdfs:seeAlso`. The vocabulary states no axiom to RiC-O, ORE or EDM.
- An agent may check an existing claim by reading it, and the reading may give an outcome, agrees, doubts or contradicts. The outcome is a hint for the person and never a status.
- The model documents explain the model in Turtle, and JSON-LD appears once, where the procedure shows how a case delivers its data.
- The model is developed by SAMOD, as [model-method.md](model-method.md) describes, and a case that meets a pattern the model does not cover proposes it as a scenario.
- A case chooses its working format and keeps the knowledge of the case in `knowledge/case/`, and it changes neither the model nor the template's own knowledge documents.

## State

The procedure is drawn from two reference cases of one author, a regional case on letters and personal documents in the holdings of one region and a person case on how collections in several countries describe one historical person. Every case named in the template appears only in invented form. LLM agents wrote the model and the procedure, a researcher corrected them at the points that shaped the model, and a fresh agent has tried the procedure twice. No person with archival or library subject knowledge has validated the model, the questions or the procedure.

The working assumption is that the knowledge structure, meaning fixed terms, the rule that agents only propose, and gaps that are marked, is what lets one person stay in control of work done by several agents. In the reference cases the structure records every entry as a proposal and marks what is undecided. No person has yet decided on single entries in either case, and the person case holds one decision about rules, so the assumption rests on what the structure records and has not been tested against a comparison.
