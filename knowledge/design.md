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
updated: 2026-12-11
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
- `src/labels.ts` builds every interface word in German and English, the role words from `design/labels.json`.
- `src/main.ts` wires them together.

Every colour, type size, spacing step and motion value comes from `design/tokens.css`, and every word of a survey state, status or producer kind comes from `design/labels.json`. Both live outside `viewer/`, `main.ts` imports them, and `vite.config.ts` allows the dev server to serve that folder. The build inlines both, so `dist/` stays self-contained. The stylesheet of the viewer names roles and component tokens only and holds no colour value of its own.

## Mark language

The landscape shows one plate per holder on the floor and one plot per source on its plate. Each row of a source, the whole source or one of its parts, stands as one column. Three attributes have one channel each, so that no attribute shares a channel with another.

| Attribute | Channel | Values |
|---|---|---|
| Survey state | form of the marks | solid box for entries taken, hollow box for entries only in the source, dotted cap without height for a count nobody made, wireframe of nominal height for a source or part nobody checked, floor slot with a cross for a search without result, floor slot with a dash for an absence the source states |
| Status | texture of the solid marks and of the plate under every column | solid for confirmed, hatched for proposal, light hatching with a question mark on the glyph for doubted, dashed outline for rejected |
| Producer kind | glyph above the column | outlined circle for a person, outlined square for a rule program, filled violet four-point sparkle for content an LLM produced |

The marks follow these rules.

- A rejected row is drawn only while the reader filters for rejected rows, and its column keeps its place.
- Confirmed by rule occurs only on quantities and datings, so it appears in the detail and never in the scene. Its sign is the solid plate of confirmed with a notch, so it never reads as a person's decision.
- Dates in the detail say approximate and inferred in words instead of the signs ≈ and [ ].
- No status uses colour. The accent colour marks only what can be operated or is selected, and violet belongs to the sparkle alone.
- Holder plates are tonal floors without a frame line. Only the group without a holder keeps its dashed edge, because that edge says it has no floor.
- One mark stands for `step` entries. The step is the smallest power of ten that keeps a column at 100 marks or fewer.
- The volume of a mark is proportional to its entries, and a remainder below the step is one smaller mark.
- A count nobody made never gets a height of its own.
- The landscape draws only listed sources, so not listed stays a sentence in the footer.
- The holder groups for several holders and no holder stand as plates of their own. The group without a holder has no floor and only a dashed edge.

The floor plan depends on the data. When a holder has a place, placed holders stand at their position, north to the back, and are pushed apart until no plate overlaps another. Holders without a place and the two holder groups stand in a block to the right of the map, so that a tall tower hides only empty floor. Without any place, the plates are packed in rows.

## Views and states

- The header holds the case name, the count unit, the switch between landscape and table, the search, and a case select when the index lists at least two cases.
- Legend and filter are one control in two aligned rows with the group names Erhebung, Herkunft, Status and Verwahrer in a column of their own: survey and origin in the first row, status and the holder group without a holder in the second. KI leads the origin group. Each entry shows a sign and its word, and pressing it dims everything that does not match. The count of the pressed entry stands in a band below the legend, so pressing moves nothing. At 1280 px the legend floats over the top of the scene; at 360 px it stands above the scene, one row per group that scrolls sideways.
- The table has seven columns. State and status each show sign and word. The head of the origin column names the producer most rows share, „Herkunft: ✦ KI, wo nicht anders vermerkt“, and only rows with another producer carry sign and word.
- The detail names the producer of every row with sign and word, the sparkle always with KI or AI, followed by the name of the producer.
- A tooltip is one line. Legend entries and words in the table show the definition the model gives, where that definition is short enough for one line and names no code identifier; otherwise a legend entry shows its word and the name of its sign. The legend tooltip stands in the band below the legend. The status sign of a record in the detail names its status in a tooltip. Tooltips open at once on keyboard focus, on hover after a pause, and close on leaving, a mouse click and Escape. On touch the first tap explains an entry and the second filters.
- Linked highlighting: hovering or focusing a legend entry brings its columns forward in the landscape after about 80 ms and fades the rest over 120 ms; hovering a source in the landscape brings its legend entries forward. Filter dimming always wins, a click previews nothing, and with reduced motion the change is immediate.
- A German and English switch in the header rebuilds the page in the other language and keeps every other part of the state. Names from the projection keep the language of the case. Dates and numbers follow the language through `Intl`.
- The detail stands in a column to the right at 1280 px and as a sheet over the lower half at 360 px. Beside the table it leaves out the rows, which the table already states.
- Without WebGL 2 the table is the view, with one line saying why, and the view switch is absent.
- An empty case shows the floor and one sentence. A projection of another contract version shows one sentence in the language of the page, writes the problems to the console and hides the controls that would have nothing to act on.
- Filters, the search and the case switch dim and never remove, in the scene and in the table alike.
- The address fragment holds case, view, holder, state, status, producer, source and the interface language. The search text never enters the address.
- The fragment keys of the regional Depot view still resolve, and the page writes the new keys back.

## Budgets

The density check of the repository `pruefansicht` runs with the profile `work`. `viewer/tests/layout.json` holds the row and figure limits: at 1280 px at most one row before the figure, the figure top at 70 px or higher, at least 95 percent width and 640 px height; at 360 px at most nine rows, the figure top at 300 px or higher, at least 95 percent width and 400 px height. The landscape, the open detail, the pressed filter, the table and the table with the detail were each within the limits at both widths and in both languages on 11 December 2026. Two cuts kept the open detail at 360 px within its limits: the lead-in before the producer left the detail, and the plate names hide while the sheet covers them.

