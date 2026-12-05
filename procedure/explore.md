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

The exploration interface lets a person with a research question but no shelfmark find suitable holdings, judge how far a finding aid describes them and follow a unit to the place in the finding aid where it is evidenced.

The rules were drawn from the Styrian case, a register of letters and personal documents in the holdings of Graz and Styria.

## Build a static page with a fixed search

### Rule

Build the interface as a static page with its data embedded at build time and a search that follows fixed rules. Use no LLM at runtime.

### Why the rule exists

A search whose answers depend on an LLM gives different answers to the same question and cannot be tested against an expected result. A static page with embedded data delivers exactly the bytes that release checked, and it runs without a server, an account or a key. Every answer of the search can be traced to a rule and a field.

### What the agent does

1. Embed the data from the released projection as part of the build, as [Release](release.md) describes.
2. Implement search and filters as fixed rules over named fields, and document which fields each rule reads.
3. Bind all criteria of a search on a single item to the same description.
4. Keep shelfmarks, dates, punctuation and quoted wording of the sources as written, including leading zeros.

### How compliance is checked

The delivered package contains no call to an external service. The same query on the same build returns the same identifiers in the same order. The double build of [Freeze](freeze.md) gives identical bytes.

### What the person decides

Nothing as a rule.

### Limits

A fixed search finds what its rules describe. A person searching with words the sources do not use finds nothing, and the interface says so.

## Use one counting unit per view

### Rule

Give every view exactly one counting unit and name it in the view. Represent each identifier of that unit exactly once as a mark. Leave all marks in place when a filter is applied.

### Why the rule exists

A register counts holdings, single descriptions and quantities of material, and each answers a different question. A view that mixes them, or a number without its unit, invites a reader to add holdings to letters. Two catalogue positions can describe the same letter, so a count of descriptions can exceed the number of letters it covers. Marks that move when a filter changes destroy the orientation a reader has just built, and a mark that appears twice or is missing makes the view lie about the register.

### What the agent does

1. Decide the counting unit of each view, for instance holdings or single descriptions, and write it into the view.
2. Draw one mark per identifier of that unit. Ground the hierarchy in documented parent identifiers. A group label of the source stays a label and creates no hierarchy.
3. On filtering, dim the marks that do not match and keep every mark at its position. Let the list of hits contain the matching entries only.
4. After a reset, make the list, the selection and the highlighting agree again.
5. Show quantities with value, unit, reference object, precision and source, and compare only quantities with the same unit and kind of reference.
6. Let statistics name the data state, the counting unit, the denominator and what is excluded. An identifier without a recorded detail belongs to the group without details in that state, and whether material exists stays open.

### How compliance is checked

Derive the expected identifiers of each view independently from the versioned data and compare them with the marks actually rendered, identifier by identifier. Count missing, additional and duplicate identifiers separately, because equal totals can hide exchanged identifiers. Compare the positions of the same identifiers before filtering, with a filter and after reset.

### What the person decides

The person chooses which counting units the case shows and which research question each view serves.

### Limits

A view per counting unit shows what the register records. It does not estimate the material that exists in the region or in an institution beyond the surveyed finding aids.

## Show what the graph states

### Rule

Let the interface show the relations and meanings stated by the graph and its projections. Compute no relations, classifications or meanings in the interface.

### Why the rule exists

A relation computed in the browser escapes the checks of the graph and of release. It can link two units the register never linked, and it can reveal a withheld assignment through a filter or a count. Material classes, place roles and hierarchy are statements with evidence, and the interface is the wrong place to invent them.

### What the agent does

1. Read hierarchy, material, roles and quantities from the released projection.
2. Display an empty field as open and keep it distinguishable from an ambiguous one.
3. Show the origin of a material statement, from the holding or from an assigned description.
4. When a view needs a relation the projection lacks, report it to the step that builds the graph and leave the view without it.

### How compliance is checked

Review the interface code for logic that derives relations or classes from text. Every value shown can be traced to a field of the projection.

### What the person decides

The person decides whether a missing relation is to be added to the graph.

### Limits

Layout and grouping for orientation are the interface's work. They create no statements about the material.

## Keep word search and material filter apart

### Rule

Offer the word search and the material filter as separate tools in the interface, and say in each which question it answers.

### Why the rule exists

A word search finds every description in which a word occurs, including a note that a letter was sent by fax. A material filter finds the descriptions the survey classified as that material. The two answer different questions. A known failure is a filter that returns far fewer results than the word search because the classified field is empty for most records. A reader who takes the filter as complete misses most of the material, and a reader who takes the word search as a material count counts letters as faxes.

### What the agent does

1. Label the material filter with the field it reads and show how many records have no value in that field.
2. Show for each hit of a word search the field in which the word was found.
3. Let a word search and a material filter be combined, and keep their results distinguishable.
4. Use equal-width colour segments for the presence of material types, so that the width carries no quantity.

### How compliance is checked

For a material that occurs in free text, run the word search and the filter and compare their results. The interface must make the difference readable without opening a record.

### What the person decides

The person decides the rule by which material classes are derived, as [Survey](survey.md) describes.

### Limits

Where the survey has left the material field empty, the filter cannot find the record. Filling the field is survey work.

## Accept the interface against research questions

### Rule

Write the research questions of the case as user stories and use them as acceptance tests. Accept the interface only when a person without introduction names the active counting unit, an institution and the boundary between two holdings within a few seconds, and can follow one unit to its evidence.

### Why the rule exists

A technically correct interface can still leave a researcher unable to tell what a number counts or where a holding ends. The first look shows whether the view explains itself. Following a unit to its evidence is the purpose of the whole register. The Styrian case set the first look at five seconds on a desktop screen without scrolling, hovering or clicking.

### What the agent does

1. Write each research question as a story with an observable acceptance criterion, for instance that a search word leads to a named holding, the matching single description and its source.
2. Record for each story the expected answer, the source of that expectation and the data state.
3. Run each story on the delivered build. Record the starting state, the action, the expected and the observed result, and the checksums of build and data.
4. Check that the place of evidence and the source address, including its page anchor, belong to the same unit. Record opening the link and reading the source as separate checks.
5. Check that returning from the source restores search, filters, selection and keyboard focus.
6. Arrange the first-look test with a person who has not seen the interface, and record their answer apart from the technical results.

### How compliance is checked

Every story has a recorded run on the same build that is to be released. A reproducible failure blocks acceptance, and missing evidence leaves acceptance open. A successful automated run does not show how easily researchers find the way, which only the first-look test and the person's judgement show.

### What the person decides

The person chooses the research questions and accepts the interface for a purpose, as [Human decisions](human.md) describes. A change of an expected answer is decided and recorded before the next run.

### Limits

Acceptance holds for the build and data state on which it was made. A new build or data state needs its own run.

## Result of this step

Before the release is published, a static build with embedded released data exists. Each view names its counting unit and shows each identifier once. The research questions are written as stories with recorded runs on that build, the first-look test has been made with a person without introduction, and the person has accepted the interface for its purpose.
