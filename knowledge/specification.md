---
title: Specification of the Findbuch model
project:
  name: Findbuch
  repository: findbuch-template
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-05
updated: 2026-12-25
language: en
version: "0.6.0"
model-version: "0.9.1"
generated-with: Claude Code (Claude Opus 5.5, Claude Opus 5.6)
template:
  name: Specification template
  version: "0.3"
  url: https://dhcraft.org/Promptotyping/templates/specification.md
related: [project, model, model-alignment, model-method, viewer-contract, interface-plan, design]
---
# Specification of the Findbuch model

This document states what draft 0.9.1 of the model is for and which questions it must answer. The field `version` above counts revisions of this document, and `model-version` names the model draft it describes. LLM agents wrote it from the work on the reference cases, and no person with subject knowledge has validated it. The specification of a single case lies in `knowledge/case/specification.md` and adds to this one.

## Range of functions

The model lets a case record what metadata sources say about archival, library and museum material, so that people can search what is documented where and judge how far each entry can be relied on. It is made for exchanging and mapping data and for guiding the agents that build a case.

In scope are sources, the records captured from them, the claims derived from records, the links between records, digital representations, and everything the survey says about its own work, meaning who produced an entry, which rule selected it, who decided it, what was not checked and how much of a source was taken. Out of scope are the originals themselves, the internal structure of an image manifest or a container file, facts about persons such as dates of life, and the editing of texts.