## Shared token set

The researcher decided the token set on 11 December 2026, and the viewer has used it since that day. The three cases are meant to show the same attributes in the same way. The set keeps the mark language above and adds three things.

- One file `design/tokens.css` holds every value in three tiers, primitive values, semantic roles named after the value lists of the model, and component tokens. A script generates `tokens.json` in the Design Tokens Community Group format 2025.10 and stops when a value falls below its contrast or distance threshold.
- The entity kinds person, family, body, place and subject get a hue each, always with their own sign and word, in the detail, the table and network views, and never on the marks of the landscape.
- Content an LLM produced gets a filled violet four-point sparkle with the fixed word KI, or AI in English. The sparkle replaces the triangle, because the triangle was distinct from circle and square but meant nothing. It marks content only and never a button that starts an AI action.

The set is shown in `design-book/`, a local review page that is not part of the published site. `design/tokens.py` writes `tokens.json`, `measurements.json` and `labels.json` beside it. `labels.json` holds for every role its word, definition, the name of its sign and its tooltip in both languages, and as page roles the two survey states the model does not define. A definition becomes a tooltip only up to 150 characters and without a code identifier, so the long definitions of confirmed, confirmed by rule, doubted and rejected have no tooltip yet. The general reasoning is the vault note „Designsystem mit semantischen Tokens“. The researcher decided four further points the same day.

- German interfaces name the provenance role KI-erzeugt, English ones AI-generated. The sign word is KI or AI.
- The word KI stands once per screen in the legend. In the figure the sparkle stands alone, in the table the column head names it and only deviating rows carry sign and word.
- The check mark for human verification is dropped from the Findbuch, because the full tile of confirmed already records that a person decided.
- Role words and tooltip definitions come from the SKOS labels and definitions of `model/core.ttl` in both languages. Where a preferred label is too long for a legend, an alternative label is the interface word everywhere.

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
- **The table has no key.** Fixed on 11 December 2026: state and status stand as sign and word, and the head of the origin column names the producer most rows share.

### Design books for the shared token set, 11 December 2026

Three variants of a design book were built independently and then merged. The researcher's feedback applies to all interfaces of the family.

| Date | Feedback | Yardstick rule | Status |
|---|---|---|---|
| 2026-12-11 | „Warum sind hier so viele horizontale Linien? Die gefallen mir eigentlich fast nie.“ | 12, tightened the same day | addressed in the design book and the viewer: header, footer, detail, table groups and plates lost their lines, the table keeps its header rule |
| 2026-12-11 | Heading, sign and a code name below it are too dense and restless, the eye is not guided (paraphrase) | 1 and 20 | addressed: one line per entry, sign plus word, role names only in tooltips and the annex |
| 2026-12-11 | „Warum ein Dreieck KI ist, macht keinen Sinn“ | none | addressed: sparkle plus the word KI |
| 2026-12-11 | Colours and icons go in the right direction and can be refined (paraphrase) | none | addressed: lightness spread and one pictogram family on a 16-unit grid |
| 2026-12-11 | Think the interface bilingual, use hover and tooltips where they make sense (paraphrase) | none | addressed in the viewer: words from the model, language switch, one-line tooltips, linked highlighting between legend and landscape |

All three variants failed to fit the legend with all groups into one row at 1280 px. The merged page sets it in two aligned rows and lets each group scroll sideways at 360 px, with KI first.

### Fresh reader and review of the applied token set, 11 December 2026

A fresh reader saw five screenshots without plan or code, and a read-only reviewer checked the rendered viewer and its code against the decisions of the day. These findings led to changes:

- Not counted had a second word in table and detail; it now has the word of its role everywhere.
- Confirmed by rule was drawn with the sign of confirmed; it has its own sign.
- The signs ≈ and [ ] in datings became words, and the status sign of a record got a tooltip.
- Legend tooltips gave only the name of the sign; they now give the definition of the model where it fits one line.
- The reader read „sonst vermerkt“ as „no origin given“; the head now says „wo nicht anders vermerkt“.
- The group without a holder stood unnamed in the status row; it has the group name Verwahrer.
- A dotted underline marked every word with a tooltip, one line in nearly every cell; the help cursor replaces it.
- The narrow legend widened the page past the screen; a regression check guards it.
- A mouse click now closes every tooltip, a pressed entry previews nothing until focus moves on, the group without a holder dims with the other entries during a preview, and an empty or refused case hides the controls that have nothing to act on.

Still open after this round:

- **One source sets the scale** and **the labels of small plates crowd**, as above. The reader could not assign towers to holders in the landscape.
- **The plate textures look alike.** The reader again saw the four status signs as one family.
- At 1280 px with the detail open the legend runs to three rows.
- At 360 px the detail sheet covers the selected tower when it stands at the front of the figure.
- With a holder selected in the table, the first screen may show only muted rows, since the table does not scroll to the group.
- The detail repeats ✦ KI on every row although all rows share it. The decision asks for the word in the detail; the yardstick asks to name what all rows share once. The researcher decides.
- The long definitions of confirmed, confirmed by rule, doubted and rejected have no tooltip. The model could give them a short interface definition.
- Spacing uses primitives directly, because the token set has no semantic spacing tier, and a few sizes such as the scene height stay literal in the stylesheet.
- Survey terms such as Erhebung, Übernommene Einträge and Fehlanzeige were not self-explaining to the fresh reader without tooltips.

## Sources

- Interface yardstick of the house rules, `Coding/Webentwicklung/UI-Praxis für agentisch erzeugte Frontends.md` in the vault, read in full on 10 December 2026.
- Design document and code of the regional Depot view, read for their structure only.
