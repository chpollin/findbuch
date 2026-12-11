---
title: Interface plan
project:
  name: Findbuch
  repository: findbuch-template
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-10
updated: 2026-12-11
language: en
version: "0.2.0"
generated-with: Claude Code (Claude Opus 5.5)
related: [project, model, specification, procedure/explore, procedure/release, journal, viewer-contract, design]
---
# Interface plan

This plan describes a general Findbuch viewer, a static page that reads the projection of any case graph written in the [model](model.md) and turns it into a coordinated set of views. Every part of it is a proposal of an LLM (Large Language Model) agent for the researcher's acceptance. Nothing here is decided until the researcher accepts it. The decisions taken so far stand under [Decisions and open questions](#decisions-and-open-questions). On 11 December 2026 the researcher replaced the landscape with the work page as the main view, so the sections on candidate views, coordinated views, semantic zoom, encoding, layout, states and technique describe the landscape slice and are superseded by the [work page](design.md#work-page) where they differ. Users, data abstraction, tasks and stories still hold. The plan follows the nested model (Munzner, 2009), the what-why-how abstraction (Munzner, 2014), the task typology of Brehmer and Munzner (2013) and the design study methodology (Sedlmair et al., 2012). Its form follows the interface plan of the house rules for frontend work.

The viewer has two uses. It is the reading surface of every case, as [explore](procedure/explore.md) requires, and it opens an online talk on 28 January 2027 to staff of Austrian museums, many from small houses, as a demonstration of what LLM agents in an AI harness can build. The second use raises the visual ambition. It does not change which tasks the views serve, because a demonstration that misstates what the graph knows would contradict the talk's own argument about labelled machine output.

## Users

The personas below are hypotheses. Their source is the target group named in the project text of the talk (reported), the procedure documents of this template (derived) and the researcher's feedback on the first view of the regional case (observed). None of them has been checked against a person doing their own work, which the nested model names as the main threat at the abstraction level. The evaluation section says how they are to be checked.

| Persona | Research episode | Material and unit | Decision the view supports | Origin |
|---|---|---|---|---|
| Registrar of a small museum | Checks whether and how the house appears in an aggregated survey | Own institution as holder, its holdings and their quantities | Whether the survey's picture of the house is right and what is missing | reported (talk target group), derived |
| Provenance researcher | Follows one thing or one holding across sources and decades | Records linked as the same thing, their holder statements and datings | Where the documented history has an interval without statement, and whether that interval is a survey gap or lies in the material | reported, derived from the vault's knowledge on provenance research |
| Collection or documentation lead of a state museum | Compares holdings across institutions of a region | Holdings per holder, levels and quantities with precision | Which institutions hold comparable material and how deeply it is described | reported |
| Case researcher | Runs a Findbuch survey and decides claims | All claims of the case, their producers, status and decisions | Which proposals to confirm or reject next, which sources are not yet checked | derived from [human decisions](procedure/human-decisions.md), observed in the regional case |
| Talk viewer | Watches the demonstration once, without operating it | Whatever the presenter shows | Whether it is visible what an agent proposed and what a person confirmed | derived from the talk's purpose |

The fifth persona is a reader of screenshots and live navigation. It justifies the first-look test and the legibility of the proof state at a distance, and it justifies no view of its own.

## Data abstraction

The viewer reads a projection that the build derives from the graph. It never reads the register or the graph directly, and it computes no relation itself, as [explore](procedure/explore.md) requires. The table names each item type of the model, its dataset type and the attributes a view uses, with their attribute type.