The template also holds a general viewer in `viewer/`, which draws the projection of a case graph as a work page, with a head sentence, a work bar, a work list with a detail per row, a matrix of not-knowing and a list of the parties per source. Its data is fixed in the [viewer contract](viewer-contract.md), its users under [Epics and user stories](#epics-and-user-stories), its tasks in the [interface plan](interface-plan.md#tasks) and its views and marks in the [design document](design.md#work-page).

The users are researchers who look for material on a person, subject or place, archivists, librarians and curators who check entries against their own finding aids, LLM agents and programs that build, check and extend a case, and people who build a search or a view on top of the graph.

## Requirements

The requirements state what the model must allow. Every class and property is also named by a competency question or a user story, which `tests/check_questions.py` checks.

### Records and derived claims

- FR-01. A record keeps what the source says as plain text, its running entry text as `findbuch:quote` where the source has one and its fields as the source gives them. Its values from lists are the survey's mapping of what the source gives, covered by its status, and are left out where the source gives none. A record does not say who asserts it. Everything read out of it is a derived claim that points to the record and may name the captured field it was read from, and then repeats the words it read unchanged. A value the survey composed from several fields is never a quote.
- FR-02. A record that passes on the entry of a record in another source must be recognisable as a copy, by a link of the kind copy that names the original, so that copy and original are not counted as two independent witnesses.
- FR-03. A case may add text fields the model does not name, each declared as a sub-property of `findbuch:field`, so that a column of a source is captured in the words of the source without being bent onto a field that means something else.
- FR-04. A researcher planning a visit needs to know whether a source restricts access to an entry, which the record keeps in the words of the source with `dcterms:accessRights`.
- FR-05. A record and a source may give a `findbuch:landingPage`, the address at which the source itself shows them, so that a person can open the entry in its source. A record and a claim may name any further address where they are documented with `rdfs:seeAlso`.

### Sources and evidence

- FR-06. Every claim says whether the source asserts it or the survey concluded it. What the source asserts has a place of evidence in that source, its own or that of its record, and where a source has several voices, `findbuch:assertingParty` says which of them asserts.
- FR-07. A place of evidence names the place in its source with `findbuch:locator` and the day it was read with `findbuch:readOn`, and it may give the `findbuch:checksum` of the retrieved file, so that a person can find the place again and see whether the file has changed.
- FR-08. A source may name its kinds with `findbuch:sourceKind`, so that a person can weigh an aggregator differently from a finding aid. The kind is recommended and left out where naming one would be an inference. Finding aids of an institution that are not yet identified stand as a source of the kind placeholder, titled with the name of the institution. A printed source may give its publisher and year in the words of its title page.
- FR-09. Every source states how much of it the survey took, by a reach or, where the survey did not check it at all, by a gap not checked that names nothing, and never by both. A placeholder source has no reach. Any other gap names a kind of thing, a concept or a whole concept scheme, with `findbuch:concerns` or a local node with `findbuch:entity`, never one node both ways, and says nothing about the rest of the source. A gap may concern a single record with `findbuch:ofRecord` or a part of the source named in words with `findbuch:refersTo`. A search without result may give its query. A source the survey never listed is unknown to the graph.

### Representations

- FR-10. A representation gives its `findbuch:address`, the portion it shows where that is determined and the rights stated for it, if any, and its place of evidence may lie in the source that serves it, which is often not the holder of the original.

### Producers, rules and decisions

- FR-11. The status of a record, claim or rule is a function of the decisions. It is the verdict of the latest decision of a person on it. Without such a decision a quantity or dating that a rule program derived under rules that all carry a person's confirmation, named with `findbuch:byRule`, is confirmed by rule, and everything else is a proposal. Confirmed by rule is a status of its own, which only the build sets, so that a query can always tell it from a person's confirmation. No record, connection, reconciliation, link, gap, reach, representation or rule is confirmed by rule, and confirmed by rule says nothing about the record the claim is read from. Only persons decide, and a verdict is confirmed, doubted or rejected. The register carries no status, and the build computes every status.
- FR-12. A person is recorded by `findbuch:function` and institution and without a name. An LLM agent is recorded by the `findbuch:llmName` of its LLM and the `findbuch:checksum` of its brief, and a rule program by the checksum of its version, so that every output can be traced to the configuration that produced it.
- FR-13. A rule states in `findbuch:ruleText` what it selects or produces, so that a person can review it before its results. Reading a source in full is a selection rule too.
- FR-14. A person who decides on a proposal can see the question an agent was asked and what it answered. A claim names the readings it rests on with `findbuch:fromReading`. A reading names what was read with `findbuch:readingOf`, the question with `findbuch:question`, which a reading by an LLM agent needs and a reading by a rule program may leave out, and the answer, and it may keep the unparsed output with `findbuch:rawAnswer`. A reading is a trace, never a claim or a decision, and carries no status. A decision may state the question it settles with `findbuch:question`.
- FR-24. An agent may check an existing claim by reading it, and the reading may say with `findbuch:outcome` whether its answer agrees with the claim, doubts it or contradicts it, so that a person sees first which proposals another session questioned. The outcome is a hint for the person and never a status, and no status rule looks at it. A record may name the readings its capture rests on, and one reading may cover a whole section of a source, as when a parser splits printed entries into fields.
- FR-15. A decision is dated with `findbuch:decidedOn`, always a time in UTC written with Z, and may decide several nodes with one verdict. `findbuch:status` is the current status, and an earlier status follows from the decisions dated before it. No decision is dated after the snapshot was frozen, so a graph with a decision names its snapshot. Two decisions of persons on one node at the same time agree, unless a later decision of a person on that node settles it.
- FR-16. A graph describes one snapshot, identified by the `findbuch:checksum` of its manifest and dated by `dcterms:created`, the time it was frozen. The status an entry had in an earlier snapshot follows from the decisions dated before that snapshot.

### Quantities and reach

- FR-17. A quantity may say with `findbuch:precision` whether it is exact, approximate, a minimum or an upper bound, so that a curator can judge a difference between two stated numbers or between a stated number and the count of a reach. Without precision the source gives the number without a qualifier. A dating may be exact, approximate or questioned by the source, and says separately with `findbuch:inferredBySource` whether the source marks it as inferred. Two differing statements of an extent are two quantities.
- FR-18. A quantity may say in words with `findbuch:refersTo` which part of the holding its number counts, and a dating what it dates where that is something other than what the record describes, such as a postmark or a print. A quantity is always asserted by the source and may count or measure, in pieces, sheets, boxes or shelf metres. A count of entries, by the survey or by the source itself, stands on a reach.
- FR-26. A reach may concern the entries within one holding with `findbuch:ofRecord`, without the entry of the holding itself, or a part of the source named in words with `findbuch:refersTo`, and may say with `findbuch:deepestLevel` down to which level the source describes it, so that a person can tell a source that lists single pieces from one that stops at the holding. Its numbers count entries.

### Relations and holdings

- FR-19. A connection says with `findbuch:basis` on which kind of passage the source bases it, independently of its role and of the control of identity of its local node. An authority identifier given by the source is a control only of a connection the source asserts. A connection has exactly one role, and where the source leaves the role open, several connections of the same record and node stand side by side.
- FR-28. A reconciliation names exactly one candidate and says with `findbuch:matchKind` whether the local node is the entity the candidate names or a part of it, as an archive is known to an authority file only through the body it belongs to. There is one reconciliation per local node and candidate, and it may name several records as the entries it rests on. The identity state of a local node follows from its reconciliations and is derived, never recorded: none without a reconciliation, confirmed once one is confirmed, doubted while one is doubted and none confirmed, open while candidates stand of which none is confirmed or doubted, and rejected only when every reconciliation is rejected.
- FR-20. A record stands within a record of the same source with `findbuch:within`. A source that places its record within a record of another source gives a link of the kind part of, which names the whole with `findbuch:whole`. A derived claim may have its place of evidence in another source than its record. The own place of evidence of a record stays in its own source. A portal entry may stand within a group of the portal and belong through a link of the kind part of under a holding another source describes.
- FR-21. A record and every claim may carry working notes and open questions of the survey in `skos:note`, which are never released without a grant.
- FR-27. A record takes as its holders those of the nearest record on its path of `findbuch:within`, itself included, whose holder connection is not rejected, and through a link of the kind part of that is not rejected, those of the whole. Links of the kind same thing or copy pass no holder on.

### Value lists and validation

- FR-22. Records belong together only through a `findbuch:Link`, whose `findbuch:linkKind` says whether they describe one thing or one text, whether one is a copy of the other, or whether one is part of the other across sources. Contradicting links stay side by side, but records confirmed as the same thing are not also confirmed as the same text on different carriers.
- FR-23. A case can add its own values for kinds of source, selection states, units, object kinds, roles, asserting parties and bases without changing the model, in a scheme that names with `findbuch:extends` the one open core scheme it extends. Values of one list cannot stand in for values of another, and a case value does not enter a core scheme. The level list is closed. A case file states nothing about a term of the `findbuch:` namespace and declares no subclass of a class of the model. A field of the case lies in the case namespace, outside every namespace the model uses, and a case adds fields to records only. A value lies in one scheme.
- FR-25. A local person, family, body, place or subject node is typed with a class outside the model, of schema.org, RiC-O or SKOS, and has a label, so that a connection, reconciliation or gap always points to something a person can recognise. The model declares no class of its own for such nodes.
- NFR-01. The model reuses Dublin Core terms for the text fields of a record and SKOS and RDFS terms for notes and further addresses. All classes, properties and value lists share one namespace in one vocabulary file, and the model states its correspondences with established vocabularies as alignment, by subclass and sub-property axioms to PROV-O and Dublin Core where they hold and otherwise by `rdfs:seeAlso`, as [model-alignment.md](model-alignment.md) lists them, so that an export can be built from them. It states no axioms beyond domain, range, subclass and sub-property statements and is validated without inference. Every class, property, scheme and value carries an English and a German label and `rdfs:isDefinedBy`, and every class and property a definition. Every definition and scope note stands in English and German, and a value whose label is too long for a legend has a short label for interfaces in that language.

## Epics and user stories

Each story from US-01 to US-23 is followed by its competency question. Question N is the SPARQL query in `model/questions/qNN.rq`, which a case can run on its own graph, and its header names the parameters it takes. The model answers a story when `tests/check_questions.py` runs the query on the test fixture for one concrete person, holding, period or institution and it returns exactly the expected rows, which the check keeps apart from the queries. The model answers each of these stories on invented data, and none has been judged by a person with subject knowledge. A question the model cannot answer is a defect of the model. The patterns behind the questions are told in [model.md](model.md). US-24 and US-25 come from the interface plan and have no query of their own.

LLM agents wrote the stories. On 25 December 2026 an agent joined them with the personas and stories of the [interface plan](interface-plan.md#epics-and-user-stories) and added acceptance criterion, status, comparison and derivation. The acceptance criterion is to be decided by a person in front of a view on a case. "Today" states whether the [work page](design.md#work-page) of the viewer meets it, read from `viewer/src/` and the [viewer contract](viewer-contract.md) on that day. No test was run for the comparison, and whether the model answers the question is stated only once, in the paragraph above. The planned occasion for confirming, changing or dropping a story is the second step of the [evaluation](interface-plan.md#evaluation), usage scenarios with three to five persons working on material of their own institution. It has not taken place.

### Personas

The personas are hypotheses, and none has been checked against a person doing this work. Reported means that the text of a planned talk to museum staff names the group as its audience, derived that the persona follows from the procedure documents, and observed that it rests on the researcher's feedback on the first view of the regional case. Other stories speak of a researcher, an editor or a curator, for whom the repository holds no closer evidence.

Registrar of a small museum. Knows the house's own holdings and quantities and checks whether and how the house appears in a survey others made. Decides whether that picture is right and what is missing. Evidence: reported and derived ([interface plan](interface-plan.md#users)).

Provenance researcher. Follows one thing or one holding across sources and decades through records, holder statements and dates. Decides whether an interval without a statement is a gap of the survey or lies in the material. Evidence: reported and derived ([interface plan](interface-plan.md#users)).

Collection or documentation lead of a state museum. Compares holdings of several institutions of a region by level and quantity. Decides which of them hold comparable material and how deeply it is described. Evidence: reported ([interface plan](interface-plan.md#users)).

Case researcher. Runs a survey with agents, reads what they propose and answers for what is released. Decides which proposals to confirm or reject next and which sources still have to be checked. Evidence: derived from [human decisions](procedure/human-decisions.md) and observed in the regional case ([interface plan](interface-plan.md#users)).

### Epics

- What is documented on my person, my subject or my years, and can I read it? US-01, US-07 and US-14.
- What does the survey say about my institution, and does it agree with our own finding aid? US-02, US-03, US-13 and US-16.
- Which institutions hold comparable material, and how deeply is it described? US-04 and US-24.
- Who held this thing according to which source, and where does the record fall silent? US-06, US-17 and US-25.
- Where has nobody looked, and where was nothing found? US-05, US-08 and US-22.
- Can I rely on this entry, and who answers for it? US-09, US-10, US-11, US-12, US-15, US-18, US-19, US-20 and US-23.

US-21 belongs to no epic. It serves the people who build a view and names a need of the tool.

### US-01 Records connected with a person

As a researcher, I want to see every record connected with a person, so that I can go to the place in each source where the connection stands. Which records concern a given person, in which role, in which source and at which place of evidence?

Acceptance criterion: Choosing a person, place or concept shows which holders have records connected with it, each with role, source and the place to look it up. A match by name alone is visibly weaker than a match by an authority identifier.

Status: proposal (agent), 2026-12-25, occasion open.

Today: partly met. The list of parties counts the records per source and names roles and name matches (`viewer/src/parties.ts`). It does not open the records or their places of evidence.

Derivation: task T7, a story of the interface plan on related material elsewhere.

### US-02 Records of a holding

As an archivist, I want to see how a source orders the records of a holding, so that I can compare it with my own finding aid. Which records does a source place under a given holding, at which level, of which object kind and with which access rights, and were they selected or captured to be considered?

Acceptance criterion: For a chosen holding the archivist reads its records in the nesting the source gives, with level, kind and access note, and can mark where their own finding aid orders them differently.

Status: proposal (agent), 2026-12-25, occasion open.

Today: partly met. The detail lists the records of a source with level and dating, without their nesting, kind or access note (`viewer/src/detail.ts`).

Derivation: task T2, the archivists among the users in [Range of functions](#range-of-functions).

### US-03 Place of an entry

As an archivist checking an entry, I want to find the place in the source where it stands, so that I can compare it with the source. For a given record, in which kind of source, at which locator, read on which day, from which retrieved file and at which landing page does it stand?

Acceptance criterion: From an entry the archivist reaches the passage in the source with the page or number given and reads on which day it was consulted.

Status: proposal (agent), 2026-12-25, occasion open.

Today: partly met. The detail links the address of the source and shows the identifier of a record. Locator and day of reading are not shown (`viewer/src/detail.ts`).

Derivation: FR-07, tasks T5 and T7.

### US-04 Quantities of a record

As a curator, I want to see the quantities given for a record next to each other, so that I can judge a difference between two stated numbers. Which quantities are read from a record, in which unit, from which field and words, how precise, and for which part of the holding?

Acceptance criterion: The quantities of a record stand side by side, each with its unit and what it counts. Approximate, minimum and maximum values are marked as such and their precision is readable in words, so that an approximate shelf length does not look exact.

Status: proposal (agent), 2026-12-25, occasion open.

Today: not met. The projection holds the quantities with their precision, and the page does not show them (`viewer/src/contract.ts`, `viewer/src/detail.ts`).

Derivation: task T3, a story of the interface plan for the documentation lead.

### US-05 Gaps of the survey

As a researcher, I want to know where nothing was found and why, so that I do not mistake an unchecked source for an empty one. For a given person, object kind, kind of content or list of forms, which sources, records or parts of a source were not checked, which were searched without result and with which query, and which state an absence?

Acceptance criterion: Entries taken, entries only in the source, an extent nobody counted and a source nobody checked each look different, and a reader tells them apart without the legend. A search without result names its search word.

Status: proposal (agent), 2026-12-25, occasion open.

Today: partly met. The matrix separates what our survey did not count, check or find from what the source says is absent, and quotes the search word (`viewer/src/matrix.ts`, `viewer/src/list.ts`). Fresh readers of the screenshots did not find all survey terms self-explaining ([design](design.md#fresh-reader-and-review-of-the-applied-token-set-11-december-2026)).

Derivation: tasks T1 and T6, a story of the interface plan for any reader.

### US-06 One thing or one text

As an editor, I want to see which records are said to describe one thing or one text, so that I can bring the witnesses together without merging drafts and sent letters. Which records are linked as one thing or as one text, with which status?

Acceptance criterion: All records said to describe one thing appear together with their dates and holders, so that a change of custody becomes visible. Each holder statement keeps its own date and none is merged into one current holder. A rejected link appears only when the reader asks for it.

Status: proposal (agent), 2026-12-25, occasion open.

Today: not met. The projection holds the links, and the page does not draw them (`viewer/src/contract.ts`). The view planned for this, the [thing track](interface-plan.md#v3-thing-track), is not built.

Derivation: task T4, a story of the interface plan for the provenance researcher.

### US-07 Digital representations

As a researcher, I want to know which records lead to a digital representation, so that I can work from images or transcriptions and know what I may reuse. Which records have a digital representation, in which form, with which kind of content and portion, and with which rights where they are stated?

Acceptance criterion: From a record the researcher opens its facsimile or transcription and reads form, kind of content, portion and rights. Where rights are restricted, only the key is shown.

Status: proposal (agent), 2026-12-25, occasion open.

Today: not met. The viewer contract has no part for representations ([viewer contract](viewer-contract.md#parts-of-a-projection)), so the page cannot show them.

Derivation: task T8, a story of the interface plan for any reader.

### US-08 Reach of the survey

As a person who judges the survey, I want to know how much of each source was taken and by which rule, so that I can judge the completeness of the results. How much of each source did the survey take, by which rule, for which holding and in which section of the source, down to which level does the source describe it, and for which sources are the entries in the source not measured?

Acceptance criterion: For each source the entries taken and the entries in the source are readable as two separate quantities. A source whose extent nobody counted shows no extent, and every number equals the one in the data of the case.

Status: proposal (agent), 2026-12-25, occasion open.

Today: partly met. The work list draws both quantities and marks an uncounted extent, and the detail names the deepest level (`viewer/src/list.ts`, `viewer/src/detail.ts`). The rule by which entries were taken is not shown.

Derivation: task T1, a story of the interface plan for the case researcher who plans the next step.

### US-09 Open roles

As an editor, I want to see the connections whose role is open, so that I can decide them. Which records connect with the same local node in several roles that no person has yet rejected, and with which status?

Acceptance criterion: The editor obtains the records with an open role, reads the possible roles beside each and can say which one the source supports.

Status: proposal (agent), 2026-12-25, occasion open.

Today: partly met. The list of parties says how many records of a source have an open role and does not name them (`viewer/src/parties.ts`).

Derivation: FR-19, task T5.

### US-10 Name matches

As a person who checks the survey, I want to find the connections that rest on a name match alone, so that I check them before anyone relies on them. Which connections did the survey conclude from a name match alone, and on which basis?

Acceptance criterion: Connections that rest on the name alone can be listed apart from the others, each with the words of the source, so that a person can decide whether the name means this person.

Status: proposal (agent), 2026-12-25, occasion open.

Today: partly met. „nur Name“ and a count stand beside the source, without the records behind them (`viewer/src/parties.ts`).

Derivation: FR-19, task T5.

### US-11 Decisions of persons

As a person responsible for a release, I want to see what persons have decided and why, so that I can trace each status that is not a proposal. Which records, claims and rules has a person decided, when, with which verdict, and what did the decision state as its question and answer?

Acceptance criterion: For every entry that is not a proposal, the reader sees who decided in which function, when, with which verdict and on which question.

Status: proposal (agent), 2026-12-25, occasion open.

Today: partly met. The work list and the parties name verdict, function and day (`viewer/src/list.ts`, `viewer/src/parties.ts`). The question and answer of the decision are not shown.

Derivation: FR-11 and FR-14, task T5.

### US-12 Unconfirmed rules

As a person who checks the survey, I want to find entries produced under a rule nobody has confirmed, so that I can review the rule before its results. Which records and claims name with `findbuch:byRule` a rule whose status is not confirmed, and what does the rule say?

Acceptance criterion: The person reads each unconfirmed rule in words, sees which entries rest on it and can say whether the rule selects what it should.

Status: proposal (agent), 2026-12-25, occasion open.

Today: not met. The page names a rule program as producer and shows no text of a rule (`viewer/src/detail.ts`).

Derivation: FR-13, task T5.

### US-13 Material of an institution

As an archivist, I want to find the records that describe material of my institution, so that I can check them against my holdings. Which records describe material a given holder keeps, through a holder connection at the record itself or at the nearest record above it whose holder connection is not rejected, and through a link of the kind part of that is not rejected, and what `findbuch:holderText` do they give? Records that a link of the kind same thing or copy relates to them are not included, since another source may name another holder.

Acceptance criterion: A registrar finds the own institution among all holders, also where the survey has not checked it yet, and finds it with or without umlauts in the spelling. Each holder appears exactly once, and its records can be compared with the inventory of the house.

Status: proposal (agent), 2026-12-25, occasion open.

Today: partly met. A filter offers each holder once and highlights its sources (`viewer/src/bar.ts`). It leads to sources, a source with several holders stands in a group of its own, and the search covers the titles of sources and parts without folding umlauts (`viewer/src/main.ts`).

Derivation: tasks T1 and T2, a story of the interface plan for the registrar.

### US-14 Records of a period

As a researcher, I want to find the records of a period, so that I can work through the material of those years. Which records are dated within a given span according to the derived datings, as far as the datings show it, and which datings are exact, approximate or questioned by the source, and which does the source mark as inferred? A single piece lies in the span if its dating lies within it. A record above the level of a piece describes a group, whose dating is the span of its material, so it counts if that span overlaps the period. A bound of the span is met only by a known bound of a dating, so a piece dated only by a latest date lies within a span that is open at its start and never within a closed one.

Acceptance criterion: For a chosen span the researcher obtains the records whose dates fall into it, sees for each whether the date is exact, approximate, questioned or inferred, and learns how many records have no date and are therefore missing.

Status: proposal (agent), 2026-12-25, occasion open.

Today: not met. Dates stand with their precision at the records in the detail (`viewer/src/detail.ts`), and the page offers no choice of a period.

Derivation: FR-17 and FR-18. No task of the interface plan asks for a period.

### US-15 Authority matches

As a person who links the case to authority files, I want to see which local persons are matched with which authority entries, so that I can decide the open matches. Which local nodes are reconciled with which candidates, as the same entity or as a part of it, with which status and asserted by whom, leaving out the rejected reconciliations? A node counts as identified once one of its reconciliations is confirmed. The other candidates that are not rejected stay beside it and are counted, but they no longer keep the node open, so a person with two confirmed authority files is identified. A node is open while it has candidates of which a person has neither confirmed nor doubted one, and doubted while at least one is doubted and none is confirmed.

Acceptance criterion: Open and doubted matches stand before the settled ones, and for each the person reads the candidates, whether the source or the survey names them and on which sources they rest.

Status: proposal (agent), 2026-12-25, occasion open.

Today: met on invented data. The list of parties sorts by identity state and names candidates, asserter and sources in the tooltip (`viewer/src/parties.ts`). A fresh reader could only guess at the meaning of several of its marks ([journal](journal.md#open)).

Derivation: FR-28, task T7.

### US-16 Placement across sources

As an archivist, I want to see which records one source places as part of a holding another source describes, so that I can compare how each source orders the material. Which records does one source place as part of a record in another source, with which status?

Acceptance criterion: For a holding the archivist sees which entries of other sources are placed under it, by whom, and whether a person has confirmed the placement.

Status: proposal (agent), 2026-12-25, occasion open.

Today: not met. The projection holds the links, and the page does not draw them (`viewer/src/contract.ts`).

Derivation: FR-20, task T3.

### US-17 Copies of entries

As a researcher who weighs agreement between sources, I want to know which records only pass on the entry of another source, so that I do not count a copy as an independent witness. Which records pass on the entry of a record in another source, and of which record?

Acceptance criterion: A copied entry is recognisable as a copy, names the entry it repeats and is not counted as a second witness.

Status: proposal (agent), 2026-12-25, occasion open.

Today: not met. The projection holds the links, and the page does not draw them (`viewer/src/contract.ts`).

Derivation: FR-02, task T4.

### US-18 Readings behind a claim

As a person who decides on a proposal, I want to see the question an agent was asked and what it answered, so that I judge the proposal by the reading behind it and not only by its result. For a given claim, which readings does it rest on, by which agent or rule program, with which question, answer and raw output?

Acceptance criterion: Beside a proposal the person reads the question put to the agent, its answer and the passage it read, and can confirm or reject the proposal from these.

Status: proposal (agent), 2026-12-25, occasion open.

Today: not met. Readings are not part of the projection ([viewer contract](viewer-contract.md#parts-of-a-projection)).

Derivation: FR-14, task T5.

### US-19 Claims another reading questions

As a person who decides on proposals, I want to see which claims another agent session doubted or contradicted when it checked them, so that I look at those first. Which claims have a reading that doubts or contradicts them, with which outcome, question and answer?

Acceptance criterion: The person can narrow the view to proposals and doubted entries and work through them while the others stay visible in the background, and the number of matching entries is given with its unit. Entries a second reading questions stand out among them.

Status: proposal (agent), 2026-12-25, occasion open.

Today: partly met. A filter by status dims the other entries and announces the number of highlighted source parts (`viewer/src/main.ts`, `viewer/src/labels.ts`), for one status at a time. Doubts of a second reading are not part of the projection.

Derivation: FR-24, task T5, a story of the interface plan for the case researcher.

### US-20 Producers of a snapshot

As a person responsible for a release, I want to see which snapshot a graph describes and who produced its entries, so that I can trace each entry to the LLM agent, program or person behind it. Which snapshot does the graph describe, when was it frozen, and who produced its entries, of which kind, with which LLM name and checksum or which function? The session role in which a producer worked has no term in the graph and is not part of the answer.

Acceptance criterion: Every entry shows whether an LLM agent, a rule program or a person produced it and what status it has. Its detail names the producer, the version where recorded and the person of the latest decision, and the page names the data state it shows.

Status: proposal (agent), 2026-12-25, occasion open.

Today: partly met. Every source part shows producer and status, and its detail names producer and version (`viewer/src/list.ts`, `viewer/src/detail.ts`). A record shows its status without its producer, and the page names the day of the build and no snapshot (`viewer/src/main.ts`).

Derivation: FR-12 and FR-16, tasks T5 and T9, a story of the interface plan for the case researcher.

### US-21 Fields of the case

As a person who builds a view on a case, I want to see the fields a case adds to the model, so that I can show columns of a source that the model does not name. Which fields that the case declares as sub-properties of `findbuch:field` do records carry, with which words?

Acceptance criterion: A reader of a case finds the statements of its own fields at the record, under the name the case gives them.

Status: proposal (agent), 2026-12-25, occasion open.

Today: not met. The projection has no place for fields of a case ([journal](journal.md#open)).

Derivation: FR-03.

### US-22 Sources not checked

As a person who judges the survey, I want to see which sources the survey only listed, so that I know where nobody has looked yet. Which sources has the survey listed without checking them at all, and of which kind are they?

Acceptance criterion: The person obtains the list of sources nobody has checked, each with its kind, and a source without any entry is as visible as one that was read.

Status: proposal (agent), 2026-12-25, occasion open.

Today: met on invented data. An unchecked source has a row of its own in the work list and in the matrix under not checked, and its detail names the kind (`viewer/src/list.ts`, `viewer/src/matrix.ts`, `viewer/src/detail.ts`). Sources the survey never listed are unknown to the graph, which the page says at its foot.

Derivation: FR-09, tasks T1 and T6.

### US-23 Confirmed by rule or by a person

As a person responsible for a release, I want to tell what a person confirmed from what holds because a confirmed rule derived it, so that I state in a release how far each value was checked. Which quantities and datings are confirmed by rule, under which rule, and which has a person confirmed?

Acceptance criterion: One figure shows for each holder which share of the entries is confirmed, proposed or doubted, names what it counts and out of how many, and keeps confirmed by rule apart from confirmed by a person. A reader of a screenshot 1280 px wide names the status of the largest share correctly.

Status: proposal (agent), 2026-12-25, occasion open.

Today: partly met. The head sentence and the work bar show the status of the source parts, in large cases per holder (`viewer/src/bar.ts`). They count reaches and gaps, which are never confirmed by rule (FR-11), so the difference between rule and person at quantities and datings does not appear.

Derivation: FR-11, tasks T5 and T9, a story of the interface plan for the viewer of a talk.

### US-24 Holdings of several institutions side by side

As a documentation lead, I want to see holdings of several institutions side by side with the deepest level at which each is described, so that I find comparable material and know where a request for single pieces makes sense.

Acceptance criterion: Each holding appears once, the depth shown is the deepest level the source reaches, and numbers in different units are never added or drawn as one amount.

Status: proposal (agent), 2026-12-25, occasion open.

Today: not met. The detail names the deepest level of one source part at a time (`viewer/src/detail.ts`). The [scaffold of holdings](interface-plan.md#v2-scaffold-of-holdings) planned for this is not built. The story has no query of its own, and US-04 and US-08 supply quantities and levels.

Derivation: FR-26, task T3, a story of the interface plan.

### US-25 Years without a holder

As a provenance researcher, I want to tell years for which no source names a holder from years our survey has not examined, so that I do not take an omission of the survey for a gap in the history of the thing.

Acceptance criterion: Between two dated statements on a thing the years without a statement appear as empty time, and a gap of the survey attached to the same thing stands beside them with a mark of its own.

Status: proposal (agent), 2026-12-25, occasion open.

Today: not met. The kind is named in the contract and derived nowhere ([viewer contract](viewer-contract.md#kinds-of-not-knowing)). The researcher decided on 10 December 2026 that a provenance event and a gap in the history of a thing come in a later model version ([interface plan](interface-plan.md#decisions-and-open-questions)), so the story has no query.

Derivation: tasks T4 and T6, a story of the interface plan.
