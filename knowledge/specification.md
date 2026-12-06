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
updated: 2026-12-06
language: en
version: "0.4.0"
generated-with: Claude Code (Claude Opus 5.5)
template:
  name: Specification template
  version: "0.3"
  url: https://dhcraft.org/Promptotyping/templates/specification.md
related: [project, model, model-alignment, model-method]
---
# Specification of the Findbuch model

This document states what draft 0.8 of the model is for and which questions it must answer. LLM agents wrote it from the work on the reference cases, and no person with subject knowledge has validated it. The specification of a single case lies in `knowledge/case/specification.md` and adds to this one.

## Range of functions

The model lets a case record what metadata sources say about archival, library and museum material, so that people can search what is documented where and judge how far each entry can be relied on. It is made for exchanging and mapping data and for guiding the agents that build a case.

In scope are sources, the records captured from them, the claims derived from records, the links between records, digital representations, and everything the survey says about its own work, meaning who produced an entry, which rule selected it, who decided it, what was not checked and how much of a source was taken. Out of scope are the originals themselves, the internal structure of an image manifest or a container file, facts about persons such as dates of life, and the editing of texts.

The users are researchers who look for material on a person, subject or place, archivists, librarians and curators who check entries against their own finding aids, LLM agents and programs that build, check and extend a case, and people who build a search or a view on top of the graph.

## Requirements

The requirements state what the model must allow. Every class and property is also named by a competency question or a user story, which `tests/check_questions.py` checks.

### Records and derived claims

- FR-01. A record keeps what the source says as plain text, its running entry text as `findbuch:quote` where the source has one and its fields as the source gives them. Its values from lists are the survey's coding of the entry, covered by its status. A record does not say who asserts it. Everything read out of it is a derived claim that points to the record and may name the captured field it was read from, and then repeats the words it read.
- FR-02. A record that passes on the entry of a record in another source must be recognisable as a copy, by a link of the kind copy that names the original, so that copy and original are not counted as two independent witnesses.
- FR-03. A case may add text fields the model does not name, each declared as a sub-property of `findbuch:field`, so that a column of a source is captured in the words of the source without being bent onto a field that means something else.
- FR-04. A researcher planning a visit needs to know whether a source restricts access to an entry, which the record keeps in the words of the source with `dcterms:accessRights`.
- FR-05. A record and a source may give a `findbuch:landingPage`, so that a person can open the entry in its source.

### Sources and evidence

- FR-06. Every claim says whether the source asserts it or the survey concluded it. What the source asserts has a place of evidence in that source, and where a source has several voices, `findbuch:assertingParty` says which of them asserts.
- FR-07. A place of evidence names the place in its source with `findbuch:locator` and the day it was read with `findbuch:readOn`, and it may give the `findbuch:checksum` of the retrieved file, so that a person can find the place again and see whether the file has changed.
- FR-08. A source may name its kinds with `findbuch:sourceKind`, so that a person can weigh an aggregator differently from a finding aid. The kind is recommended and left out where naming one would be an inference. An institution known only by name is a source of the kind placeholder.
- FR-09. Every source states how much of it the survey took, by a reach or, where the survey did not check it at all, by a gap not checked for the whole source. A gap names what it concerns, a concept, a whole concept scheme or a local node, and may concern a single record with `findbuch:ofRecord` or a part of the source named in words with `findbuch:refersTo`. A source the survey never listed is unknown to the graph.

### Representations

- FR-10. A representation gives its `findbuch:address` and the rights stated for it, if any, and its place of evidence may lie in the source that serves it, which is often not the holder of the original.

### Producers, rules and decisions

- FR-11. The status of a record, claim or rule is a function of the decisions. It is the verdict of the latest decision of a person on it, otherwise confirmed if a rule program produced it and all the rules it names with `findbuch:byRule` are confirmed, and otherwise proposal. A connection resting on a name match is never confirmed by a rule program alone, and neither is an open connection with several roles or an open reconciliation with several candidates. Only persons decide, and a verdict is confirmed, doubted or rejected.
- FR-12. A person is recorded by `findbuch:function` and institution and without a name. An LLM agent is recorded by the `findbuch:llmName` of its LLM and the `findbuch:checksum` of its prompt, and a rule program by the checksum of its version, so that every output can be traced to the configuration that produced it.
- FR-13. A rule states in `findbuch:ruleText` what it selects or produces, so that a person can review it before its results. Reading a source in full is a selection rule too.
- FR-14. A person who decides on a proposal can see the question an agent was asked and what it answered. A claim names the readings it rests on with `findbuch:basedOn`. A reading names what was read with `findbuch:readingOf`, the question with `findbuch:question` and the answer, and it may keep the unparsed output with `findbuch:rawAnswer`. A reading is a trace, never a claim or a decision, and carries no status. A decision may state the question it settles with `findbuch:question`.
- FR-24. An agent may check an existing claim by reading it, and the reading may say with `findbuch:outcome` whether its answer agrees with the claim, doubts it or contradicts it, so that a person sees first which proposals another session questioned. The outcome is a hint for the person and never a status, and no status rule looks at it. A record may name the readings its capture rests on.
- FR-15. A decision is dated with `findbuch:decidedOn`, by a day or by a time in UTC, and `findbuch:status` is the current status. An earlier status follows from the decisions dated before it.
- FR-16. A graph describes one snapshot, identified by the `findbuch:checksum` of its manifest and dated by `dcterms:created`, the time it was frozen. The status an entry had in an earlier snapshot follows from the decisions dated before that snapshot.

