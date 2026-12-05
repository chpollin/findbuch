---
title: Release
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
# Release

Release decides which objects, fields and relations of the register reach which audience for which purpose, and proves that nothing withheld can be read or inferred from what is delivered.

The rules were drawn from the Styrian case, a register of letters and personal documents in the holdings of Graz and Styria. Its public projection has so far been tested with invented data only.

## Keep three data states, each with its own release

### Rule

Keep the raw state of the survey, the local research view and the public version apart, and give each its own release. A release for one state never covers another.

### Why the rule exists

The raw state holds internal notes, working references and entries whose rights are unclear. The local research view serves the researcher and a small circle and may show what the public may not. When the public build reuses the selection made for the local view, everything that was acceptable for the small circle goes public. A link to a source and the usability of the source in the institution are different statements, and only the second answers whether a reader can see the material.

### What the agent does

1. Keep the raw state in the survey system and freeze it as [Freeze](freeze.md) describes.
2. Build the local research view from a frozen state through a projection that selects the fields released for the local audience.
3. Build a public version through a separate projection with its own release, documented per object, field and purpose.
4. Record for every derived state its input checksum, its audience, the version of its release rules and the checksum of the checked output.

### How compliance is checked

Each delivered package names its audience and the release it was built from. The public package comes from the public projection and from no other code path.

### What the person decides

The person decides the audience of each state and grants the public release.

### Limits

The rule separates states. It does not decide what a state may contain, which the following rules govern.

## Deliver by positive selection

### Rule

Build every delivered state by selecting what may be shown. Give the existence of an object its own grant. Give every field a grant for its concrete value and for each purpose it serves, namely display, search, facets and statistics. Show a relation only when both of its ends are visible, and repeat the removal of orphaned relations until nothing changes. Let a restriction hold for subordinate and referring units as well, and treat a reference that cannot be resolved as restricted.

### Why the rule exists

Hiding from a complete set leaves traces. In an early local build of the Styrian case, restricted details had empty fields and still carried their identifiers in the embedded data. A search for a restricted identifier returned its parent holding, and adding a hidden child changed the total of the parent. Each of these reveals that the hidden unit exists. A grant for a field name allows any value that later appears in it, so the grant binds the concrete value. A value released for display can still leak through search suggestions, facet counts or a chart, so the grant names each purpose. Removing one object can leave another object pointing at nothing, and that object in turn may carry the only link to a third, which is why the removal runs until it reaches a fixed point.

### What the agent does

1. Read the release as a separate, curated input. Never generate it from the incoming graph.
2. Admit an object only when its identifier and type have an existence grant covering all purposes the output uses.
3. For each admitted object, copy a field only when the grant names it, its value equals the value in the graph and the grant covers the purposes the output uses.
4. Drop an object whose required fields are not all granted.
5. Remove every object or relation that points to an object outside the selection, and repeat until a pass removes nothing.
6. Apply each restriction to the units below the restricted one and to units that refer to it. Treat a parent or reference that does not resolve as restricted, and repeat this propagation to a fixed point as well.
7. Compute counts, facets, time spans and chart data only after the selection, from the selected objects.

### How compliance is checked

Tests remove each purpose in turn from an existence grant, a field grant and a relation grant, and the dependent object must disappear from the output. A test changes a value in the graph without changing the grant, and the changed value must not appear. A test with a broken parent reference must hide the child.

### What the person decides

The person decides for each object, field and purpose whether it is released. The agent prepares the release as a list of proposals and marks which fields carry wording of the source, persons, roles or rights.

### Limits

In the Styrian case the renderer uses one data model for all four purposes, so every released fact needs a grant for all four, and an object with a dangling relation is removed as a whole. A case that wants to release a value for display alone needs a renderer that keeps the purposes apart.

## Prove protection with a differential test for every output channel

### Rule

Run a differential test for every output channel, including embedded data, search index, suggestions, facets, statistics, downloads and charts. Feed two inputs that differ only in protected content, or only in one fully hidden unit, and require the delivered bytes to be equal. Plant a marker in withheld content and require it to appear in no delivered file. Require a permitted control value to be findable.

### Why the rule exists

Every channel can leak on its own. A search index can hold a withheld name although the display hides it, and a facet count can drop by one when a hidden child is added. Comparing bytes catches leaks that nobody thought of looking for. The marker catches withheld text that slipped into a file. The control value proves that the test looks at the real output, because a test against an empty package would pass every protection check.

### What the agent does

