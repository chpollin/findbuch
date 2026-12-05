---
title: Findbuch model, holdings extension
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
version: "0.2.0"
generated-with: Claude Code (Claude Opus 5.5)
template:
  name: Domain knowledge template
  version: "0.3"
  url: https://dhcraft.org/Promptotyping/templates/domain-knowledge.md
related: [model, model-relations, specification]
---
# Findbuch model, holdings extension

This document explains the extension `model/holdings.ttl` for cases that ask what institutions keep and how deeply it is described. It adds the level of a record and the state of description with depth and coverage, and it works on records, so the hierarchy of a holding is the hierarchy of its records in the source. The conventions of the snippets are those of [model.md](model.md#how-the-model-is-built).

## How deeply a source describes a holding

The catalogue of the estate of Anna Beispiel describes the estate as a whole and every piece in it, so its state of description of the estate reaches down to the single piece and covers the holding completely. An edition that prints a selection of the letters describes the same holding down to the single piece as well, but only for a part, and its state says in words what it selects. Each state belongs to the pair of one source and one holding record, so two sources that describe one holding at different depths both keep their state.

### State of description

`findbuch:DescriptionState`, German working word Erschließungsstand.

> How one source describes one holding: down to which level (depth) and how much of the named holding it records (coverage).

It belongs to the pair of source and holding record, so it lies in the source of that record. A property of the holding alone, such as "well described", is excluded.

### Level of description

`findbuch:levelList`, German working word Beschreibungsebene.

> The level at which a record describes material, from the holding down to the single piece.

- `findbuch:level-holding`, holding.
- `findbuch:level-part`, part of a holding.
- `findbuch:level-unit`, file, volume or folder. A folder, box, volume or file described as one. It is one level among others and not the unit of description in general, which may stand at any level.
- `findbuch:level-piece`, single piece.

The list is open, and a case adds levels of its own in a scheme that extends it. Only the core levels are ordered, by `skos:broader`. The level of a record is given as the source gives it, and the depth of a state of description is the deepest level down to which the source describes the holding. Only between core levels do the shapes check that a depth is not shallower than the level of its holding record and that a record is not placed within a record of a narrower level.

### Coverage

`findbuch:coverageList`, German working word Abdeckung.

> How much of a named holding a source describes.

- `findbuch:coverage-complete`, complete.
- `findbuch:coverage-selection`, selection. The source describes a selection of the holding, which the state of description names in words.
- `findbuch:coverage-unknown`, not stated.

A state whose coverage is a selection says in words what the selecting source records, since a selection can be named without numbers. Coverage is a different thing from `dcterms:coverage`, which names the spatial or temporal topic of a resource.

### In Turtle

<!-- fixture: musterland:r-estate musterland:catalogue musterland:agent musterland:snap -->
```turtle
musterland:state-estate-letters a findbuch:DescriptionState ;
    findbuch:inSource musterland:catalogue ;
    findbuch:ofRecord musterland:r-estate ;
    findbuch:depth findbuch:level-piece ;
    findbuch:coverage findbuch:coverage-selection ;
    findbuch:selection "Only the letters of Carl Muster are described piece by piece." ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy musterland:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot musterland:snap .
```

The questions US-02 and US-03 of the [specification](specification.md#epics-and-user-stories) ask how a source orders the records of a holding and how deeply each source describes it.
