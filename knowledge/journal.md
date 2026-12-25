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
updated: 2026-12-25
language: en
version: "0.2.6"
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

- Recommendation of the independent evaluation of draft 0.9.1, for the researcher to decide: keep the model frozen at 0.9.1 until a case has a search view on the graph and a person has decided on a sample of its entries, which would give the first measured rate of capture errors.
- A reconciliation records candidates for a local node of one case. How local nodes of different cases are brought together is not modelled.
- Candidate scenario for a later draft, reach. A reach holds several things at once, the coverage of the survey, the depth to which the source describes, entry counts the source states and in one reference case the state of evaluation as a note, and both reference cases stretched it, with frequencies of chants in an index and with counts of a holding's entries without a total. A later draft could separate what the survey took from what the source states about itself.
- Candidate scenario for a later draft, times. The shapes test the written form of a time, UTC with Z, and compare times as strings, which forces every consumer to switch off literal normalisation in rdflib. A comparison by value would remove that.
- Candidate scenario for a later draft, properties whose meaning depends on the class. `findbuch:refersTo`, `findbuch:ofRecord`, `findbuch:checksum` and `findbuch:byRule` mean different things on different classes, and most corrections of the last drafts lay there.
- Candidate scenario for a later draft, reference code for search. The template ships a projection build and a viewer but no search on the graph, which every case still writes anew. Neither reference case has yet run the code in `tools/` on its own data.
- Review the work page on an authorised projection. The earlier prototypes remain as inactive test material.
- The list of parties on the work page waits for the researcher's look. A fresh reader who saw only its screenshots named every party with its sources and identity state as `questions.py` computes them, and guessed at what graphite against ink, the black label, „nur Name“, a struck gap and „laut Quelle“ mean, which on the page only the tooltips and the keys of the work bar explain. In the stress case a party in nearly a hundred sources gives a long run of numbers per holder whose sources only the tooltips name. Labels of records in sources that are not withheld can still name a withheld party, since the build does not rewrite them.
- Dry run of the projection build on the museums case, 11 December 2026, kept local. The build ran, and it showed these gaps in the template. The holder is assigned per source, so a source with many holders falls into one group of several holders and the work page cannot be split by institution. A reach of zero entries out of zero is projected as complete. Search narrows the visible list but the browser still builds all rows. The projection has no place for fields of a case such as sector or region. Part labels are long, English and carry code identifiers. In the museums repository the graph gives institutions neither links to their records nor coordinates.
- Publication of the viewer and presentation rights for real cases remain separate decisions. The default build contains no case.
- Translation gaps in fixture labels concern the test corpus only.
- Candidate scenario for a later draft, completeness. Completeness as users ask for it in US-08 is not modelled. The model records how deep a source describes a holding as the deepest level of a reach, and how completely it describes the holding goes into `skos:note` and cannot be filtered.
- To weigh by the researcher: a core field for the shelfmark as the source gives it, which the fixture keeps as a field of the case; a core role author beside the roles of letters, which the fixture keeps as a case role; the order of records under one parent, which the model does not record.
- To decide by the maintainer, listed in [model-method.md](model-method.md#versions-and-publication): the creator as an address.
- The projection build `tools/build_projection.py` labels concepts with the preferred label and does not yet use the short labels the model now gives for interfaces, so the viewer still shows the long words. Adopting them changes the projection of the fixture and its expected file in `viewer/public/cases/`.
- The German definitions and scope notes and the short labels of 11 December 2026 were written by an agent and wait for the researcher's reading. A check against RNAB, the German ISAD(G), the GND documentation and the terminology of the Archivschule Marburg on 11 December 2026 found Bestandsbildner, Verwahrer, Sachbegriff and Abgleich in established use, and Fehlanzeige, Mensch, Arbeitsanweisung and fraglich in none of these sources and in conflict with none.
- The two reference cases migrate to draft 0.9.1 in their own repositories, with the namespace `https://chpollin.github.io/findbuch#` in place of the placeholder address under example.org and the renames and rule changes of the CHANGELOG for drafts 0.8.5 and 0.9, among them the status confirmed by rule, one role per connection and one candidate per reconciliation, holder connections inherited from the nearest record, counts of entries and hits on reaches, decisions as UTC times with Z, licences as addresses and rights in words, and their tests reading the model from a pinned state.
- The interface plan still describes the landscape in its sections from candidate views to technique, and a note at its head marks them as superseded where the work page differs. Rewriting those sections for the work page, or reducing the plan to users, data and tasks, is open.
- Fields of the viewer contract that only the landscape used, the holder counts and places and the search fields, are no longer read by the viewer. The contract keeps them for other views. Whether they stay is open, and `noHolderStatement` and `unplaced` are not shown anywhere although the contract says the viewer names them.
- The viewer calls every reach and gap row a source part (Quellenteil), also a gap about a person such as Anna Beispiel, which is not a part of the source. Whether the word stays is a decision of the researcher.
- The status word of a record in the detail has no tooltip, although the design document asks for the model's definition where it is short enough, and `breakTip` in `viewer/src/labels.ts` is unused.

## Entries

### 2026-12-25 One place for personas, epics and stories

- Trigger: the operator ordered that every specification holds epics and user stories that start from research questions.
- Changed: the [specification](specification.md#epics-and-user-stories) now holds the personas and epics that stood only in the [interface plan](interface-plan.md#epics-and-user-stories). The plan keeps a table that says where each of its stories went, with the conditions on the marks. US-01 to US-23 keep their identifiers, wording and queries and gain acceptance criterion, status, comparison with the work page and derivation. US-24 and US-25 come from the plan and have no query.
- Found: the page shows no quantities, links, representations, readings or rules, so the stories on things across sources and on readings behind a claim are not met there, although the model answers their questions.
- Limits: every story is a proposal of an agent, and no person has confirmed one. The comparison read documents and code. The checks in `tests/`, among them `check_questions.py` and `check_links.py`, were not run after the change.

### 2026-12-22 Probe of the search a reader runs

- Trigger: the researcher decided to carry the check for omitted entries of the person case into the template if it proves useful in the regional case.
- Found: the template already probes the selection rule of each source. It had no probe for the later search. An agent ran five persons and five kinds of document, with forms fixed beforehand, through the local search of the regional case. Forms of names added almost nothing. A plural with umlaut was missed, and the hit list did not say where a holding was recorded only as a whole.
- Changed: [Explore](procedure/explore.md#probe-the-search-with-the-researchers-words) describes the probe, and [Pitfalls](procedure/pitfalls.md) names the failure. Model, viewer and tools are unchanged.
- Limits: ten subjects, one register, read by an agent and confirmed by no person. Terms and counts stay outside this public repository. The local search of the regional case has not been changed.

### 2026-12-22 German wording of record

The German definition of `findbuch:Record` now says „Er ist kein Archivgut“, because the check of 11 December found Unterlage in the singular only in a draft GND guide. „Bestandsteil“ stays the short label. An agent took both from a list of questions after the researcher had cleared in general what could safely be answered with yes. The researcher has not confirmed them one by one. The [changelog](../CHANGELOG.md) records the change.

### 2026-12-12 Search scope and exchange evidence

The [viewer](../viewer/README.md) already filters source parts. The template describes person searches separately from that filter. The [exchange test](procedure/release.md) checks a fixture and confers no release rights. The earlier museums plan now links to the later check of record scope.

### 2026-12-12 Distinguish a holding from its subset

In the museums case a holding and its subset with provenance information appeared under the same title. The [viewer projection](viewer-contract.md) now keeps the scope alongside the record label. A search can distinguish the two. The language switch keeps the search in memory within the same case. The overview states a uniform unreviewed total once. Neither an unreviewed count nor a field value confirms a historical attribution.

### 2026-12-12 Real cases in working views

The researcher ruled out invented data in working views, screenshots and presentations. The regular viewer opens with a local file chooser and refuses invented input. The [test workflow](../viewer/README.md) isolates the synthetic examples. The museums projection exposed two problems. A single status filled a large grid without distinguishing any parts, and the records of an entire aggregator could be mistaken for those of one institution. The work page groups that status, supports text search and identifies the scope of the record list. The local browser check opened a source by keyboard at desktop and phone widths. Institutional attribution still requires evidence in the graph.

### 2026-12-12 Independent CMIF schema check

The [offline check](../tests/README.md#optional-offline-cmif-schema-check) verified the invented fixture against the original v1.1.0 grammar and the XPath assertions of its companion rule file. Negative controls cover the missing header, each missing action, a dangling source reference, an empty date and the identifier warning. The model and grant remain unchanged.

### 2026-12-12 Synthetic correspondence export

- Trigger: test whether a Findbuch description can enter CorrespExplorer without turning a group of letters into a single communication.
- Changed: added a [local CMIF projection](procedure/release.md#synthetic-correspondence-export), an invented graph and a grant for this test alone. The model stays unchanged.
- Evidence: [check_cmif.py](../tests/check_cmif.py) checks the source path, record selection, handling of dates and byte stability under changes to withheld data. No real records or release decisions enter the test.

### 2026-12-11 German archival labels renamed

- Trigger: a check of the German labels of the model against RNAB, the German ISAD(G), the GND documentation and the terminology of the Archivschule Marburg, read at their sources.
- Found: RNAB names the level below a holding „Teil eines Bestands“ and reserves „Teilbestand“ for a holding with missing or scattered parts, while the German ISAD(G) uses Teilbestand for sub-fonds. In GND and RNAB „Ansetzung“ is the authorised form of a name, which the model expresses by an authority ID and not by the source's own controlled term.
- Decided: the researcher renamed the level to „Teil eines Bestands“, whose model definition includes series, with the agent's short label „Bestandsteil“ for interfaces, which the definitions check asks for above 18 characters, and the short label of the controlled term of the source to „Registerbegriff der Quelle“.
- Changed: model/core.ttl, design/labels.json, viewer/public/cases/musterland.json, CHANGELOG.md.
- Evidence: the twelve template checks and the viewer acceptance pass after regenerating labels and projection.

### 2026-12-11 Parties per source and the identity rule

- Trigger: the researcher decided on 11 December 2026 that a node counts as identified once one reconciliation is confirmed, and that contract 0.2 carries the parties of a case as entries the build derives and counts.
- Found: no shape and no competency question encoded the old rule of US-15, which lived only in the prose of the specification, the model document and the scope note of `findbuch:Reconciliation`.
- Decided: the build derives one of five identity states per local node and writes per source the records naming it, split by their most open state, with inclusive counts of open roles, name matches and role words, and the gap rows about it. A holder counts on its own connections only. A withheld party also loses the targets of its candidates, because an authority address names the person. Part 5 of the work page lists the parties with one cell per source, as a grid up to twelve sources and otherwise stacked and grouped by holder, with the short page word „nur Name“ for the model's Namensgleichheit so that it fits a column.
- Rejected: a network view of the parties, which the researcher set aside, and summing role counts, which overlap.
- Changed: `model/core.ttl`, model.md, specification.md, CHANGELOG.md, `tests/fixtures/viewer-extension.ttl`, `tools/build_projection.py`, `model/viewer.schema.json`, viewer-contract.md, `tests/check_projection.py`, `design-book/figures/questions.py`, `design-book/figures/d-arbeitsseite/make_stress.cjs`, `design/tokens.py`, `design/labels.json`, the viewer with `viewer/src/parties.ts`, design.md, `viewer/README.md`.
- Evidence: the new checks in `tests/check_projection.py` fail on a build without the withhold protection and on one that keeps a node with several live candidates open, `questions.py` exits 1 on a projection without parties, `npm run accept` fails 17 checks with the list of parties switched off and passes all checks with it, and all twelve template checks pass.

### 2026-12-11 Curation after the work page entered the viewer

- Trigger: the work page replaced the landscape in the viewer, and a fresh reviewer read the knowledge base against the code.
- Found: six documents still said the template ships no code for Release and Explore, the specification and the interface plan described the landscape, and the contract and comments named the floor of a holder and a search the viewer no longer has. Two faults in the code: a row of a withheld source kept the part label that names its records, and the detail called every dating that is not exact approximate, also one the source questions.
- Decided: rows of a withheld source are withheld with it, and the detail shows the model's short label fraglich for a dating the source questions. The literature of the figure variants was checked in full text, which narrowed the claims on log axes, on the magnitude encoding and on the dashboard workshop.
- Rejected: changing the kinds of not-knowing in `questions.py`, since partly taken and nothing taken have a known size and the viewer and the acceptance check count them the same way.
- Changed: `tools/build_projection.py`, `tests/check_projection.py`, `viewer/src/detail.ts`, `viewer/src/labels.ts`, README.md, SETUP.md, project.md, specification.md, viewer-contract.md, interface-plan.md, design.md, procedure/explore.md, procedure/release.md, procedure/overview.md.
- Evidence: the new check in `tests/check_projection.py` fails on the old build and passes on the new one, all twelve template checks pass, and `npm run accept` passes all its checks.

### 2026-12-11 The work page as the viewer's main view

- Trigger: the researcher's acceptance of the work page D as the main view of the viewer.
- Decided: the viewer carries the work page in its own TypeScript modules with the contract types and loads nothing from the design book. The landscape, its scene code and three.js left the viewer and stand in the Git history.
- Decided: the old table gives way to the work list. The detail stays, as a row directly below its source part, because it gives what the list cannot, the kinds and all holders of the source, the producer by name and version, who asserts the part, the deepest level and the records of the source.
- Decided: the address keeps case, holder, state, status, producer, source and language and adds the open part, and the view key is read and dropped. The search of the landscape was retired, since it was never in the address and the work page has no place for it.
- Decided: three weaknesses of D were fixed in the viewer. At 360 px the last line of a row reads „erzeugt von Mensch, bestätigt von …“, the head of the completeness column keys dot, wall and break once, and the doubted key is the inverse label with its word in place of a lone question mark.
- Changed: viewer/, design-book/figures/d-arbeitsseite/make_stress.cjs, .gitignore, knowledge/design.md, viewer/README.md.
- Evidence: typecheck, lint, the unit checks and the build pass. `npm run accept` passes on Musterland and the stress case in both languages and at both widths, covering the task answers, one bar cell and one list row per source part, dimming filters and Escape, keyboard paths, focus tooltips, the language switch, the detail at 360 px, the empty and error states and the absence of console errors. The density check passes in every state with the limits of D. A fresh reader answered all four task questions from screenshots as computed, and the axis key and the holder filter changed on its findings.

### 2026-12-11 Figure variants for the main view

- Trigger: the researcher found the landscape and the first figure variants unsuitable and asked for a critical review, a literature check and a work page in the manner of a dashboard.
- Decided: four task questions with answers computed by `design-book/figures/questions.py` serve as the acceptance case of every figure. Fresh readers answer them from screenshots only.
- Decided by the researcher: the work page D as the main view, with the rules in [design.md](design.md#work-page).
- Rejected: variants A, B and C, for the reasons in [design.md](design.md#figure-variants-for-the-main-view-11-december-2026), and a dashboard of equal-ranked tiles.
- Built: the work page D, revised twice on reader findings. The stress cases are generated by the script beside each figure and stay out of git.
- Changed: design-book/, knowledge/design.md, .gitignore.
- Evidence: in the third reader round all four task questions were answered as computed. The density check passes on Musterland and the stress case at 1280 and 360 px in both languages, and the interaction checks of the builder pass.

### 2026-12-11 German definitions and short labels for interfaces

- Trigger: the researcher decided on 11 December 2026 that the model becomes fully bilingual for interfaces.
- Decided: every English `skos:definition` and `skos:scopeNote` in `model/core.ttl` has a German one, written with the German labels of the model as terms. The English text is unchanged.
- Decided: the German text stands only in the model. The knowledge documents stay English and quote the English text, and the specification page shows both languages.
- Decided: a value whose preferred label in a language is longer than 18 characters has a short label, `skos:altLabel`, in that language, which an interface shows as the word for the term. A short label is unique among all labels of its language and never the word for a kind of local node. `findbuch:PersonProducer` has one as well, Human and Mensch, so that the producer kind never reads as the entity kind person.
- Decided: the definitions of `findbuch:gapKind-notChecked` say in plain words what `findbuch:refersTo` named, since interfaces show them as tooltips, and `findbuch:status-confirmedByRule` has the English short label rule-confirmed beside the German regelbestätigt.
- Rejected: a short label in both languages for every such value, since SKOS forbids a short label equal to the preferred label and some values are short in one language.
- Changed: model/core.ttl, model/README.md, tests/check_definitions.py, tests/check_spec.py, tests/README.md, tools/build_spec.py, knowledge/model.md, knowledge/model-method.md, knowledge/specification.md.
- Evidence: `tests/check_definitions.py` passes and fails when a German definition is removed, a short label repeats another term's label or the word person, a long label has no short label, or a short label is not shorter than its label. `tests/check_spec.py` passes on the page that now shows both languages.

### 2026-12-10 Viewer contract and first slice of the viewer

- Trigger: the interface plan, whose regime, cube, bridges and provenance questions the researcher decided on 10 December 2026.
- Decided: a projection JSON as the only input of the viewer, with its contract `findbuch-viewer/0.1` in `model/viewer.schema.json` and [viewer-contract.md](viewer-contract.md). The build derives holders by FR-27, the state of every reach and gap, the proof state with the latest decision of a person, the kinds of not-knowing and normalised search fields, and refuses a graph without computed statuses.
- Decided: the fixture extension `tests/fixtures/viewer-extension.ttl` adds places, a source with nothing taken, a source with several holders, a stated absence, a rejected search, a doubted reach, a person as producer and a dating confirmed by rule, so that every status, producer kind and kind of not-knowing occurs.
- Decided: the viewer in `viewer/` with Vite, TypeScript and bundled Three.js, the landscape with table and detail as first slice, status by texture, survey state by form and producer by glyph ([design.md](design.md)). The fragment keys of the regional Depot view still resolve. The viewer is not part of the Pages build.
- Rejected: full schema validation in the browser, since the build validates and the page checks contract version and keys only.
- Corrected after two fresh-reader tests: status marks that shared the square of the rule program, legend marks too alike, proof lines without verbs, a narrow layout widened by the legend, labels outside the figure.
- Changed: tools/build_projection.py, model/viewer.schema.json, tests/check_projection.py, tests/fixtures/viewer-extension.ttl, viewer/, knowledge/viewer-contract.md, knowledge/design.md, knowledge/interface-plan.md, tests/check_links.py, which now skips installed packages.
- Evidence: `tests/check_projection.py` passes and fails when a projected state is changed. `npm run accept` compares the scene and table with the projection, 508 of 508 checks, and fails when a slot form is swapped. The density check passes at both widths for the landscape, the detail, the table, and the table with detail.

### 2026-12-09 Reference code for downloads under fixed rules

- Trigger: a case over all museums of a country was planned, and a reading of the regional case found that its downloads ran by hand, without a pause, without reading robots.txt and once under a browser name.
- Decided: one script, `tools/acquire_source.py`, through which every download of a case goes, with rules that no command line option switches off. A refused, redirected or failing robots.txt closes the host, which is stricter than RFC 9309. The pause counts from the end of a response and holds across runs. The crawl delay is read by the script itself, since `urllib.robotparser` drops a value with a fraction without a word.
- Rejected: following redirects, since the target was neither profiled nor checked against its robots.txt. Reading the allowed number of requests from the profile, which is prose, so the check role compares plan and profile.
- Changed: `tools/acquire_source.py`, `tests/check_acquire.py`; README, AGENTS, tests/README, INDEX, the procedure document sources, CHANGELOG. No term, rule or fixture changed.
- Evidence: the check runs against a server on the same machine that counts its requests. An independent review of the first version found that the pause started at the request, so that a long download used it up, that differently spelled addresses of one server got separate pauses and closures, that a crawl delay with a fraction and a robots.txt with a byte order mark were ignored, and that a request was sent before the target file was opened. Each has a check now. The check of the pause after a long response was not shown to fail on the first version, and no request to a server outside the machine has been made with the script yet.

### 2026-12-06 Reference code for snapshot, status and validation

- Trigger: an evaluation found that each reference case wrote its build and check code anew at length, that the status computation existed three times, and that a stranger could not get from the documents to a first result.
- Decided: three single-file scripts in `tools/`, which a case runs, imports or copies into its `scripts/`, with the standard library, `rdflib` and `pyshacl` only. The status function follows `fbs:StatusShape` and refuses a status in the input, an unsettled tie, a decision after the snapshot and decisions without a snapshot. The manifest is `manifest.json` in the snapshot folder, sorted by path. The partitioned validation carries, for every own node, its outgoing triples, the full triples of the nodes it points to, its chain of `findbuch:within`, the decisions that point at it with their producers, the reaches and gaps of a source, the connections that name a local node and the links that share a record, beside a skeleton of the model, the case lists and the snapshot, so that no shape needs a separate pass on the whole graph. The results are grouped and not classified, since whether a result is a gap in the data or a fault of the mapping is a judgement of the case. The checks keep the form of the existing ones and need no test runner.
- Rejected: classifying results by cause in the tool, since the regional case's table of causes held its own data and mapping. A separate whole-graph pass for the cross-node shapes, since each could be carried cheaply in the parts.
- Changed: `tools/compute_status.py`, `tools/freeze_snapshot.py`, `tools/validate_graph.py`, `tests/check_status.py`, `tests/check_snapshot.py`, `tests/check_validate.py`; README, SETUP, AGENTS, tests/README, INDEX, the procedure documents freeze, graph, checks and case-files, CHANGELOG. No term, rule or fixture changed.
- Evidence: the status check gives back every status of the fixture from its decisions and rules. Whole and partitioned validation give equal grouped results on the fixture and on two variants with planted cross-node errors in parts of one node each, and a part of one decided link built from outgoing triples alone reports it as undecided where the whole graph reports the later decision.

### 2026-12-06 Correction pass after an independent evaluation

- Trigger: an independent evaluation of draft 0.9.1 found statements that reached beyond the evidence of the reference cases, a stale holder rule in the survey step, draft history in explanatory documents, a changelog of sections headed Unreleased, and a conflict between project.md and this journal on what the researcher decided.
- Corrected: README, SETUP and the procedure say that the first pass ends with a validated graph, that Release and Explore are instructions without shipped code and that neither reference case has yet run them on a graph in the model. The claim of observed control by one person became the working assumption with its evidence. The survey step and the build follow the holder rule and the rule on decisions at the same time that draft 0.9 set. History left the explanatory documents for CHANGELOG.md, which now has one section per draft. project.md and this journal say alike what the researcher decided and what agents wrote. model-method.md states the limits of the evidence behind the model.
- Changed: README, SETUP, CHANGELOG, project, journal, model-alignment, model-method, the procedure documents overview, survey, graph, release, explore and human-decisions, and tests/README. No term, definition, rule, query or test changed.
- Evidence: the six checks other than the example check and ruff pass.

### 2026-12-06 Model draft 0.9.1, permanent namespace and specification page

- Trigger: the maintainer decided the permanent namespace and asked for a vocabulary specification page on GitHub Pages to which every term resolves.
- Decided: the hash namespace `https://chpollin.github.io/findbuch#` with the ontology `https://chpollin.github.io/findbuch` and the shapes namespace `https://chpollin.github.io/findbuch/shapes#`. The version address is `core.ttl` at the release tag on GitHub, since a versioned path on the site would vanish with the next build, and the prior version is `core.ttl` at the last commit of draft 0.9. `tools/build_spec.py` builds the page from the model files with one section per term whose id is the local name, and the workflow runs only in the template repository, so that a case created from the template publishes nothing under its own account. The kind of a list is read from the shapes and checked against its scope note.
- Rejected: rendering SPARQL constraints and the alternatives of `sh:or`, which the page gives as the message of a violation or leaves out.
- Changed: namespace in `model/`, the fixture, the checks and the documents; `tools/build_spec.py`, `tests/check_spec.py`, `.github/workflows/pages.yml`, `.gitignore`; README, AGENTS, the model and tests READMEs, model-method, model, INDEX, CITATION.cff and CHANGELOG. No term changed.
- Evidence: the seven checks and ruff pass. A probe that changed the scope note of a closed list made `check_spec.py` fail.

### 2026-12-06 Model draft 0.9

- Trigger: a code review of the check scripts, with probes, and a third review of the model on draft 0.8.5, collected as one list of decided changes.
- Found: a planted error counted as caught when any constraint of its shape fired at its node, and pyshacl merges the alternatives of one shape into one message. The question check compared rows as a set, merged the rows of all bindings and could not see a misnamed binding, which SPARQL ignores. The holder rule rejected a holder at a record within another, which the edition sections of the reference cases need. A case could slip a class or field past the namespace tests by naming the model with `rdfs:isDefinedBy`.
- Decided: every planted error names a message fragment, and each alternative of a claim, a link and a gap is a named shape so that its message names the rule. Questions declare their parameters, and a bound run must change the rows. The holder is inherited from the nearest record with a holder connection. The rules listed under 0.9 in the CHANGELOG, among them abstract claim and producer, one generic domain constraint, a snapshot for every graph with a decision and the publication metadata. Repeated runs of a reading are several readings with the same target, producer and question, counted by a grouping query, and whether a source has running entry text is a line of its profile, so both scenarios from the Charlemagne case stay out of the model.
- Rejected: a constraint per property for the domain rule, since one SPARQL constraint covers every property of the model with a declared domain. A pattern on `findbuch:readOn`, since rdflib already rejects a malformed `xsd:date`.
- Changed: `model/` with the shapes and `model/questions/`, the fixture, all six checks and `ruff.toml`, the model documents, the specification, the procedure documents, project, model and tests READMEs, README, CITATION.cff and CHANGELOG.
- Evidence: the six checks and ruff pass. A copy of the shapes without the rule that a gap names no node both as entity and as kind lets the corresponding planted error be reported as not caught.

### 2026-12-06 Model draft 0.8.5

- Trigger: an archival and an ontology review of draft 0.8, a second trial run with an invented case, a check of the cited standards at their sources, a lookup of the holders of the regional case in Wikidata and the exports of both reference cases on drafts 0.7 and 0.8, collected as one list of decided changes.
- Found: a rule could confirm itself, and with a cycle of rules both confirmed and proposal were valid. Confirmed by rule could not be told from a person's confirmation. Several holders of the regional case are known to an authority file only through the body they belong to. A date with a question mark could not be expressed, and inferred by the source was a precision although it says where a date comes from. A decision after the freeze and a counted quantity asserted by the source were accepted. rdflib rewrote the zone Z of every time as +00:00 when pyshacl had switched literal normalisation back on, which the checks first reported as rejected variations.
- Decided: confirmed by rule is a status of its own, only for quantities and datings, set only by the build. One role per connection and one candidate per reconciliation, with `findbuch:matchKind`. Holder connections only at records within no other record, inherited along within and not rejected links of the kind part of, and not along same thing or copy. Counts of entries only on reaches. `findbuch:inferredBySource` beside the precision, and the precision questioned by the source. Decisions as UTC times with Z, several nodes per decision, none after the freeze. Shapes for case schemes, case fields and case subclasses. `skos:note` for working notes. The source's level wording, the shelfmark of the holder and the number of hits of a query stay with the case. A holder named on a title page is read as running text. A source-stated total of entries stands on the reach. The competency questions moved into query files, and the expected rows stay in the check.
- Rejected: a core field for the shelfmark, a core role author and the order of siblings, which stay to weigh. A third basis value for statements on a title page, since running text covers them. `schema:parentOrganization` on local nodes, since the kind of match settles the parent body within a reconciliation.
- Changed: `model/` with `model/questions/`, the fixture, `tests/check_example.py`, `check_questions.py` and `check_snippets.py`, the model documents, the alignment with a section checked at source, the specification with FR-28 and US-23, the procedure documents, project, index, README, SETUP, AGENTS and CHANGELOG.
- Evidence: the six checks pass, with every planted error caught at its node, every accepted variation conforming, every term used and touched by a question, every competency question answered and every snippet conforming, and ruff check and format pass.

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
