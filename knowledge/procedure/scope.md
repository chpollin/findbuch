---
title: Scope
project:
  name: Findbuch
  repository: findbuch-template
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-05
updated: 2026-12-06
language: en
version: "0.1.0"
generated-with: Claude Code (Claude Opus 5.5)
related: [overview, case-files, human-decisions]
---
# Scope

The agent delimits the case with the researcher so that for any entry it can test whether the entry belongs. The step writes `knowledge/case/project.md` and the first user stories in `knowledge/case/specification.md`, and ends when the researcher has accepted both.

## Kind of case and extensions

1. Ask the researcher what the Findbuch is about and what a user is to find with it. Write the answers as two to five user stories, each in the form "As a …, I want …, so that …" followed by its competency question.
2. Propose the kind of case, as [Overview](overview.md#two-kinds-of-case) describes. A regional or material-bound case selects by the evidenced place of keeping and the kind of material. A person- or subject-bound case selects by the evidenced relation to the person or subject, wherever the material is kept.
3. Propose the extensions from the questions. A question about what an institution holds and how deeply it is described needs holdings, and a question about how records connect with a person, body, place or subject needs relations.

The researcher decides the kind of case, the subject and the extensions.

## Scope rule

The scope rule is one sentence that names what counts as evidence that an entry belongs. A scope stated as a topic lets every session draw the line differently. In the regional reference case a place named in a title was taken as evidence until the rule fixed that only the evidenced place of keeping counts.

1. Draft the rule with the researcher. A regional case might write "An entry belongs when a source states that an institution in the region keeps the material and the material is a letter or a personal document.", a person-bound case "An entry belongs when a source connects it with the person as author, addressee, former owner, depicted person or subject."
2. For a person- or subject-bound case, list the relations that count, such as written by, addressed to, formerly owned by, depicting, about and mentioning. A bare name match is a lead and enters as a proposal with the link control name match.
3. Test the rule on five real entries the researcher names, two of which should fall outside, and record the five with their results in the charter. Where the first source yields fewer entries outside, take them from another source the case will survey, so that the test still holds two.
4. Name the entries the rule leaves open. They enter as candidates with a reason and are never left out silently.
5. State what is out of scope on purpose.

A session of the check role receives the five entries and the rule alone and must reach the same results. The researcher decides the rule and every later change, and each change is recorded with its date in the case specification.

## Custody and secondary evidence in a person-bound case

Material along a person often lies where a regional survey would not look. The researcher decides which of these routes the case follows, and each becomes a source or a known gap.

- Dealers' and auction catalogues, which describe material at the time of sale. The holder is the dealer or consignor as worded, at the date of the catalogue.
- Heirs and private owners, known from estate inventories, correspondence or acknowledgements in editions. Their names are personal data and stay out of any public release unless the researcher clears them.
- Changing custody. Each source states the holder at its own date, and the holder is copied as worded. Records from different dates about one object are related by a same-item claim and never merged into one current holder.
- Material known only from secondary sources, such as a letter quoted in a biography or listed in an edition as lost. The biography or edition is the source, and the record describes what it says.

Where no kind of source of the model fits a route, such as an auction catalogue, the case adds a kind to its own list, since the list of kinds of source is open.

## Levels, kinds and counting units

Numbers in different units were added in early views of both reference cases, and an entry at folder level was read as if it described single letters. The case therefore names its lists before the survey.

1. List the levels of description the sources use (holdings extension), and keep each source's level as it gives it. A case without the holdings extension records no level, and a level the source states stays in the wording of the record.
2. List the object kinds the case covers and the wording by which a source states each.
3. List the counting units, such as holdings, records, pieces, sheets or boxes. Unlike units are never added.
4. For a person- or subject-bound case, list the expected meanings of a statement and the asserting parties.
5. Name the rights and restrictions the case expects, so that [Release](release.md) can be planned.

Values the model does not offer go into the case lists in `register/case-lists.ttl`, which `knowledge/case/data.md` describes, as [Case files](case-files.md#how-a-case-declares-its-namespace) shows. The researcher decides which object kinds and meanings are in scope and which restrictions apply.

A person- or subject-bound case has no closed denominator. Its Findbuch can say what was checked and what was found, and it cannot say what share of all existing material it covers.