| Item | Dataset type | Attributes used | Attribute types |
|---|---|---|---|
| Holder | Derived item, from a Connection with role holder or from the holder text of a record | label, kind of local node, location where known, sector where known | categorical, spatial (point), categorical |
| Source | Item | label, kind, holder, reach or not-checked gap | categorical, link |
| Record | Item in a tree (`within`) and a network (links) | level, holder (inherited), datings, quantities, representations | ordinal (closed level list), temporal span, quantitative with unit and precision, categorical |
| Place of evidence | Attribute of a claim | address, page or field | identifier |
| Claim | Item attached to a record or a node | asserted by (source or survey), asserting party, basis, identity control, match kind, producer, status, latest decision | categorical, categorical, categorical, ordinal-like, categorical, categorical, ordered categorical, temporal |
| Producer | Item | kind (LLM agent, rule program, person), name, version | categorical |
| Reach | Attribute of a source or part | by rule, entries in source (optional), entries taken, unit, deepest level | categorical, quantitative, quantitative, categorical, ordinal |
| Gap | Item | kind (not checked, no result, absence stated), concerns, entity, refers to, of record, query | categorical, links, text |
| Link | Network edge between records | kind (same thing, same text, copy, part of), status | categorical, ordered categorical |
| Connection | Network edge between record and local node | role, status | categorical |
| Reconciliation | Edge between local node and authority | match kind, identity control, status | categorical |
| Dating | Attribute | earliest, latest, precision, inferred by source | temporal span, ordinal, boolean |
| Quantity | Attribute | value, unit, precision | quantitative, categorical, ordinal |
| Representation | Attribute | form, content kind, portion, rights | categorical |

Three derived attributes carry most of the encoding.

Proof state
: the triple of asserter (source or survey), producer kind and status. It answers who says a thing and how far it holds. Status comes from the build, which takes it from the latest decision of a person or from a rule for quantities and datings. A reading outcome is a hint and never a status.

Kind of not-knowing
: one of the closed list in the encoding section. The model distinguishes three kinds of gap, and the reach adds two more states of the survey, partial and unmeasured. Two further absences lie outside the model, a source the survey never listed and an interval in the history of a thing whose transfer is not documented.

Count unit
: every aggregate names what it counts. The museums case counts holdings per institution, the archive and letters case counts records per source. Quantities with different units are never added. A holding of shelf metres and a holding of pieces stand side by side as two marks.

The two cases differ in shape, and the viewer reads both through the same projection.

- The Austrian museums case has institutions as holders, an institution list with locations and sector codes, and holdings derived from object records by a stated rule. Single objects are not records, and their datings and connections stay out. Its register holds no records yet, so every view below runs on it only after its survey has written holdings.
- The Styrian archive and letters case has a private register with sources, nested records down to the piece, holder statements per record, records linked as the same thing across sources, and datings. It may be shown publicly only with invented data of the same shape, which the existing stress fixture of the regional case already provides in part.

## Tasks

The tasks below pair an action with a target in the typology of Brehmer and Munzner (2013) and name the competency questions of the [specification](specification.md) they answer. Tasks marked hypothesized have no data in either case yet and rest only on the procedure documents. The design study methodology warns that tasks derived from data rather than from people's work are the weakest kind, and the evaluation section treats these as the first to test.

| Id | Domain task | Abstract task | Competency questions | Evidence |
|---|---|---|---|---|
| T1 | See what the survey covered and where it has not looked | summarize distribution of reach and gaps over holders and sources | US-05, US-08, US-22 | derived, observed in the regional case |
| T2 | Find a holder or holding and see what is recorded about it | locate, then identify attributes | US-02, US-13 | reported |
| T3 | Compare holdings of institutions by level and quantity | compare quantities with precision across items | US-04, US-16 | reported |
| T4 | Follow one thing across sources and see who held it when | browse a network along same-thing links, identify temporal order | US-06, US-17 | derived, hypothesized for the museums case |
| T5 | Judge a claim by its producer, status, place of evidence and decisions | lookup, identify dependencies | US-11, US-12, US-19, US-20, US-23 | derived |
| T6 | Tell the kinds of not-knowing apart | identify categorical attribute of an absence | US-05, US-22 | derived |
| T7 | Find persons, places and concepts shared by several holders | explore, identify features of a bipartite network | US-01, US-03, US-15 | hypothesized |
| T8 | Reach a facsimile or transcription | lookup | US-07 | derived |
| T9 | Show in one image what agents proposed and what persons confirmed | present a summary of proof state | US-23 | derived from the talk |

