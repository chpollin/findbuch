---
title: Sources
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
# Sources

Before any record is captured, the agent of the survey role finds the sources of the case and writes a profile for each. A profile says how the source is reached, what it counts, how the case selects from it, under which rights its metadata and its media may be used, and what the agent actually read. The rules come mainly from the person case of the reference cases, in which agents profiled catalogues, registers, aggregators and authority files.

## Find the sources

The two kinds of case find their sources differently.

- In a regional or material-bound case, start from a public register or directory of the institutions of the region and list every institution that may hold the material. Each institution's finding aids become sources, and a portal across institutions is a way in whose entries point to the local finding aid. The list of institutions can be closed, and an institution not yet looked at is recorded as an empty result `not-checked`.
- In a person- or subject-bound case, start from the known-item list and from the sources the researcher names, then follow authority files, aggregators, editions, bibliographies and the routes of custody settled in [Scope](scope.md). The list stays open, and every source known to exist but not yet profiled is recorded as a trace in the journal.

The researcher decides whether a source whose rights are unclear is used, and whether a download that is large or needs an account is made.

## Profile every source

Copy [knowledge/sources/source-profile.md](../knowledge/sources/source-profile.md) to `knowledge/sources/<source_id>.md` and fill every section. A section without findings says so in one sentence. Without a profile every later step reconstructs the route, unit and rule behind a count, and two agents reconstruct them differently. In the person case several sources described one object at different levels, a decorative unit in one catalogue, a manuscript in another, and an aggregator stated one licence for its interface while single records carried other licences.

1. Describe the source without evaluation, name who provides it, and give its kind from [schema/glossary.md](../schema/glossary.md).
2. Describe what one entry describes, the levels above and below it, and the fields that matter for the case.
3. Record the access route with format, paging, limits and update rhythm, and give the exact request or file that yields the selection and the one that yields the population.
4. Record the terms for metadata and for media separately, each with the page that states them and the date read. A term without a readable page is marked as unsupported.
5. Record the join keys, meaning identifiers by which entries of this source can be related to entries of others, each with one checked example.
6. Record what you read in full, what in part and what you could not open, each with its date. Re-check a fixed number of the profile's statements against a fresh request or a local file, and read a fixed number of entries in full. Set both numbers once for the case in `knowledge/data.md`.
7. State for each statement of the profile how it is known, whether checked on a named day, taken from the provider's documentation, or unverified.

The check role reads each profile against the source for the re-checked statements. A profile is a proposal until the researcher accepts it, and it describes the source on the day of reading.

## Write the selection rule and measure the reach

Every selection, meaning one selection rule applied to one source, gets a row in `register/rules.csv` and a row in `register/reach.csv`, as [Formats](formats.md#reach-and-probe) gives them. A number of selected records means something only beside the population it was drawn from, and a comparison of two sources needs the same counting unit on both sides. In the person case the counts of a manuscript catalogue, a register of works and a knowledge base stood side by side in one view although they counted decorative units, work articles and items.

1. Write the selection rule as one sentence and as the query or code that implements it.
2. Name the counting unit as the source defines it.
3. Measure the population where it can be obtained, with date and input checksum. Where it cannot, set `not-measured` and give the reason.
4. Name the control of the link the rule relies on, an authority identifier, a controlled term of the source or a name match. Keep selections by name match apart from the others in every comparison.

In a regional case a selection is often the whole finding aid of a holding, and its population is the number of positions in it. The reach then records whether every position was accounted for, as [Survey](survey.md#account-for-every-position-of-a-section) describes.

The check role confirms that every selection has a counting unit and a measured population or a reason, and that no view adds counts of different units. The researcher decides which kinds of link the case counts and whether selections by name match enter comparisons.

## Probe the reach of every selection rule

A selection rule finds what the source states in the way the rule asks. In the person case a keyword rule missed units that named the person only in their text, a rule over a story database missed a cycle filed under another hero, and an authority number in an aggregated catalogue had been attached to a later ruler of the same name. None of this shows in the count.

1. Compare each rule's result with a second route to the same entries, such as a search on documented name forms, a register of the source or the known-item list.
2. Write each miss and each false hit to `register/probe.csv` with its kind of reason.
3. Set `probe_state` in the reach row to `misses-found`, `none-found` or `not-checked`, and for `none-found` name the basis and its size, because a check against few known items is a weak claim.
4. Where no probe is possible, set `not-checked` and give the reason.
5. Keep `register/known-items.csv` and run its check after every change of a selection rule. The run fails when an expected result changes.

The researcher decides whether a rule is widened, narrowed or kept with its documented limits, and which items enter the known-item list. A probe sees only what its second route can see.

## Record empty results with their route

A route that yields nothing is a result of that route. In the regional case a holding without any recorded piece stays open as to whether material exists, and in the person case a query for coins issued in the person's name returned nothing on the day it was run.

1. Write every empty result to `register/empty-results.csv` with source, route, date and one of the three cases.
2. Record a route that refused or failed, such as a bot check, with its outcome in words.
3. Record `absence-stated` only where the source states the absence, with its place of evidence.

The agent puts before the researcher every empty result for a source the researcher expected to hold material, because it often points to a wrong rule or a wrong route.

## Result of this step

Every source has a profile in `knowledge/sources/`. Every selection has its rule, a reach row with population or reason, and a probe state. The known-item list exists with its check. Empty results are recorded with their route. The list of profiles with the open questions on rights, downloads and kinds of link is before the researcher.
