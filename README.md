# Findbuch. Agent-Built Finding Aids as Knowledge Graphs

## Overview

A Findbuch in the sense of this repository aggregates metadata records from many sources, such as catalogues, inventories, databases, editions, bibliographies and aggregators. A person searches it to learn what is documented where, how deeply it is described and how far each entry is supported by evidence. In archival usage a Findbuch is the finding aid of a single holding. Here the word names a register across many sources.

This repository is a template. It holds the knowledge by which LLM agents in an AI harness, a program that lets an LLM read and write files and run commands, build such a Findbuch together with a researcher, and the Findbuch model, the data model the result is written in. The repository is itself a Promptotyping project, a way of working in which LLM agents build research artefacts from research data and a curated project knowledge base. Its knowledge base in `knowledge/` instructs the agent, and a case continues that knowledge base with its own documents.

## Audience and requirements

The template addresses researchers, archivists and librarians who want to survey what is documented on a region, a kind of material, a person or a subject across many institutions.

- You need an AI harness that can read and write files and run commands, such as Claude Code.
- You need Python with `rdflib` and `pyshacl` for the checks.
- The agent writes the graph, so you do not need to write RDF yourself. You need a basic understanding of linked data to judge what the agent built.

## Concept

### Captured and derived layer

The captured layer takes each record in the words of its source and adds the survey's mapping of level, object kind and selection state. The record keeps its text fields as the source words them, names its source and points to the exact place where it stands. This layer is what a search is built on. The template ships a projection build in `tools/build_projection.py` and a general viewer in `viewer/`, and no search code, so a case builds its search in the step Explore. At present neither reference case has a search over a graph in the model. The regional case had views on an earlier data structure and is rebuilding them on the graph, and the person case has an atlas that does not read the export.

<!-- fixture: ex:catalogue ex:agent -->
```turtle
ex:p1 a findbuch:PlaceOfEvidence ;
    findbuch:inSource ex:catalogue ;
    findbuch:locator "S. 3, Zusammenfassung" ;
    findbuch:readOn "2026-01-08"^^xsd:date .

ex:r-estate a findbuch:Record ;
    findbuch:inSource ex:catalogue ;
    findbuch:level findbuch:level-holding ;
    findbuch:selectionState findbuch:selectionState-selected ;
    dcterms:identifier "NL 12" ;
    dcterms:title "Nachlass Anna Beispiel" ;
    dcterms:date "1880–1925" ;
    dcterms:extent "53 Schreiben" ;
    findbuch:holderText "Stadtarchiv Musterstadt" ;
    findbuch:quote "NL 12. Nachlass Anna Beispiel, 1880–1925. 53 Schreiben. Stadtarchiv Musterstadt" ;
    findbuch:evidence ex:p1 ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .
```

The extent, the date and the holder stay text. `findbuch:quote` keeps the whole entry as the source gives it, and `findbuch:evidence` names the page.

The derived layer holds what agents read out of the records afterwards, such as quantities, datings, connections with persons and subjects, and matches with authority files. Each derived claim points back to its record, and a claim read from a field names that field and repeats the words it read.

<!-- fixture: ex:r-estate ex:p1 ex:catalogue ex:agent -->
```turtle
ex:q-estate-stated a findbuch:Quantity ;
    findbuch:ofRecord ex:r-estate ;
    findbuch:fromField dcterms:extent ;
    findbuch:quote "53 Schreiben" ;
    findbuch:value 53 ;
    findbuch:unit findbuch:unit-pieces ;
    findbuch:evidence ex:p1 ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .
```

The number 53 can now be summed and compared, and anyone can see that it was read from the extent field of record NL 12 and that no person has confirmed it yet. It carries no precision, since the catalogue gives the number without a qualifier.

Two prefixes appear in the snippets. `findbuch:` marks the terms of the model. `ex:` marks the data of an invented example case and is a placeholder. A real case uses a prefix of its own in its place, named after the case. Both snippets rest on the source and agent nodes of the test data, and `tests/check_snippets.py` validates them against the model.

### Working principles

- Everything an agent produces is a proposal. Only a person confirms, doubts or rejects, by a dated decision. The one exception is a quantity or dating a rule program derived under rules a person confirmed, which holds as confirmed by rule, a status of its own, until a person decides on it.
- Every claim says whether the source asserts it or the survey concluded it.
- An agent leaves a trace of what it read. A reading records the answer, the producer and what was read, and the question and the day where they are given. A reading may check an existing claim and say that it agrees, doubts or contradicts. This is a hint for the person and never changes a status.
- The survey records its own gaps. A source that was not checked, a search without result and an absence the source states are three different cases, and for each source the Findbuch says how much of it was taken.
- Records of different sources are connected only by claims, for instance that two records describe the same thing or the same text, that one is an aggregator's copy of the other, or that one belongs under a holding another source describes.

### Agent roles

