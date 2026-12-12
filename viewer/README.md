# Findbuch viewer

A static work page that draws the projection of a Findbuch case: a sentence and a work bar with one cell per source part, a work list with one row per source part and a detail below the row, a matrix of what the survey does not know per source, and a list of the parties with one cell per source that counts the records naming them, how firmly each is identified and which gaps of the survey name them. The page reads prebuilt JSON and computes nothing that the build has not stated. The [viewer contract](../knowledge/viewer-contract.md) defines the data and the [design document](../knowledge/design.md) defines the marks.

## Build a projection

Use `tools/build_projection.py` on a built case graph with computed statuses and an appropriate release selection. Keep the output outside the template. Open the JSON through the file chooser. It stays in the browser.

The default catalogue in `viewer/public/cases/index.json` is empty.

## Source scope

Search narrows the work list by source part. The overall status describes the whole selection. Records in a detail belong to the entire source. A match on a part does not assign those records to that part.

## Run, check and build

Run these from `viewer/` after `npm ci`.

```
npm run dev          # local server with reload
npm run typecheck    # tsc --noEmit
npm run lint         # biome ci .
npm test             # unit checks of address, parts, breakdown, filters, axis, labels and contract
npm run build        # static site in dist/
npm run accept       # checks the regular build and a separate temporary test build
npm run preview      # serves dist/ on localhost
```

`npm run accept` needs Chrome and a built `dist/` or `FINDBUCH_DIST`. It rejects a populated default catalogue, checks refusal of invented input and runs synthetic regression cases in an isolated test build. Set `PLAYWRIGHT_CHANNEL=chromium` to use bundled Chromium.

A loopback server can load a same-origin projection via `?data=` or an index via `?cases=`. Serve only the assets and authorised data for that local session. Metadata alone cannot establish provenance or permission.

The density check of the repository `pruefansicht` runs against the dev server with `node <pruefansicht>/tools/check_ui_density.cjs --profile work --layout tests/layout.json <url>`.

## Address

The fragment holds the shared state: `case`, `holder`, `state`, `status`, `producer`, `source`, `part` for the open detail and `lang`. The keys of the regional Depot view, `verwahrer`, `zustand` and `quelle`, still resolve. The former view switch, `view` or `ansicht`, is read and dropped.
