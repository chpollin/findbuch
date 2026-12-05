---
title: Source profile template
project:
  name: Findbuch
  repository: findbuch
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: stub
created: 2026-12-05
updated: 2026-12-05
language: en
---
# Source profile template

Copy this file to `knowledge/sources/<source_id>.md` for each source, replace the title and fill every section as [procedure/sources.md](../../procedure/sources.md) describes. A section without findings says so in one sentence. Each statement says how it is known, whether checked on a named day, taken from the provider's documentation, or unverified. The bracketed lines are instructions and are deleted when the section is filled.

## Source

[source_id, title, provider, kind of source from schema/glossary.md, address. One paragraph without evaluation on what the source holds.]

## What one entry describes

[What one entry describes, the levels above and below it, and the fields that matter for the case, each with the name the source gives it and the column of register/records.csv it goes to.]

## Access route

[Bulk export, interface or query service, with format, paging, limits, update rhythm, and whether a release, revision or checksum can be recorded. The exact request or file that yields the population and the one that yields the selection.]

## Population and selection

[One block per selection: rule_id, the rule in one sentence, counting unit, population size with date and input checksum or the reason it is not measured, control of the link the rule relies on. The reach_id of the row in register/reach.csv.]

## Probe and known items

[The second route of each probe, its probe_state, the kinds of reason found, and the known items of this source with their expected results.]

## Join keys

[Identifiers that relate entries of this source to entries of others, each with one checked example and what a relation through it asserts.]

## Rights

[Terms for metadata and terms for media as two separate statements, each with the page that states them and the date read, or marked as unsupported.]

## Evidence read

[What was read in full, in part, and what could not be opened, each with its date. The re-checked statements of this profile with whether each held, and the entries read in full.]

## Empty results and open questions

[Routes of this source that gave nothing or failed, as recorded in register/empty-results.csv, and the questions on rights, downloads or kinds of link that wait for the researcher.]
