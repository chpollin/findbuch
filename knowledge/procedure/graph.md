---
title: Graph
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
version: "0.1.2"
generated-with: Claude Code (Claude Opus 5.5)
related: [overview, case-files, freeze, checks, ../model]
---
# Graph

The agent of the build role converts a snapshot of the register into a graph in the terms of the model and validates it against the shapes. The graph in `build/` is regenerated from a snapshot and never edited by hand, so every correction goes back to the register.

## Map the register to the model

1. Read [model.md](../model.md), its core and the building blocks the case chose in [Scope](scope.md), and load the vocabulary `model/core.ttl` and the shapes `model/core-shapes.ttl`.
2. For a table format, write the mapping of every column to a class or property of the model into `knowledge/case/data.md`, one line per column. The captured fields map to the Dublin Core terms the model names for a record, and every selection state and kind of gap maps to its value in the model's lists. A further field of the source maps to a sub-property of `findbuch:field` the case declares, and a working note maps to `skos:note`. The register has no status column, since the build computes every status from the decisions and rules, and a status found in the register stops the build. Columns kept outside the graph, such as the probe state of a reach, are listed there too.
3. Load the case lists (object kinds, roles, asserting parties, kinds of reason of the probe, and any units or bases the model does not offer) from `register/case-lists.ttl` of the snapshot, where each is a SKOS scheme that names the core scheme it extends, as [model.md](../model.md#value-lists-and-case-schemes) and [Case files](case-files.md#how-a-case-declares-its-namespace) show.
4. Use a base address under the reserved domain `.invalid` for the case's own identifiers until the researcher decides where they resolve.

The researcher decides the case lists and the base address. A field the model cannot take is a pattern the model does not cover, as [Overview](overview.md#when-a-source-shows-a-pattern-the-model-does-not-cover) describes.

## Build and validate

1. Write the build script in `scripts/`. It reads the manifest checksum from `knowledge/case/data.md`, verifies the snapshot as [Freeze](freeze.md) describes, and writes the graph as Turtle and as JSON-LD with `model/findbuch.context.jsonld`. The build adds one snapshot node to the graph, a `findbuch:Snapshot` with that manifest checksum as `findbuch:checksum` and the time it was frozen as `dcterms:created`. No entry names it, since the graph describes one snapshot.
2. Make the build compute every status from the decisions and rules, as [model.md](../model.md#decision) defines it, and fail on a status written in the register, a value outside a list, a reference to a record or producer that does not exist, two decisions with the same time that disagree on the same node while no later decision of a person on that node settles them, and a decision dated after the snapshot was frozen. Before it validates, the build also fails on a case file that states a triple whose subject lies in the `findbuch:` namespace or declares a subclass of a class of the model, since a case that redefines a term of the model would pass the shapes it changed. It prints every such value with the entry it came from and never drops one silently. In the regional case values outside fixed lists were emptied without a message, and a material filter then found almost nothing. `tools/compute_status.py` computes the statuses and refuses a status in the input, an unsettled tie, a decision after the snapshot and a graph with decisions and no snapshot, and `tools/freeze_snapshot.py node` writes the snapshot node. The mapping of the register and the other refusals of this step are code the case writes.
3. Validate the graph against the shapes with SHACL, with inference none and the model file loaded into the data graph, as [model-method.md](../model-method.md#the-three-tests) describes. A large case graph can take too long to validate with pyshacl in one run. The case may then validate in partitions, in which every node is checked exactly once and the model files and case lists are loaded into each part. A shape that compares several nodes, such as the status against the decisions on an entry or the time of a decision against the snapshot, needs those nodes in the same part. rdflib writes the zone Z of an `xsd:dateTime` as +00:00 when it normalises literals, which the shapes reject, so a build that validates with rdflib and pyshacl switches `rdflib.NORMALIZE_LITERALS` off before every parse and validation, as [Checks](checks.md) describes. `tools/validate_graph.py` does this, validates whole or with `--partition-size` in parallel parts that carry what each shape reads across nodes, the decisions that point at a node included, and writes the results grouped by shape, path, constraint and message. Whether a result is a gap in the data or a fault of the mapping it leaves to the case, which records that judgement in `knowledge/case/data.md`.
4. For a table format, rebuild the register from the graph and compare every mapped cell with the snapshot as text. A conversion that drops a column, reorders rows or trims a leading zero from a shelfmark damages the evidence and stays invisible otherwise.
5. Compare two builds by sorted output, such as sorted N-Triples, or by graph isomorphism, never byte by byte on JSON-LD, whose serialisation order is not stable between runs.

The check role confirms that the build fails on purpose, with a test per failure condition that breaks one entry of a copy of the snapshot and expects the refusal.

## By kind of case

A regional case builds the levels and the records placed within other records first, then quantities, datings and reaches. A person- or subject-bound case builds the building block relations, with connections towards the local entities and their reconciliations. In the first pass, before Derive has run, the graph holds the captured layer only, on which a search and views by source, holder text and level can be built in [Explore](explore.md).

Validation shows that the graph keeps the rules of the model. Whether the records say what the sources say is established by the check role at the places of evidence. At the end of the step the case lists and the base address are before the researcher.
