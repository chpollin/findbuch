---
title: Graph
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
# Graph

The agent of the build role converts a snapshot of the register into a graph in the terms of the model and validates it against the model's shapes. The graph is a build artefact in `build/`. It is regenerated from a snapshot and never edited by hand, so every correction goes back to the register.

## Map the register to the model

1. Read [schema/README.md](../schema/README.md) and [schema/glossary.md](../schema/glossary.md), and load `schema/core.ttl` with the extensions the case chose in [Scope](scope.md).
2. Write the mapping of every column of [Formats](formats.md) to a class or property of the model into `knowledge/data.md`, one line per column. The captured fields map to the Dublin Core terms the model names for a record, and every status, selection state and empty case maps to its value in the model's lists.
3. Write the case's own lists, meaning object kinds, meanings, asserting parties, reasons of the probe and any counting units, levels or evidence types the model does not offer, into `knowledge/data.md`, each value with a definition and one worked record. The build generates SKOS concept schemes from these lists, as `example/example.ttl` shows under its case prefix.
4. Use a base address under the reserved domain `.invalid` for the case's own identifiers until the researcher decides where they resolve.

The researcher decides the case's lists and the base address. A column the model cannot take is a pattern the model does not cover, as [Overview](overview.md#when-a-case-meets-a-pattern-the-model-does-not-cover) describes.

## Build and validate

1. Write the build script in `scripts/`. It reads the manifest checksum from `knowledge/data.md`, verifies the snapshot as [Freeze](freeze.md) describes, and writes the graph as Turtle and as JSON-LD with `schema/findbuch.context.jsonld`.
2. Make the build fail on a value outside a list, a reference to a record or producer that does not exist, and a status that disagrees with the latest decision of a person in `decisions.csv`. It prints every such value with the row it came from and never drops one silently. In the regional case values outside fixed lists were emptied without a message, and a material filter then found almost nothing.
3. Validate the graph against the shapes of the model with SHACL, with inference set to none and the schema files loaded into the data graph, as [schema/method.md](../schema/method.md) describes for the worked example.
4. Rebuild the register files from the graph and compare every mapped column cell by cell with the snapshot, as text. Columns without a mapping, such as the internal `note`, are listed in `knowledge/data.md` as kept outside the graph. A conversion that drops a column, reorders rows or trims a leading zero from a shelfmark damages the evidence and stays invisible otherwise.

The check role confirms that the build fails on purpose, with a test per failure condition that breaks one row of a copy of the snapshot and expects the refusal.

## How the graph differs by kind of case

A regional case builds the holdings extension first, with levels, `within` relations between records of one source and states of description. A person- or subject-bound case builds the relations extension, with statements towards the local entities of `entities.csv` and their reconciliations. In the first pass, before Derive has run, the graph holds the captured layer only, which is enough for search and for the views of [Explore](explore.md) by source, holder text and level.

## Limits

Validation shows that the graph keeps the rules of the model. It does not show that the records say what the sources say, which the check role establishes at the places of evidence.

## Result of this step

`build/` holds the graph of one snapshot in Turtle and JSON-LD, validated against the shapes, with every mapped cell of the register rebuilt unchanged from it. The mapping and the case's own lists are in `knowledge/data.md`, and the lists and the base address are before the researcher.
