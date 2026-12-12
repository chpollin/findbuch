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
updated: 2026-12-12
language: en
version: "0.2.0"
generated-with: Claude Code (Claude Opus 5.5)
related: [interface-plan, model, specification, procedure/explore, procedure/release]
---
# Viewer data contract

The viewer reads one JSON file per case, the projection, and never the register or the graph. A case build writes it from its built graph with `tools/build_projection.py`, which validates it against [model/viewer.schema.json](../model/viewer.schema.json) before writing. The schema is canonical for the shape of every field. This document says what each part means, where the build takes it from in the [model](model.md), and which decisions the build takes so that the viewer computes no relation, status or count, as [explore](procedure/explore.md) requires. The contract is version `findbuch-viewer/0.2`, written in the field `contract`. It is a proposal of an LLM agent and serves the [work page](design.md#work-page).

## Parts of a projection

| Part | Holds | Taken from |
|---|---|---|
| `case` | key, title, language of the labels (`de` or `en`), whether the data are invented, and the count unit of the case | the arguments of the build, the unit from `model/core.ttl` |
| `release`, `built`, `snapshot`, `modelVersion` | local or public release, build time in UTC, freezing time and manifest checksum of the snapshot, model draft | the arguments, the snapshot node, `owl:versionInfo` |
| `levels` | the closed level list in its order, holding group to piece | the model |
| `producers` | every LLM agent, rule program and person, with kind, label and version | `findbuch:llmName`, `findbuch:function`, `findbuch:checksum` |
| `holders` | every group a source stands under, with label, kind, place, kinds of not-knowing and counts | holder connections, `schema:latitude` and `schema:longitude` of the local node |
| `sources` | every source with title, kinds, address, its group and holders, its statement, a search field and its rows | the source, its reaches and gaps |
| `records` | every record with source, label, identifier, level, the record it stands within, holders, selection state, datings, quantities, connections and proof state | the record and its derived claims |
| `links` | every link with kind, records, whole or original and proof state | `findbuch:Link` |
| `parties` | every local node with kind, its derived identity state and candidates, and what each source records of it | local nodes, their connections and reconciliations |

A connection of a record carries its key, the local node, the role term, the basis term where one is given, the control of identity (`authority`, `sourceTerm` or `nameMatch`) and its proof state.

Keys are the local names of the nodes where they are unique in the graph and the full IRI otherwise, so a key in the address of the viewer stays short and still names one node.

## Holders

A record takes its holders as FR-27 of the [specification](specification.md) defines them, from the holder connection that is not rejected at the record itself or at the nearest record above it on its path of `findbuch:within`, and through a link of the kind part of that is not rejected, from the whole. A holder text without a connection derives no holder. A source stands under its one holder, under the group `_several` when its records name more than one, and under the group `_none` when they name none, which includes every source without records. Each group carries the number of its sources, of its sources per statement and of its reaches and gaps per status, so that a view can name them without counting.

A place is a pair of latitude and longitude on the local node of the holder. The model leaves it to the case, because a local node is typed outside the model (FR-25). A holder without a place carries the kind of not-knowing `unplaced`.

## Rows of a source

Every reach and gap of a source is one row. A row that names no record, no part in words, no concept and no local node concerns the whole source, and every other row is a part named by what it concerns: the identifier and label of its record, its words, the label of its local node or the labels of its concepts. When a row targets both a record and a narrower scope in `findbuch:refersTo`, the label keeps the record and appends the scope in parentheses. A case calling `build()` may supply `scope_labels` as a dictionary mapping exact scope strings to concise display labels in the case language. Unknown and empty translations fall back to the original wording. The mapping changes neither the record nor the counts. Withholding a row suppresses both parts of its label. Rows stand whole first and then by key.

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

## Parties

The build writes one party per local node, in the order the work page reads them, the doubted first, then the open, the not reconciled, the identified and the rejected, within a state by the number of reconciliations still open and then by label. The kind is `person`, `family`, `body`, `place` or `subject`, from the type of the node.

The identity state follows from the reconciliations of the node under the rule of [US-15](specification.md#us-15-authority-matches), as the researcher decided on 11 December 2026.

| State | Holds when |
|---|---|
| `none` | the node has no reconciliation |
| `open` | it has candidates, none confirmed and none doubted |
| `doubted` | at least one candidate is doubted and none is confirmed |
| `confirmed` | at least one candidate is confirmed, whatever stands beside it |
| `rejectedOnly` | every candidate is rejected |

`identity` also counts the reconciliations by status, names the latest decision on any of them and lists each candidate with its target, its kind of match, its proof state and the records and sources it rests on. A source that a reconciliation rests on is evidence for the identity and does not make an occurrence.

`occurrences` holds one entry per source that records the node, in the order of the sources. `records` counts the records of that source with a connection of their own to the node that is not rejected, and `byState` splits them by the most open state of their connections into doubted, unreviewed and judged. `rejected` counts records whose connections are all rejected. `roleOpen` counts records whose connection has no role from the model, and `nameMatchOnly` those whose connections rest on a name match alone. Each role carries the records that hold it. These counts are inclusive, overlap and are never summed. `gaps` names the gap rows of the source whose entity is the node, so that a source with no record can still say that the survey searched it for the node. A holder is a party with the role holder on its own connections only, without the inheritance of FR-27.

## Counts and units

Every count names what it counts. The case names its count unit, and every reach names its own. Counts in different units are never added, by the build or by the viewer. Holder counts count sources and rows, and a view that shows them labels them so.

## Withheld entries

A source or row whose key the build is given with `--withhold` keeps its key, counts, state and proof state and loses its title, address, query and part label. The rows of a withheld source are withheld with it, and its records are left out. The list of keys is a negative selection, so a case derives it from the positive selection of its grant files, as its [release](procedure/release.md) requires. A withheld local node is a withheld party. It keeps its key, counts and states and loses its label, its search field and the targets and labels of its candidates, because an authority address names the person. A row whose entity is withheld is withheld with it, and a holder group named by it carries its key as label. An occurrence in a withheld source loses its role words. The labels of records in sources that are not withheld are not rewritten and can still name a withheld party. The counts of a withheld entry still shape the figure, which is a known effect of keeping them. The template defines no protection rules of its own.

## Search fields

Holders, sources and records carry a search field in lower case, with German umlauts folded and other diacritics stripped, so that a view can match substrings without a search library. The work page filters the list of source parts. Counts in the overview retain the scope of the whole selection. A record in the detail belongs to the source unless separate evidence locates it more precisely.

## Checks

`tests/check_projection.py` projects the test fixture together with `tests/fixtures/viewer-extension.ttl`, which adds what the first slice needs, and requires that the union conforms to the shapes, that its statuses follow from its decisions, that the projection conforms to the schema and equals the committed projection of the viewer, that every status, producer kind and kind of not-knowing the graph can hold occurs, that holders follow FR-27, and that the parties derive every identity state under the rule of US-15, count what the fixture holds and lose their words when withheld. It varies the fixture so that a confirmed candidate withdrawn leaves a node open and a doubted one makes it doubted. It shows that the build refuses an unbuilt graph and that the schema rejects planted faults. The viewer checks the contract version and the structure it relies on when it loads a projection.
