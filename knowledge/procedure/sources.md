---
title: Sources
project:
  name: Findbuch
  repository: findbuch-template
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-05
updated: 2026-12-09
language: en
version: "0.2.0"
generated-with: Claude Code (Claude Opus 5.5)
related: [overview, case-files, survey]
---
# Sources

Before any record is captured, the agent of the survey role finds the sources of the case and profiles each. A profile says how the source is reached, what it counts, how the case selects from it, under which rights its metadata and media may be used, and what the agent actually read. The rules come mainly from the person case of the reference cases, in which agents profiled catalogues, registers, aggregators and authority files.

## Find the sources

- In a regional or material-bound case, start from a public register of the institutions of the region and list every institution that may hold the material. Each institution's finding aids become sources, and a portal across institutions is a way in whose entries point to the local finding aid. The finding aids of an institution not yet looked at, or known only by its name with no finding aid found, are entered as one source of the kind placeholder, titled with the name of the institution, until they are profiled, and that source gets a gap not checked that names nothing in place of a reach.
- In a person- or subject-bound case, start from the known-item list and the sources the researcher names, then follow authority files, aggregators, editions, bibliographies and the routes of custody settled in [Scope](scope.md). Every source known to exist and not yet profiled is noted in the case journal.

The researcher decides whether a source with unclear rights is used and whether a large download or one that needs an account is made.

## Profile every source

Without a profile every later step reconstructs the route, unit and rule behind a count, and two agents reconstruct them differently. In the person case several sources described one object at different levels, and an aggregator stated one licence for its interface while single records carried others.

Write `knowledge/case/sources/<source_id>.md` with the sections below. A section without findings says so in one sentence, and each statement says how it is known, whether checked on a named day, taken from the provider's documentation, or unverified.

```markdown
## Source
source_id, title, provider, kind of source, address, and one paragraph without evaluation on what the source holds.

## What one entry describes
What one entry describes, the levels above and below it, whether the entry has running text or only fields, and the fields that matter for the case with the names the source gives them.

## Access route
Format, paging, limits, update rhythm, whether a release or checksum can be recorded, and the exact request or file that yields the entries in the source and the one that yields the selection.

## Entries and selection
Per selection the rule in one sentence, unit, number of entries in the source with date and input checksum or the reason it is not measured, the deepest level the source describes, and the control of identity the rule relies on.

## Probe and known items
The second route of each probe, its state, the kinds of reason found, and the known items of this source with their expected results.

## Join keys
Identifiers that relate entries of this source to others, each with one checked example and what a relation through it asserts.

## Rights
Terms for metadata and terms for media separately, each with the page that states them and the date read, or marked as unsupported.

## Evidence read
What was read in full, in part and not at all, each with its date, the re-checked statements with whether each held, and the entries read in full.

## Gaps and open questions
Routes that gave nothing or failed, and the questions on rights, downloads or kinds of link that wait for the researcher.
```

The number of re-checked statements and of entries read in full is set once for the case in `knowledge/case/data.md`. The check role reads each profile against the source for the re-checked statements. A profile is a proposal until the researcher accepts it, and it describes the source on the day of reading.

## Download under fixed rules

The sources of a Findbuch are run by archives, libraries and museums, many of them small, and a case that asks hundreds of them must not cost any of them anything. Every download of a case therefore goes through `tools/acquire_source.py`, and no agent requests a source by another route, with a browser name or in parallel sessions. In the regional case agents fetched lists and inventories by hand without a pause, without reading robots.txt and once under a browser name.

