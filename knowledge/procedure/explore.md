---
title: Explore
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
# Explore

The agent of the build role builds the views and the search from a released projection, so that a person with a research question and no shelfmark can find records, judge how deeply and how reliably each source documents them, and follow a record to its place of evidence.

## Build a static page with a fixed search

A search whose answers depend on an LLM gives different answers to the same question and cannot be tested against an expected answer. A static page with embedded data delivers exactly the bytes the release checked, and it runs without a server, an account or a key.

1. Embed the projection at build time and call no external service at runtime.
2. Implement search and filters as fixed rules over named fields, and document which fields each rule reads.
3. Keep shelfmarks, dates, punctuation and quoted wording as the source writes them, including leading zeros.
4. Start a local server and give the researcher the address.

The check role confirms that the same query on the same build returns the same ids in the same order.

## Show what the graph states

A relation or class computed in the browser escapes the checks of the graph and the release. In the person case the interface decided the meaning of a link by testing the evidence text, and three kinds of source statement appeared as one relation.

1. Read levels, statements, quantities, datings and claims between records from the projection and compute none in the page.
2. Show the status of every derived value and who set it, so that a reader sees what is a proposal and what a person confirmed.
3. Show the empty results and the reach of every source beside the hits, so that a source that was not checked never looks empty.
4. When a view needs a relation the projection lacks, report it as a data note and leave the view without it.

## Use one counting unit per view

A view that mixes records, holdings and quantities, or a number without its unit, invites a reader to add holdings to letters.

1. Give each view one counting unit and write it into the view.
2. Draw one mark per id of that unit, grounded in `within` relations the source states. A group label of the source creates no hierarchy.
3. On filtering, dim the marks that do not match and keep every mark in place. After a reset, list, selection and highlighting agree again.
4. Show quantities with value, unit, record and whether the source stated or the survey counted them.

The check role derives the expected ids of each view independently from the snapshot and compares them with the rendered marks as sets.

## Keep word search and classification apart

A word search finds every record in which a word occurs, including a note that a letter was sent by fax. A filter on object kind or meaning finds what a source or a confirmed claim classified. Offer both as separate tools, say in each which question it answers, show for each hit the field the word was found in, and show for each filter how many records have no value in its field.

## Views by kind of case

- A regional or material-bound case starts from an overview per institution and holding, counted in holdings, with the state of description of each holding and the depth down to which each source describes it.
- A person- or subject-bound case starts from an overview per source, counted in records, with the reach of each selection, and offers views by meaning, type of evidence and control of the link. Records related by a same-item claim are shown together with their dates, so that changing custody stays visible.

The researcher chooses the counting units and the research question each view serves.

## Accept the views against the user stories

1. Run each user story of `knowledge/specification.md` on the delivered build and record the starting state, the action, the expected and the observed result, and the checksums of build and snapshot in `checks/runs.csv`.
2. Check that the place of evidence and the address shown belong to the same record, and that returning from the source restores search, filters and selection.
3. Let the stranger role try each story, as [Checks](checks.md#use-the-result-as-a-stranger) describes.
4. Arrange a first look with a person who has not seen the interface. Within a few seconds and without clicking, the person names what the view counts, one source or institution, and what a mark stands for. Record the answer apart from the technical results.

A reproducible failure blocks acceptance, and a missing run leaves it open. The researcher accepts the views for a stated purpose, as [Human decisions](human.md) describes. Acceptance holds for the build and snapshot on which it was made.

## Result of this step

A static build with the embedded released projection exists and is served locally. Each view names its counting unit, shows status, empty results and reach, and keeps word search and classification apart. The user stories have recorded runs on that build, the stranger and the first look have been recorded, and the researcher has accepted the views for their purpose.
