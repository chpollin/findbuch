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

This document tells the agent how to delimit a case with the researcher, so that for any entry it can be tested whether the entry belongs to the Findbuch.

## Choose the axis of the case

Rule. A case has one axis by which material is selected, and the scope rule names it.

Why. The reference cases differ on exactly this point, and most later choices follow from it. A regional case selects by the place where material is kept and by its kind. A case on a person or subject selects by the evidenced relation to that person or subject, wherever the material is kept.

What the agent does.

1. Ask the researcher what the Findbuch is about and what a user is to find with it.
2. Propose one of two axes and state the consequences. On the axis of place and material the unit is the holding of an institution, the list of institutions can often be closed against a public register, and the kind of material carries the meaning. On the axis of person or subject the unit is the single description that a source connects with the subject, the list of institutions stays open, and the kind of relation carries the meaning.
3. Write the choice to `knowledge/project.md`.

What the person decides. The axis and the subject of the case.

## Write the scope rule as a test

Rule. The scope rule is one sentence against which an entry can be tested, and it names what counts as evidence for belonging.

Why. A scope stated as a topic lets every session draw the line differently. A rule such as "an entry belongs when a source states that the institution keeps the material in the region" can be applied and checked. In the regional reference case a place named in a title was taken as scope evidence until the rule fixed that only the evidenced place of keeping counts.

What the agent does.

1. Draft the rule with the researcher and test it on five real examples, among them two that should fall outside.
2. Name the cases the rule leaves open and how they are recorded, usually as a candidate with a reason and never as a silent exclusion.
3. For a case on a person or subject, state separately what relation to the subject counts, for example written by, addressed to, formerly owned by, depicting, mentioning, named after. A bare name match is a lead with the status proposal.
4. State what is out of scope on purpose.

How it is checked. A second reading of the five examples by another session reaches the same result from the rule alone.

What the person decides. The rule itself and every later change to it. A changed rule is recorded with its date in `knowledge/specification.md`.

## Fix levels, kinds and counting units

Rule. Before the survey starts, the case names its levels of description, its kinds of object and its counting units.

Why. Numbers from different units were added in early views of the reference cases, and an entry at folder level was read as if it described single letters.

What the agent does.

1. List the levels the sources use, for example institution, holding, part of a holding, unit, single piece, and keep the level of each source as it is.
2. List the kinds of object the case covers and the wording by which a source evidences each.
3. List the counting units, such as holdings, described units, sheets or boxes, and state that unlike units are never added.
4. Name the rights and restrictions the case expects, so that [Release](release.md) can be planned.

What the person decides. Which kinds of object are in scope and which restrictions apply.

## Limits

A scope rule on the axis of person or subject has no closed denominator. The Findbuch can then say what was checked and what was found, and it cannot say what share of all existing material it covers.

## Result of this step

`knowledge/project.md` holds the subject, the axis, the scope rule with its tested examples, the levels, the kinds of object, the counting units and the expected restrictions. The researcher has accepted it.
