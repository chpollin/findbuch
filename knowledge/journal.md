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
- Candidate scenario, not modelled: how completely one source describes a holding. Draft 0.8 records how deep it goes as the deepest level of a reach, and the completeness goes into `skos:editorialNote` and cannot be filtered. It returns when a case needs it.
- Candidate scenario from the regional register, not modelled: a date the source queries with a question mark. Draft 0.8 models only the date the source marks as inferred.
- The two reference cases migrate to draft 0.8 in their own repositories, with the renames of the CHANGELOG, the status computed from decisions, the levels mapped to the closed list, access statements in `dcterms:accessRights`, further columns as fields of the case, links of the kind same thing and part of in place of same unit and of placement across sources, and the reach without `findbuch:query`.
- The definitions of record, claim, reading, dating, `findbuch:assertedBy`, the role holder with its inheritance and the level file are agent drafts and wait for the researcher. LLM agent and rule program stand as `prov:SoftwareAgent` although each names a configuration and not one run.
- The alignment beyond PROV-O and the SKOS documentation properties rests on audits that read the specifications through extraction and in part, and no person with knowledge of these vocabularies has checked it. No export into them exists.

## Entries

### 2026-12-06 Model draft 0.8

- Trigger: the researcher decided a list of changes from a terminology and evidence pass over draft 0.7 and from the build of the regional case over its whole register, among them five renames, so that the reference cases migrate once.
- Decided: the status is a function of the decisions, checked by four SPARQL conditions, and neither a connection resting on a name match nor an open connection or reconciliation is ever confirmed by rule. The second exclusion was found by the test run, since a confirmed rule would otherwise have demanded a confirmed status that the connection shape forbids for an entry with several roles. A graph describes one snapshot with `dcterms:created`, and `findbuch:inSnapshot` is gone. One `findbuch:checksum` serves snapshot, LLM agent and rule program. The rule run became a rule program per version, the LLM agent names its LLM, `findbuch:producedBy` is a sub-property of `prov:wasAttributedTo`, a reading is an entity, and a place of evidence is a `prov:Location` without `prov:atLocation`, since that property locates the entity itself. `findbuch:within` stays in one source, and a link of the kind part of names the whole across sources, while same thing replaces same object and same unit. Transmission, access and the rights list are removed, and `dcterms:accessRights` keeps an access statement in the words of the source. A case declares further fields as sub-properties of `findbuch:field`, and the record shape admits only those declared directly, since the shapes run without inference. The level list is closed and gains the group of holdings, the unit level became the file. Statement became connection with role, basis and control of identity, and the core names five roles, of which the holder passes down a holding. The empty result became the gap, with a whole-source gap not checked standing in for the reach of a placeholder source. A reach names the record of its section and the deepest level, and reading in full is a rule. A dating may be inferred, on a dating only. Shelf metres are a core unit. The definitions of record, claim, reading, dating and `findbuch:assertedBy` say what each excludes. The required LLM name and day of reading stay, and a register surveyed before the model existed keeps them as lasting gaps.
- Rejected: a series level beside the part, since a part already covers a series and no real case needed both. `findbuch:query` on a reach, since a rule now says how a source was read.
- Changed: `model/`, the fixture and all six checks, the model documents, the alignment, which now separates checked from unchecked correspondences, the specification, the procedure documents, README, project, index, SETUP and CHANGELOG.
- Evidence: the six checks pass, with every planted error caught at its node, every accepted variation conforming, every term used and every competency question answered, and ruff check and format pass.

### 2026-12-06 Model draft 0.7

- Trigger: the researcher decided to revise the model from evidence. A sample of real entries of the regional case and the export of the Charlemagne case were counted against draft 0.6, a profile of the whole regional register followed, and RiC-O 1.1 and the definition of EDM were read in part. Aim: easy to use, not overloaded, reuse where a definition truly fits.
- Found: no real case used the item, the known items, the provider, the purpose of a decision, the intermediate node of a statement, the selection in words, the state of the population or the state of description. Both real cases give their entries as fields and no running entry text. Real data need hierarchies and evidence across sources, a quantity for a part of a holding, the qualifier at most, a dating of something other than the described thing, and a way to say once per source that a kind of thing was not checked. Most real extent statements carry no qualifier. The register states the kind of a source nowhere and keeps finer selection states.
- Decided: the terms nobody used are removed. SameItem, SameText, SameUnit and CopyOf are one class `findbuch:Link` with the closed list `findbuch:linkKindList`. A link of a kind other than copy may name more than two records, so a letter in three sources needs one link. The state of description is an open scenario. Holdings and relations are folded into one vocabulary file and one shapes file, grouped into a core and building blocks. `findbuch:within` is a sub-property of `dcterms:isPartOf` and `findbuch:decidedOn` of `dcterms:created`. Records and claims take `skos:note`, records `rdfs:seeAlso`. `findbuch:within` and the evidence of a derived claim may cross sources. `findbuch:wording` is renamed `findbuch:quote`, optional on a record and required on a claim that names its field. A record is no claim, since the agreed definition of a claim excludes copying an entry, and its closed shape forbids `findbuch:assertedBy`. `findbuch:refersTo` says in words what the number of a quantity or the bounds of a dating refer to. Precision is optional, may stand on a dating and gains the value at most. An empty result may name a value of a list as what was searched for and a single record. `findbuch:sourceKind` is optional and the selection state an open list. Record follows the proxy reading, and no axiom to RiC-O is stated. The ontology header carries title, description, licence, version and dates, and every term carries label, definition and `rdfs:isDefinedBy`.
- Changed: `model/`, with `holdings.ttl` and `relations.ttl` folded into `core.ttl` and `core-shapes.ttl`, the context, the fixture, all six checks, the model documents, with `model-holdings.md` and `model-relations.md` merged into `model.md`, the alignment with sections on RiC-O 1.1 and EDM, the specification, the procedure, README, project, index and CHANGELOG.
- Evidence: the six checks pass, and the checks now fail on a term without label, definition or `rdfs:isDefinedBy`, on a term no data use and on a term no question or user story names.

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
