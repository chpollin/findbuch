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
version: "0.3.0"
generated-with: Claude Code (Claude Opus 5.5)
related: [interface-plan, viewer-contract, specification, journal]
---
# Design of the viewer

This document records how the viewer in `viewer/` is built, which budgets its views keep and what the researcher has said about its interfaces. The users and tasks of the viewer stand in the [interface plan](interface-plan.md), and the data it reads is fixed by the [viewer contract](viewer-contract.md). The researcher accepted the work page and the token set on 11 December 2026. Statements not recorded as accepted are proposals.

## Regime and structure

The viewer uses Vite with TypeScript, as the researcher decided on 10 December 2026. It has no runtime dependency, and the page loads no script, font or style from another host. It reads prebuilt projection JSON from `viewer/public/cases/` and computes no relation, status or holder.

- `src/contract.ts` holds the types of the projection and a check of its contract version and keys at load.
- `src/marks.ts` turns the rows of a projection into source parts and holds their order, breakdown, filters and the decade axis as pure functions.
- `src/context.ts` derives what every part of the page reads from one projection in one language.
- `src/bar.ts` draws the head sentence, the work bar, the samples of pencil and ink with the producer and holder filters, and the small multiples.
- `src/list.ts` and `src/detail.ts` draw the work list and the detail of one source part.
- `src/matrix.ts` draws the matrix of not-knowing.
- `src/state.ts` reads and writes the address fragment.
- `src/labels.ts` builds every interface word in German and English, the role words from `design/labels.json`.
- `src/main.ts` wires them together, with filters, tooltips, keyboard paths and the language switch.

Every colour, type size, spacing step and motion value comes from `design/tokens.css`, and every word of a survey state, status or producer kind comes from `design/labels.json`. Both live outside `viewer/`, `main.ts` imports them, and `vite.config.ts` allows the dev server to serve that folder. The build inlines both, so `dist/` stays self-contained. The stylesheet of the viewer names roles and component tokens only and holds no colour value of its own. The words the work page adds, such as ungeprüft, Urteil, laut Quelle, unsere Erhebung, klärt sich noch, Bleistift, Tinte and erfundene Daten, live in `src/labels.ts` alone.

## Work page

