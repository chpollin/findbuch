# Findbuch. Agent-Built Finding Aids as Knowledge Graphs

A Findbuch in the sense of this repository aggregates metadata records from many sources, such as catalogues, inventories, databases, editions, bibliographies and aggregators. It never holds the originals. A person searches it to learn what is documented where, how deeply, and how far each entry can be trusted. In archival usage a Findbuch is the finding aid of a single holding. Here the word names a register across many sources.

This repository is a template. It holds the procedure by which LLM agents in an AI harness build such a Findbuch together with a researcher, and the data model the result is written in. Someone with a subject of their own clones the repository, hands the start prompt to a harness such as Claude Code, and is guided through a first complete pass.

Everything here is a draft. LLM agents wrote the procedure and the model, a researcher corrected them at the points that determined their shape, and no person with archival or library subject knowledge has validated them.

## The idea

The work runs in two layers.

- The captured layer takes each record from its source unchanged, with its text fields as the source words them, its source and the exact place where it stands. This layer alone gives a first searchable Findbuch.
- The derived layer holds what agents read out of the records afterwards, such as quantities, datings, connections with persons and subjects, and matches with authority files. Each derived claim points back to the record and the field it came from.

Three rules hold throughout.

- Everything an agent produces is a proposal. Only a person confirms, doubts or rejects, by a dated decision.
- Every claim says whether the source asserts it or the survey concluded it.
- The survey records its own gaps. A source that was not checked, a search without result and an absence the source states are three different things, and for each source the Findbuch says how much of it was taken.

Several agents work on a case in separate roles. One surveys the sources, one derives, one checks entries against their places of evidence, one builds, and one uses the result as a stranger would. The working assumption of the method is that this knowledge structure, with fixed terms, proposals and marked gaps, lets one person stay in control of work done by several agents. The author has observed this in the two reference cases. It has not been tested by comparison.

## Start

Clone the repository, open it in an AI harness that can read and write files and run commands, and give it the start prompt in [SETUP.md](SETUP.md). The agent reads the procedure, clarifies the case with you and carries one source through all steps, up to a view you can open locally.

The checks of the model run from a fresh checkout and need Python with `rdflib` and `pyshacl`.

    python -X utf8 tests/check_example.py
    python -X utf8 tests/check_questions.py
    python -X utf8 tests/check_context.py
    python -X utf8 tests/check_snippets.py
    python -X utf8 tests/check_definitions.py
    python -X utf8 tests/check_links.py

## What the repository holds

| Path | Holds |
|---|---|
| [SETUP.md](SETUP.md) | the start prompt that sets up a case |
| [AGENTS.md](AGENTS.md) | the working rules for every agent in the repository |
| [knowledge/](knowledge/INDEX.md) | the knowledge base of the template, with the model documents, the specification and the procedure in [knowledge/procedure/](knowledge/procedure/overview.md), continued by your case in `knowledge/case/` |
| [model/](model/README.md) | the model files and the JSON-LD context |
| [tests/](tests/README.md) | the checks of the model and the documents, with invented test data |

`model/`, `tests/` and the template's own documents in `knowledge/` stay as they are in a case. What holds in one case goes into `knowledge/case/`.

## The procedure

Each document is an instruction to the agent. It names what the agent does, what it checks and what it puts before the person for a decision. [Overview](knowledge/procedure/overview.md) is the entry.

1. [Scope](knowledge/procedure/scope.md) settles the kind of case, the subject and the rule for what belongs to it.
2. [Sources](knowledge/procedure/sources.md) profiles each source with its selection rule and reach.
3. [Survey](knowledge/procedure/survey.md) writes the captured layer, record by record.
4. [Freeze](knowledge/procedure/freeze.md) fixes a snapshot with checksums.
5. [Graph](knowledge/procedure/graph.md) builds the knowledge graph and validates it against the model.
6. [Checks](knowledge/procedure/checks.md) verifies entries and prepares what a person validates.
7. [Release](knowledge/procedure/release.md) selects what an audience may see.
8. [Explore](knowledge/procedure/explore.md) builds views and search.
9. [Derive](knowledge/procedure/derive.md) adds the derived layer, after which steps 4 to 8 run again.

[Case files](knowledge/procedure/case-files.md) says where a case writes and what each entry holds, [Human decisions](knowledge/procedure/human-decisions.md) what stays with the person, [Pitfalls](knowledge/procedure/pitfalls.md) the failures seen so far, and the [index](knowledge/INDEX.md#terms) the words the procedure adds to the model.

A case is either bound to a region or a kind of material, and then asks what institutions hold and how deeply they describe it, or bound to a person or subject, and then asks which records connect with it wherever they are kept. The steps say where the two differ.

## The model

Findbuch Core is an application profile with a small vocabulary of its own. It declares classes and properties in RDFS, value lists in SKOS and rules in SHACL, and it takes the text fields of a record from Dublin Core. It serves the exchange and mapping of data and guides the agents that fill it. It adds no logical axioms and uses no reasoner.

Its central things are these.

- A source is a catalogue, database, edition or other place where metadata stand.
- A record is one metadata entry as its source gives it.
- An item is the physical object records are about. It appears only where a person has confirmed that several records describe the same object.
- A representation is a digital form of what a record describes, such as an image, an IIIF manifest, a METS container or a text.
- A claim is anything derived or concluded, with its producer, its status and the place of its evidence.

Two extensions add what only some cases need. Holdings adds the level of a record and the state of description. Relations adds the statement that connects a record with a person, body, place or subject.

[model/README.md](model/README.md) describes the files, [knowledge/model.md](knowledge/model.md) explains every term, and [knowledge/specification.md](knowledge/specification.md) states the user stories and competency questions the model must answer.

## How the model is developed

The model follows SAMOD, the Simplified Agile Methodology for Ontology Development (Peroni, 2017, DOI 10.1007/978-3-319-54627-8_5). Each step starts from a scenario in plain language, states the questions the model must answer, and passes only when the example data conform and the questions return their expected answers. [knowledge/model-method.md](knowledge/model-method.md) describes the cycle and where this work deviates from it. Validation uses SHACL without inference, the tests include wrong data that must be rejected and correct data that must be accepted, and LLM agents fill the role of the engineer.

## State and limits

- The procedure has been tried once by a fresh agent and revised from its findings. It has not yet carried a case of another person to the end.
- The model has been tested on its invented test data and on the real data of one case. An independent review found errors in two earlier drafts, and the current draft takes them up.
- The rules catch typical errors of agents. They do not make data trustworthy. Whether a quoted wording really stands in the source, whether a place of evidence is exact and whether the questions are the right ones are judgements for people, and [knowledge/model-method.md](knowledge/model-method.md#limits-of-the-rules) lists these limits.
- The namespaces of the model are placeholders.
- The review by people with subject knowledge is open.

The procedure is drawn from two cases of one author, a regional case and a case on one historical person. Both appear here only in invented form.

## Licence and citation

Text and documentation are under CC BY 4.0, see [LICENSE](LICENSE). Code is under MIT, see [LICENSE-MIT](LICENSE-MIT). [CITATION.cff](CITATION.cff) says how to cite the repository.
