# Changelog

No draft in this log has been tagged or released, and earlier drafts were applied to the two reference cases. No person with archival or library subject knowledge has validated any of these states.

## Model draft 0.9.5, in work

The model is bilingual for interfaces since 11 December 2026. Every English definition and scope note has a German one, and values whose label is too long for a legend carry a short `skos:altLabel` per language, which interfaces use as their word. No class, property or value list differs from draft 0.9.1. `tests/check_definitions.py` checks both languages and the short labels.

Renamed German labels, decided by the researcher on 11 December 2026 after a check against the German archival rules RNAB, the German ISAD(G) and the GND documentation. The level part of a holding is „Teil eines Bestands“ in place of „Teilbestand“, which RNAB reserves for a holding with missing or scattered parts. Its short label for interfaces is „Bestandsteil“. The short label of the controlled term of the source is „Registerbegriff der Quelle“ in place of „Ansetzung“, which in GND and RNAB names the authorised form of a name.

Changed German wording on 22 December 2026. The definition of a record says „Er ist kein Archivgut“ in place of „keine Unterlage im archivischen Sinn“, because Unterlage in the singular was found only in a draft GND guide. The English definition is unchanged.

Changed rule, decided by the researcher on 11 December 2026. A local node counts as identified once one of its reconciliations is confirmed. The other candidates that are not rejected stay beside it and are counted, but they no longer keep the node open. Until then a node stayed open while more than one reconciliation was not rejected, which kept a person with two confirmed authority files, such as an entry of the GND and one of Wikidata, open for good. The scope note of `findbuch:Reconciliation` in both languages, US-15 and FR-28 of the [specification](knowledge/specification.md) state the rule, and FR-28 names the derived identity state of a node: none, open, doubted, confirmed or rejected only. No shape and no competency question encoded the old rule, so none changed.

Reference code. `tools/` holds three single-file scripts that every case needs, with the standard library, `rdflib` and `pyshacl` only, which a case runs, imports or copies into its `scripts/`.

- `tools/freeze_snapshot.py` copies the register into a snapshot named by the UTC time, writes `manifest.json` with path, byte count and SHA-256 of every file in a stable order, verifies a snapshot against its recorded checksum and refuses a changed byte, a missing or extra file, a duplicate entry and a path outside the folder, and writes the snapshot node.
- `tools/compute_status.py` writes the status of every record, claim and rule from the decisions and rules and refuses a status in the input, an unsettled tie, a decision after the snapshot and decisions without a snapshot.
- `tools/validate_graph.py` validates against the shapes without inference, whole or in parallel parts that carry what each shape reads across nodes, and writes the results grouped by shape, path, constraint and message.

`tests/check_status.py`, `tests/check_snapshot.py` and `tests/check_validate.py` check them on the fixture and on invented data.

Viewer. `tools/build_projection.py` writes the projection JSON of a built case graph for the viewer and validates it against `model/viewer.schema.json`, whose contract [viewer-contract.md](knowledge/viewer-contract.md) describes. `tests/fixtures/viewer-extension.ttl` extends the fixture so that every status, producer kind and kind of not-knowing occurs, and `tests/check_projection.py` checks build, schema and fixture. Contract `findbuch-viewer/0.2` adds the connections of every record and a list of the parties of a case, one per local node, with its derived identity state, its candidates and per source the records that name it, the most open state of their connections, open roles, name matches, role words and the gaps that name it. `--withhold` withholds a party with its label, search field and the targets of its candidates. `viewer/` holds the general viewer, a work page with a list of the parties per source, built with Vite and TypeScript, with its own unit checks and an acceptance script.

