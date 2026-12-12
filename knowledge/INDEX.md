---
title: Index
project:
  name: Findbuch
  repository: findbuch-template
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-05
updated: 2026-12-12
language: en
version: "0.1.2"
generated-with: Claude Code (Claude Opus 5.5)
template:
  name: Index template
  version: "0.5"
  url: https://dhcraft.org/Promptotyping/templates/index.md
related: [project, specification, model, model-method, model-alignment, journal, procedure/overview, procedure/case-files, procedure/scope, procedure/sources, procedure/survey, procedure/freeze, procedure/graph, procedure/checks, procedure/release, procedure/explore, procedure/derive, procedure/human-decisions, procedure/pitfalls, interface-plan, viewer-contract, design]
---
# Index

This knowledge base holds everything the Findbuch template knows, the model a case writes in, the procedure its agents follow and the state of the template. It is written for the agents and the researcher of a case and for whoever develops the template. A case adds its own documents in `knowledge/case/`, which the agent creates in its first session as [Case files](procedure/case-files.md#knowledge-documents-of-the-case) describes.

## Documents

| Path | Function | Routing question | Updated |
|---|---|---|---|
| [project.md](project.md) | Charter | What is the template, and what is decided? | on a change of purpose, scope or decisions |
| [specification.md](specification.md) | Specification | Which questions must the model answer, and why does each property exist? | on a new scenario or requirement |
| [model.md](model.md) | Domain knowledge | What does the model record, in its core and its building blocks, and how is it written? | with every change of `model/core.ttl` |
| [model-alignment.md](model-alignment.md) | Domain knowledge | Which established term comes closest to each term of the model, and how do they differ? | with every change of `model/core.ttl` |
| [model-method.md](model-method.md) | Method | How is the model developed and tested, and where do its rules end? | on a change of the tests or the method |
| [interface-plan.md](interface-plan.md) | Design | Which views does the general viewer offer, for which tasks, and how does it encode proof state and not-knowing? (proposal) | on a change of views, encoding or regime |
| [design.md](design.md) | Design | How is the first slice of the viewer built, which budgets does it keep, and what has the researcher said about its interfaces? (proposal) | on every change of the viewer's marks, layout or states |
| [viewer-contract.md](viewer-contract.md) | Data contract | What does the projection hold that a case build writes for the viewer, and how is each part derived from the graph? | on a change of `model/viewer.schema.json` or `tools/build_projection.py` |
| [journal.md](journal.md) | Journal | What is open, and how did the template reach its state? | at the end of every session |
| [procedure/overview.md](procedure/overview.md) | Procedure | Which kind of case, which roles, which order of steps? | on a change of roles or steps |
| [procedure/case-files.md](procedure/case-files.md) | Procedure | Where does a case write, and what does each entry hold? | on a change of the case layout |
| [procedure/scope.md](procedure/scope.md) to [procedure/derive.md](procedure/derive.md) | Procedure | What does the agent do in this step? | when a case finds a step that does not fit |
| [procedure/human-decisions.md](procedure/human-decisions.md) | Procedure | What does a person decide, and how is it recorded? | on a change of the status rule |
| [procedure/pitfalls.md](procedure/pitfalls.md) | Procedure | Which failures happened before? | when a case meets a new failure |

The steps between scope and derive are [sources](procedure/sources.md), [survey](procedure/survey.md), [freeze](procedure/freeze.md), [graph](procedure/graph.md), [checks](procedure/checks.md), [release](procedure/release.md) and [explore](procedure/explore.md), in the order the overview gives.

## Storage zones

- `knowledge/` holds the durable knowledge documents of the template, and `knowledge/case/` those of the case built from it.
- `model/` holds the model files, which are canonical for every definition, the JSON-LD context and the competency questions as query files. Its [README](../model/README.md) says what each file is.
- `tools/` holds the reference code a case runs, imports or copies into its `scripts/`, `acquire_source.py` for [Sources](procedure/sources.md#download-under-fixed-rules), `freeze_snapshot.py` for [Freeze](procedure/freeze.md), `compute_status.py` and `validate_graph.py` for [Graph](procedure/graph.md), and the build of the specification page, which writes into `_site/`, a folder git ignores. The page holds only what `model/` holds, and nothing from `knowledge/`.
- `tests/` holds the checks of the template and of its reference code, and `tests/fixtures/` their invented test data. Case agents do not read the fixtures or the expected answers in `tests/check_questions.py`.
- `register/`, `snapshots/`, `checks/`, `release/`, `scripts/` and `build/` exist only in a case, as [Case files](procedure/case-files.md#where-the-case-lives) describes. `register/` is working data, `snapshots/` frozen states that never change, and `build/` generated output that is never edited.

## Reading paths

- For a local letter index in CMIF, see [Synthetic correspondence export](procedure/release.md#synthetic-correspondence-export).

- Starting a case: [../SETUP.md](../SETUP.md), then [procedure/overview.md](procedure/overview.md), [procedure/case-files.md](procedure/case-files.md) and [model.md](model.md), then the step at hand. The building blocks in model.md follow once the case has chosen them.
- Continuing a case: `knowledge/case/journal.md` for what is open, then the step at hand and the case documents it names.
- Deciding on a proposal of an agent: [procedure/human-decisions.md](procedure/human-decisions.md), then the pattern of the claim in the model documents.
- Changing the model: [model-method.md](model-method.md), [specification.md](specification.md), the model documents and [journal.md](journal.md), since a change runs one SAMOD iteration with its tests.

## Convention

The knowledge base follows the [Promptotyping convention](https://dhcraft.org/Promptotyping/templates/convention.md), which explains the naming of files, the frontmatter schema and the routing of content to documents. The rules a case needs are these. Every document opens with YAML frontmatter holding `title`, `project` (with `name` and `repository`), `method` (with `name` and `url`), `status` (`draft` until the researcher accepts the document, and `active` for a journal), `created` and `updated` as ISO dates, `language`, `version` as a quoted semantic version, `generated-with` naming harness and model, and `related` listing the documents it builds on. Below it stands one first-level heading with the title. A journal puts `## Open` first and dated entries below, newest first. Links are relative Markdown links, and `tests/check_links.py` checks them.

## Terms

The terms of the model are defined in the model documents, quoted from the model files, and the procedure uses them in that sense. Where a procedure document and the model differ, the model files hold, and the agent of a case reports the difference as a data note on the template. These terms name parts of the work the model does not represent.

### Case catalogue

The competency questions of a case with their concrete parameters, expected answers and places of evidence, against which the checks run.

### Data note

A report by one role about an error in an entry another role owns, resolved by the owning role.

### Findbuch

The register across many sources that a case builds, aggregating metadata records about archival, library and museum material. In archival usage the word names the finding aid of a single holding.

### Finding aid

A catalogue, inventory, list or database by which an institution describes what it keeps. It is one kind of source among several.

### Kind of case

Regional or material-bound, or person- or subject-bound, as the [procedure overview](procedure/overview.md#two-kinds-of-case) describes.

### Known-item list

The versioned list of entries known beforehand, with the result each selection rule is expected to give for them.

### Manifest

The list of every file of a snapshot with path, byte count and SHA-256.

### Probe

The comparison of a selection rule's result with a second route to the same entries, listing misses and false hits.

### Projection

A selection from the graph for one audience and purpose, built by positive selection as [Release](procedure/release.md) describes.

### Register

The working data in `register/` that the survey and derive roles write. A snapshot freezes the register, and the graph is built from the snapshot.

### Scope rule

The sentence against which the survey tests whether an entry belongs to the case, written in [Scope](procedure/scope.md).

### Selection rule

A rule by which records are selected from one source, a rule of the model that selects.

### Verification, agentic review, scholarly validation

Verification tests a result against a requirement written down in advance, best as code that can fail. Agentic review is the examination by an LLM agent against named criteria, and its findings are evidence. Scholarly validation is the judgement of a person with subject knowledge whether a result is warranted by the sources and fits its purpose.