### Quantities and reach

- FR-17. A quantity may say with `findbuch:precision` whether it is exact, approximate, a minimum or an upper bound, so that a curator can judge a difference between a stated and a counted number. Without precision the source gives the number without a qualifier. A dating may be exact, approximate or inferred by the source. Two differing statements of an extent are two quantities.
- FR-18. A quantity may say in words with `findbuch:refersTo` which part of the holding its number counts, and a dating what it dates, such as a postmark or a print. A quantity may count or measure, in pieces, records or shelf metres.
- FR-26. A reach may concern one holding with `findbuch:ofRecord` and may say with `findbuch:deepestLevel` down to which level the source describes it, so that a person can tell a source that lists single pieces from one that stops at the holding.

### Relations and holdings

- FR-19. A connection says with `findbuch:basis` on which kind of passage the source bases it, independently of its role and of the control of identity of its local node. An authority identifier given by the source is a control only of a connection the source asserts.
- FR-20. A record stands within a record of the same source with `findbuch:within`. A source that places its record within a record of another source gives a link of the kind part of, which names the whole with `findbuch:whole`. A derived claim may have its place of evidence in another source than its record. The own place of evidence of a record stays in its own source.
- FR-21. A record and every claim may carry working notes and open questions of the survey in `skos:editorialNote`, which are never released without a grant, and a record may name a further place where the entry is documented with `rdfs:seeAlso`.
- FR-27. The holder of a holding is connected once, at the topmost record of the holding in a source, and holds for the records within it.

### Value lists and validation

- FR-22. Records belong together only through a `findbuch:Link`, whose `findbuch:linkKind` says whether they describe one thing or one text, whether one is a copy of the other, or whether one is part of the other across sources. Contradicting links stay side by side, but records that a confirmed link puts on one carrier are not also confirmed as one text on different carriers.
- FR-23. A case can add its own values for kinds of source, selection states, units, object kinds, roles, asserting parties and bases without changing the model, in a scheme that names the core scheme it extends with `findbuch:extends`. Values of one list cannot stand in for values of another, and a case value does not enter a core scheme. The level list is closed.
- FR-25. A local person, family, body, place or subject node is typed with a class outside the model, of schema.org, RiC-O or SKOS, and has a label, so that a connection, reconciliation or gap always points to something a person can recognise. The model declares no class of its own for such nodes.
- NFR-01. The model reuses Dublin Core terms for the text fields of a record and SKOS and RDFS terms for notes and further addresses. All classes, properties and value lists share one namespace in one vocabulary file, and the model states its correspondences with established vocabularies as alignment, by subclass and sub-property axioms to PROV-O and Dublin Core where they hold and otherwise by `rdfs:seeAlso`, as [model-alignment.md](model-alignment.md) lists them, so that an export can be built from them. It adds no further logical axioms and is validated without inference. Every class, property, scheme and value carries an English and a German label, and every class and property a definition and `rdfs:isDefinedBy`.

## Epics and user stories

Each story is followed by its competency question. A story is met when question N of `tests/check_questions.py`, run on the test fixture for one concrete person, holding, period or institution, returns exactly its expected rows. Every story is met on invented data, and none has been judged by a person with subject knowledge. A question the model cannot answer is a defect of the model. The patterns behind the questions are told in [model.md](model.md).

### US-01 Records connected with a person

As a researcher, I want to see every record connected with a person, so that I can go to the place in each source where the connection stands. Which records concern a given person, in which role, in which source and at which place of evidence?

### US-02 Records of a holding

As an archivist, I want to see how a source orders the records of a holding, so that I can compare it with my own finding aid. Which records does a source place under a given holding, at which level, of which object kind and with which access rights, and were they selected or captured to be considered?

### US-03 Place of an entry

As an archivist checking an entry, I want to find the place in the source where it stands, so that I can compare it with the source. For a given record, in which kind of source, at which locator, read on which day, from which retrieved file and at which landing page does it stand?