Downloads. `tools/acquire_source.py`, standard library only, is the one route by which a case downloads from a source. It refuses a source without a profile, names itself with a contact address, reads and obeys robots.txt, sends one request at a time with a pause after every response, keeps a file that exists, follows no redirect, closes a host after the first refusal, server error or failed connection, and logs every request with status, byte count and SHA-256. [Sources](knowledge/procedure/sources.md#download-under-fixed-rules) states the rules, and `tests/check_acquire.py` checks them against a server on the same machine.

## Model draft 0.9.1, 2026-12-06

Draft 0.9.1 gives the model its permanent address and a specification page. No class, property, value list or value changed, and no rule changed.

Namespace. Every address that was a placeholder under example.org moves to the maintainer's GitHub Pages address.

- `findbuch:` is now `https://chpollin.github.io/findbuch#`.
- The ontology is now `https://chpollin.github.io/findbuch`, which every term names with `rdfs:isDefinedBy`.
- `fbs:` is now `https://chpollin.github.io/findbuch/shapes#`, and the shapes graph is `https://chpollin.github.io/findbuch/shapes`.

A draft has no version address. The header names the prior version as `core.ttl` at the last commit of draft 0.9, and the first release, 1.0, gets a version address at its release tag. The namespace of the invented case, `ex:` and `auth:` under example.org, stays a placeholder.

Specification page. `tools/build_spec.py` builds a static page from the model files with one section per class, property, value list and value, whose anchor is the local name of the term, so that every term IRI resolves to its section. It shows labels in English and German, definition, scope note and comment, the class hierarchy, domain and range, the kind of each list and the simple rules and violation messages of the shapes, and it copies the model files, the context and the query files beside the page. `.github/workflows/pages.yml` builds and publishes it from main, and `tests/check_spec.py` checks the targets, links and copies.

## Model draft 0.9, 2026-12-06

Draft 0.9 is a curation release. It takes up a code review of the check scripts and a third review of the model, adds no class or property and prepares the vocabulary for publication. The checks now require the reason a shape gives for a planted error, and the competency questions take their parameters from declared headers.

Renamed labels, old to new.

- German label of `findbuch:Gap` from Lücke to Erhebungslücke, and of `findbuch:gapKind` and `findbuch:gapKindList` from Art der Lücke to Art der Erhebungslücke

Removed rules.

- A holder connection only at a record within no other record of its source. A record within another may have a holder of its own and takes the holders of the nearest record on its path of `findbuch:within`, itself included.
- `findbuch:query` required on a gap searched without result. The query is optional.
- The exemption of a class or field that names the model with `rdfs:isDefinedBy` from the namespace tests for case classes and case fields.

Changed rules.

- Two decisions of persons on one node at the same time must agree only while no later decision of a person on that node exists.
- A case field lies outside every namespace the model uses, those of the model, Dublin Core, RDFS, SKOS, PROV-O, schema.org, RiC-O, OWL and XML Schema, and within the model only `findbuch:holderText` is a field.
- A case class is detected by its namespace, and the reason given is that questions and build find nodes by their type without inference.
- `findbuch:entriesInSource` gives, for a selection by query, the number of hits the source reports for the query.
- A derived claim names derivation rules, and the selection rule of its record stays with the record and the reach.

Added rules.

- `findbuch:Claim` and `findbuch:Producer` are abstract, and a node typed only with one of them is rejected.
- A property of the model stands only on a node of its declared domain where that domain is a class of the model.
- A node that decides is typed as a decision, and a graph with a decision names its snapshot.
- A value lies in one scheme.
- Every bound of a dating is written with a four-digit year, and `findbuch:inferredBySource` is only true.
- A source has a reach or a gap not checked for the whole source, never both, and a placeholder source has no reach.
- A licence of a source is an address with `dcterms:license`, and rights in words are `dcterms:rights`.
- A gap never names one node as `findbuch:entity` and as `findbuch:concerns`.

Definitions. Source, Gap, Dating, LLM agent (a brief in place of a prompt), `findbuch:ofRecord`, `findbuch:entriesInSource`, `findbuch:earliest`, `findbuch:latest`, `findbuch:gapKindList`, `findbuch:asserter-source` and `findbuch:status-confirmedByRule` are reworded. Claim and Producer say in their scope notes that they are abstract, and Producer that it is not the creator of the material. `findbuch:precision-exact`, `findbuch:form-repository` and `findbuch:sourceKind-aggregator` gain definitions, and every closed list says Closed in its scope note.

Publication. The ontology header gives `owl:versionIRI`, `owl:priorVersion` and the preferred prefix and namespace, every list and value names the ontology with `rdfs:isDefinedBy`, every value without a broader value is a top concept, and the shapes graph has a header with version and licence. CITATION.cff names both licences and version 0.9.0.

Questions. Every query header declares its parameters. Question 14 takes the period as `?from` and `?to`, question 19 makes the question of a reading optional and says that it needs the model in the queried graph, question 20 runs without the model, and question 23 gives the record and its status beside each claim.

Checks.

- A planted error names a fragment of the message its shape must report.
- The question check compares rows as a multiset per binding, keeps prefixes and datatypes in its cells, and rejects a bound parameter that is undeclared, absent from the query or without effect.
- The definition check rejects a duplicate entry and requires `rdfs:isDefinedBy` on lists and values.
- The link check compares file names case for case and reads images, titled links and headings with code.
- Term usage counts only the fixture and accepted variations.
- The scripts pin rdflib and pyshacl, and a ruff configuration sets the house rules.

## Model draft 0.8.5, 2026-12-06

Draft 0.8.5 takes up an archival and an ontology review of draft 0.8, a second trial run with an invented case, a check of the cited standards at their sources and findings from the exports of the two reference cases.

Renamed, old name to new name.

- `findbuch:basedOn` to `findbuch:fromReading`
- `findbuch:searchedFor` to `findbuch:concerns`
- `skos:editorialNote` to `skos:note` for working notes

Removed.

- `findbuch:precision-inferred`, replaced by `findbuch:inferredBySource`
- `findbuch:portion-unknown`, so that a portion not determined is left out

Added.

- `findbuch:inferredBySource`, `findbuch:matchKind`, `findbuch:matchKindList` with `findbuch:matchKind-same` and `findbuch:matchKind-partOf`, `findbuch:status-confirmedByRule` and `findbuch:precision-uncertain`
- the shapes `fbs:ExtendsShape`, `fbs:CaseFieldShape` and `fbs:CaseClassShape`

Changed rules.

- Confirmed by rule is a status of its own, which only the build sets and only for a quantity or dating a rule program derived under rules a person confirmed, so that confirmed always means a decision of a person, and a rule never confirms a rule.
- The register carries no status, and the build computes every status.
- Doubted and rejected are defined per carrier, as confirmed is.
- A connection has exactly one role, so that an open role is several connections side by side.
- A reconciliation has exactly one candidate, so that an open match is several reconciliations side by side, and says with a kind of match whether its local node is the candidate or a part of it, as an archive known to an authority file only through its abbey. A reconciliation is one per local node and candidate and may rest on several records.
- The holder is connected only at a record within no other record, a rule draft 0.9 removed, and its inheritance along `findbuch:within` and links of the kind part of is one normative sentence, which a competency question follows.
- A quantity is always asserted by the source, a count of entries stands on a reach, and a reach names a part of its source in words.
- A dating says separately whether the source marks it as inferred, and takes the precision questioned by the source for a date with a question mark.
- A decision is always a time in UTC written with Z, may decide several nodes, and is never dated after the snapshot was frozen.
- A gap not checked that names nothing stands for a source not checked at all.
- A part of a link is never of a broader level than its whole.
- A case scheme extends exactly one open core list, a field of the case lies outside the namespaces of the model, Dublin Core, RDFS and SKOS, and a case declares no subclass of a class of the model.
- Working notes return to `skos:note`, and records and claims may name further addresses with `rdfs:seeAlso`.
- A source may give publisher and year.
- Reach, rule and gap belong to the core.

Definitions. Several labels and definitions are corrected, among them Producer, Gap, Reading, Reconciliation, the levels holding, file and piece, and the circular definitions of connection, LLM agent and rule.

Questions and documents.

- The competency questions moved into `model/questions/`, one query file per question without expected rows, and a new question tells what holds by rule from what a person confirmed.
- The alignment takes over the statements checked at source, each marked as read in full or through a summarising fetch.
- The model documents carry the model version apart from their own document version.

Checks. The checks switch off literal normalisation of rdflib, which rewrote the zone Z as +00:00, and the example check runs its variations in parallel processes.

## Model draft 0.8, 2026-12-06

Draft 0.8 settles the decisions of a terminology and evidence pass over draft 0.7, so that the two reference cases migrate once.

Renamed, old name to new name.

- `findbuch:RuleRun` to `findbuch:RuleProgram`
- `findbuch:Statement` to `findbuch:Connection`
- `findbuch:EmptyResult` to `findbuch:Gap`
- `findbuch:emptyCase`, `findbuch:emptyCaseList` and `findbuch:emptyCase-notChecked`, `-noResult`, `-absenceStated` to `findbuch:gapKind`, `findbuch:gapKindList` and `findbuch:gapKind-notChecked`, `-noResult`, `-absenceStated`
- `findbuch:linkControl`, `findbuch:linkControlList` and `findbuch:linkControl-authority`, `-sourceTerm`, `-nameMatch` to `findbuch:identityControl`, `findbuch:identityControlList` and `findbuch:identityControl-authority`, `-sourceTerm`, `-nameMatch`
- `findbuch:meaning` and `findbuch:meaningList` to `findbuch:role` and `findbuch:roleList`, with the new core values `findbuch:role-holder`, `-creator`, `-sender`, `-addressee`, `-subject`
- `findbuch:role` on a person to `findbuch:function`
- `findbuch:countingUnit`, `findbuch:countingUnitList` and `findbuch:countingUnit-records`, `-pieces`, `-sheets`, `-boxes` to `findbuch:unit`, `findbuch:unitList` and `findbuch:unit-records`, `-pieces`, `-sheets`, `-boxes`
- `findbuch:evidenceType`, `findbuch:evidenceTypeList` and `findbuch:evidenceType-field`, `-index`, `-text` to `findbuch:basis`, `findbuch:basisList` and `findbuch:basis-field`, `-index`, `-text`
- `findbuch:population` to `findbuch:entriesInSource`
- `findbuch:selected` to `findbuch:entriesTaken`
- `findbuch:selectionState-candidate` to `findbuch:selectionState-considered`
- `findbuch:level-unit` to `findbuch:level-file`
- `findbuch:linkKind-sameObject` and `findbuch:linkKind-sameUnit` to `findbuch:linkKind-sameThing`
- `findbuch:model` to `findbuch:llmName`
- `findbuch:promptChecksum` and `findbuch:manifestChecksum` to `findbuch:checksum`
- `skos:note` to `skos:editorialNote` for working notes

Removed.

- `findbuch:inSnapshot`
- `findbuch:transmission` with `findbuch:transmissionList` and its values
- `findbuch:access` with `findbuch:accessList` and its values, replaced by `dcterms:accessRights` in the words of the source
- `findbuch:rightsList` with `findbuch:rights-notStated`, so that `findbuch:rights` on a representation is a literal or an address
- `findbuch:query` on a reach

Added.

- `findbuch:field`, `findbuch:whole`, `findbuch:deepestLevel`, `findbuch:level-holdingGroup`, `findbuch:linkKind-partOf`, `findbuch:sourceKind-placeholder`, `findbuch:unit-shelfMetres` and `findbuch:precision-inferred`

Changed rules.

- The status of an entry is a function of the decisions. It is the verdict of the latest decision of a person, otherwise confirmed for an entry of a rule program whose rules are all confirmed, except a connection resting on a name match and an open connection or reconciliation, and otherwise proposal. The shapes check all four conditions.
- A graph describes one snapshot, which carries its checksum and the time of freezing as `dcterms:created`, and no entry names it.
- Producers are an LLM agent per LLM and prompt, a rule program per version and a person recorded by function.
- `findbuch:producedBy` is again a sub-property of `prov:wasAttributedTo`, a reading is a `prov:Entity` and a place of evidence a `prov:Location`.
- The definitions of record, claim, reading, dating and `findbuch:assertedBy` say what each is and is not.
- `findbuch:within` stays inside one source, and a record that belongs under a holding of another source is related by a link of the kind part of, which names the whole.
- A case keeps further fields of its sources as sub-properties of `findbuch:field`, and a record is closed to the fields the model names and those a case declares.
- The list of levels is closed and holds levels only.
- The core names the roles holder, creator, sender, addressee and subject, and a record within a holding takes its holder from there unless it states another.
- A source known only by name is of the kind placeholder and has a gap not checked in place of a reach.
- A reach names the record of the section it covers and the deepest level the source describes, and reading a source in full is a rule like any other.
- A dating may be inferred, as a finding aid marks with square brackets.
- Shelf metres are a unit of the core.

Documents.

- The alignment separates correspondences checked against PROV-O and SKOS from unchecked ones, and moves the status, the object kind and the levels of holding into the unchecked list.
- `knowledge/procedure/graph.md` and the pitfalls add validation in partitions for a large case graph, and the pitfalls say that a register surveyed before the model existed keeps lasting gaps in the LLM name and the day of reading.

## Model draft 0.7, 2026-12-06

Draft 0.7 revises the model from the evidence of two real cases. It also takes up a trial run of the setup with an invented case, which showed where an agent had to guess.

Renamed.

- `findbuch:wording` to `findbuch:quote`
- the four claims between records, SameItem, SameText, SameUnit and CopyOf, to one class `findbuch:Link` with the closed list `findbuch:linkKindList`

Removed, as terms no real case used.

- the item, the known items, the provider, the purpose of a decision, the intermediate node of a statement and the state of the population
- the state of description, which the journal keeps as an open scenario

Changed rules.

- `findbuch:quote` is optional on a record. A record is no claim and does not say who asserts it.
- Records and claims take working notes in `skos:note`, and records further addresses in `rdfs:seeAlso`.
- Hierarchy and evidence may cross sources.
- `findbuch:refersTo` says what a number or a dating refers to. Precision is optional and gains the value at most.
- An empty result may name a value of a list and a single record.
- The kind of a source is optional, and the selection state is an open list.
- `findbuch:within` and `findbuch:decidedOn` are sub-properties of Dublin Core terms.
- The ontology header carries its metadata, and every term its label, definition and defining ontology. The checks fail on a term without them, on a term without use in the test data and on a term without a competency question or user story.

Files and documents.

- Holdings and relations are folded into one vocabulary file and one shapes file.
- `knowledge/model.md` explains a core every case needs and the building blocks a case adds, with three levels, an overview and a drawing per main pattern.
- The alignment adds sections on RiC-O 1.1 and EDM.

Procedure, after the trial run.

- The build adds snapshot membership, and the case lists stand in one SKOS file in the register.
- The procedure states for each of its entries where it lives outside the graph.
- It settles candidates, positions left out, unlabelled printed entries, holders named on a title page, institutions without finding aids, absences stated for a part, acquisitions, checksums of briefs and UTC days.
- The model documents show tested snippets for source, LLM agent, person, rule run and snapshot, and the JSON-LD context declares `schema:` and `rdfs:`.

## Model draft 0.6, 2026-12-05

Draft 0.6 gives the model one namespace and reuse by alignment. It also makes the template a Promptotyping project.

Model.

- Core, extensions and value lists share one namespace, `findbuch:`, under a naming rule that keeps classes, properties, value lists (stem followed by List) and values (stem, hyphen, name) apart. The shapes keep the prefix `fbs:` at an address of their own, and the test data use one invented case namespace, `musterland:`.
- Correspondences with established vocabularies are stated as alignment, with subclass axioms to PROV-O where they hold and `rdfs:seeAlso` in place of `skos:closeMatch`, and `knowledge/model-alignment.md` lists them.
- `findbuch:producedBy` is no longer a sub-property of `prov:wasAttributedTo`.
- A reading may read any claim and give an outcome, agrees, doubts or contradicts, which no status rule reads, and a record may name the readings it rests on.
- Local nodes must carry a type from schema.org or `skos:Concept` and a label.
- Every value list has a definition.
- A new competency question asks for claims a reading doubts or contradicts.

Documents and repository.

- All knowledge of the template lies in `knowledge/`, following the Promptotyping convention, with an index, charter, specification, journal, model documents and the procedure in `knowledge/procedure/`.
- The model files moved from `schema/` to `model/`.
- The glossary and the scenarios are merged into `knowledge/model.md`, `knowledge/model-holdings.md` and `knowledge/model-relations.md`, which explain each pattern once with its definitions quoted from the model files. The model documents explain the model in Turtle, and the case files show once how a case delivers JSON-LD and declares its prefix.
- The requirements became `knowledge/specification.md`, the method `knowledge/model-method.md`.
- The procedure is shortened, prescribes no working format and names the fields of each entry by reference to the model, and a case keeps its knowledge in `knowledge/case/`, created in its first session.
- The worked example became test data in `tests/fixtures/example.ttl`, which case agents do not read, and its invented duke is now named Mustermund.
- New checks validate the snippets, compare the quoted definitions with the model files and resolve every relative link.

## Model draft 0.5, 2026-12-05

Draft 0.5 takes up an independent review of draft 0.4 and aligns the procedure with the model.

Model.

- The model is rebuilt on source, record, item and representation with a captured and a derived layer, documented in SAMOD form with scenarios, glossary, method and a JSON-LD context.
- It keeps one notion of deciding, lets only persons decide, adds the same-unit and copy claims, binds case value lists to the core lists they extend and states the limits of its rules.
- The README describes the repository in this state.

Procedure.

- The procedure follows the two layers of the model and uses the model's terms with `schema/glossary.md` as canonical source.
- New documents are `procedure/formats.md`, which gives the layout of a case and the columns of every file the steps write, and `procedure/derive.md`, the step that writes the derived layer.
- Survey, freeze, release and explore hold for regional or material-bound cases and for person- or subject-bound cases and say where the two differ.
- Scope and survey cover dealers' and auction catalogues, heirs and private owners, changing custody and material known only from secondary sources.
- The overview names the roles of the agents, states the multi-agent setting as the working assumption of the method and adds where a case enters the SAMOD cycle of the model.
- The status vocabulary, the order of steps and the description of the two reference cases agree across the procedure, `SETUP.md` and `AGENTS.md`, and the reference cases appear only in invented form.
- The case knowledge stubs carry the sections each document needs, the source profile is a fillable template, and each case keeps its user stories and competency questions in `knowledge/specification.md`.

## Version 0.1.0, 2026-12-05

README, start prompt, agent instructions, drafts of the twelve procedure documents, a draft of the core ontology with vocabularies and shapes, a worked example with invented data and its check, and stubs for the case knowledge base.
