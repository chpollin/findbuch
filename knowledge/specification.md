# Requirements of the Findbuch model

This document states what draft 0.5 of the model is for and which questions it must answer. LLM agents wrote it from the work on the reference cases. No person with subject knowledge has validated it.

## Purpose

The model lets a case record what metadata sources say about archival, library and museum material, so that people can search what is documented where and judge how far each entry can be relied on. It is made for exchanging and mapping data and for guiding the agents that build a case.

## Scope

In scope are sources, the records captured from them, the claims derived from records, the items a confirmed claim names, digital representations, and everything the survey says about its own work, meaning who produced an entry, which rule selected it, who decided it, what was not checked and how much of a source was taken.

Out of scope are the originals themselves, the internal structure of an image manifest or a container file, facts about persons such as dates of life, and the editing of texts.

## Users

- Researchers who look for material on a person, a subject or a place and need to know where it is documented.
- Archivists, librarians and curators who check entries against their own finding aids.
- LLM agents and programs that build, check and extend a case.
- People who build a search or a view on top of the graph.

## Competency questions

Each question is given as a user story followed by its competency question. The cases of the worked example that motivate the questions are told in [scenarios.md](scenarios.md). Each competency question runs as a query with its expected answer on the worked example in `tests/check_questions.py`. A question the model cannot answer is a defect of the model.

1. As a researcher, I want to see every record connected with a person, so that I can go to the place in each source where the connection stands.

   Which records concern a given person, in which meaning, in which source and at which place of evidence?
2. As an archivist, I want to see how a source orders the records of a holding, so that I can compare it with my own finding aid.

   Which records does a source place under a given holding, at which level, of which object kind, and were they selected or captured as candidates?
3. As a researcher planning a visit, I want to know how deeply each source describes a holding, so that I know where single pieces are listed.

   Down to which level and with what coverage does each source describe a given holding?
4. As a curator, I want to see the quantities given for a record next to each other, so that I can judge a difference between a stated and a counted number.

   Which quantities are derived from a record, in which counting unit, from which field, and does the source state each or did the survey count it?
5. As a researcher, I want to know where nothing was found and why, so that I do not mistake an unchecked source for an empty one.

   For a given person or object kind, which sources were not checked, which were searched without result, and which state an absence?
6. As an editor, I want to see which records are said to describe one object or one text, so that I can bring the witnesses together without merging drafts and sent letters.

   Which records are claimed to describe the same item or to carry the same text, with which status, and which item does a confirmed same-item claim name?
7. As a researcher, I want to know which records lead to a digital representation, so that I can work from images or transcriptions and know what I may reuse.

   Which records have a digital representation, in which form, with which kind of content, portion and rights?
8. As a person who judges the survey, I want to know how much of each source was taken and by which rule, so that I can judge the completeness of the results.

   How much of each source did the survey take, by which rule or by reading it in full, and for which sources is the total not measured?
9. As an editor, I want to see the connections whose meaning is open, so that I can decide them.

   Which statements have several candidate meanings, and what are they?
10. As a person who checks the survey, I want to find the connections that rest on a name match alone, so that I check them before anyone relies on them.

    Which statements did the survey conclude from a name match alone?
11. As a person responsible for a release, I want to see what persons have decided and why, so that I can trace each status that is not a proposal.

    Which claims and rules has a person decided, with which verdict, and what did the decision state as its answer and purpose?
12. As a person who checks the survey, I want to find claims produced under a rule nobody has confirmed, so that I can review the rule before its results.

    Which claims name with `fb:byRule` a rule whose status is not confirmed?
13. As an archivist, I want to find the records that place material in my institution, so that I can check them against my holdings.

    Which records hold a given institution's material according to the captured holder text?
14. As a researcher, I want to find the records of a period, so that I can work through the material of those years.

    Which records are dated within a given span according to the derived datings, as far as the datings show it? A bound of the span is met only by a known bound of a dating, so a dating with only a latest date lies within a span that is open at its start and never within a closed one.
15. As a person who links the case to authority files, I want to see which local persons are matched with which authority entries, so that I can decide the open matches.

    Which local persons are reconciled with which authority entries, who asserts each, and which reconciliations are open because they have several candidates?
16. As an archivist, I want to see which records in different sources describe the same holding or file, so that I can compare how each source describes it.

    Which records in different sources are claimed to describe the same unit of description, with which status?
17. As a researcher who weighs agreement between sources, I want to know which records only pass on the entry of another source, so that I do not count a copy as an independent witness.

    Which records pass on the entry of a record in another source, and of which record?
