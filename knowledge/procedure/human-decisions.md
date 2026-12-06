---
title: Human decisions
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
version: "0.1.1"
generated-with: Claude Code (Claude Opus 5.5)
related: [overview, checks, case-files]
---
# Human decisions

This document lists what a person decides or checks in a case, and how the agent puts it before them and records the answer. Everything else the agent decides itself and reports.

## The rule on status

Everything an LLM agent produces is a proposal, and only a person confirms, doubts or rejects it, by a dated decision. The status of an entry follows from the decisions. It is the verdict of the latest decision of a person on the entry, otherwise confirmed by rule for a quantity or dating a rule program derived under rules a person has all confirmed, and otherwise proposal. Confirmed by rule is a status of its own, so that a release can say what a person confirmed. A rule holds only by a person's decision. A check by another agent session decides nothing, because a reviewer on the same LLM can share the blind spots of the first. An agent that doubts a claim writes a data note, and the status stays proposal until a person decides.

## How a decision is put and recorded

1. Put one question at a time, as a question a yes or no can answer, with the agent's recommendation, a concrete example from the case and what changes for the person with each answer. A question that can be answered only by knowing the tools is the agent's to decide.
2. Put records and claims beside their places of evidence, opened in the source, and rules with the counts of each reading and one worked record.
3. Record the answer as a decision with the person as producer, the verdict, the answer in the person's words, the question it settles, and the time in UTC written with Z. One decision may decide several records, claims or rules that share the verdict. A decision overwrites nothing, and a later decision of a person supersedes an earlier one.
4. Rebuild, so that the build sets the status of the target from the latest decision. Two decisions with the same time that disagree on the same entry stop the build until the person settles them with a later one. A decision taken after a snapshot was frozen counts from the next snapshot on.
5. Record a decision on scope, kind of case or rules also in the case specification, with its date.

## What the researcher decides

- the kind of case, the subject, the building blocks and the scope rule, and every change to them
- the routes of custody the case follows, and whether sources with unclear rights or large downloads are used
- the case lists of object kinds, roles, asserting parties and units, the mapping of the sources' levels, and the fields of the case
- every selection rule after its probe, and the known-item list
- every derivation rule, and every doubted rule on the counts of its readings
- the connections of the same record and node that stand side by side with different roles, the reconciliations of the same node with different candidates, and the proposed links between records
- the base address of the case's identifiers
- the snapshot behind each release and every change of a pinned checksum
- the audience and grant of every projection, and every public release
- rights to borrowed wording and reproductions, and the clearing of personal data
- whether a pattern the model does not cover is put to the template as a proposal
- the wording of statements about the limits of the Findbuch

## What a subject expert checks

Scholarly validation answers whether the records and claims are warranted by the sources and whether the Findbuch fits its purpose. The agent prepares it so that the expert's time goes into judgement.

1. Start with the case catalogue, the competency questions with their expected answers. As long as an agent has set the expected answers, the checks measure agreement with an agent.
2. Draw a sample of records and claims by a rule stated in advance, across sources, levels and producers, and give the expert each beside its place of evidence.
3. Record the expert's judgement per item as a decision. A deviation goes back to the role that owns the entry.
4. State in the release what was validated, on which sample, and what was not.

## Condition for version 1.0

A version 1.0 of a case requires that a person with the necessary subject knowledge, named or named by role, has accepted the state for a stated purpose. Until then a version states its checking level, for example built or reviewed by agents, and says that no person has validated it.

## What the agent decides and reports

Technical and organisational choices that can be taken back stay with the agent, among them the order of work, the working format and file layout, tooling, scripts and the wording of internal documents. The agent reports them and does not ask.

Of the reference cases only the person case holds a decision of the researcher, which concerns rules. No person has decided on single entries in either case, and no scholarly validation of records has been completed, so this practice is itself untested.