T1, T5 and T6 are the core. They are the tasks where the Findbuch model holds more than an ordinary collection interface, because its claims carry producer and status and its gaps carry a kind. T3 is the main task of the museums case. T4 is the main task a provenance researcher brings, and it depends on same-thing links, which only the archive and letters case has.

## Epics and user stories

Each story names its persona, its task and its acceptance criterion. A criterion is decidable on the rendered page against the projection.

### E1 Coverage of the survey

- As a registrar I want to see my institution among all holders, so that I can tell whether the survey reached it (T1, T2). Accepted when every holder of the projection has exactly one mark at the holder level, holders with only a not-checked gap included, and a search for the holder's name in any spelling with or without umlauts selects that mark.
- As a case researcher I want to see per source how much was taken and how much the source states, so that I can plan the next step (T1). Accepted when each source shows taken entries and entries in source as two separable quantities, an unmeasured source shows no height for the source side, and the number in the detail equals the projection value.
- As any reader I want the four survey states of a source to look different, so that I do not read an unchecked source as an empty one (T6). Accepted when taken, only in source, unmeasured and not checked each have their own mark form and a reader in the first-look test names them apart without the legend text.

### E2 Holdings and levels

- As a documentation lead I want holdings of several institutions side by side with their deepest described level, so that I can compare how deeply each is described (T3). Accepted when each holding has one cell, the level ladder fills to the deepest level the reach states, and cells of different quantity units never stack.
- As a documentation lead I want quantities with their precision, so that an approximate shelf length does not look exact (T3). Accepted when approximate, lower bound and upper bound values carry their own marks and the tooltip states the precision in words.

### E3 Proof state

- As a case researcher I want every claim to show producer kind and status, so that I know what an agent proposed and what a person confirmed (T5, T9). Accepted when every mark below the source level carries status by texture and producer kind by glyph, and the detail names the producer, the version where recorded and the person of the latest decision.
- As a case researcher I want to filter to proposals and doubted claims without losing the context, so that I can work through them (T5). Accepted when the filter dims non-matching marks and removes none, and the count of matching claims is shown with its unit.
- As a talk viewer I want one figure that shows the share of confirmed, proposed and doubted claims per holder, so that the difference between agent and person is visible at once (T9). Accepted when the figure counts claims, names the unit and the denominator, and a reader of a 1280 px screenshot names the status of the largest share correctly.

### E4 Things across sources

- As a provenance researcher I want to see all records linked as the same thing in one row with their datings and holders, so that changing custody becomes visible (T4). Accepted when every record of a same-thing cluster appears in the row, holder statements keep their own date and are never merged into one current holder, and rejected links are drawn only when the reader switches them on.
- As a provenance researcher I want an interval without any holder statement to look different from a survey gap that touches the same period, so that I do not read a research omission as a gap in the history (T4, T6). Accepted when an interval between datable statements is drawn as empty time and a gap of the survey attached to the thing is drawn with its own mark beside it.

### E5 Bridges and representations

- As a curator I want to select a person, place or concept and see which holders have records connected to it, with role and identity control, so that I find related material elsewhere (T7). Accepted when the selection highlights connected records in all open views and a name match is visibly weaker than an authority match.
- As any reader I want to open the facsimile or transcription of a record from its detail (T8). Accepted when the detail lists each representation with form, content kind, portion and rights, and restricted rights show the key only.

## Candidate views

The brief named seven candidate views. Each is weighed here against the tasks it would serve and the data it needs.

