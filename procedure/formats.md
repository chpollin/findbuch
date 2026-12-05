---
title: Formats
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
# Formats

The procedure writes its working data into the files below. Every step refers to them by name, and an agent that writes one of these files keeps its columns exactly. The model terms used in the column descriptions are defined in [schema/glossary.md](../schema/glossary.md), and the mapping of the columns to the classes and properties of the model is written by the case into `knowledge/data.md` when it builds the graph, as [Graph](graph.md) describes.

## Layout of a case

```text
knowledge/                 what holds in the case (project, specification, data, journal, INDEX)
knowledge/sources/         one profile per source, <source_id>.md, from the template source-profile.md
register/                  the working register, written by the survey and derive roles
register/raw/              raw answers of LLM readings, one file per claim
snapshots/<snapshot_id>/   frozen states of register/, each with manifest.csv
checks/                    the case catalogue and the record of check runs
release/                   one grant per audience
scripts/                   the code of the case for selection, derivation, build and checks, with its tests
build/                     the graph and the views, regenerated from a snapshot and never edited
```

A case whose register holds restricted material or personal data of living persons keeps the repository private, or keeps `register/` and `snapshots/` outside it and records their path in `knowledge/data.md`. `build/` is regenerated and is not committed.

## Conventions for every file

- CSV with a header row, UTF-8, line feed as line ending, quoting as in RFC 4180.
- An empty cell means that there is no value. An empty cell never means "not checked" or "nothing found", which are recorded in `empty-results.csv`.
- Several values in one cell are separated by ` | ` (space, vertical bar, space).
- Dates are ISO 8601 (`2026-12-05`), times are UTC (`2026-12-05T10:30Z`).
- Identifiers are case-local and never reused. A source has a short slug (`cat-a`). A record has the slug of its source and a running number (`cat-a-0001`). Claims, rules, producers, decisions and notes use a prefix for their kind (`q-`, `d-`, `st-`, `rec-`, `link-`, `rule-`, `prod-`, `dec-`, `note-`).
- Status is one of `proposal`, `confirmed`, `doubted`, `rejected`. Every row an LLM agent writes is a `proposal`. A row a rule run writes is `confirmed` only when every rule the run applied is confirmed, and never for a statement whose link rests on a name match. Every other change of status is a decision of a person in `decisions.csv`, as [Human decisions](human.md) describes.
- Each file has exactly one role that writes it. The other roles read it and send corrections as data notes.

## Producers

`register/producers.csv`. Each session appends its own row before it writes anything else and changes no other row. The role that records a person's first decision adds the person, and the role that runs a rule adds the rule run. One row per agent session, per person and per rule run.

- `producer_id`
- `kind`, one of `llm-agent`, `person`, `rule-run`
- `model`, the exact model identifier of an LLM agent, as the harness reports it
- `prompt_checksum`, SHA-256 of the brief or prompt the agent session started from, for an LLM agent
- `role`, the role and institution of a person, without a name unless the person asks to be named
- `rules`, the `rule_id`s a rule run applied
- `session_role`, the role in the case, one of `survey`, `derive`, `check`, `build`, `stranger`, or empty for a person

## Rules

`register/rules.csv`, written by the role that applies the rule.

- `rule_id`
- `kind`, `selection` for a rule that selects records from a source, `derivation` for a rule that produces claims
- `text`, the rule in one sentence
- `code`, the path of the script or the exact query that implements it
- `producer_id`, who wrote the rule
- `status`

## Records

`register/records.csv`, the captured layer, written only by the survey role. One row per metadata entry, as the source gives it.

- `record_id`
- `source_id`, the profile in `knowledge/sources/`
- `wording`, the full text of the entry, unchanged
- `title`, `description`, `identifier`, `extent`, `date`, `holder`, the fields of the entry as worded, each copied unchanged and left empty where the entry has no such field
- `within`, the `record_id` of the record under which the same source places this one
- `level`, the level of description as the source gives it, from the case's list of levels (holdings extension)
- `object_kind`, `transmission`, `access`, filled only where the source itself classifies, from the lists in [schema/glossary.md](../schema/glossary.md) and the case's own lists
- `selection`, `selected` when the selection rule selected the entry, `candidate` when the survey captured it for a judgement although the rule did not select it
- `rule_id`, the selection rule
- `locator`, the place of evidence, such as section, page, anchor, record number or field, with printed and file pagination kept apart
- `address`, the stable address of the entry or the page
- `read_on`, the date the agent read the place of evidence
- `file_checksum`, SHA-256 of the downloaded file the entry was read from, where there is one
- `note`, an internal note of the survey, such as why a candidate was captured, which no release carries
- `producer_id`
- `status`

## Empty results

`register/empty-results.csv`, written by the survey role.

- `empty_id`, `source_id`
- `case`, one of `not-checked`, `no-result`, `absence-stated`
- `searched_for`, the person, subject, holding or object kind
- `query`, the query or route as it was put to the source, required for `no-result`
- `outcome`, for a route that refused or failed, such as a bot check, in words
- `locator`, required for `absence-stated`
- `read_on`, `producer_id`, `status`

## Reach and probe

`register/reach.csv`, written by the survey role. One row per selection, meaning per pair of source and selection rule.

- `reach_id`, `source_id`, `rule_id`
- `section`, the part of the source the row covers when the survey accounts for a section position by position, otherwise empty
- `counting_unit`, the unit of the population as the source defines it
- `population_state`, `measured` or `not-measured`
- `population`, the measured size, or the reason it was not measured
- `population_route`, the request or file that yields the population
- `selected`, the number of entries the rule selected
- `known_expected`, `known_found`, from the check against `known-items.csv`
- `probe_state`, one of `misses-found`, `none-found`, `not-checked`
- `probe_basis`, the second route of the probe and its size, required for `none-found`
- `read_on`, `input_checksum`, `producer_id`, `status`

