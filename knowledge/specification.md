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
version: "0.3.0"
generated-with: Claude Code (Claude Opus 5.5)
template:
  name: Specification template
  version: "0.3"
  url: https://dhcraft.org/Promptotyping/templates/specification.md
related: [project, model, model-alignment, model-method]
---
# Specification of the Findbuch model

This document states what draft 0.7 of the model is for and which questions it must answer. LLM agents wrote it from the work on the reference cases, and no person with subject knowledge has validated it. The specification of a single case lies in `knowledge/case/specification.md` and adds to this one.

## Range of functions

The model lets a case record what metadata sources say about archival, library and museum material, so that people can search what is documented where and judge how far each entry can be relied on. It is made for exchanging and mapping data and for guiding the agents that build a case.

In scope are sources, the records captured from them, the claims derived from records, the links between records, digital representations, and everything the survey says about its own work, meaning who produced an entry, which rule selected it, who decided it, what was not checked and how much of a source was taken. Out of scope are the originals themselves, the internal structure of an image manifest or a container file, facts about persons such as dates of life, and the editing of texts.

The users are researchers who look for material on a person, subject or place, archivists, librarians and curators who check entries against their own finding aids, LLM agents and programs that build, check and extend a case, and people who build a search or a view on top of the graph.

## Requirements

The requirements state what the model must allow. Every class and property is also named by a competency question or a user story, which `tests/check_questions.py` checks.

### Records and derived claims

- FR-01. A record keeps what the source says as plain text, its running entry text as `findbuch:quote` where the source has one and its fields as the source gives them. A record is no claim and does not say who asserts it. Everything read out of it is a derived claim that points to the record and may name the captured field it was read from, and then repeats the words it read.
- FR-02. A record that passes on the entry of a record in another source must be recognisable as a copy, by a link of the kind copy that names the original, so that copy and original are not counted as two independent witnesses.
- FR-03. A survey records the form of transmission of a document with `findbuch:transmission` where the source states it, so that an editor can tell an original from a draft or a later copy.
- FR-04. A researcher planning a visit needs to know whether a source marks an entry as restricted, recorded with `findbuch:access`.
- FR-05. A record and a source may give a `findbuch:landingPage`, so that a person can open the entry in its source.

### Sources and evidence

- FR-06. Every claim says whether the source asserts it or the survey concluded it. What the source asserts has a place of evidence in that source, and where a source has several voices, `findbuch:assertingParty` says which of them asserts.
- FR-07. A place of evidence names the place in its source with `findbuch:locator` and the day it was read with `findbuch:readOn`, and it may give the `findbuch:checksum` of the retrieved file, so that a person can find the place again and see whether the file has changed.
- FR-08. A source may name its kinds with `findbuch:sourceKind`, so that a person can weigh an aggregator differently from a finding aid. The kind is recommended and left out where naming one would be an inference.
- FR-09. A source counts as not checked only if an empty result says so. A source the survey never listed is unknown to the graph, and no question can say anything about it. An empty result may name a value of a list as what was searched for, so that a case says once per source that a kind of thing was not checked, and may concern a single record with `findbuch:ofRecord`.

### Representations

- FR-10. A representation gives its `findbuch:address` and the rights stated for it, and its place of evidence may lie in the source that serves it, which is often not the holder of the original.

### Producers, rules and decisions

