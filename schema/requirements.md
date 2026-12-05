# Requirements of the Findbuch model

This document states what the model is for and which questions it must answer. It is a draft written by an LLM agent from the work on the reference cases. No person has accepted it.

## Purpose

The model lets a case record what metadata sources say about archival, library and museum material, so that people can search what is documented where and judge how far each entry can be relied on.

## Scope

In scope are sources, the records captured from them, the items records are about, digital representations, and everything the survey says about its own work: who produced an entry, which rule selected it, what was not checked and how much of a source was taken.

Out of scope are the originals themselves, the internal structure of an image manifest or a container file, facts about persons such as dates of life, and the editing of texts.

## Users

- Researchers who look for material on a person, a subject or a place and need to know where it is documented.
- Archivists, librarians and curators who check entries against their own finding aids.
- LLM agents and programs that build, check and extend a case.
- People who build a search or a view on top of the graph.

## Competency questions

Each question is implemented as a query with its expected answer on the worked example in `tests/check_questions.py`. A question the model cannot answer is a defect of the model.

1. Which records concern a given person, in which meaning, in which source and at which place of evidence?
2. Which records does a source place under a given holding, at which level and of which object kind?
3. Down to which level and with what coverage does each source describe a given holding?
4. Which quantities are given for a record, in which counting unit, and does the source state each or did the survey count it?
5. For a given person or object kind, which sources were not checked, which were searched without result, and which state an absence?
6. Which records are proposed to be about the same item, and which items have more than one record?
7. Which records have a digital representation, in which form, with which kind of content, extent and rights?
8. How much of each source did the survey take, by which rule, and for which sources is the total not measured?
9. Which statements have an undecided meaning, and what are the candidates?
10. Which statements did the survey conclude from a name match alone?
11. Which claims has a person confirmed, and for what purpose?
12. Which claims were produced by a rule that is not confirmed?

## Requirements beyond the questions

- Every claim says whether the source asserts it or the survey concluded it.
- Nothing an LLM agent produced counts as confirmed without the decision of a person.
- Contradicting claims stay side by side.
- A case can add its own value lists without changing the core.
- The model reuses established vocabularies where they fit.

## Open

- Identity of persons and bodies across sources is not yet modelled.
- No subject expert has reviewed the questions.
