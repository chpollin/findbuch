---
title: Scope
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
# Scope

The agent delimits the case with the researcher so that for any entry it can test whether the entry belongs. The result is `knowledge/project.md`, accepted by the researcher, and the first user stories in `knowledge/specification.md`.

## Settle the kind of case and the extensions

Most later choices follow from the kind of case, so it is settled first.

1. Ask the researcher what the Findbuch is about and what a user is to find with it. Write the answers as two to five user stories with their competency questions into `knowledge/specification.md`, in the form "As a …, I want …, so that …" followed by the question.
2. Propose the kind of case and say what follows from it, as [Overview](overview.md#two-kinds-of-case) describes. A regional or material-bound case selects by the evidenced place of keeping and the kind of material, and uses the holdings extension. A person- or subject-bound case selects by the evidenced relation to the person or subject, wherever the material is kept, and uses the relations extension.
3. Propose the extensions from the competency questions. A question about what an institution holds and how deeply it is described needs holdings. A question about how records connect with a person, body, place or subject needs relations.

The researcher decides the kind of case, the subject and the extensions.

## Write the scope rule as a test

The scope rule is one sentence that names what counts as evidence that an entry belongs. A scope stated as a topic lets every session draw the line differently. In the regional reference case a place named in a title was first taken as evidence until the rule fixed that only the evidenced place of keeping counts.

1. Draft the rule with the researcher. A regional case might write "An entry belongs when a source states that an institution in the region keeps the material and the material is a letter or a personal document.", a person-bound case "An entry belongs when a source connects it with the person as author, addressee, former owner, depicted person or subject."
2. For a person- or subject-bound case, list the relations that count, such as written by, addressed to, formerly owned by, depicting, about, mentioning. A bare name match is a lead and enters as a proposal with link control `name-match`.
3. Test the rule on five real entries the researcher names, two of which should fall outside, and write the five with the result into `knowledge/project.md`.
4. Name the entries the rule leaves open. They enter as candidates with a reason and are never left out silently.
5. State what is out of scope on purpose.

The agent checks the rule by giving the five entries and the rule alone to a session of the check role, which must reach the same results. The researcher decides the rule and every later change, and a change is recorded with its date in `knowledge/specification.md`.

## Cover custody and secondary evidence in a person-bound case

Material along a person is often not where a regional survey would look. The scope settles with the researcher which of these routes the case follows, and each becomes a source or a known gap.

- Dealers' and auction catalogues, which describe material at the time of sale. The holder is the dealer or consignor as worded, at the date of the catalogue.
- Heirs and private owners, known from estate inventories, correspondence or acknowledgements in editions. Their names are personal data and stay out of any public release unless the researcher clears it.
- Changing custody. Each source states the holder at its own date, and the holder is copied as worded. Records from different dates about one object are related by a same-item claim and never merged into one current holder.
- Material known only from secondary sources, such as a letter quoted in a biography or listed in an edition as lost. The biography or edition is the source and the record describes what it says, with its place of evidence.

Where no kind of source in [schema/glossary.md](../schema/glossary.md) fits a route, such as an auction catalogue, the case adds a kind of its own to its lists in `knowledge/data.md` if the glossary marks the list of kinds as open, and otherwise treats it as a pattern the model does not cover, as [Overview](overview.md#when-a-case-meets-a-pattern-the-model-does-not-cover) describes.

## Fix levels, kinds and counting units

Numbers in different units were added in early views of both reference cases, and an entry at folder level was read as if it described single letters. The case therefore names its lists before the survey.

1. List the levels of description the sources use (holdings extension), such as holding, part of a holding, unit, single piece, and keep each source's level as it gives it.
2. List the object kinds the case covers and the wording by which a source states each.
3. List the counting units, such as holdings, records, pieces, sheets or boxes. Unlike units are never added.
4. For a person- or subject-bound case, list the meanings of a statement and the asserting parties the case expects.
5. Name the rights and restrictions the case expects, so that [Release](release.md) can be planned.

Values the model does not offer go into the case's own lists in `knowledge/data.md`. The researcher decides which object kinds and meanings are in scope and which restrictions apply.

## Limits

A person- or subject-bound case has no closed denominator. Its Findbuch can say what was checked and what was found, and it cannot say what share of all existing material it covers.

## Result of this step

`knowledge/project.md` holds the subject, the kind of case, the extensions, the scope rule with its five tested entries, the routes of custody the case follows, the levels, object kinds, counting units and expected restrictions. `knowledge/specification.md` holds the first user stories and competency questions. The researcher has accepted both.
