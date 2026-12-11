---
title: Viewer data contract
project:
  name: Findbuch
  repository: findbuch-template
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-10
updated: 2026-12-10
language: en
version: "0.1.0"
generated-with: Claude Code (Claude Opus 5.5)
related: [interface-plan, model, specification, procedure/explore, procedure/release]
---
# Viewer data contract

The viewer reads one JSON file per case, the projection, and never the register or the graph. A case build writes it from its built graph with `tools/build_projection.py`, which validates it against [model/viewer.schema.json](../model/viewer.schema.json) before writing. The schema is canonical for the shape of every field. This document says what each part means, where the build takes it from in the [model](model.md), and which decisions the build takes so that the viewer computes no relation, status or count, as [explore](procedure/explore.md) requires. The contract is version `findbuch-viewer/0.1`, written in the field `contract`. It is a proposal of an LLM agent and serves the [work page](design.md#work-page).

## Parts of a projection

| Part | Holds | Taken from |
|---|---|---|
| `case` | key, title, language of the labels (`de` or `en`), whether the data are invented, and the count unit of the case | the arguments of the build, the unit from `model/core.ttl` |
| `release`, `built`, `snapshot`, `modelVersion` | local or public release, build time in UTC, freezing time and manifest checksum of the snapshot, model draft | the arguments, the snapshot node, `owl:versionInfo` |
| `levels` | the closed level list in its order, holding group to piece | the model |
| `producers` | every LLM agent, rule program and person, with kind, label and version | `findbuch:llmName`, `findbuch:function`, `findbuch:checksum` |
| `holders` | every group a source stands under, with label, kind, place, kinds of not-knowing and counts | holder connections, `schema:latitude` and `schema:longitude` of the local node |
| `sources` | every source with title, kinds, address, its group and holders, its statement, a search field and its rows | the source, its reaches and gaps |
| `records` | every record with source, label, identifier, level, the record it stands within, holders, selection state, datings, quantities and proof state | the record and its derived claims |
| `links` | every link with kind, records, whole or original and proof state | `findbuch:Link` |

Keys are the local names of the nodes where they are unique in the graph and the full IRI otherwise, so a key in the address of the viewer stays short and still names one node.

## Holders

A record takes its holders as FR-27 of the [specification](specification.md) defines them, from the holder connection that is not rejected at the record itself or at the nearest record above it on its path of `findbuch:within`, and through a link of the kind part of that is not rejected, from the whole. A holder text without a connection derives no holder. A source stands under its one holder, under the group `_several` when its records name more than one, and under the group `_none` when they name none, which includes every source without records. Each group carries the number of its sources, of its sources per statement and of its reaches and gaps per status, so that a view can name them without counting.

A place is a pair of latitude and longitude on the local node of the holder. The model leaves it to the case, because a local node is typed outside the model (FR-25). A holder without a place carries the kind of not-knowing `unplaced`.

## Rows of a source

Every reach and gap of a source is one row. A row that names no record, no part in words, no concept and no local node concerns the whole source, and every other row is a part named by what it concerns: the identifier and label of its record, its words, the label of its local node or the labels of its concepts. Rows stand whole first and then by key.

A reach row carries its unit, the entries taken, the entries in the source where measured, the deepest level, and a state from its two counts.

- `complete`, entries taken equal to entries in the source
- `partlyTaken`, fewer taken than the source has
- `nothingTaken`, none taken from a counted source
- `notCounted`, the entries in the source unknown

The shapes require entries taken and forbid more taken than the source has, so no other state exists. A gap row carries its kind as its state and its query where it has one. The statement of a source is the state of its first whole row that is not rejected, `partsOnly` when only parts are recorded, and `noStatement` when nothing is.

## Proof state

Every row, record, dating, quantity and link carries a proof state.

- `asserter`, source or survey, and null for a record, which does not say who asserts it (FR-01)
- `producer` and `producerKind`, an LLM agent, a rule program or a person
- `status`, proposal, confirmed, confirmed by rule, doubted or rejected, read from the built graph
- `decision`, the latest decision of a person on the node with its verdict, its time and the function of the person, who is recorded without a name (FR-12)

The build reads every status and computes none, because only `tools/compute_status.py` sets a status. A record or claim without a status stops the build with the instruction to run that step. Confirmed by rule occurs only on quantities and datings (FR-11).

## Kinds of not-knowing

The kinds form a closed list, which the schema names. Each kind the graph holds is the value of an item. The last two lie outside the graph and are never a value, and the viewer states them where they matter.

| Kind | On | From |
|---|---|---|
| `absenceStated` | gap row | a gap of the kind absence stated |
| `noResult` | gap row | a gap of the kind searched without result, with its query |
| `notChecked` | gap row | a gap of the kind not checked |
| `partlyTaken` | reach row | entries taken below entries in the source |
| `notCounted` | reach row | no entries in the source |
| `nothingTaken` | reach row | no entry taken from a counted source |
| `undated` | record | no dating that is not rejected |
| `unplaced` | holder | no place on the local node |
| `notListed` | none | a source the survey never listed is unknown to the graph |
| `noHolderStatement` | none | an interval in the history of a thing between datable holder statements, which a later model version may derive |

## Counts and units

Every count names what it counts. The case names its count unit, and every reach names its own. Counts in different units are never added, by the build or by the viewer. Holder counts count sources and rows, and a view that shows them labels them so.

## Withheld entries

A source or row whose key the build is given with `--withhold` keeps its key, counts, state and proof state and loses its title, address, query and part label. The rows of a withheld source are withheld with it, and its records are left out. The list of keys is a negative selection, so a case derives it from the positive selection of its grant files, as its [release](procedure/release.md) requires. The counts of a withheld entry still shape the figure, which is a known effect of keeping them. The template defines no protection rules of its own.

## Search fields

Holders, sources and records carry a search field in lower case, with German umlauts folded and other diacritics stripped, so that a view can match substrings without a search library. The work page has no search.

## Checks

`tests/check_projection.py` projects the test fixture together with `tests/fixtures/viewer-extension.ttl`, which adds what the first slice needs, and requires that the union conforms to the shapes, that its statuses follow from its decisions, that the projection conforms to the schema and equals the committed projection of the viewer, that every status, producer kind and kind of not-knowing the graph can hold occurs, and that holders follow FR-27. It shows that the build refuses an unbuilt graph and that the schema rejects planted faults. The viewer checks the contract version and the structure it relies on when it loads a projection.