| View | Tasks | Decision | Reason |
|---|---|---|---|
| Landscape of holders with reach and gaps (the existing 3D Depot) | T1, T2, T6, T9 | Adopt as entry view | Only view that shows coverage and all kinds of not-knowing for every holder at once. The researcher accepted its texture language and asked for an image of this kind. |
| Scaffold of holdings and parts across sources | T2, T3 | Adopt as second view | The closed level list makes the ladder a faithful encoding of the deepest described level. It is the main task of the museums case. |
| Provenance chain of an object | T4, T6 | Adopt in a reduced form named thing track | Same-thing links with datings exist in the archive and letters case. Provenance events and gaps in the history of transfer are not in the model, so the view draws only holder statements and empty intervals and infers no transfer. |
| Holdings timeline | T3, T4 | Adopt as linked strip under the scaffold | Datings are a building block of the model and serve comparison over time. An undated group with its reasons is required. |
| Bridges of persons, dealers and places | T7 | Defer | Within a case it is computable. Across cases local nodes are not modelled, and in the museums case single objects and their connections are out of scope. |
| Space-time cube | T4 at most | Reject for the core, keep as a later option for the archive and letters case | The cube suits chains such as an itinerary. Aggregated holdings form clouds, and the cube literature reports few insights from it beyond filtering. The landscape already gives the talk a spatial image. |
| Statement ledger (mirrored bar per holding, source-stated against survey-added) | T5, T9 | Adopt as the evidence column of the scaffold and as the detail panel | It carries proof state per holding without a separate screen. A separate view would split the reader's attention from the material. |
| Table | all, as lookup | Adopt as fallback and companion | It is the lookup form, the fallback without WebGL2 and the accessible equivalent of every figure. |

### V1 Landscape of the survey

The landscape is the entry view and the main figure. Each holder is a floor area, each source a plot on it, and each source a column of marks for taken entries, the remainder that the source states, and the gaps as slots in the floor. The design keeps the decisions of the regional view, one instanced mesh, an orthographic camera, units never added, merged identical nameless rows, restricted rows that show the key only.

Floor layout depends on the case. When holders carry a location, as the institutions of the museums case do, floor areas sit at their geographic position on a plain outline of the country, and holders without location gather in a strip at the edge labelled with that reason. When holders have no location, floor areas are packed in a grid ordered by holder label, with equal area per source so that size encodes the number of sources and nothing else.

The landscape answers one question. Where has the survey looked, how much has it taken, and where has it not looked.

### V2 Scaffold of holdings

The scaffold is a 2D view with a band per holder and an equal cell per holding. Each cell is a ladder of the five levels, filled up to the deepest level the reach states, with the quantity beside it in its own unit and precision. Parts of a holding that sit in different sources stand in the same cell as separate ladders joined by a hairline, which shows placement across sources (US-16). A narrow ledger column at the right of each band shows the claims of the holder as a mirrored bar, source-stated to the left, survey-added to the right, textured by status.

The scaffold answers one question. Which holdings does each institution have, and how deeply are they described.

### V3 Thing track

The thing track is a row per cluster of records linked as the same thing, on a time axis. Each record is a segment from earliest to latest dating, with an opaque core for the exact part and a transparent span for approximate or uncertain dating, which follows the finding that transparency serves uncertain spans on timelines better than hatching (Potter et al., 2025). The holder of the record is written on the segment and repeated in a thin holder band beneath the row, so that changes of custody show as changes in the band. Where no statement covers a period between two datable records, the band is empty and the axis shows a plain gap. Gaps of the survey attached to any record of the cluster stand as slots below the band with their kind.

The view draws no transfer, because the model has no provenance event. A label at the empty interval names it as an interval without holder statement. The open question at the end asks whether the model gains a provenance event and a gap in the history of a thing as derived claims.

The thing track answers one question. Who held this thing according to which source, and where is nothing stated.

### V4 Holdings timeline

The timeline is a strip under the scaffold, with a lane per holder on a shared time scale and a mark per holding over its dating span. An undated block at the right of each lane holds the holdings without dating, split by reason where the projection states one. It shares the selection with the scaffold and is hidden on narrow screens behind a switch.