### US-04 Quantities of a record

As a curator, I want to see the quantities given for a record next to each other, so that I can judge a difference between a stated and a counted number. Which quantities are derived from a record, in which unit, from which field and words, how precise, for which part of the holding, and does the source state each or did the survey count it?

### US-05 Gaps of the survey

As a researcher, I want to know where nothing was found and why, so that I do not mistake an unchecked source for an empty one. For a given person, object kind, kind of content or list of forms, which sources, records or parts of a source were not checked, which were searched without result, and which state an absence?

### US-06 One thing or one text

As an editor, I want to see which records are said to describe one thing or one text, so that I can bring the witnesses together without merging drafts and sent letters. Which records are linked as one thing or as one text, with which status?

### US-07 Digital representations

As a researcher, I want to know which records lead to a digital representation, so that I can work from images or transcriptions and know what I may reuse. Which records have a digital representation, in which form, with which kind of content and portion, and with which rights where they are stated?

### US-08 Reach of the survey

As a person who judges the survey, I want to know how much of each source was taken and by which rule, so that I can judge the completeness of the results. How much of each source did the survey take, by which rule, for which holding and in which section of the source, down to which level does the source describe it, and for which sources are the entries in the source not measured?

### US-09 Open roles

As an editor, I want to see the connections whose role is open, so that I can decide them. Which connections have several possible roles, and what are they?

### US-10 Name matches

As a person who checks the survey, I want to find the connections that rest on a name match alone, so that I check them before anyone relies on them. Which connections did the survey conclude from a name match alone, and on which basis?

### US-11 Decisions of persons

As a person responsible for a release, I want to see what persons have decided and why, so that I can trace each status that is not a proposal. Which records, claims and rules has a person decided, when, with which verdict, and what did the decision state as its question and answer?

### US-12 Unconfirmed rules

As a person who checks the survey, I want to find entries produced under a rule nobody has confirmed, so that I can review the rule before its results. Which records and claims name with `findbuch:byRule` a rule whose status is not confirmed, and what does the rule say?

### US-13 Material of an institution

As an archivist, I want to find the records that describe material of my institution, so that I can check them against my holdings. Which records describe material a given institution holds, through the connection of role holder at the topmost record of a holding, the records within it and the records another source places as part of it, and what `findbuch:holderText` do they give?

### US-14 Records of a period

As a researcher, I want to find the records of a period, so that I can work through the material of those years. Which records are dated within a given span according to the derived datings, as far as the datings show it, and which datings are exact, approximate or inferred by the source? A single piece lies in the span if its dating lies within it. A record above the level of a piece describes a group, whose dating is the span of its material, so it counts if that span overlaps the period. A bound of the span is met only by a known bound of a dating, so a piece dated only by a latest date lies within a span that is open at its start and never within a closed one.

### US-15 Authority matches

As a person who links the case to authority files, I want to see which local persons are matched with which authority entries, so that I can decide the open matches. Which local persons are reconciled with which authority entries, who asserts each, and which reconciliations are open because they have several candidates?

### US-16 Placement across sources

As an archivist, I want to see which records one source places as part of a holding another source describes, so that I can compare how each source orders the material. Which records does one source place as part of a record in another source, with which status?

### US-17 Copies of entries

As a researcher who weighs agreement between sources, I want to know which records only pass on the entry of another source, so that I do not count a copy as an independent witness. Which records pass on the entry of a record in another source, and of which record?

### US-18 Readings behind a claim

As a person who decides on a proposal, I want to see the question an agent was asked and what it answered, so that I judge the proposal by the reading behind it and not only by its result. For a given claim, which readings does it rest on, by which agent or rule program, with which question, answer and raw output?

### US-19 Claims another reading questions

As a person who decides on proposals, I want to see which claims another agent session doubted or contradicted when it checked them, so that I look at those first. Which claims have a reading that doubts or contradicts them, with which outcome, question and answer?

### US-20 Producers of a snapshot

As a person responsible for a release, I want to see which snapshot a graph describes and who produced its entries, so that I can trace each entry to the LLM agent, program or person behind it. Which snapshot does the graph describe, when was it frozen, and who produced its entries, of which kind, with which LLM name and checksum or which function?

### US-21 Fields of the case

As a person who builds a view on a case, I want to see the fields a case adds to the model, so that I can show columns of a source that the model does not name. Which fields that the case declares as sub-properties of `findbuch:field` do records carry, with which words?

### US-22 Sources not checked

As a person who judges the survey, I want to see which sources the survey only listed, so that I know where nobody has looked yet. Which sources has the survey listed without checking them at all, and of which kind are they?
