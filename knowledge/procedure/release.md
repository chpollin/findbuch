---
title: Release
project:
  name: Findbuch
  repository: findbuch-template
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-05
updated: 2026-12-12
language: en
version: "0.1.1"
generated-with: Claude Code (Claude Opus 5.5)
related: [overview, case-files, human-decisions, explore]
---
# Release

The agent of the build role prepares which records, fields and claims reach which audience for which purpose, builds the projection the researcher grants, and proves that nothing withheld can be read or inferred from what is delivered. It decides nothing in this step. The template ships `tools/build_projection.py`, which writes the projection the viewer reads and strips the words of the keys it is told to withhold. Which keys those are follows from the grant files, and that selection is code the case writes in `scripts/`. No reference case has yet run this step on a graph in the model, and the public projection of the regional reference case has been tested with invented data only.

## Synthetic correspondence export

[export_cmif.py](../../tools/export_cmif.py) projects one invented online edition onto a local [CMIF](https://correspsearch.net/en/documentation.html) test for CorrespExplorer. Use the validated [built graph](../../tests/fixtures/correspondence/graph.ttl) and the separate [test grant](../../tests/fixtures/correspondence/grant.json). The grant is a trusted fixture. It supplies the header, including the licence of the example, and permits each listed record's existence and outcome to be counted. Its identifiers and URLs are invented. It gives no permission to export a case. Never feed a private register to this example.

    python -X utf8 tests/check_cmif.py
    python -X utf8 tools/export_cmif.py tests/fixtures/correspondence/graph.ttl tests/fixtures/correspondence/grant.json <new-directory>

The [XML](../../tests/fixtures/correspondence/example.cmif.xml) represents individual records selected as letters at piece level. The case maps the letter kind explicitly. A confirmed source connection for each role must match the granted claim, person and literal name. The grant chooses one sender and one addressee. No name matching or identity reconciliation takes place. For a day on the sending action the grant must name a confirmed source dating and its value. Both bounds must coincide at day precision. Inferences, partial dates and postmarks leave the action undated. The example tests one such undated return letter.

The local record key in `correspDesc/@xml:id` and the namespace of the grant recover the record. Follow `findbuch:evidence` to its locator. The approved edition page is `@ref`, and `@source` points to the bibliographic entry in the header. Each record is one description. Detecting duplicate descriptions and handling multiple parties are outside this test.

The [summary](../../tests/fixtures/correspondence/summary.json) counts mutually exclusive outcomes for the admitted records. Only dated and undated records become edges. Aggregates, missing levels, unusable source links, unavailable roles and other ineligible records are counted separately when present. A missing role may mean either no claim or no permission to use one. The test changes protected free text and adds a hidden child and an unapproved name, then requires byte equality of both outputs. A permitted control name must appear. The check covers the local XML structure and the graph shapes. The [offline schema check](../../tests/README.md#optional-offline-cmif-schema-check) validates the same fixture against the pinned CMIF v1.1.0 Relax NG schema and evaluates its companion XPath assertions. The check establishes neither permission to export a case nor eligibility for correspSearch.

## Keep the audiences apart

The register holds working notes, entries with unclear rights and personal data. A local view for the researcher and a small circle may show more than a public one, and a public build that reuses the local selection makes public everything that was acceptable for the small circle.

1. Build a local projection and, when the researcher asks for one, a public projection, each by its own grant and its own code path.
2. Record for each projection its snapshot checksum, audience, grant version and the checksum of the checked output in `knowledge/case/data.md`.

The researcher decides the audience of each projection and grants every public release.

## Grant what is shown

Hiding from a complete set leaves traces. In an early local build of the regional case, restricted records had empty fields and still carried their identifiers in the embedded data, a search for a restricted identifier returned its parent, and a hidden child changed the parent's total.

1. Keep the grant as a separate file per audience under `release/`, accepted by the researcher, with one entry per record, field or kind of claim and the purposes it may serve. Never generate it from the graph.
2. Admit a record only when its existence is granted, and copy a field only when the grant names it.
3. Remove every claim and relation whose ends are not both admitted, and repeat until a pass removes nothing.
4. Let a restriction hold for the records within the restricted one and for claims that point to it.
5. Compute counts, facets and charts only after the selection, and test totals with and without a hidden child.

The agent prepares the grant as proposals and marks the fields that carry wording of the source, personal data, rights or working notes. A working note in `skos:note` is never released without a grant. The researcher decides each.

## Rights to the captured wording

The captured layer keeps each entry's text in its quote and fields, which is text written by others. A shelfmark, a count or a reference is a fact about a source, while a paragraph of catalogue text, a transcription or an image is the work of others.

1. Take the terms for metadata and for media of each source from its profile.
2. Release quotes and descriptions publicly only where the terms of the source cover it, and otherwise keep the reference with its address and leave the text out.
3. Release representations only as links, with the rights stated for them.

The researcher obtains or confirms licences and permissions and decides which borrowed text the public version needs at all.

## Protect persons and restricted material

- A regional case meets restricted holdings, closure periods and consent conditions. Record them per record in `dcterms:accessRights`, in the words of the source. A search for restriction wording in free text only finds candidates for the survey to check, because it misses other phrasing and matches a sentence saying there is no restriction.
- A person- or subject-bound case meets private owners, heirs, consignors at auctions and living correspondents, whose names are personal data. Leave them out of every public projection unless the researcher has cleared them, and reduce the holder text of such records to a description such as "private ownership" in the public projection.

For every case, drop values that contain an e-mail address, a telephone number, a local or network file path or a working note, and search the delivered package for these patterns and for known internal markers.

## Prove protection for every output channel

Where the case withholds anything, run a differential test for every output channel, including embedded data, search index, suggestions, facets, statistics, downloads and charts.

1. Build from two inputs that differ only in a protected value, or only in one fully hidden record, and require the delivered bytes to be equal.
2. Plant a marker in withheld content and require it to appear in no delivered file, and confirm that the search finds the marker when it is planted in a delivered file on purpose.
3. Require a permitted control value to be found, which shows that the test reads the real output.

The researcher accepts the list of channels the tests cover, and a channel added later needs its own test. At the end of the step the grant with its open questions on wording, persons and rights is before the researcher.