Several agents work on a case in separate roles. One surveys the sources, one derives, one checks entries against their places of evidence, one builds the graph and the views, and one uses the result as a stranger would. The working assumption of the method is that a knowledge structure the researcher has shaped, with fixed terms, proposals and marked gaps, lets that person stay in control of work done by several agents. What the two reference cases show so far is that the structure records every entry as a proposal and marks what is undecided. In neither case has a person yet decided on single entries, and the person case holds one decision about rules. The assumption therefore rests on what the structure records, and it has not been tested by comparison.

## Usage

Clone the repository, open it in the harness and give the agent the start prompt in [SETUP.md](SETUP.md). The agent reads the knowledge base, clarifies the case with you and carries one source through the steps up to a validated graph. For the steps Release and Explore the template ships a projection build and a general viewer, and the case writes its search.

Four parts every case needs come as reference code in `tools/`, standard library, `rdflib` and `pyshacl` only. A case runs them, imports their functions or copies them into its `scripts/` and adapts them there.

    python -X utf8 tools/acquire_source.py <plan of the download>.json
    python -X utf8 tools/freeze_snapshot.py freeze register snapshots
    python -X utf8 tools/freeze_snapshot.py node snapshots/<snapshot_id> <manifest checksum> --node <IRI of the snapshot> --out build/snapshot.ttl
    python -X utf8 tools/compute_status.py snapshots/<snapshot_id>/*.ttl build/snapshot.ttl --out build/graph.ttl
    python -X utf8 tools/validate_graph.py build/graph.ttl --out build/validation.json

`acquire_source.py` downloads the files of a source one request at a time, obeys robots.txt, pauses after every response, stops at the first refusal and logs every request with its checksum. `freeze_snapshot.py` copies the register into a snapshot with a manifest of SHA-256 checksums, verifies a snapshot against the checksum the case recorded and writes the snapshot node. `compute_status.py` writes the status of every record, claim and rule from the decisions and rules and refuses a graph that breaks the status rule. `validate_graph.py` validates against the shapes, whole or with `--partition-size` in parallel parts for a large graph, and groups the results without judging their cause.

The checks of the model, the documents and the reference code run from a fresh checkout.

    python -X utf8 tests/check_example.py
    python -X utf8 tests/check_questions.py
    python -X utf8 tests/check_context.py
    python -X utf8 tests/check_snippets.py
    python -X utf8 tests/check_definitions.py
    python -X utf8 tests/check_links.py
    python -X utf8 tests/check_spec.py
    python -X utf8 tests/check_status.py
    python -X utf8 tests/check_snapshot.py
    python -X utf8 tests/check_validate.py
    python -X utf8 tests/check_acquire.py
    python -X utf8 tests/check_projection.py

## Repository structure

| Path | Content |
|---|---|
| [SETUP.md](SETUP.md) | the start prompt that sets up a case |
| [AGENTS.md](AGENTS.md) | the working rules for every agent in the repository |
| [knowledge/](knowledge/INDEX.md) | the knowledge base with the model documents, the specification, the alignment with established vocabularies, the method and the journal |
| [knowledge/procedure/](knowledge/procedure/overview.md) | the steps of the procedure, each an instruction to the agent |
| [model/](model/README.md) | the model files in Turtle and the JSON-LD context |
| [tests/](tests/README.md) | the checks of the model, the documents and the reference code, with invented test data |
| `tools/` | the reference code for snapshot, status and validation, the build of the viewer's projection, `tools/build_projection.py`, and the build of the specification page, `tools/build_spec.py` |
| [viewer/](viewer/README.md) | the general viewer, which draws the projection of a case as a work page |
| `design/` | the shared token set and the labels the viewer takes from the model |
| `design-book/` | a local review page of the token set and the figure variants, not part of the published site |

`model/`, `tests/`, `tools/` and the template's own documents in `knowledge/` stay unchanged in a case, which copies a file of `tools/` into its `scripts/` before it adapts it. A case writes its own knowledge to `knowledge/case/` and its data in a format the agent proposes and the researcher accepts.

## Procedure

Each step document names what the agent does, what it checks and what it puts before the person for a decision. [Overview](knowledge/procedure/overview.md) is the entry.

1. [Scope](knowledge/procedure/scope.md) settles the kind of case, the subject and the rule for what belongs to it.
2. [Sources](knowledge/procedure/sources.md) profiles each source with its selection rule and reach.
3. [Survey](knowledge/procedure/survey.md) writes the captured layer, record by record.
4. [Freeze](knowledge/procedure/freeze.md) fixes a snapshot with checksums.
5. [Graph](knowledge/procedure/graph.md) builds the knowledge graph and validates it against the model.
6. [Checks](knowledge/procedure/checks.md) verifies entries and prepares what a person validates.
7. [Release](knowledge/procedure/release.md) selects what an audience may see, with code the case writes.
8. [Explore](knowledge/procedure/explore.md) builds views and search, with code the case writes.
9. [Derive](knowledge/procedure/derive.md) adds the derived layer, after which steps 4 to 8 run again.

[Case files](knowledge/procedure/case-files.md) says where a case writes and how it declares its namespace, [Human decisions](knowledge/procedure/human-decisions.md) lists what stays with the person, and [Pitfalls](knowledge/procedure/pitfalls.md) collects the failures seen so far.

A case is bound either to a region or a kind of material, and then asks what institutions hold and how deeply their sources describe it, which a reach records as the deepest level, or to a person or subject, and then asks which records connect with it wherever they are kept. The steps say where the two differ.

## Data model

The Findbuch model is an application profile with a small vocabulary of its own. It declares classes and properties in RDFS, value lists in SKOS and rules in SHACL, and it takes the text fields of a record from Dublin Core. It uses no reasoner and states no axioms beyond domain, range, subclass and sub-property statements.

- A source is a catalogue, database, edition or other place where metadata stand.
- A record is the captured entry of one source, a metadata record in the library sense, kept in the words of the source.
- A place of evidence is the exact spot in a source, with the date it was read.
- A claim is anything derived or concluded, with its producer, who asserts it and its status, and with its place of evidence where the source asserts it.
- A producer is the LLM agent, rule program or person that produced an entry.
- A decision is the dated record of a person's verdict. The status of every entry follows from the decisions, and without one a quantity or dating derived under confirmed rules is confirmed by rule.
- A rule is a procedure stated in words by which the survey selects records or derives claims.
- A reach says how much of a source the survey took, by which rule and down to which level the source describes it.
- A gap says that the survey has nothing from a source for something, and why, so that an unchecked source is not read as an empty one.
- A snapshot is the frozen state a graph describes.

These terms form the core every case needs. Building blocks add what only some cases need, such as quantities and datings, connections of a record with a person, family, body, place or subject, reconciliations with authority files, readings of agents, links between records, and representations, which are digital forms of what a record describes, such as an image, an IIIF manifest, a METS file or a text. All terms stand in one vocabulary file.

All terms of the model share one namespace, `https://chpollin.github.io/findbuch#`, with the prefix `findbuch:`. Every term resolves to its section of the specification page at https://chpollin.github.io/findbuch/, so `findbuch:Record` is `https://chpollin.github.io/findbuch#Record` and opens the section on Record. The page lists every class, property, value list and value with its labels, definition, scope note and rules, and the model files lie beside it, as https://chpollin.github.io/findbuch/core.ttl and so on. `tools/build_spec.py` builds the page from `model/`, and a GitHub Actions workflow publishes it from main. A case keeps its data and its own value lists in a namespace of its own. Most terms have a similar term in an established vocabulary and differ from it in a way that can be named, mostly because they describe a claim about a thing where the standard term describes the thing. [knowledge/model-alignment.md](knowledge/model-alignment.md) lists these correspondences. An export into standard forms does not exist yet.

[knowledge/model.md](knowledge/model.md) explains every term with a tested snippet, [knowledge/specification.md](knowledge/specification.md) states the user stories and competency questions the model must answer, and [model/README.md](model/README.md) describes the files.

## Model development

The model follows SAMOD, the Simplified Agile Methodology for Ontology Development (Peroni, 2017, https://doi.org/10.1007/978-3-319-54627-8_5). Each iteration starts from a scenario in plain language, states the questions the model must answer, and passes only when the example data conform and the questions return their expected answers. This work deviates from SAMOD in three respects. Validation uses SHACL without inference in place of a reasoner, the tests include wrong data that must be rejected and correct variations that must be accepted, and LLM agents fill the role of the ontology engineer. [knowledge/model-method.md](knowledge/model-method.md) describes the cycle.

## Status and limitations

- The model is a draft, version 0.9.1. It has been tested on invented test data, and earlier drafts were applied to the real data of the two reference cases.
- LLM agents wrote the knowledge base and the model, and a researcher decided their terms and shape. No person with archival or library subject knowledge has reviewed them, and no such review is planned.
- The procedure has been tried twice by a fresh agent on an invented case and revised from the findings each time. It has not yet carried a case of another person to the end. The reference code for snapshot, status and validation is distilled from the two reference cases and tested on invented data, and neither case has run it yet. For Release and Explore the template ships a projection build and a viewer, tested on the invented fixture, and no search. Neither step has yet been run in a reference case on a graph in the model.
- Validating the graphs of the two reference cases against the shapes shows that they do not yet conform. The remaining violations are missing producer details, locators, days of reading and reach figures in the data. The validation does not show how often a record was captured wrongly, since no rate of capture errors against the sources has been measured, and every entry in both cases is a proposal.
- The rules catch typical errors of agents. Whether a quoted wording really stands in the source, whether a place of evidence is exact, whether an agent's answer is correct and whether the questions are the right ones remain judgements for people. [knowledge/model-method.md](knowledge/model-method.md#limits-of-the-rules) lists these limits.
- The alignment with established vocabularies rests in part on the PROV-O and SKOS definitions, on ISAD(G) and EDM read in full and on summaries of other specifications fetched at their sources, and for the rest on a partial reading. No person with knowledge of these vocabularies has checked it.

## License and citation

Text and documentation are under CC BY 4.0, see [LICENSE](LICENSE). Code is under MIT, see [LICENSE-MIT](LICENSE-MIT). [CITATION.cff](CITATION.cff) says how to cite the repository.
