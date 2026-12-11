# Findbuch viewer

A static work page that draws the projection of a Findbuch case: a sentence and a work bar with one cell per source part, a work list with one row per source part and a detail below the row, a matrix of what the survey does not know per source, and a list of the parties with one cell per source that counts the records naming them, how firmly each is identified and which gaps of the survey name them. The page reads prebuilt JSON and computes nothing that the build has not stated. The [viewer contract](../knowledge/viewer-contract.md) defines the data and the [design document](../knowledge/design.md) defines the marks.

## Build a projection

A case writes its projection with `tools/build_projection.py` from a built graph, in which `tools/compute_status.py` has set every status. For the invented fixture of the template:

```
python -X utf8 tools/build_projection.py tests/fixtures/example.ttl tests/fixtures/viewer-extension.ttl --case musterland --title "Musterland, Archiv und Briefe" --language de --invented --built 2026-01-25T12:00:00Z --out viewer/public/cases/musterland.json
```

`viewer/public/cases/index.json` lists the cases the page offers.

## Run, check and build

Run these from `viewer/` after `npm ci`.

```
npm run dev          # local server with reload
npm run typecheck    # tsc --noEmit
npm run lint         # biome ci .
npm test             # unit checks of address, parts, breakdown, filters, axis, labels and contract
npm run build        # static site in dist/
npm run accept       # compares the built work page with the projection, on Musterland and the stress case
npm run preview      # serves dist/ on localhost
```

`npm run accept` needs a built `dist/` and an installed Chrome. It also opens the invented stress case of the design book, `design-book/figures/d-arbeitsseite/stress.json`, and runs its generator `make_stress.cjs` when the file is missing. Only the check serves the stress case, and it is never copied into `dist/`. Set `PLAYWRIGHT_CHANNEL=chromium` to use the browser Playwright bundles instead. With `-- --shots <directory>` it writes screenshots at 1280 x 800 and 360 x 740.

On `localhost`, `?data=<path>` opens one projection of the same origin, and `?cases=<path>` opens another case index. A published copy ignores both, so its address can never point the page at other data. To look at the stress case with the dev server, copy it into the ignored folder `viewer/local/` and open `?data=/local/stress.json`.

The density check of the repository `pruefansicht` runs against the dev server with `node <pruefansicht>/tools/check_ui_density.cjs --profile work --layout tests/layout.json <url>`.

## Address

The fragment holds the shared state: `case`, `holder`, `state`, `status`, `producer`, `source`, `part` for the open detail and `lang`. The keys of the regional Depot view, `verwahrer`, `zustand` and `quelle`, still resolve. The former view switch, `view` or `ansicht`, is read and dropped.