1. Prefer the route that asks least: an export of the whole source, then a harvesting interface such as OAI-PMH, then single requests. Where the provider recommends a route for large amounts, take it.
2. Write the profile first. The script refuses a source without `knowledge/case/sources/<source_id>.md`, and the profile states the route, the rights and the number of requests the source allows.
3. Write a plan with the source, a contact address, the pause, the largest number of requests and the requests with their target files, and run it. The script reads robots.txt before the first request to a host and obeys it, sends one request at a time with the pause after every response, also across runs, keeps a file that exists, and stops asking a host after the first refusal, server error or failed connection. It follows no redirect.
4. A refusal is a result. Record it as a gap with its route, as [below](#record-gaps-with-their-route), and put the question to the institution on the list for the researcher. Nothing is retried under another name, route or address.
5. Where a source names neither an interface nor terms for its metadata, nothing is downloaded, and the question goes on the same list.

The downloaded files lie in `register/acquisitions/<source_id>/` beside `acquisition-log.json`, which holds for every request its address, time, status, byte count and SHA-256, and the robots.txt as read. A case keeps large downloads out of git and commits the log, as [Case files](case-files.md#where-the-case-lives) describes for restricted material. `python -X utf8 tools/acquire_source.py PLAN.json --dry-run` lists the requests of a plan without making one.

The check role compares the number of requests in the plan with what the profile allows, since the script reads the number from the plan. The researcher decides on every download that needs an account, on every source with unclear rights and on the contact address the client names.

## Write the selection rule and measure the reach

Every selection, one selection rule applied to one source, gets a rule and a reach. A number of entries taken means something only beside the entries in the source it was drawn from, and a comparison of two sources needs the same unit on both sides. In the person case the counts of a manuscript catalogue, a register of works and a knowledge base stood side by side in one view although they counted decorative units, work articles and items.

1. Write the selection rule as one sentence and as the query or code that implements it.
2. Name the unit as the source defines it.
3. Count the entries in the source where they can be obtained, with date and input checksum. Otherwise the reach gives no number, and the profile records the reason. For a selection by query the entries in the source are the number of hits the source reports for the query. A total the source states for itself belongs on the reach and never in a quantity.
4. Give the deepest level the source describes, which says how far down the reach can see.
5. Name the control of identity the rule relies on, an authority identifier, a controlled term of the source or a name match, and keep selections by name match apart from the others in every comparison.

In a regional case a selection is often the whole finding aid of a holding, the reach names the holding record as `findbuch:ofRecord`, and its entries in the source are the positions in it, accounted for as [Survey](survey.md#account-for-every-position-of-a-section) describes.

The check role confirms that every selection has a unit and a counted number of entries or a reason, and that no view adds counts of different units. The researcher decides which kinds of link the case counts and whether selections by name match enter comparisons.

## Probe every selection rule

A rule finds what the source states in the way the rule asks. In the person case a keyword rule missed units that named the person only in their text, a rule over a story database missed a cycle filed under another hero, and an authority number in an aggregated catalogue had been attached to a later ruler of the same name. None of this shows in the count.

1. Compare each rule's result with a second route to the same entries, such as a search on documented name forms, a register of the source or the known-item list.
2. Record each miss and each false hit as a probe finding with its kind of reason.
3. Set the probe state of the reach to misses found, none found or not checked. For none found name the second route and its size, since a check against few known items is a weak claim. For not checked give the reason.
4. Keep the known-item list and rerun its check after every change of a selection rule. The run fails when an expected result changes.

The researcher decides whether a rule is widened, narrowed or kept with its documented limits, and which items enter the known-item list. A probe sees only what its second route can see.

## Record gaps with their route

A route that yields nothing is a result of that route. In the regional case a holding without any recorded piece stays open as to whether material exists, and in the person case a query for coins issued in the person's name returned nothing on the day it was run.

1. Record every gap with source, route, date and its kind of gap. A gap about one person, kind or part says nothing about the rest of the source, and only a gap not checked that names nothing stands for the whole source.
2. Record a route that refused or failed, such as a bot check, with its outcome in words.
3. Record an absence stated by the source only where the source states it, with its place of evidence. A kind of thing the source says it does not hold, such as letters, is named by `findbuch:concerns` with the value of the case list. An absence stated for a part, such as the letters of one year within an estate, names the kind by `findbuch:concerns` and the part in the words of the source by `findbuch:refersTo`. A local person, family, body, place or subject is named by `findbuch:entity`, and one node is never named both ways.

The agent puts before the researcher every gap for a source the researcher expected to hold material, since it often points to a wrong rule or route. At the end of the step the list of profiles with the open questions on rights, downloads and kinds of link is before the researcher.
