---
title: Release
project:
  name: Findbuch
  repository: findbuch
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-05
updated: 2026-12-05
language: en
---
# Release

The agent of the build role decides nothing in this step. It prepares which records, fields and claims reach which audience for which purpose, builds the projection the researcher grants, and proves that nothing withheld can be read or inferred from what is delivered. The public projection of the regional reference case has so far been tested with invented data only.

## Keep the audiences apart

The register holds internal notes, entries whose rights are unclear and personal data. A local view for the researcher and a small circle may show more than a public one, and a public build that reuses the local selection makes everything public that was acceptable for the small circle.

1. Build a local projection and, when the researcher asks for one, a public projection, each by its own grant and its own code path.
2. Record for each projection its snapshot checksum, its audience, the version of its grant and the checksum of the checked output, in `knowledge/data.md`.

The researcher decides the audience of each projection and grants every public release.

## Grant what is shown

Hiding from a complete set leaves traces. In an early local build of the regional case, restricted records had empty fields and still carried their identifiers in the embedded data, a search for a restricted identifier returned its parent, and a hidden child changed the parent's total.

1. Keep the grant as a separate file the researcher accepts, `release/<audience>.csv`, with one row per record, field or claim kind and the purposes it may serve, out of display, search, facets and statistics. Never generate it from the graph.
2. Admit a record only when its existence is granted, and copy a field only when the grant names it.
3. Remove every claim and relation whose ends are not both admitted, and repeat until a pass removes nothing.
4. Let a restriction hold for the records `within` the restricted one and for claims that point to it.
5. Compute counts, facets and charts only after the selection.

The agent prepares the grant as a list of proposals and marks the fields that carry wording of the source, personal data, rights or internal notes. The researcher decides each.

## Check rights to the captured wording

The captured layer keeps each entry's wording, which is text written by others. A shelfmark, a count or a reference is a fact about a source, and a paragraph of catalogue text, a transcription or an image is the work of others.

1. Take the terms for metadata and for media of each source from its profile.
2. Release wording and descriptions publicly only where the terms of the source cover it, and otherwise keep the reference with its address and leave the text out.
3. Release representations only as links, with the rights the provider states.

The researcher obtains or confirms licences and permissions, and decides which borrowed text the public version needs at all.

## Protect persons and restricted material

The two kinds of case meet different protections.

- A regional case meets restricted holdings, closure periods and consent conditions. Record them per record in the `access` column as the source states them, and use a search for restriction wording in free text only to find candidates for the survey to check, because it misses other phrasing and matches a sentence saying there is no restriction.
- A person- or subject-bound case meets private owners, heirs, consignors at auctions and living correspondents. Their names are personal data. Leave them out of every public projection unless the researcher has cleared them, and keep the holder text of such records at a description such as "private ownership" in the public projection.

For every case, drop values that contain an e-mail address, a telephone number, a local or network file path or an internal note, and search the delivered package for these patterns and for known internal markers.

## Prove protection for every output channel

Where the case withholds anything, run a differential test for every output channel, including embedded data, search index, suggestions, facets, statistics, downloads and charts.

1. Build from two inputs that differ only in a protected value, or only in one fully hidden record, and require the delivered bytes to be equal.
2. Plant a marker in withheld content and require it to appear in no delivered file. Confirm that the search finds the marker when it is planted in a delivered file on purpose.
3. Require a permitted control value to be found, which shows that the test reads the real output.

The researcher accepts the list of channels the tests cover. A channel added later needs its own test.

## Result of this step

Each projection has its grant, audience, snapshot checksum and output checksum. Fields and records are delivered by positive selection, the pattern search over the package has passed, and where anything is withheld the differential tests pass for every channel. The grant with its open questions on wording, persons and rights is before the researcher.
