---
title: Design of the viewer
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
related: [interface-plan, viewer-contract, specification, journal]
---
# Design of the viewer

This document records how the first slice of the viewer in `viewer/` is built, which budgets its views keep and what the researcher has said about its interfaces. The views and their tasks are proposed in the [interface plan](interface-plan.md), and the data the viewer reads is fixed by the [viewer contract](viewer-contract.md). The researcher has not yet confirmed the pattern of the slice, so every design statement here is a proposal.

## Regime and structure

The viewer uses Vite with TypeScript, as the researcher decided on 10 December 2026. Three.js is installed and bundled, and the page loads no script, font or style from another host. It reads prebuilt projection JSON from `viewer/public/cases/` and computes no relation, status or holder.

- `src/contract.ts` holds the types of the projection and a check of its contract version and keys at load.
- `src/marks.ts` holds the mark language and its scaling as pure functions.
- `src/layout.ts` computes the floor plan without a 3D library.
- `src/scene.ts` draws the landscape.
- `src/table.ts` and `src/detail.ts` draw the table and the detail.
- `src/state.ts` reads and writes the address fragment.
- `src/main.ts` wires them together.

## Mark language

The landscape shows one plate per holder on the floor and one plot per source on its plate. Each row of a source, the whole source or one of its parts, stands as one column. Three attributes have one channel each, so that no attribute shares a channel with another.

| Attribute | Channel | Values |
|---|---|---|
| Survey state | form of the marks | solid box for entries taken, hollow box for entries only in the source, dotted cap without height for a count nobody made, wireframe of nominal height for a source or part nobody checked, floor slot with a cross for a search without result, floor slot with a dash for an absence the source states |
| Status | texture of the solid marks and of the plate under every column | solid for confirmed, hatched for proposal, light hatching with a question mark on the glyph for doubted, dashed outline for rejected |
| Producer kind | glyph above the column | circle for a person, square for a rule program, triangle for an LLM agent |

The marks follow these rules.

- A rejected row is drawn only while the reader filters for rejected rows, and its column keeps its place.
- Confirmed by rule occurs only on quantities and datings, so it appears in the detail and never in the scene.
- No status uses colour. The accent colour marks only what can be operated or is selected.
- One mark stands for `step` entries. The step is the smallest power of ten that keeps a column at 100 marks or fewer.
- The volume of a mark is proportional to its entries, and a remainder below the step is one smaller mark.
- A count nobody made never gets a height of its own.
- The landscape draws only listed sources, so not listed stays a sentence in the footer.
- The holder groups for several holders and no holder stand as plates of their own. The group without a holder has no floor and only a dashed edge.

The floor plan depends on the data. When a holder has a place, placed holders stand at their position, north to the back, and are pushed apart until no plate overlaps another. Holders without a place and the two holder groups stand in a block to the right of the map, so that a tall tower hides only empty floor. Without any place, the plates are packed in rows.

## Views and states

- The header holds the case name, the count unit, the switch between landscape and table, the search, and a case select when the index lists at least two cases.
- Legend and filter are one control. Each entry shows a mark and its word, and pressing it dims everything that does not match. Only the pressed entry shows a count, with its unit. At 1280 px the legend floats over the top of the scene; at 360 px it stands above the scene, one row per group that scrolls sideways.
- The detail stands in a column to the right at 1280 px and as a sheet over the lower half at 360 px. Beside the table it leaves out the rows, which the table already states.
- Without WebGL 2 the table is the view, with one line saying why, and the view switch is absent.
- An empty case shows the floor and one sentence. A projection of another contract version shows one error line.
- Filters, the search and the case switch dim and never remove, in the scene and in the table alike.
- The address fragment holds case, view, holder, state, status, producer and source. The search text never enters the address.
- The fragment keys of the regional Depot view still resolve, and the page writes the new keys back.

## Budgets

The density check of the repository `pruefansicht` runs with the profile `work`. `viewer/tests/layout.json` holds the row and figure limits: at 1280 px at most one row before the figure, the figure top at 70 px or higher, at least 95 percent width and 640 px height; at 360 px at most nine rows, the figure top at 300 px or higher, at least 95 percent width and 400 px height. The landscape, the open detail, the table and the table with the detail were each within the limits at both widths on 10 December 2026.

## Operator feedback

### Landscape of the regional Depot view

This list is carried over from the design document of the regional case. That repository is private, so the list is repeated here in the words recorded there.

| Date | Feedback | Yardstick rule | Status |
|---|---|---|---|
| 2026-12-09 | „das ist keine echte Info-Vis, viel zu viel Text, das passt so gar nicht. Ich will so was Cooles wie den Cube.“ | 41, main figure uses the full width; legend in the control | addressed by the landscape as main figure with the legend in the filter; open until the researcher has seen the slice |
| 2026-12-09 | Columns overlapped in a narrow window (paraphrase) | none | fixed in the Depot view; the template viewer fits the floor plan to the window width and has no fixed column widths |
| 2026-12-09 | The texture language of the proof state was liked (paraphrase) | none | kept: status by texture, survey state by form |

### Fresh-reader findings on the first slice, 10 December 2026

Two fresh readers saw screenshots of the landscape, the open detail, the table and the narrow landscape, without plan or design document. The first reading led to these changes:

- The status marks became floor plates, so they no longer share the black square of the rule program.
- The legend marks for only in the source, not checked, without result and stated absence were redrawn apart from each other.
- The group without a holder got a mark of its own.
- Proof lines name the producer and the person who decided with a verb.
- The phone legend fades at its right edge to show that it scrolls.

The second reader read the coverage correctly from the table but not from the landscape. These points remain open.

- **One source sets the scale.** The image database of the fixture states 211,000 entries. Its hollow tower fills most of the figure, and the other plates shrink to about 30 px.
- **The labels of small plates crowd.** They overlap one another and the marks, and the label of the large plate stands at its far front corner instead of near the tower.
- **The plate textures look alike.** At legend size the status plates and the floor slots of without result and stated absence read as one family of rhombi.
- **The table has no key.** Its producer glyphs are explained only by the legend of the landscape.

## Sources

- Interface yardstick of the house rules, `Coding/Webentwicklung/UI-Praxis für agentisch erzeugte Frontends.md` in the vault, read in full on 10 December 2026.
- Design document and code of the regional Depot view, read for their structure only.