`register/probe.csv` lists what a probe found, one row per miss or false hit.

- `probe_row_id`, `reach_id`
- `found`, `miss` for an entry the rule did not select and should have, `false-hit` for one it selected wrongly
- `source_identifier`, `label`, the entry as the source gives them
- `reason_kind`, from a list the case keeps in `knowledge/data.md`, such as name form without the controlled term, another person of the same name, place or object named after the subject
- `evidence`, the locator or query that shows it
- `producer_id`, `status`

## Known items

`register/known-items.csv`, proposed by the survey role, adopted row by row by the researcher.

- `known_id`, `source_id`, `source_identifier`, `label`
- `expected`, `found` or `not-found` under the current selection rule
- `basis`, why the item is known, such as a citation in research literature or a holding the researcher has seen
- `producer_id`, `status`

## Derived claims

The derived layer, written only by the derive role, one file per kind of claim. Every file has these common columns.

- `claim_id`
- `record_id`, the record the claim was read from
- `from_field`, the column of `records.csv` the claim was read from, such as `extent` or `date`
- `wording`, the exact span of that field, unchanged
- `asserted_by`, `source` when the source states it, `survey` when the case concluded, counted or matched it
- `asserting_party`, who within the source asserts it, such as cataloguer or editor, from the case's list
- `locator`, required when `asserted_by` is `source` and the place differs from the record's
- `rule_id`, the derivation rule, where a rule produced the claim
- `producer_id`, `status`

The kinds add these columns.

- `quantities.csv` adds `value` (as a number, the source's form stays in `wording`), `counting_unit` and `precision` (`exact`, `approximate`, `at-least`).
- `datings.csv` adds `earliest` and `latest`, each a year or a date.
- `states.csv` (holdings extension) adds `depth`, the deepest level down to which the source describes the holding of `record_id`, `coverage` (`complete`, `selection`, `not-stated`) and `coverage_words`, what the source records of the holding when it records a selection.
- `statements.csv` (relations extension) adds `entity_id`, `meaning` (one value, or several candidates when `meaning_decided` is `no`), `meaning_decided`, `evidence_type` and `link_control` (`authority`, `source-term`, `name-match`).
- `reconciliations.csv` adds `entity_id`, `candidates` (the addresses of authority entries) and `decided` (`yes` when exactly one candidate is the match).
- `links.csv` replaces `record_id` by `records`, two or more record ids, and adds `kind` (`same-item`, `same-text`, `same-unit`, `copy-of`) and `item_id`, filled only for a same-item claim a person has confirmed.
- `representations.csv` adds `form`, `content_kind`, `portion` (how much of what the record describes it shows), `address`, `provider` and `rights` (the licence as stated, or `not-stated`).

`register/entities.csv` lists the local persons, bodies, places and subjects that statements and reconciliations point to, with `entity_id`, `kind` and `label`. It holds no facts about them.

## Decisions

`register/decisions.csv`. The agent writes a row only to record what a person decided, in the person's words.

- `decision_id`
- `target_id`, the claim, record or rule decided on
- `verdict`, `confirmed`, `doubted`, `rejected` or `proposal`
- `answer`, what the person decided, in their words
- `purpose`, what the decision was taken for, where the person stated it
- `decided_on`, `producer_id` (a person)

The status of the target is the verdict of the latest decision by a person. The build checks that every `status` column agrees with it.

## Data notes

`register/notes.csv`. Every role writes here what it finds wrong in a file it does not own and what it cannot resolve from the sources, such as a position of a section that matches no record. The owning role resolves it.

- `note_id`, `target_id`, `observation`, `evidence`
- `raised_by`, `raised_on`
- `resolution`, what the owning role changed or why it changed nothing, and `resolved_on`

An agent that doubts a claim writes a data note. Setting the status `doubted` is a decision of a person.

## Manifest

`snapshots/<snapshot_id>/manifest.csv`, written by the build role when it freezes. The snapshot id is the UTC time of freezing, such as `2026-12-05T1030Z`.

- `path`, relative to the snapshot folder
- `bytes`
- `sha256`

The SHA-256 of `manifest.csv` itself is recorded outside the snapshot, in the list of snapshots in `knowledge/data.md`.

## Grant

`release/<audience>.csv`, prepared by the build role as proposals and accepted by the researcher row by row. Nothing is delivered to an audience without a row.

- `target`, a `record_id`, a column name of a register file, or a kind of claim such as `quantities`
- `scope`, one of `record`, `field`, `claim-kind`
- `purposes`, one or more of `display`, `search`, `facets`, `statistics`
- `decision_id`, the decision of the researcher that granted the row
- `note`, why the row is granted or what it leaves out

## Case catalogue

`checks/case-catalogue.csv`, written by the check role from the competency questions in `knowledge/specification.md`.

- `case_id`
- `story_id`, the user story in `knowledge/specification.md`
- `question`, the competency question with its concrete parameter, such as one person, holding, period or institution
- `expected`, the record or claim ids the answer must contain
- `expected_answer`, the answer in words
- `locator`, the places of evidence that support the expected answer
- `expected_by`, the producer of the expectation
- `status`

## Check runs

`checks/runs.csv`, written by the role that runs the check.

- `run_id`, `run_at`
- `kind`, one of `verification`, `agentic-review`, `scholarly-validation`, `stranger-use`
- `case_id`, where the run checks a case of the catalogue
- `snapshot`, the manifest checksum the run read
- `build_checksum`, the checksum of the artefact it ran on
- `result`, one of `pass`, `fail`, `blocked`, `not-run`
- `missing`, `additional`, `duplicate`, the identifiers by which the found set differs from the expected set
- `producer_id`, `note`
