---
title: Case files
project:
  name: Findbuch
  repository: findbuch-template
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-05
updated: 2026-12-05
language: en
version: "0.1.0"
generated-with: Claude Code (Claude Opus 5.5)
related: [overview, ../model, ../model-holdings, ../model-relations]
---
# Case files

This document says where a case writes, what each kind of entry holds and who writes it. The fields of every entry the model knows are those of its class in [model.md](../model.md), [model-holdings.md](../model-holdings.md) and [model-relations.md](../model-relations.md), and this document names only what the procedure adds.

## Where the case lives

```text
knowledge/case/              the knowledge of the case, created in the first session
knowledge/case/sources/      one profile per source, <source_id>.md
register/                    the working data, written by the survey and derive roles
register/raw/                unparsed output of LLM readings, where it is kept as a file
snapshots/<snapshot_id>/     frozen states of register/, each with its manifest
checks/                      the case catalogue and the record of check runs
release/                     one grant per audience
scripts/                     the code of the case for selection, derivation, build and checks, with its tests
build/                       the graph and the views, regenerated from a snapshot and never edited
```

A case whose register holds restricted material or personal data of living persons keeps the repository private, or keeps `register/` and `snapshots/` outside it and records their path in `knowledge/case/data.md`. `build/` is not committed. The agent never reads `tests/fixtures/`, which holds the template's test data and no example to copy.

## Knowledge documents of the case

The agent creates these documents in the first session, with the sections listed, and fills them as the steps proceed. Each follows the [convention](../INDEX.md#convention) with `status: draft` until the researcher accepts it.

- `project.md`, the charter from [Scope](scope.md), with the sections Subject and purpose, Kind of case and extensions, Scope rule (the rule, the five tested entries with their places of evidence and results, the entries it leaves open, what is out of scope on purpose), Routes of custody, Levels, object kinds and counting units, Rights and restrictions, Persons and roles (by role, and which session takes which role), Acceptance (date and words of the researcher).
- `specification.md`, with the sections User stories and competency questions (each with a stable id such as US-01, and whether a question of the model's [specification](../specification.md) answers it), Decisions on scope and rules (dated, each with its decision), Patterns the model does not cover (as [Overview](overview.md#when-a-source-shows-a-pattern-the-model-does-not-cover) describes).
- `data.md`, with the sections Working format and location, Fixed numbers of the survey (how many statements of each profile are re-checked and how many entries read in full), Case lists (one per list the case supplies or extends, each value with identifier, definition, one worked record and the decision that adopted it), Mapping to the model (for a table format), Base address, Snapshots (id, manifest checksum, date, reason, and the projections built from it with audience, grant version and output checksum).
- `sources/<source_id>.md`, one profile per source, with the sections [Sources](sources.md#profile-every-source) gives.
- `journal.md`, with `## Open` first and dated entries below, as the [convention](../INDEX.md#convention) prescribes. A place where the procedure did not fit the case is an entry of its own, so that the template can learn from it.

## Choosing the working format

The case chooses how the register is written and records the choice in `knowledge/case/data.md`. Tables, one file per kind of entry, are easy for people to read and correct, and need a mapping to the model and a build that converts them. JSON-LD files with the shared context `model/findbuch.context.jsonld` are in the terms of the model from the start and validate against the shapes directly, and are harder to review by hand. Text files of the register use UTF-8 and line feed as line ending, since the snapshot checksums depend on it.

## What each kind of entry holds

These rules hold for every entry, whatever the format.

- A missing value is left empty and means only that there is no value. Not checked and nothing found are empty results.
- Identifiers are local to the case and never reused. A source has a short slug, a record the slug of its source and a running number, and the other entries a prefix for their kind.
- Dates follow ISO 8601, and times are given in UTC.
- The status is proposal, confirmed, doubted or rejected. Every entry an LLM agent writes is a proposal. A rule run writes confirmed only when every rule it applied is confirmed, and never for a statement whose link rests on a name match. Every other change of status is a decision of a person.

The entries of the model carry the fields of their class. The procedure adds these.

- Producer. The role of the session in the case (survey, derive, check, build or stranger), and for a rule run the rules it applied.
- Rule. Whether it selects records or produces claims, and the path of the code or the exact query that implements it.
- Record. An internal note of the survey, such as why a candidate was captured, which no release carries.
- Reach. The section of the source it covers, the request or file that yields the population, the input checksum, the probe state (misses found, none found, not checked) and, for none found, the second route and its size.
- Probe finding. The reach, whether it is a miss or a false hit, the entry as the source identifies and labels it, the kind of reason from the case's list, the evidence, producer and status.
- Known item. The source, the entry as the source identifies and labels it, the result expected under the current selection rule, why it is known, producer and status.
- Entity. A local person, body, place or subject that statements and reconciliations point to, with its kind and a label and no facts about it.
- Data note. The entry it concerns, the observation, its evidence, who raised it and when, and the resolution with its date.
- Manifest. Path, byte count and SHA-256 of every file of a snapshot.
- Grant. What it admits (a record, a field or a kind of claim), the purposes it may serve (display, search, facets, statistics), the decision that granted it and a note on what it leaves out.
- Case catalogue entry. The user story, the competency question with its concrete parameter, the expected record or claim ids, the expected answer in words, the places of evidence that support it, who set the expectation, and status.
- Check run. Its time and kind (verification, agentic review, scholarly validation, stranger use), the case catalogue entry it checks, the snapshot and build checksums it ran on, its result (pass, fail, blocked, not run), the ids missing, additional and duplicate against the expected set, producer and note.

## Who writes what

Each kind of entry has exactly one role that writes it. The other roles read it and send corrections as data notes, and the owning role resolves them.

- Each session writes its own producer entry before anything else and changes no other. The role that records a person's first decision adds the person, and the role that runs a rule adds the rule run and the rule.
- The survey role writes records, places of evidence, empty results, reaches, probe findings and known items, and the researcher adopts known items one by one.
- The derive role writes the derived claims, readings and entities.
- The check role writes data notes, the case catalogue and the check runs.
- The build role writes snapshots, manifests, the build and the grant proposals, which the researcher accepts entry by entry.
- Any role records a decision, and only in the words of the person who took it.
