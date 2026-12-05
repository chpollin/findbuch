# Requirements of the Findbuch model

This document states what the model is for and which questions it must answer. It is a draft written by LLM agents from the work on the reference cases. No person with subject knowledge has validated it.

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

   Which records have a digital representation, in which form, with which kind of content, extent and rights?
8. As a person who judges the survey, I want to know how much of each source was taken and by which rule, so that I can judge the completeness of the results.

   How much of each source did the survey take, by which rule, and for which sources is the total not measured?
9. As an editor, I want to see the connections whose meaning is open, so that I can decide them.

   Which statements have an undecided meaning, and what are the candidates?
10. As a person who checks the survey, I want to find the connections that rest on a name match alone, so that I check them before anyone relies on them.

    Which statements did the survey conclude from a name match alone?
11. As a person responsible for a release, I want to see what persons have decided and why, so that I can trace each status that is not a proposal.

    Which claims and rules has a person decided, with which verdict, and what did the decision state as its answer and purpose?
12. As a person who checks the survey, I want to find claims produced under a rule nobody has confirmed, so that I can review the rule before its results.

    Which claims were produced by a rule that is not confirmed?
13. As an archivist, I want to find the records that place material in my institution, so that I can check them against my holdings.

    Which records hold a given institution's material according to the captured holder text?
14. As a researcher, I want to find the records of a period, so that I can work through the material of those years.

    Which records are dated within a given span according to the derived datings?
15. As a person who links the case to authority files, I want to see which local persons are matched with which authority entries, so that I can decide the open matches.

    Which local persons are reconciled with which authority entries, who asserts each match, and which are undecided?

## Requirements beyond the questions

- A record keeps the entry as the source gives it, as plain text. Everything read out of it is a derived claim that points to the record and may name the field and repeat the wording it was derived from.
- Every claim says whether the source asserts it or the survey concluded it. What the source asserts has a place of evidence in that source.
- A claim or a rule leaves the status proposal only if a person produced it, if the latest decision of a person gives that status, or, for confirmed, if a rule run produced it whose rules are all confirmed. Nothing an LLM agent produced counts as confirmed, doubted or rejected without a person.
- Records belong to one object only through a same-item claim, and only a confirmed one names the item.
- Contradicting claims stay side by side.
- A case can add its own value lists for counting units, object kinds, meanings, asserting parties, evidence types and levels without changing the core. Values from the closed lists of the core cannot stand in for them.
- The model reuses Dublin Core terms for the text fields of a record and states its closeness to established vocabularies with `skos:closeMatch`. It adds no logical axioms and is validated without inference.

## Open

- A reconciliation records candidates for a local node. How local nodes of different cases are brought together is not modelled.
- No person with subject knowledge has reviewed the questions or the model.
