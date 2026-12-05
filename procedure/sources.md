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

Before any entry is recorded, the agent finds the sources of a case and writes for each one a profile that says how its data can be obtained, what it counts, how the subject is selected from it, under which rights it may be used and what the agent has actually read.

The rules were drawn mainly from the Charlemagne case, a survey of how European collections describe one historical person, in which agents profiled catalogues, registers, aggregators and authority files. The Styrian case, a register of letters and personal documents in the holdings of Graz and Styria, contributed the rule on null results.

## Profile every source

### Rule

Write one profile per source before you select from it. The profile states the access route, the population with its counting unit, the selection rule, the join keys, the rights for metadata and the rights for media as two separate statements, and the evidence you actually read.

### Why the rule exists

A count from a source means something only together with the route that produced it, the unit it counts and the rule that selected it. Without a profile every later step has to reconstruct these, and two agents reconstruct them differently. In the Charlemagne case several sources described the same object at different levels, a decorative unit in one catalogue, a manuscript in another, so that a join without named keys and units would have added unlike things. The rights for metadata and for media differed in most sources, and an aggregator stated one licence for its interface while single records carried other licences in a field of their own.

### What the agent does

1. Describe the source in one paragraph without evaluation, naming who provides it and what it holds.
2. Describe what one record describes, the levels above and below it, and the fields that matter for the case.
3. Record the access route, meaning bulk export, interface or query service, with format, paging, limits, update rhythm and whether a checksum, release or revision can be recorded. Give the exact request or file that yields the selection and the one that yields the population.
4. Record the population and its counting unit as the next rule requires.
5. Record the selection rule as a sentence and as the query or code that implements it.
6. Record the join keys, meaning the identifiers by which records of this source can be linked to records of other sources, each with one checked example, and say what a join through each key asserts.
7. Record the terms for metadata and the terms for media separately, each with the page that states them and the date you read it. Where a page cannot be read, say so and leave the term marked as unsupported.
8. Record the evidence you read. List what you read in full, what in part and what you could not open, and every sample request with its date. Re-check a fixed number of the profile's statements against a local file or a fresh request and read a fixed number of records in full. Set both numbers once for the case and keep them for every source, so that profiles stay comparable.
9. State in each sentence of the profile how its content is known, whether checked against a file or request on a named day, taken from the provider's documentation, or unverified.

### How compliance is checked

Every source the case uses has a profile with all sections. A section without findings says so in one sentence. Every profile names the re-checked statements and the records read, and each re-checked statement says whether it held. A term of use without a readable page is marked as unsupported.

### What the person decides

Present the list of profiles with the access route, the unit and the rights of each. The researcher decides whether a source whose rights are unclear is used, and whether a download that is large or needs an account is made.

### Limits

A profile is a proposal of the agent that wrote it until the researcher or a deterministic check confirms it. A profile describes the source at the date of reading, and sources that are replaced weekly or served live can differ the next day.

## Name the population of every selection

### Rule

Give every selection the population it is drawn from, with its counting unit and its measured size, or with the explicit value "not measured". Group the sources by what they allow you to measure.

### Why the rule exists

A number of selected records says how many records a source links to the subject under one rule. Whether that number is large or small depends on the population, and a comparison of two sources needs the same counting unit on both sides. In the Charlemagne case the counts of a manuscript catalogue, a register of works and a knowledge base stood side by side in one view, although they counted decorative units, work articles and items, and only the first two had a measured population.

### What the agent does

1. Name the counting unit as the source defines it, for instance a decorative unit, a work article, an object record or a story.
2. Name the population, meaning the set of records of that unit from which the selection is drawn, and the request or file that yields it.
3. Measure its size where the population can be obtained, and record the date and the checksum or release of the input. Where it cannot be obtained, record "not measured" and the reason.
4. Assign the source to one of four groups.
   - A measurable population with a controlled link, where the selection uses an identifier or a controlled term of the source.
   - A measurable population with a link through a name match or mixed evidence, where the selection rests on a name form in a field or on authority links that only some records carry.
   - A selection without a measured population, where the source offers no defined set of eligible records.
   - A trace, where a source is known to exist and has no profile or no loading route yet.
5. Keep sources of the first two groups apart in every comparison.

### How compliance is checked

Every selection carries a counting unit and either a size with date and input checksum or the value "not measured" with its reason. No view or report adds counts of different counting units.

### What the person decides

Present the grouping. The researcher decides which kinds of link the case counts and whether sources with a name match enter comparisons at all.

### Limits

