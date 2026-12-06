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
updated: 2026-12-06
language: en
version: "0.2.0"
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
- Candidate scenario from the Charlemagne case, not yet modelled: a case records how stable a reading is across repeated runs (a single run, runs that agree, runs that differ). This differs from the outcome, which is read from the answer of one reading, and the model has no term for it.
- The alignment with established vocabularies rests on an audit that read the specifications through extraction and in part, and no person with knowledge of these vocabularies has checked it. No export into them exists.

## Entries

### 2026-12-06 Gaps found by a trial run of the setup

- Trigger: a fresh agent carried an invented case through `SETUP.md` to a validated graph and had to guess at snapshot membership, nodes shown only in the test data, procedure entries outside the model, the place of the case lists, the JSON-LD context and several points of survey and reach.
- Decided: the register holds no `findbuch:inSnapshot`, and the build creates the snapshot node from the manifest checksum and adds the membership. The case lists are written once, as SKOS in `register/case-lists.ttl`, and `knowledge/case/data.md` describes and links them. The entries the procedure adds stay outside the graph, each in a named place, and none needed a model term. The context declares `schema:` and `rdfs:`, a context path resolves against the file that names it, and builds are compared in sorted form. Acquisitions lie in `register/acquisitions/` from download on, days are UTC days, and the prompt checksum hashes the brief as received. No worked example case was added, as the researcher decided earlier.
- Changed: `model/findbuch.context.jsonld`, the model documents with snippets for source, LLM agent, person, rule run and snapshot, the procedure documents case-files, freeze, graph, checks, scope, sources, survey and overview, the index with a summary of the convention, `tests/README.md` and the docstring of `tests/check_snippets.py`.

### 2026-12-05 Model draft 0.6

- Trigger: the researcher decided on one namespace, reuse by alignment, an outcome for readings and Turtle for explanation, and asked for the defects listed under Open to be fixed.
- Decided: core, extensions and value lists share the namespace `findbuch:`. A value list is named by its stem followed by List and a value by the stem, a hyphen and its name, while classes and properties carry neither, so no two kinds share a name. The shapes keep `fbs:` at an address outside the vocabulary namespace, and the extensions use the prefixes node of the core shapes and add nothing to it. A case keeps data and lists in one case namespace, `musterland:` in the tests. Reuse runs by alignment, with subclass axioms to PROV-O where they hold and `rdfs:seeAlso` elsewhere, since `skos:closeMatch` would have made the classes concepts. `findbuch:producedBy` is no longer a sub-property of `prov:wasAttributedTo`, since it also serves readings, which are activities. A reading may read any claim and give an outcome from a closed list of three values, and a record may rest on readings. Local nodes are typed with a class of schema.org or as `skos:Concept` and labelled, with no class of the model. The context leaves the bounds of a dating and the date of a decision uncoerced, since each allows two datatypes, and a case writes them as typed values. `findbuch:searchedFor` names a node, and search words go into `findbuch:query`. Every value list carries a definition, and so does every value whose label alone does not say what it means. The model documents explain the model in Turtle, and JSON-LD appears once, in the case files.
- Changed: `model/`, `tests/`, the model documents, `knowledge/model-alignment.md` (new), the specification with FR-24, FR-25 and US-19, the case files, project, index and CHANGELOG.
- Evidence: `tests/check_example.py`, `check_questions.py`, `check_context.py`, `check_snippets.py`, `check_definitions.py` and `check_links.py` pass. New planted errors and accepted variations cover the outcome, readings of claims, records resting on readings, local nodes and search terms.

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
