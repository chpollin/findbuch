---
title: Human decisions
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
# Human decisions

This document lists what a person decides or checks in a Findbuch case, so that an agent knows what to put before the researcher and what to carry out on its own.

## The rule on proposals

Every entry, assignment and reading an LLM agent produces is a proposal. It stays one until a person with the necessary subject knowledge or a validated deterministic rule confirms it. A check by another agent session does not confirm it, because a reviewer on the same LLM can share its blind spots. A confirmation is recorded as a decision of its own with the person's role, the date and the purpose, and it overwrites nothing.

## What the researcher decides

The agent prepares each of these with a recommendation and concrete examples, puts it as a question that can be answered without knowing the tools, and records the answer in `knowledge/`.

- the subject, the axis and the scope rule of the case, and every change to them
- the kinds of object and the vocabulary of meanings
- every assignment rule that was doubted, on the basis of counts for each reading
- the purpose and audience of each release and what is released for it
- rights at borrowed catalogue text and at reproductions, per source
- whether and where anything is published
- the wording of statements about the limits of the Findbuch

## What a subject expert checks

Scholarly validation answers whether the entries are warranted by the sources and whether the Findbuch fits its purpose. The agent prepares it so that the expert's time goes into judgement.

1. Start with the case catalogue, the research questions with their expected answers. As long as an agent has set the expected answers, the checks only measure agreement with an agent.
2. Draw a sample of entries by a stated rule across institutions and levels. Give the expert each entry beside the cited place of the source.
3. Record per entry what the expert found, with role and date, as a decision of its own. A deviation goes back to the survey.
4. State in the release what was validated, by which sample, and what was not.

## Condition for version 1.0

A version 1.0 of a case requires that a named person, or a person named by role, with the necessary subject knowledge has accepted the state for a stated purpose. Until then a version states its checking level honestly, for example "built" or "reviewed by agents", and says that no person has validated it.

## What the agent decides and reports

Technical and organisational choices that can be taken back stay with the agent, among them file layout, order of work, tooling and the wording of internal documents. It reports them and does not ask.

## Limits

The reference cases have so far recorded a researcher's decision on rules, and none of them has completed a scholarly validation of entries. This document therefore describes the intended practice and is itself untested.