1. Prepare two synthetic inputs with the same permitted values. In the first pair vary only a protected name, alias, place, date or source anchor. In the second pair add one fully hidden child to a visible holding.
2. Build the delivered package from each input.
3. Compare the packages byte by byte. Where a channel is computed at runtime, compare its results, order, suggestions, excerpts, facet values and combined filter counts as well.
4. Open the hidden identifier directly and confirm that the answer cannot be told apart from the answer to an identifier that does not exist.
5. Search every delivered file, including embedded data, index, downloads and cache inventory, for the planted marker in its normalised forms. Confirm that the search fails when the marker is planted in a delivered file on purpose.
6. Search for the permitted control value and confirm that it is found.

### How compliance is checked

The tests run with every build of a delivered package and pass. The report names the input checksums and the checked output checksum and contains no protected values.

### What the person decides

The person accepts the list of output channels the tests cover. A channel added later needs its own test before it is delivered.

### Limits

The tests prove protection for the variations they contain. In the Styrian case they ran on invented data, and a public release with real data needs them run again on the real package.

## Record restrictions in an explicit field

### Rule

Record the rights and restrictions of every level, holding, sub-holding and item, in an explicit field during the survey. Use detection by wording in free text only as a search for candidates the survey then checks.

### Why the rule exists

The Styrian case detects restrictions by matching wording such as terms for closure periods or consent in free text. Such matching is bound to one language and to the phrasing of the finding aids. It misses a restriction phrased differently and it over-matches a sentence that says there is no restriction. An explicit field makes the restriction a recorded statement with a place of evidence.

### What the agent does

1. Add a rights field per level to the register with the values the case defines, including open.
2. Fill it from the finding aid with its place of evidence, as [Survey](survey.md) describes.
3. Run a wording search over free text as a check and report each hit whose rights field says otherwise.

### How compliance is checked

Every level has a value in the rights field. The wording search over free text finds no hit that contradicts it without a recorded reason.

### What the person decides

The person decides the values of the rights field and every case in which a finding aid is ambiguous about a restriction.

### Limits

An explicit field records what the institution states. A restriction the finding aid does not mention stays unknown.

## Keep internal content inside the survey system

### Rule

Keep internal notes, contact data and local file paths inside the survey system. Run a marker search for them over every delivered package, also when the case has no restricted material.

### Why the rule exists

Working notes, an e-mail address copied from a finding aid or a path on the surveyor's machine are easily carried along with a free-text field. The search costs little and catches these whether or not the case has restrictions.

### What the agent does

1. Leave internal note fields out of every projection.
2. Drop a value that contains an e-mail address, a telephone marker, a control character or a local or network file path.
3. Accept a source link only when it is an ordinary web address without credentials, local host names or unexpected query parameters.
4. Search the delivered package for these patterns and for known internal markers.

### How compliance is checked

The search over the delivered package returns no hit.

### What the person decides

Nothing as a rule.

### Limits

Pattern searches catch the forms they describe. A personal detail written as ordinary prose needs the positive selection above.

## Check rights to borrowed text and reproductions before a public build

### Rule

Before a public build, check per source the rights to every catalogue text, transcription, commentary and reproduction the build takes over.

### Why the rule exists

A reference to a finding aid, a shelfmark or a quantity is a structured statement about a source. A paragraph of catalogue text, a transcription or an image is the work of others. Its reuse needs a licence that covers it or a permission from the person or body entitled to give it, and a link to the source does not grant that.

### What the agent does

1. List every borrowed text and reproduction the public build would contain, with its source.
2. Record for each the licence with its scope and conditions, or the permission and who gave it.
3. Leave out what has no recorded basis, and keep the reference to the source.

### How compliance is checked

Every borrowed text and reproduction in the public package has a recorded licence or permission.

### What the person decides

The person obtains or confirms the licences and permissions and decides which borrowed content the public version needs at all.

### Limits

The agent records what a licence states. Whether it applies to a specific use is for the person to judge.

## Which parts every case needs

Every case needs positive selection of fields, removal of orphaned relations and the marker search over the delivered package, since these protect against internal content leaking even when no material is restricted. A case with restricted material needs in addition the existence grants, the inheritance of restrictions to subordinate and referring units, and the differential tests for every output channel.

## Result of this step

Before the exploration interface is released, each delivered state has its own documented release with audience, purpose and rule version. The projection builds the delivered data by positive selection, and the marker search over the package has passed. Where material is restricted, the differential tests pass for every output channel. Borrowed texts and reproductions in a public package have a recorded licence or permission, and the person has granted the release.