- FR-11. A record, claim or rule leaves the status proposal only if a person produced it, if the latest decision of a person gives that status, or, for confirmed, if a rule run produced it and all the rules it names with `findbuch:byRule` are confirmed. Nothing an LLM agent produced counts as confirmed, doubted or rejected without a person, and only persons decide.
- FR-12. A person is recorded by `findbuch:role` and institution and without a name. An LLM agent session is recorded with its `findbuch:model` and may give the `findbuch:promptChecksum` of its instructions, so that its output can be traced to the run that produced it.
- FR-13. A rule states in `findbuch:ruleText` what it selects or produces, so that a person can review it before its results.
- FR-14. A person who decides on a proposal can see the question an agent was asked and what it answered. A claim names the readings it rests on with `findbuch:basedOn`. A reading names what was read with `findbuch:readingOf`, the question with `findbuch:question` and the answer, and it may keep the unparsed output with `findbuch:rawAnswer`. A reading is a trace, never a claim or a decision, and carries no status. A decision may state the question it settles with `findbuch:question`.
- FR-24. An agent may check an existing claim by reading it, and the reading may say with `findbuch:outcome` whether its answer agrees with the claim, doubts it or contradicts it, so that a person sees first which proposals another session questioned. The outcome is a hint for the person and never a status, and no status rule looks at it. A record may name the readings its capture rests on.
- FR-15. A decision is dated with `findbuch:decidedOn`, by date or by time, and `findbuch:status` is the current status. An earlier status follows from the dated decisions.
- FR-16. A release freezes the survey as a snapshot identified by its `findbuch:manifestChecksum`, and every record, claim, reading and decision names the snapshots it belongs to with `findbuch:inSnapshot`.

### Quantities and reach

- FR-17. A quantity may say with `findbuch:precision` whether it is exact, approximate, a minimum or an upper bound, so that a curator can judge a difference between a stated and a counted number. Without precision the source gives the number without a qualifier. A dating may carry a precision as well. Two differing statements of an extent are two quantities.
- FR-18. A quantity may say in words with `findbuch:refersTo` which part of the holding its number counts, and a dating what it dates, such as a postmark or a print.

### Relations and holdings

- FR-19. A statement says with `findbuch:evidenceType` how the source evidences the connection, independently of its meaning and of the control of the link. An authority identifier given by the source is a control only of a statement the source asserts.
- FR-20. A record may stand within a record of another source with `findbuch:within`, as a portal entry within the holding a finding aid describes, and a derived claim may have its place of evidence in another source than its record. The own place of evidence of a record stays in its own source.
- FR-21. A record and every claim may carry working notes and open questions of the survey in `skos:note`, which are never released without a grant, and a record may name a further place where the entry is documented with `rdfs:seeAlso`.

### Value lists and validation

- FR-22. Records belong together only through a `findbuch:Link`, whose `findbuch:linkKind` says whether they describe one object, one text or one unit of description, or whether one is a copy of the other. Contradicting links stay side by side, but records that a confirmed link puts on one carrier are not also confirmed as one text on different carriers.
- FR-23. A case can add its own values for kinds of source, selection states, counting units, object kinds, meanings, asserting parties, evidence types and levels without changing the model, in a scheme that names the core scheme it extends with `findbuch:extends`. Values of one list cannot stand in for values of another.
- FR-25. A local person, body, place or subject node is typed with a class of schema.org or as `skos:Concept` and has a label, so that a statement or reconciliation always points to something a person can recognise. The model declares no class of its own for such nodes.
- NFR-01. The model reuses Dublin Core terms for the text fields of a record and SKOS and RDFS terms for notes and further addresses. All classes, properties and value lists share one namespace in one vocabulary file, and the model states its correspondences with established vocabularies as alignment, by subclass axioms to PROV-O and sub-property axioms to Dublin Core where they hold and otherwise by `rdfs:seeAlso`, as [model-alignment.md](model-alignment.md) lists them, so that an export can be built from them. It adds no further logical axioms and is validated without inference. Every class and property carries a label, a definition and `rdfs:isDefinedBy`.

## Epics and user stories

Each story is followed by its competency question. A story is met when question N of `tests/check_questions.py`, run on the test fixture for one concrete person, holding, period or institution, returns exactly its expected rows. Every story is met on invented data, and none has been judged by a person with subject knowledge. A question the model cannot answer is a defect of the model. The patterns behind the questions are told in [model.md](model.md).

### US-01 Records connected with a person

As a researcher, I want to see every record connected with a person, so that I can go to the place in each source where the connection stands. Which records concern a given person, in which meaning, in which source and at which place of evidence?

### US-02 Records of a holding

As an archivist, I want to see how a source orders the records of a holding, so that I can compare it with my own finding aid. Which records does a source place under a given holding, at which level, of which object kind, in which form of transmission and with which access, and were they selected or captured as candidates?

