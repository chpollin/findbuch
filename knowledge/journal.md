---
title: Journal
project:
  name: Findbuch
  repository: findbuch-template
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: active
created: 2026-12-05
updated: 2026-12-05
language: en
version: "0.1.0"
generated-with: Claude Code (Claude Opus 5.5)
template:
  name: Journal template
  version: "0.7"
  url: https://dhcraft.org/Promptotyping/templates/journal.md
related: [INDEX, project, specification, model]
---
# Journal

This journal records what is open in the template and how it reached its state. A case keeps its own journal in `knowledge/case/journal.md`.

## Open

- No person with archival or library subject knowledge has reviewed the scenarios, the competency questions, the model or the procedure.
- A reconciliation records candidates for a local node of one case. How local nodes of different cases are brought together is not modelled.
- The closed shape of a record does not list `fb:basedOn`, so a record cannot name the readings it rests on, although `fb:basedOn` has the domain claim and a record is a claim. Decide whether records may rest on readings.
- The JSON-LD context does not coerce `fb:earliest`, `fb:latest` and `fb:decidedOn`, so a plain string in JSON-LD fails the shapes. It has no prefix for case identifiers, and it coerces `fb:searchedFor` to an IRI, so a search term given as text would be read as an address. Decide whether the context should carry these.
- The value lists carry no `skos:definition`, only labels and in part scope notes, so the model documents can quote scope notes and labels but no definition of a list.

## Entries

### 2026-12-05 Template as a Promptotyping project

- Trigger: the researcher decided that the template itself be a Promptotyping project whose knowledge documents carry its function. The procedure, the model documents, a worked example and empty case stubs had stood in separate top folders.
- Decided: `knowledge/` holds all knowledge of the template and, in `knowledge/case/`, of a case. The glossary and the scenarios became one explanation per pattern with a JSON-LD snippet, the worked example became the test fixture, and the procedure prescribes no working format. The invented duke was renamed Mustermund, since the earlier name could be read as a historical person.
- Rejected: a worked example for case agents, by decision of the researcher. The complete dataset stays as test material, which case agents do not read.
- Changed: `model/`, `knowledge/`, `tests/fixtures/`, `tests/check_snippets.py`, `tests/check_definitions.py`, `tests/check_links.py`, README, SETUP, AGENTS.
- Evidence: `tests/check_example.py`, `check_questions.py`, `check_context.py`, `check_snippets.py`, `check_definitions.py` and `check_links.py` pass. A probe with broken snippets showed that the snippet check rejects a plain-string date, a value from the wrong list, a record without place of evidence, a record naming a reading and an unknown fixture node.

### 2026-12-05 Model draft 0.5 and procedure aligned with the model

- Found: an independent review of draft 0.4 probed the shapes with wrong datasets that passed and correct ones that were rejected.
- Changed: the record became the captured layer with a closed shape, the derived claims point to it, the reading was added as the trace behind a proposal, and the procedure was rewritten for the two layers. [CHANGELOG.md](../CHANGELOG.md) lists the changes.
- Evidence: the planted errors and correct variations of the review are part of `tests/check_example.py`.
