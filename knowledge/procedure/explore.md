---
title: Explore
project:
  name: Findbuch
  repository: findbuch-template
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-05
updated: 2026-12-22
language: en
version: "0.1.2"
generated-with: Claude Code (Claude Opus 5.5)
related: [overview, release, checks, human-decisions]
---
# Explore

The agent of the build role builds the views and the search from a released projection, so that a person with a research question and no shelfmark can find records, judge how deeply and how reliably each source documents them, and follow a record to its place of evidence. The [viewer](../../viewer/README.md) filters source parts and preserves the scope of each record. A case supplies any additional person or item search. A source-level match alone cannot place an item in a particular part.

## Build a static page with a fixed search

A search whose answers depend on an LLM gives different answers to the same question and cannot be tested against an expected answer. A static page with embedded data delivers exactly the bytes the release checked, and it runs without a server, an account or a key.

1. Embed the projection at build time and call no external service at runtime.
2. Implement search and filters as fixed rules over named fields, and document which fields each rule reads.
3. Keep shelfmarks, dates, punctuation and quoted wording as the source writes them, including leading zeros.
4. Start a local server and give the researcher the address.

The check role confirms that the same query on the same build returns the same ids in the same order.

## Show what the graph states

A relation or class computed in the browser escapes the checks of graph and release. In the person case the interface decided the role of a connection by testing the evidence text, and three kinds of source statement appeared as one relation.

1. Read levels, connections, quantities, datings and links between records from the projection, and compute none in the page.
2. Show the status of every derived value and who set it.
3. Show the gaps and the reach of every source beside the hits, with the deepest level each source describes, so that a source that was not checked never looks empty.
4. When a view needs a relation the projection lacks, report it as a data note and leave the view without it.

## One unit per view

A view that mixes records, holdings and quantities, or a number without its unit, invites a reader to add holdings to letters.

1. Give each view one unit and write it into the view.
2. Draw one mark per id of that unit, grounded in the placements within records that the source states. A group label of the source creates no hierarchy.
3. On filtering, dim the marks that do not match and keep every mark in place. After a reset, list, selection and highlighting agree again.
4. Show quantities with value, unit, record and whether the source stated or the survey counted them.

The check role derives the expected ids of each view independently from the snapshot and compares them with the rendered marks as sets.

## Word search and classification apart

A word search finds every record in which a word occurs, including a note that a letter was sent by fax. A filter on object kind or role finds what a source or a confirmed claim classified. Offer both as separate tools, say in each which question it answers, show for each hit the field the word was found in, and show for each filter how many records have no value in its field.

## Probe the search with the researcher's words

A search can leave out entries in two ways that its hit list does not show. The word stands in another form, or the survey took only the description of a holding and none of its pieces. [Sources](sources.md#probe-every-selection-rule) probes the rule that selected the entries. This probe concerns the search a reader runs on them afterwards.

1. Before looking at the register, write down a few persons and a few kinds of document a reader would look for, each with the form the reader would type first and further documented forms, such as inflected and older spellings, initials, pseudonyms and plurals.
2. Run every form through the search the reader uses, and read the entries found only by a further form. Record them as misses or as false hits.
3. Decide per kind of miss. A regular change of form, such as a German plural with umlaut, belongs into the search as a rule. A synonym or a pseudonym is offered to the reader as a further search and never added silently, since it changes the question.
4. For every holding among the hits, compare the extent the source states with the entries the survey took. Where pieces were not taken, say so at the hit in words, such as "described as a whole, single letters not recorded", with the extent in the words of the source. A total of gaps elsewhere on the page does not tell the reader which hit it concerns.

In the regional case further forms of personal names added almost nothing, because the survey had written the names in one form. The plural with umlaut of a common kind of document was missed, and a holding with a large stated extent and few entries taken looked like any other hit. The person case had shown the opposite, since its museum aggregator gave most entries only under inflected or Latin forms. The probe therefore has to be run for each case. Its forms and results stay with the case, because they can quote the register.

## Views by kind of case

- A regional or material-bound case starts from an overview per institution and holding, counted in holdings, with the levels down to which each source has records within the holding and the quantities the sources state. The model records no state of description, so the view shows only what the records and claims give.
- A person- or subject-bound case starts from an overview per source, counted in records, with the reach of each selection, and offers views by role, basis and control of identity. Records related by a link of the kind same thing are shown together with their dates, so that changing custody stays visible.

The researcher chooses the units and the research question each view serves.

## Accept the views against the user stories

1. Run each user story of the case on the delivered build, and record as a check run the starting state, the action, the expected and observed result, and the checksums of build and snapshot.
2. Check that the place of evidence and the address shown belong to the same record, and that returning from the source restores search, filters and selection.
3. Let the stranger role try each story, as [Checks](checks.md#use-the-result-as-a-stranger) describes.
4. Arrange a first look with a person who has not seen the interface. Within a few seconds and without clicking, the person names what the view counts, one source or institution, and what a mark stands for. Record the answer apart from the technical results.

A reproducible failure blocks acceptance, and a missing run leaves it open. The researcher accepts the views for a stated purpose, as [Human decisions](human-decisions.md) describes, and the acceptance holds for the build and snapshot on which it was made.