The researcher accepted the work page D of the design book on 11 December 2026 as the main view of the viewer, together with the changes to the mark language it brings. The viewer has carried it since that day in place of the landscape. The reasons and the reader rounds stand under [figure variants for the main view](#figure-variants-for-the-main-view-11-december-2026).

The page has a fixed reading order:

1. A head sentence that names the open source parts and breaks them down, in Musterland „15 von 18 Quellenteilen offen: 14 ungeprüft, 1 bezweifelt“.
2. A work bar with one cell per source part, ordered doubted, proposal, confirmed, confirmed by rule and rejected. It is legend and filter at once. From 100 source parts it becomes one small bar per holder, sorted by open parts, and only there the holder takes position.
3. A work list with one row per source part, sorted by status, with columns for source and part, holder, producer, judgement and completeness.
4. A matrix of sources against the kinds of not-knowing.
5. A list of the parties per source, one row per person, family, body, place or subject the case names.

Its marks follow these rules.

- Open is always broken down into unreviewed and doubted, so that a doubted part never reads as decided.
- The review state of every row is pencil or ink. An unreviewed proposal stands in graphite with a light weight, and what a person judged stands in ink. The state has two values and is never a confidence scale. Graphite keeps the contrast of body text.
- Solid black belongs to doubted alone, as an inverse label with a question mark, and it is the only strong mark of the page. Confirmed is a frame with a filled lower third, and proposal stays hatched.
- Rejected parts stay visible and are struck through in ink, because a rejected search finding matters for source criticism.
- Every row names its producer. The sparkle stands alone in rows an LLM produced, and a rule program or a person stands with sign and word. This follows the house rule that review and trust states are marked in every row, since a page that marks only deviations makes the unmarked look reviewed.
- The judgement column names the verb and the person, as in „bezweifelt von …, 23. Jan. 2026, klärt sich noch“.
- Completeness is a dot at the entries taken and a back wall at the size of the source on one axis in decade steps, labelled once, with a labelled place for zero and the number beside it. An unknown size ends in a break line and keeps its full row. The head of the column keys dot, wall and break once. The page draws no area and no percent bar.
- The kinds of not-knowing are grouped by who speaks: „unsere Erhebung“ over not counted, not checked and no result, „laut Quelle“ over stated absence. The page writes „laut Quelle: fehlt“, and a search without result quotes its query. The short label Fehlanzeige stays in the model and in tooltips.
- At 360 px legend, bar and key wrap and never scroll sideways, and the small multiples show the four holders with the most open parts as one line each with their doubted cells, followed by one sentence for the rest. A row stacks into three lines, and its last line reads „erzeugt von Mensch, bestätigt von …“, so that producer and judgement stand as two parallel verbs and no word reads as a name. The scale of the axis is hidden there, since the row states its counts in words.
- A case of invented data says so beside the language switch.

The list of parties follows the same marks, as the researcher decided on 11 December 2026.

- The parties stand in the order the build gives: doubted, open, not reconciled, identified, and last the rejected, whose identity is struck through.
- Each row names the kind of the node with its sign and word on the tint of its hue. The hues of the kinds come from the token set and are used for nothing else on the page.
- Each row names its producer as the work list does, how firmly the node is identified and, in the judgement column, the verb and the person of the latest decision. The identity reads „2 Kandidaten offen“ in graphite, „ohne Abgleich“ and „identifiziert, daneben 1 Kandidat offen“ in ink, and a doubted node takes the black label. A candidate the source itself asserts adds „laut Quelle“.
- Each source has one cell in the fixed order of the sources. The cell holds the number of records that name the node there, in graphite while one is unreviewed, in ink when all are judged and as the black label with a question mark when one is doubted. „Rolle offen“ and „nur Name“ beside the number are properties of the records and always stand in ink. A gap of the survey about the node takes the words of the matrix, and a rejected one is struck through. An empty cell means nothing is recorded.
- Role words and their counts, which overlap and are never summed, stand in the tooltip and the accessible name of a cell, together with the source title.
- Up to twelve sources the source titles stand turned at the head of the columns at 1280 px. At 360 px, and with more sources, each party lists only the sources where something is recorded, and with more than twelve sources it groups their cells under the holder, so that nothing scrolls sideways. The page draws no network of parties, which the researcher considered and rejected.

## Mark language

The mark language of the 3D landscape, which the viewer showed until 11 December 2026, stands in the Git history of this document and of `viewer/src/scene.ts`. The work page above replaces it.

## Views and states

- The header holds the case title, the note on invented data, a case select when the index lists at least two cases, and the language switch.
- The work bar and its keys filter by status, the producer signs beside pencil and ink filter by producer kind, the holder select filters by holder, and an item of the matrix filters by source and kind of not-knowing. Every filter dims and never removes, a live region states how many parts are highlighted, and Escape clears all filters. A cell of the bar filters by its status, in the small multiples by its status and holder.
- The bar is one tab stop whose cells move with the arrow keys, Home and End. Hovering or focusing a cell lights its row and its matrix item, and the other way round.
- The work list has five columns, source and part, holder, producer, judgement and completeness, under group rows per status. Its rows are in the tab order. Enter, Space or a click opens the detail of a part as a row directly below it, and Escape on the row or in the detail closes it and returns the focus to the row. The row stays in view on every screen.
- The detail gives what the row cannot: the kinds and all holders of the source with its address, the producer by name and version, who asserts the part, the deepest level the survey describes, and the records of the source with status, level and dating.
- A tooltip is one line. Keys, producer signs, the axis key, the column heads of the matrix and the status of a record show the definition the model gives, where it is short enough and names no code identifier, otherwise the word. Tooltips open at once on keyboard focus, on hover after a pause, and close on leaving, a mouse click and Escape. On touch a tap shows the tooltip.
- The language switch rebuilds the page in the other language and keeps every other part of the state. Names, part labels and units from the projection keep the language of the case. Dates follow the language through `Intl`, and numbers are grouped with a narrow space in both languages.
- An empty case shows its header and one sentence. A projection that cannot be loaded or follows another contract version shows one sentence in the language of the page, writes the problems to the console and hides the controls.
- Each party is one tab stop. The arrow keys move left and right along its identity and its source cells, up and down to the party before or after, and Home and End to its ends. A focused cell shows its tooltip.
- The address fragment holds case, holder, state, status, producer, source, the open part and the interface language. The keys of the regional Depot view still resolve, and the page writes the new keys back. The key of the former view switch is read and dropped.
- A projection on the same host opens through `?data=` and an index through `?cases=` on a local development host only, as the README describes. The stress case of the design book opens that way and never enters `viewer/public/cases/`.

## Budgets

The density check of the repository `pruefansicht` runs with the profile `work`. `viewer/tests/layout.json` holds the row and figure limits taken from the work page D: at 1280 px at most two rows before the figure, the figure top at 110 px or higher, at least 90 percent width and 560 px height; at 360 px at most six rows, the figure top at 230 px or higher, at least 85 percent width and 400 px height. The figure is the cells of the bar, the small multiples and the body of the work list. Musterland and the stress case, each with no filter, a pressed filter and in English, and Musterland with an open detail, were within the limits at both widths on 11 December 2026, as were the empty case and the refused contract. Three cuts kept the narrow page within its limits. The holder filter moved from the head of the list into the row of filters, the scale of the axis hides at 360 px, and the spacing between header, sentence and list tightened. The narrow figure height keeps only a few pixels of reserve above its limit, and the stress case reaches the wide limit on text elements exactly. The list of parties stands below the first viewport, so the density check, which measures that viewport, does not measure it. Musterland and the stress case stayed within the limits with it on 11 December 2026, and the acceptance script checks it for rows, cells, states, keyboard and sideways scrolling at both widths and in both languages.

## Shared token set

The researcher decided the token set on 11 December 2026, and the viewer has used it since that day. The three cases are meant to show the same attributes in the same way. The set kept the mark language of the earlier landscape and added three things.

- One file `design/tokens.css` holds every value in three tiers, primitive values, semantic roles named after the value lists of the model, and component tokens. A script generates `tokens.json` in the Design Tokens Community Group format 2025.10 and stops when a value falls below its contrast or distance threshold.
- The entity kinds person, family, body, place and subject get a hue each, always with their own sign and word, in the detail, tables and network views, and never on the marks of the main figure.
- Content an LLM produced gets a filled violet four-point sparkle with the fixed word KI, or AI in English. The sparkle replaces the triangle, because the triangle was distinct from circle and square but meant nothing. It marks content only and never a button that starts an AI action.

The set is shown in `design-book/`, a local review page that is not part of the published site. `design/tokens.py` writes `tokens.json`, `measurements.json` and `labels.json` beside it. `labels.json` holds for every role its word, definition, the name of its sign and its tooltip in both languages, and as page roles the two survey states the model does not define. A definition becomes a tooltip only up to 150 characters and without a code identifier, so the long definitions of confirmed, confirmed by rule, doubted and rejected have no tooltip yet. The general reasoning is the vault note „Designsystem mit semantischen Tokens“. The researcher decided four further points the same day.

- German interfaces name the provenance role KI-erzeugt, English ones AI-generated. The sign word is KI or AI.
- The word KI stands once per screen in the legend. On the work page every row carries its producer sign, as the rules of the work page above say, which replaces the earlier decision that only deviating rows carry a sign.
- The check mark for human verification is dropped from the Findbuch, because ink and the sign of confirmed already record that a person decided.
- Role words and tooltip definitions come from the SKOS labels and definitions of `model/core.ttl` in both languages. Where a preferred label is too long for a legend, an alternative label is the interface word everywhere.

## Operator feedback

### Landscape of the regional Depot view

This list is carried over from the design document of the regional case. That repository is private, so the list is repeated here in the words recorded there.

| Date | Feedback | Yardstick rule | Status |
|---|---|---|---|
| 2026-12-09 | „das ist keine echte Info-Vis, viel zu viel Text, das passt so gar nicht. Ich will so was Cooles wie den Cube.“ | 41, main figure uses the full width; legend in the control | addressed by the landscape as main figure with the legend in the filter; superseded by the work page D, accepted on 11 December 2026 |
| 2026-12-09 | Columns overlapped in a narrow window (paraphrase) | none | fixed in the Depot view; the landscape of the template viewer fitted its floor plan to the window width, and the work page has no fixed column widths |
| 2026-12-09 | The texture language of the proof state was liked (paraphrase) | none | kept: status by texture, survey state by form |

### Fresh-reader findings on the first slice, 10 December 2026

Two fresh readers saw screenshots of the landscape, the open detail, the table and the narrow landscape, without plan or design document. The first reading led to these changes:

- The status marks became floor plates, so they no longer share the black square of the rule program.
- The legend marks for only in the source, not checked, without result and stated absence were redrawn apart from each other.
- The group without a holder got a mark of its own.
- Proof lines name the producer and the person who decided with a verb.
- The phone legend fades at its right edge to show that it scrolls.

The second reader read the coverage correctly from the table but not from the landscape. These points stayed open until the work page replaced the landscape and the table on 11 December 2026.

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

All three variants failed to fit the legend with all groups into one row at 1280 px. The merged page set it in two aligned rows and let each group scroll sideways at 360 px, with KI first. The work page wraps instead.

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

Open after this round. The points on towers, plates, the detail sheet and the table lapsed with the landscape, and the last three still hold for the work page.

- **One source sets the scale** and **the labels of small plates crowd**, as above. The reader could not assign towers to holders in the landscape.
- **The plate textures look alike.** The reader again saw the four status signs as one family.
- At 1280 px with the detail open the legend runs to three rows.
- At 360 px the detail sheet covers the selected tower when it stands at the front of the figure.
- With a holder selected in the table, the first screen may show only muted rows, since the table does not scroll to the group.
- The detail repeats ✦ KI on every row although all rows share it. The decision asks for the word in the detail; the yardstick asks to name what all rows share once. The researcher decides.
- The long definitions of confirmed, confirmed by rule, doubted and rejected have no tooltip. The model could give them a short interface definition.
- Spacing uses primitives directly, because the token set has no semantic spacing tier, and a few sizes such as the scene height stay literal in the stylesheet.
- Survey terms such as Erhebung, Übernommene Einträge and Fehlanzeige were not self-explaining to the fresh reader without tooltips.

### Figure variants for the main view, 11 December 2026

The researcher found the landscape of the viewer and the first three figure variants unsuitable and asked for a critical review, a check against the research literature and a work page in the manner of a dashboard. The round worked from four task questions with answers computed from the data. `design-book/figures/questions.py` computes the expected answer to each question from a projection and fails when a row lacks the fields an answer needs. The four questions ask where a person still has to decide, how completely each source is taken and where that is unknown, who produced and who judged an entry, and which parties occur in which sources. The fourth question cannot be answered from the projection, which carries no parties.

Variants A, a shelf section, B, a plot map, and C, a depot plan, were built on Musterland and on an invented stress case. They stand in the commit history of 11 December 2026 and were removed from the design book after this round. Two critical reviewers, one for design and Digital Humanities and one for task and perception, rendered them and read their code. A third agent searched the literature. Their findings, as far as they bear on the next views:

- All three variants gave the strongest channel, position, to the holder, which no task question asks about.
- B and C left the most frequent open state, the proposal, without a mark, so that open work was encoded by the absence of a sign. In visual search a target is found without scanning only when it carries a feature of its own, and a target that differs by absence is found worst (Healey, web page).
- All three left LLM provenance unmarked as the normal case. The house rules exempt review and trust states from marking only deviations, because an unmarked state looks reviewed. In one study annotators who reviewed LLM suggestions moved their labels towards the LLM baseline, and introducing the suggestions as „from AI“ made no notable difference to how helpful they were rated (Schroeder et al., 2025, preprint).
- B drew magnitude as square area in log steps and gave sources of unknown size a substitute size. Area is the least accurately read of the tested channels (Heer & Bostock, 2010), lay readers understood growth comparisons on a log axis far worse than on a linear one (Romano et al., 2020), and encoding the order of magnitude and the value within it separately was more accurate than a log axis for ratios across all magnitudes and for differences within equal or adjacent magnitudes (Batziakoudi et al., 2025).
- C encoded the filled length of a shelf as share times size and framed every holder with a line, against the decision on frame lines above.
- All three showed invented parties as if they were data.
- A tile dashboard was rejected by both reviewers, because all questions concern the same source part and tiles give the eye no entry point. The workshop findings on dashboard design patterns name too much information, colour without a clear function and single numbers without comparison as the common faults, and the authors call their patterns purely descriptive (Bach et al., 2023).

Variant D, `design-book/figures/d-arbeitsseite/`, is the work page that followed from this. Its reading order and marks stand under [work page](#work-page) as they now hold.

In three rounds fresh readers saw only screenshots. In the last round the reader answered all four task questions as computed and named the head sentence and the doubted part in the five-second test. The reader also explained why doubted stays open. The density check passes on both cases at both widths in both languages without loosening the layout limits.

The researcher accepted D with these changes to the mark language on 11 December 2026. The rules of the [work page](#work-page) state them as they now hold:

- Rejected parts stay visible and are struck through, instead of appearing only under a filter, because a rejected search finding matters for source criticism.
- Pencil and ink become the channel of the review state of every row: graphite for an unreviewed proposal, ink for what a person judged. The status is two-valued and never a confidence scale.
- The producer sign stands in every row, with its word where the producer is not an LLM, instead of naming KI once per screen.
- Solid black belongs to doubted alone, and confirmed becomes a frame with a filled lower third.
- „Offen“ is always broken down into unreviewed and doubted, and the judgement column names the verb, as in „bezweifelt von …, klärt sich noch“.
- The page says „laut Quelle: fehlt“ where the model's short label is Fehlanzeige.
- At 360 px legend and bar wrap instead of scrolling sideways. Readers in all four variants took sideways scrolling for clipping, and rule 43 of the house rules, which had said the opposite, was changed the same day.

Still open on D after it entered the viewer:

- Read without its legend, pencil looks deactivated rather than provisional. It cannot be lighter, since its contrast of about 4.7 to 1 is near the limit for body text. The fresh reader of the viewer said the same of the grey word Bleistift.
- The producer signs of a rule program and a person, an outlined square and circle, read to a fresh reader like a checkbox and a radio button.
- The narrow density keeps little reserve, as the budgets above say.
- A role the data give to the person who judged, such as Archivist, reads as a name, and in the fixture it comes in English.
- Holder names are cut in the wide small bars, and the sentence on the further holders cannot be opened.
- In the matrix a rejected entry, struck through, reads as deleted.

The viewer fixes three weaknesses of D. At 360 px the producer no longer reads as the name of the person who judged, the dot, wall and break of the axis have a visible key, and the doubted key is the inverse label with its word, as in the list, in place of a lone question mark that readers took for a help button.

## Sources

- Interface yardstick of the house rules, `Coding/Webentwicklung/UI-Praxis für agentisch erzeugte Frontends.md` in the vault, read in full on 10 December 2026.
- Design document and code of the regional Depot view, read for their structure only.
- Literature on the figure variants. Read in full text on 11 December 2026: Sun et al. (2022), Toward Systematic Considerations of Missingness in Visual Analytics, arXiv:2108.04931; Batziakoudi et al. (2025), Lost in Magnitudes, CHI '25, arXiv:2404.15150; Schroeder et al. (2025), Just Put a Human in the Loop?, arXiv:2507.15821, preprint; Bach et al. (2023), Dashboard Design Patterns, IEEE TVCG 29(1); Wittenberg et al. (2025), Labeling AI-generated media online, PNAS Nexus 4(6), which found that a label „AI-generated“ did not significantly lower the intention to share misleading posts. Read only through a summarising fetch: Healey, Perception in Visualization (web page, NC State University); Gratzl et al. (2013), LineUp, IEEE TVCG 19(12); Romano et al. (2020), Health Economics 29(11), whose table values were checked verbatim. Heer & Bostock (2010) as summarised in the vault document on graphical perception.