A measured population is the population the source holds in the acquired export or response. It is no estimate of what exists on the subject beyond that source.

## Probe the reach of every selection rule

### Rule

Give every selection rule a reach probe, written in one format shared by all probes, that lists the records the rule misses and the records it finds wrongly, each with a reason. Where a rule cannot be probed, record why. Keep a versioned list of known items with their expected result, re-check it at every change of a selection rule, and let the run fail when a known item is gained or lost.

### Why the rule exists

A selection rule finds what the source states in the way the rule asks for it. In the Charlemagne case a probe over a manuscript catalogue found units that name the person in their own text and lack the controlled keyword, and units with the keyword whose text never names him, so that neither the keyword nor a text search alone reached all units. A rule over a story database left out a cycle in which the person is a principal figure, because the cycle was filed under another hero. A rule that selected by an authority number in an aggregated catalogue found a record whose cataloguer had attached that number to a later ruler of the same name. None of this is visible in the count of the selection.

### What the agent does

1. For each selection rule, write a probe that compares the rule's result with a second route to the same records, for instance a search on documented name forms, a register of the source or a list of items known from research.
2. Record each miss and each false hit with its identifier, label, reason, evidence and status. Name the kind of reason, for instance a name form without the controlled term, another person of the same name, or a place or object named after the subject.
3. Record the probe's inputs with their checksums, the script, the date and the producer.
4. Where no probe is possible from the data at hand, record that and the reason, so that every selection has exactly one probe record.
5. Keep a list of known items with source, identifier and expected outcome in a versioned file, and run its check after every change to a selection rule.

### How compliance is checked

Every selection has one probe record in the shared format. The check of the known-item list runs after every change to a selection rule and fails when an expected outcome changed. A probe that names a selection the case lacks fails the build.

### What the person decides

Present the misses and false hits by kind, with examples. The researcher decides whether a rule is widened, narrowed or kept with its documented limits, and which items enter the known-item list. The choice of known items by an agent is itself a proposal.

### Limits

A probe finds only what its second route can see. A depiction that no text names, or a work in which the subject acts without being named, escapes a probe on names as well. Every miss and false hit is a proposal until a person confirms it.

## Label a negative probe on few items as weak

### Rule

When a rule was checked only against a short list of known items and none was missed, record the result as "checked, none found" and state that it rests on few items.

### Why the rule exists

"Checked" reads as a guarantee. In the Charlemagne case the reach of each selection was marked as "checked, misses found", "checked, none found" or "not checked", and a check by the known-item list rested on a few items, so "checked, none found" made a weak claim. Without the label a reader takes the absence of misses as evidence of completeness.

### What the agent does

1. Use three states for the reach of a selection, "checked, misses found", "checked, none found" and "not checked".
2. Wherever "checked, none found" is shown, name the basis of the check, meaning the probe or the list of known items, and its size.

### How compliance is checked

Every selection carries one of the three states. Every "checked, none found" names its basis.

### What the person decides

Nothing as a rule. Report selections whose only check is a short list of known items.

### Limits

The label describes the check. It cannot make a weak check stronger.

## Keep a null result apart from a missing holding

### Rule

Record a selection or a finding aid that yields nothing as a null result of that route. Never record it as evidence that the holding or the material does not exist.

### Why the rule exists

An empty result is read as absence. In the Styrian case a holding without any recorded item counts in the null group of the register state, and whether physical material exists remains open. In the Charlemagne case a query for coins issued in the person's name returned no rows on the day it was run, which says something about that query and that service. The template's distinction of the three empty cases in [Survey](survey.md#keep-the-three-empty-cases-apart) applies to sources as well.

### What the agent does

1. Record a null result with the route, the request or file, the date and the counting unit.
2. Distinguish a route that answered with nothing from a route that refused or failed, and record a refusal or a bot check as an outcome of its own.
3. Record absence only where the source states it, with its place of evidence.

### How compliance is checked

Every null result names its route and date. No view, report or count treats a null result as zero holdings without saying that it is the result of that route.

### What the person decides

Present null results for sources the researcher expected to hold material, because they often point to a wrong rule or a wrong route.

### Limits

A null result can be correct. The rule keeps the statement at the reach of the route that produced it.

## Result of this step

Every source of the case has a profile with access route, population and counting unit, selection rule, join keys, separate rights for metadata and media, and the evidence read. The sources are grouped by what they allow to be measured. Every selection rule has a probe record in the shared format, and a versioned list of known items with its check exists. Null results are recorded with their route. The list of profiles with the open questions on rights, downloads and kinds of link is before the researcher.