### V5 Table

The table lists the items of the current selection and level with every attribute a view encodes, in words. It is the fallback when WebGL2 is missing and the target of keyboard navigation in the landscape. Its rows carry the same identifiers as the marks, so a selection in either moves both.

## Coordinated views

All views share one state, held in the URL fragment so that the presenter can link a slide to an exact view and a reader can return to it. The state holds the selected item, the filters, the zoom level and the active view. The existing fragment keys of the regional view (`#verwahrer=`, `#zustand=`, `#quelle=`, `#ansicht=tabelle`) are kept under English aliases, so old links still resolve.

Selection and filter stay apart. Selecting an item highlights it and everything linked to it in every open view. Filtering dims what does not match and removes nothing, and the scales stay fixed under a filter, because rescaling after a filter was the coordination failure most often seen in agent-generated interfaces (Zeng et al., 2026). A selection answers within the interaction time the coordination literature expects, about a tenth of a second.

The navigation matrix says where a click leads.

| From | Holder | Source | Holding or part | Record | Claim | Local node |
|---|---|---|---|---|---|---|
| Landscape | zoom to holder | open source column | to scaffold cell | to table row | to detail | not offered |
| Scaffold | band in landscape | column in landscape | highlight in timeline | to table row | ledger detail | bridges, deferred |
| Thing track | holder band | source of segment | cell in scaffold | detail | detail | bridges, deferred |
| Table | any view | any view | any view | detail | detail | filter by node |

## Semantic zoom

The landscape and the scaffold zoom through one aggregation tree, holder group, holder, source, holding, part, file, piece or record. Holder groups are the federal states and sectors in the museums case and source kinds in the archive and letters case. Each level has a visual entity budget, a few dozen marks at the group level and at most about a hundred marks per screen elsewhere, following the rules for hierarchical aggregation (Elmqvist & Fekete, 2010).

- An aggregate mark at every level shows the count with its unit and the mix of proof states and kinds of not-knowing as proportions of its texture.
- An aggregate keeps an item that cannot be placed lower in the tree as a remainder labelled somewhere in the holder, the form the cube project uses for coarse places.
- Drill-down ends at the deepest level the reach states for that source. Below it the view shows a floor labelled as the deepest described level instead of empty space.
- The count unit changes only where the tree changes from holdings to records, and the label of the axis changes with it.

## Encoding of proof state and not-knowing

Status, producer kind, asserter and kind of not-knowing each take one visual channel, so that none of them depends on colour alone.

| Attribute | Channel | Values |
|---|---|---|
| Status | Texture of the mark | confirmed by a person solid, confirmed by rule solid with a fine rule line, proposal hatched, doubted light hatched with a question glyph, rejected outline only and hidden by default |
| Producer kind | Glyph at detail level, shape in the ledger | person circle, rule program square, LLM agent triangle |
| Asserter | Position | source-stated left or below, survey-added right or above |
| Holder | Position and label | floor area, band or lane |
| Colour | Redundant second channel for status only | palette decided in the project's design document |

The kinds of not-knowing form a closed list. Each kind that the graph holds has its own mark. Each kind that lies outside the graph is stated where it matters and drawn nowhere.

| Kind | Source in the graph | Mark | Statement about |
|---|---|---|---|
| Absence stated by the source | gap of kind absence stated | slot with a dash | the material |
| Searched without result | gap of kind no result, with its query | slot with a cross | the survey |
| Not checked | gap of kind not checked | wireframe outline with a minimum footprint | the survey |
| Partly taken | reach with entries taken below entries in source | hollow remainder above the solid part | the survey |
| Not counted | reach without entries in source | dotted cap with no height | the survey |
| Nothing taken from a counted source | reach with entries taken zero | full hollow outline | the survey |
| Undated or unplaced | dating or location missing | separate block with reason | the record |
| Source never listed | none | a line in the legend of every figure that the views show only listed sources | the limits of the graph |
| Interval without holder statement | none, derived by position | empty interval on the axis | the documented history |