### US-03 Place of an entry

As an archivist checking an entry, I want to find the place in the source where it stands, so that I can compare it with the source. For a given record, in which kind of source, at which locator, read on which day, from which retrieved file and at which landing page does it stand?

### US-04 Quantities of a record

As a curator, I want to see the quantities given for a record next to each other, so that I can judge a difference between a stated and a counted number. Which quantities are derived from a record, in which counting unit, from which field and words, how precise, for which part of the holding, and does the source state each or did the survey count it?

### US-05 Empty results

As a researcher, I want to know where nothing was found and why, so that I do not mistake an unchecked source for an empty one. For a given person, object kind or kind of content, which sources or records were not checked, which were searched without result, and which state an absence?

### US-06 One object or one text

As an editor, I want to see which records are said to describe one object or one text, so that I can bring the witnesses together without merging drafts and sent letters. Which records are linked as one object or as one text, with which status?

### US-07 Digital representations

As a researcher, I want to know which records lead to a digital representation, so that I can work from images or transcriptions and know what I may reuse. Which records have a digital representation, in which form, with which kind of content, portion and rights?

### US-08 Reach of the survey

As a person who judges the survey, I want to know how much of each source was taken and by which rule, so that I can judge the completeness of the results. How much of each source did the survey take, by which rule or by reading it in full, in which section of the source, and for which sources is the total not measured?

### US-09 Open meanings

As an editor, I want to see the connections whose meaning is open, so that I can decide them. Which statements have several candidate meanings, and what are they?

### US-10 Name matches

As a person who checks the survey, I want to find the connections that rest on a name match alone, so that I check them before anyone relies on them. Which statements did the survey conclude from a name match alone, and from which type of evidence?

### US-11 Decisions of persons

As a person responsible for a release, I want to see what persons have decided and why, so that I can trace each status that is not a proposal. Which records, claims and rules has a person decided, when, with which verdict, and what did the decision state as its question and answer?

### US-12 Unconfirmed rules

As a person who checks the survey, I want to find claims produced under a rule nobody has confirmed, so that I can review the rule before its results. Which records and claims name with `findbuch:byRule` a rule whose status is not confirmed, and what does the rule say?

### US-13 Material of an institution

As an archivist, I want to find the records that place material in my institution, so that I can check them against my holdings. Which records hold a given institution's material according to the captured holder text?

### US-14 Records of a period

As a researcher, I want to find the records of a period, so that I can work through the material of those years. Which records are dated within a given span according to the derived datings, as far as the datings show it? A bound of the span is met only by a known bound of a dating, so a dating with only a latest date lies within a span that is open at its start and never within a closed one.

### US-15 Authority matches

As a person who links the case to authority files, I want to see which local persons are matched with which authority entries, so that I can decide the open matches. Which local persons are reconciled with which authority entries, who asserts each, and which reconciliations are open because they have several candidates?

### US-16 One unit of description

As an archivist, I want to see which records in different sources describe the same holding or file, so that I can compare how each source describes it. Which records in different sources are linked as the same unit of description, with which status?

### US-17 Copies of entries

As a researcher who weighs agreement between sources, I want to know which records only pass on the entry of another source, so that I do not count a copy as an independent witness. Which records pass on the entry of a record in another source, and of which record?

### US-18 Readings behind a claim

As a person who decides on a proposal, I want to see the question an agent was asked and what it answered, so that I judge the proposal by the reading behind it and not only by its result. For a given claim, which readings does it rest on, by which agent or rule run, with which question, answer and raw output?

### US-19 Claims another reading questions

As a person who decides on proposals, I want to see which claims another agent session doubted or contradicted when it checked them, so that I look at those first. Which claims have a reading that doubts or contradicts them, with which outcome, question and answer?

### US-20 Producers of a snapshot

As a person responsible for a release, I want to see who produced the entries of a snapshot, so that I can trace each entry to the session, program or person behind it. Who produced the entries of a snapshot, of which kind, with which model and prompt checksum or which role?
