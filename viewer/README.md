# Findbuch viewer

A static page that draws the projection of a Findbuch case: a landscape with one plate per holder and one tower per source, a table of every source and row, and a detail of the selected source or holder. The page reads prebuilt JSON and computes nothing that the build has not stated. The [viewer contract](../knowledge/viewer-contract.md) defines the data and the [design document](../knowledge/design.md) defines the marks.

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
npm test             # unit checks of state, marks, floor plan and contract
npm run build        # static site in dist/
npm run accept       # compares the built scene and table with the projection
npm run preview      # serves dist/ on localhost
```

`npm run accept` needs a built `dist/` and an installed Chrome. Set `PLAYWRIGHT_CHANNEL=chromium` to use the browser Playwright bundles instead. With `-- --shots <directory>` it writes screenshots at 1280 x 800 and 360 x 740.

On `localhost`, `?data=<path>` opens one projection of the same origin, and `?cases=<path>` opens another case index. A published copy ignores both, so its address can never point the page at other data.

## Address

The fragment holds the shared state: `case`, `view=table`, `holder`, `state`, `status`, `producer` and `source`. The keys of the regional Depot view, `verwahrer`, `zustand`, `quelle` and `ansicht=tabelle`, still resolve.