Two open points of the regional view are resolved by this list. The states nothing taken and not counted, which drew the same marks there, now have separate forms. The wireframe of an unchecked source gets a minimum footprint and a count on its holder's aggregate, because readers could not find the wireframes.

## Parts and main figure

The entry page has four parts in this order.

1. A header line with the case name, the count unit of the case and the switch between landscape, scaffold, thing track and table.
2. The main figure, the landscape, filling the width, with the legend at the marks.
3. A detail panel that opens beside the figure on selection and never covers the selected mark.
4. A footer line with the build date of the projection, the release kind (local or public) and the statement that only listed sources are shown.

The main figure shows every holder and source of the case. It introduces the terms the other views use, taken, in source, not counted, not checked, searched without result, absent according to source, proposal, doubted and confirmed. It counts composition within each source, and frequency only at the holder aggregate. The legend sits at the marks as small labelled samples, never as a block below the figure.

Budgets follow the three levels of the house rules. The entry view carries at most the header line, the figure labels and the footer line as text. A detail panel carries at most a heading, five attribute lines and the list of claims. Every sentence stands in exactly one place.

## Layout

At 1280 px wide the header takes one row, the figure starts directly below it and takes the full width and at least three quarters of the viewport height, and the detail panel opens at the right as a column of fixed width while the figure narrows. At 360 px the header folds into two rows, the figure takes the full width, the legend moves into a strip that scrolls horizontally under the figure, and the detail panel opens as a sheet from the bottom over at most half the height.

```
1280 x 800
+--------------------------------------------------------------+
| Case name   unit: holdings   [Landscape][Scaffold][Track][Table]
+--------------------------------------------------------------+
|                                               | Detail       |
|        landscape of holders                   | holder       |
|        floor areas, source columns,           | source       |
|        slots for gaps, labels at marks        | reach        |
|                                               | claims       |
|                                               |              |
+--------------------------------------------------------------+
| projection built <date>   public   only listed sources shown |
+--------------------------------------------------------------+

360 x 740
+--------------------------+
| Case name                |
| [Land][Scaf][Track][Tab] |
+--------------------------+
|                          |
|   landscape, full width  |
|                          |
+--------------------------+
| legend strip  >>>        |
+--------------------------+
| detail sheet on select   |
+--------------------------+
```

The density check runs with the work profile. The layout file names the header as the only row before the figure, a figure top below one row height and a figure width of the full scope at both widths.

## States

- Empty case, a projection without sources, shows the floor and one sentence saying that the survey has listed no source yet.
- A source with only a not-checked gap is a full mark in its own right.
- A projection that fails its schema check shows the error and the table of what loaded, never a blank figure.
- Without WebGL2 the table opens with a line saying the figure needs WebGL2.
- Dense cases with more marks than the budget aggregate one level higher and show the aggregate's count.
- Reduced motion turns camera transitions into cuts.

## Shown and evidence only

The human view shows labels, counts with their unit, status, producer kind, kinds of not-knowing and dates where they trigger an action. Identifiers of claims and decisions, the place of evidence as address, rule identifiers, prompt hashes and the build log stay in the detail as evidence and out of the figure. Restricted rows show their key only, and private owners, heirs and consignors appear only as private ownership, as [release](procedure/release.md) requires.

## Technical recommendation

The regime is Vite with TypeScript. Three thresholds of the house rules hold. Several views and two cases share the projection loader, the state and the encoding module. Three.js brings its own module graph. Typechecking is wanted for the contract between the build and the viewer, because the page must compute no relation and must therefore trust the shape of the projection. The existing regional view runs without a build and with Three.js vendored under an import map, and it would move into the new structure as the landscape module. The cost is a Node toolchain in the template, which a case uses only to run the build once.

