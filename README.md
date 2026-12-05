# Findbuch. Agent-Built Finding Aids as Knowledge Graphs

This README is a first outline. It states what the repository is meant to become and what exists today. Nothing here is validated. The procedure documents and the graph model are drafts.

A Findbuch in the sense of this repository is a register of evidence. It records which holdings on a subject exist, which institution keeps them, how deeply a finding aid describes them and at which place of the source that is stated. It collects references and copies no content. In archival usage a Findbuch is the finding aid of a single holding. Here the word names a register across many institutions and their finding aids.

The repository is a template. It holds the procedure by which LLM agents survey sources, record entries with their evidence, freeze a state, build a knowledge graph from it, check it and release an exploration interface, with a researcher who decides and a subject expert who accepts the result. Someone with other data clones the repository, hands the start prompt to an AI harness such as Claude Code, and is guided through setting up and running a case of their own.

The procedure is a Promptotyping profile. Promptotyping is the working practice, and this repository adds the procedure for one kind of research artefact.

## How the repository is organised

| Path | Holds | Read by |
|---|---|---|
| `SETUP.md` | the start prompt that sets up a case | the person, once |
| `AGENTS.md` | the working rules for every agent in the repository | agents, first |
| `procedure/` | the procedure, step by step, independent of any case | agents and people |
| `knowledge/` | the knowledge base of your own case, following the Promptotyping convention | agents and people |
| `example/` | a small case with invented data | agents and people |
| `schema/` | context and profile of the core schema | agents |
| `tests/` | checks that run from a fresh checkout | agents |

The two folders `procedure/` and `knowledge/` hold different kinds of knowledge. `procedure/` states how the work is done and stays as it is. `knowledge/` states what holds in one case and grows with it.

## The procedure

Each step is written as an instruction to the agent and names what the agent does, what it checks and what it puts before the person for a decision.

1. [Overview](procedure/overview.md)
2. [Scope](procedure/scope.md), delimiting the case by region and material or by person or subject
3. [Sources](procedure/sources.md), finding and profiling sources
4. [Survey](procedure/survey.md), recording entries with their evidence
5. [Freeze](procedure/freeze.md), freezing a state with checksums
6. [Graph](procedure/graph.md), building the knowledge graph
7. [Checks](procedure/checks.md), verification, agentic review and scholarly validation
8. [Release](procedure/release.md), releasing per purpose and audience
9. [Explore](procedure/explore.md), views and search
10. [Human decisions](procedure/human.md)
11. [Pitfalls](procedure/pitfalls.md)
12. [Terms](procedure/terms.md)

## What the procedure rests on

The procedure is drawn from projects of the same author in which LLM agents built graphs from frozen source states. Each contributes the part it has worked out furthest. These repositories are private or local at present.

- A regional finding aid for letters and personal documents in Graz and Styria contributes freezing with a manifest, the round trip, release per field and purpose, the protection of hidden units, quantities and coverage.
- Charlemagne in European Collections contributes the single statement as unit, evidence types, the closed producer register, rules with status and reach probes.
- Stefan Zweig Digital contributes persons, roles, holders and provenance in an ontology aligned with Records in Contexts.
- Further cases with the same patterns are Luschan, M³GIM, Klawiter-Rescue and the Barbarossa regesta.

## State

- Version 0.1.0, built. All procedure documents exist as drafts written by an LLM agent from the reference cases. No person has validated the procedure.
- Text is licensed under CC BY 4.0, code under MIT.
- Every entry an LLM agent produces is a proposal until a person or a validated deterministic rule confirms it. Version 1.0 of a case requires acceptance by a named person with subject knowledge.
- The procedure has not yet been run by a fresh agent on a new case. That run is the test of this template.

## Open

- The repository name. The template is to be called `findbuch`. That name is in use for the Styrian case, so this working copy is called `findbuch-template` until the case repository is renamed.
- Where the template keeps the knowledge about its own development, since `knowledge/` is reserved for the case of the person who uses it.
- `procedure/` extends the Promptotyping convention, which so far places procedures in the action layer. Whether the convention adopts the folder is undecided.
- The graph model. `procedure/graph.md` describes what the two reference cases do today. A shared model worked out from the questions both cases must answer is still to be designed.