18. As a person who decides on a proposal, I want to see the question an agent was asked and what it answered, so that I judge the proposal by the reading behind it and not only by its result.

    For a given claim, which readings does it rest on, by which agent or rule run, with which question and answer?

## Requirements beyond the questions

### Records and derived claims

- A record keeps the entry as the source gives it, as plain text, and its full text is its `fb:wording`. Everything read out of it is a derived claim that points to the record and may name the captured field it was read from and repeat the wording it was derived from.
- A record that passes on the entry of a record in another source must be recognisable as a copy, so that copy and original are not counted as two independent witnesses.
- A survey records the form of transmission of a document with `fb:transmission` where the source states it, so that an editor can tell an original from a draft or a later copy.
- A researcher planning a visit needs to know whether a source marks an entry as restricted, recorded with `fb:access`.
- A record and a source may give a `fb:landingPage`, so that a person can open the entry in its source.

### Sources and evidence

- Every claim says whether the source asserts it or the survey concluded it. What the source asserts has a place of evidence in that source, and where a source has several voices, `fb:assertingParty` says which of them asserts.
- A place of evidence names the place in its source with `fb:locator` and the day it was read with `fb:readOn`, and it may give the `fb:checksum` of the retrieved file, so that a person can find the place again and see whether the file has changed.
- A source names its kinds with `fb:sourceKind`, so that a person can weigh an aggregator differently from a finding aid.
- A source counts as not checked only if an empty result says so. A source the survey never listed is unknown to the graph, and no question can say anything about it.

### Representations

- A representation gives its `fb:address` and its `fb:provider`, since the institution that serves an image is often not the holder of the original, and the rights the provider states.

### Producers, rules and decisions

- A claim or a rule leaves the status proposal only if a person produced it, if the latest decision of a person gives that status, or, for confirmed, if a rule run produced it and all the rules it names with `fb:byRule` are confirmed. Nothing an LLM agent produced counts as confirmed, doubted or rejected without a person. Only persons decide.
- A person is recorded by `fb:role` and institution, not by name. An LLM agent session is recorded with its `fb:model` and may give the `fb:promptChecksum` of its instructions, so that its output can be traced to the run that produced it.
- A rule states in `fb:ruleText` what it selects or produces, so that a person can review it before its results.
- A person who decides on a proposal can see the question an agent was asked and what it answered. A claim names the readings it rests on with `fb:basedOn`. A reading names what was read with `fb:readingOf`, the question with `fb:question` and the answer, and it may keep the unparsed output with `fb:rawAnswer`. A reading is a trace, never a claim or a decision, and carries no status. A decision may state the question it settles with `fb:question`.
- A decision is dated with `fb:decidedOn`, by date or by time, and `fb:status` is the current status. An earlier status follows from the dated decisions.
- A release freezes the survey as a snapshot identified by its `fb:manifestChecksum`, and every claim names the snapshots it belongs to with `fb:inSnapshot`.

### Quantities and reach

- A quantity says with `fb:precision` whether it is exact, approximate or a minimum, so that a curator can judge a difference between a stated and a counted number.
- A reach may record how many entries known beforehand the survey expected in a source, `fb:knownItemsExpected`, and how many it found, `fb:knownItemsFound`, so that a person can judge what a selection rule misses.

### Relations and holdings

- A statement says with `fbr:evidenceType` how the source evidences the connection, independently of its meaning and of the control of the link. An authority identifier given by the source is a control only of a statement the source asserts.
- A connection may run through an intermediate thing, `fbr:via`, such as a work about the person through which a dataset mentions the person.
- A state of description whose coverage is a selection says in words what the source selects, `fbh:selection`, since a selection can be named without numbers.

### Value lists and validation

- Records belong to one object only through a same-item claim, and only a confirmed one names the item. Contradicting claims stay side by side, but records that a confirmed same-item claim puts on one carrier are not also confirmed as one text on different carriers.
- A case can add its own values for kinds of source, counting units, object kinds, meanings, asserting parties, evidence types and levels without changing the core, in a scheme that names the core scheme it extends with `fb:extends`. Values of one list cannot stand in for values of another.
- The model reuses Dublin Core terms for the text fields of a record and states its closeness to established vocabularies with `skos:closeMatch`. It adds no logical axioms and is validated without inference.

## Open

- A reconciliation records candidates for a local node. How local nodes of different cases are brought together is not modelled.
- No person with subject knowledge has reviewed the questions or the model.