- Three.js, installed and bundled, draws the landscape with one instanced mesh per mark form. Textures are generated in a shader from the status and kind attributes, so that a change of encoding needs no new image files.
- The scaffold, the thing track and the timeline are SVG while they stay within the entity budget, and Canvas 2D for a dense level. The cube project measured that SVG falls below the frame rate at a few thousand points, which the budget keeps well away from.
- D3 enters only as single modules where they save real code, scales and time ticks. The core library is not needed.
- No CDN at runtime, no API key, no live API call.
- A build step in the case writes a projection JSON from the graph. It holds every aggregate per level and per proof state, so that the page counts nothing. A JSON Schema in the template defines the projection and is checked by the build and by the viewer at load.
- An acceptance script compares the rendered instance buffers and SVG marks with the projection, as the regional view already does for its scene.
- Search fields are normalised at build time with diacritics stripped and umlauts folded, and the page matches substrings.
- The local and public projections follow grant files with positive selection, from which the case derives the keys the build withholds, as [release](procedure/release.md) describes. A public build of the archive and letters case runs on the invented fixture only.

## First worked slice

The first slice is the landscape with its table and detail panel on the invented fixture of the archive and letters case, extended so that every kind of not-knowing and every status occurs. The fixture holds no content of the private register, only its structure. The museums case follows as soon as its survey has written holdings for a bounded set of institutions, which is the factual dependency of every view on that case. The pattern to confirm on the slice is the mark language of the encoding tables.

## Evaluation

Approval of a demonstration is no validation (Sedlmair et al., 2012), and a reaction of the kind that people liked it is no finding. The views are checked in three steps.

1. A fresh-reader test of every view on screenshots at both widths, with the one question the view answers and the expected answer written down before.
2. Usage scenarios with three to five persons from the personas, a registrar and a provenance researcher first, working on their own institution's material in the museums case, with think-aloud and a critique question on what the view gets wrong. This tests the hypothesized personas and tasks T4 and T7 before further views are built on them.
3. The case researcher's own use in the archive and letters case, recorded in the journal as a judgement in the researcher's words.

## Decisions and open questions

The researcher decided four of the five questions of this plan on 10 December 2026.

1. A provenance event and a gap in the history of a thing come in a later model version. Until then, the thing track draws only holder statements.
2. The viewer uses Vite with TypeScript, and the regional Depot view moves into it as the landscape. The first slice stands in `viewer/`, its data in the [viewer contract](viewer-contract.md) and its marks in the [design document](design.md).
3. Still open: should the talk show the museums case or the invented fixture of the archive and letters case? Recommendation the museums case, because it is open data from the audience's own institutions, provided its survey has holdings by then, and the fixture otherwise.
4. The space-time cube stays out of the first release.
5. Bridges of persons and places wait until local nodes across cases are modelled.

## Sources

- Brehmer, M., & Munzner, T. (2013). A multi-level typology of abstract visualization tasks. IEEE Transactions on Visualization and Computer Graphics, 19(12), 2376–2385.
- Elmqvist, N., & Fekete, J.-D. (2010). Hierarchical aggregation for information visualization. IEEE Transactions on Visualization and Computer Graphics, 16(3), 439–454.
- Munzner, T. (2009). A nested model for visualization design and validation. IEEE Transactions on Visualization and Computer Graphics, 15(6), 921–928.
- Munzner, T. (2014). Visualization Analysis and Design. CRC Press.
- Sedlmair, M., Meyer, M., & Munzner, T. (2012). Design study methodology. IEEE Transactions on Visualization and Computer Graphics, 18(12), 2431–2440.
- Potter et al. (2025) and Zeng et al. (2026) as summarised in the vault's knowledge on missing and uncertain data and on coordinated views. Their full texts were not read for this plan.

These sources were read through the vault's knowledge documents on data and task abstraction, the nested model, design study methodology, coordinated views, semantic zoom, missing and uncertain data, cultural heritage collections and design patterns for research interfaces, which summarise them. Their full texts were not opened for this plan.
