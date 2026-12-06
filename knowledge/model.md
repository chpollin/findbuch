---
title: Findbuch model
project:
  name: Findbuch
  repository: findbuch-template
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-05
updated: 2026-12-06
language: en
version: "0.3.0"
generated-with: Claude Code (Claude Opus 5.5)
template:
  name: Domain knowledge template
  version: "0.3"
  url: https://dhcraft.org/Promptotyping/templates/domain-knowledge.md
related: [model-alignment, model-method, specification]
---
# Findbuch model

This document explains draft 0.7 of the Findbuch model one pattern at a time. Each pattern says in plain language what situation it records, gives the classes and value lists it uses with their definitions and scope notes, and shows a Turtle snippet. The definitions and scope notes are quoted from [model/core.ttl](../model/README.md), which is canonical, and `tests/check_definitions.py` fails when a quotation here differs from it. The correspondences with established vocabularies are in [model-alignment.md](model-alignment.md), and how the model is developed and tested is in [model-method.md](model-method.md).

## Three levels

The model keeps apart three levels of what a Findbuch says.

- Description. What a source says. A source, its records and their places of evidence, and the claims the source asserts, such as the extent an entry states.
- Survey. What the survey reads or states. The claims the survey concludes, the readings of agents and rule runs, the rules, what was not found and how much of each source was taken.
- Checking. Who checks and who decides. The producer of every entry, the outcome of a reading that checks a claim, and the decisions of persons, from which the status of every record, claim and rule follows.

## Overview

```text
                         Source
                           ^
                           | inSource
                           |
   PlaceOfEvidence <---- Record <------ within (another Record)
         ^      evidence   ^  ^
         |                 |  | links, original
         | evidence        |  +--------------------- Link
         |                 | ofRecord
         +------------- Claim: Quantity, Dating, Statement, Reconciliation,
                           |   Representation, EmptyResult, Reach, Link
                           | basedOn
                           v
                        Reading ---- readingOf ---> Record, Claim or PlaceOfEvidence

   Decision ---- decides ---> Record, Claim or Rule
   every entry ---- producedBy ---> Producer: LLMAgent, RuleRun or PersonProducer
   every entry ---- inSnapshot ---> Snapshot
   Record, Claim ---- byRule ---> Rule
```

The core is what every case needs, the classes `findbuch:Source`, `findbuch:Record`, `findbuch:PlaceOfEvidence`, `findbuch:Claim`, `findbuch:Producer` with `findbuch:LLMAgent`, `findbuch:RuleRun` and `findbuch:PersonProducer`, `findbuch:Decision` and `findbuch:Snapshot`. A case adds the building blocks it needs.

- Derivation. `findbuch:Quantity`, `findbuch:Dating` and `findbuch:Rule`.
- Relations. `findbuch:Statement` and `findbuch:Reconciliation`.
- Digital forms. `findbuch:Representation`.
- Gaps of the survey. `findbuch:EmptyResult` and `findbuch:Reach`.
- Readings. `findbuch:Reading`.
- Belonging together. `findbuch:Link`.

All terms stand in one vocabulary file and are checked by one shapes file. A building block a case does not use costs it nothing.

## How the model is built

The Findbuch model is an application profile with a small vocabulary of its own. It declares RDFS classes and properties, SKOS value lists and SHACL shapes, and takes the text fields of a record from Dublin Core terms. It adds no logical axioms beyond its subclass and sub-property relations to PROV-O and Dublin Core and assumes no reasoner. Validation runs with inference none and with the model file loaded into the data graph, so that SHACL class targets follow `rdfs:subClassOf` and no declared range makes a node an instance of a class.

The vocabulary has one namespace, `findbuch:`, for all classes, properties and value lists, and its address `https://example.org/findbuch/` is a placeholder. The ontology header gives title, description, licence, version and dates, and every class and property names the ontology with `rdfs:isDefinedBy`. The naming rule keeps the four kinds of term apart. A class is written UpperCamel and a property lowerCamel, and neither has a hyphen or ends in List. A value list is its stem followed by List, and a value is the stem of its list, a hyphen and its name, so the property `findbuch:status`, the list `findbuch:statusList` and the value `findbuch:status-proposal` cannot share a name. The stem is the name of the property the list serves wherever the list serves one. The shapes have a prefix of their own, `fbs:`, with an address outside the vocabulary namespace.

The data of a case and the value lists of the case live in one case namespace with a short prefix. In the snippets and the test data the prefix `ex:` stands for this case namespace. It belongs to an invented case and has the address `https://example.org/case/`, and it is a placeholder in every snippet. A real case replaces it with a prefix named after the case, such as `styria:`, and never writes `ex:` into its own data. The lists of the invented case follow the same naming rule as the model, as in `ex:objectKindList` and `ex:objectKind-letter`. How a real case declares its prefix is described in [Case files](procedure/case-files.md#how-a-case-declares-its-namespace).

The model keeps its own terms and names the closest established term for each of them as an alignment. Where a class is a subclass of a PROV-O class, as a claim is a `prov:Entity` and a reading a `prov:Activity`, the axiom is stated, and so are two sub-properties of Dublin Core, `findbuch:within` of `dcterms:isPartOf` and `findbuch:decidedOn` of `dcterms:created`. Every other correspondence is given with `rdfs:seeAlso`, which entails nothing, and a comment names the difference.

A Findbuch aggregates metadata records from many sources and never holds the originals. The record is the captured layer. It keeps what the source says, interprets nothing, and its shape is closed, so a record carries no property the model does not name for records. Everything the survey reads out of a record is a derived claim that points to it.

Three terms collide with an established use of the same word. A source is always the source of metadata, while in German historical usage a Quelle often means the original. A record is the described thing as one source describes it. In RiC-O a finding aid and its entries are themselves records, record resources that describe a separate node for the described thing, and a Findbuch record is neither that entry as a document nor the identified thing. A link of the kind copy concerns the metadata entry one source passes on from another, while a handwritten or photographic copy of a document is a form of transmission.

The snippets are Turtle, because Turtle shows a pattern more readably than JSON-LD. They use the prefixes `findbuch:`, `ex:`, `auth:` (`https://example.org/authority/`), `schema:`, `skos:`, `dcterms:`, `rdfs:` and `xsd:` without declaring them. A snippet that rests on nodes of the test data names them in a comment above it, and `tests/check_snippets.py` validates every snippet against the shapes, as [tests/README.md](../tests/README.md#snippets-and-definitions) describes. How a case delivers the same data as JSON-LD is shown once, in [Case files](procedure/case-files.md#how-a-case-declares-its-namespace).

## Core

### A record as the source gives it

The catalogue of the estate of Anna Beispiel opens with an entry for the estate as a whole, which reads "NL 12. Nachlass Anna Beispiel, 1880–1925. 53 Schreiben. Stadtarchiv Musterstadt". The survey keeps this text unchanged as the quote of a record, copies identifier, title, date, extent and holder as the entry words them, gives the level the catalogue gives, and records the page where the entry stands and the day it was read. It interprets nothing, so the date and the extent stay strings of words and become a dating and a quantity only as derived claims. Every piece of the estate is captured the same way and placed within this record, because the catalogue lists it there.

```text
   Source "Katalog Nachlass Anna Beispiel"
      ^
      | inSource
   Record  ---- evidence ---->  PlaceOfEvidence "S. 3, Zusammenfassung", read on 2026-01-08
      |  quote, dcterms:title, dcterms:identifier, dcterms:date, dcterms:extent, holderText
      |  level, selectionState, skos:note, rdfs:seeAlso
      +---- within ---->  a record of the same or another source
```

#### Source

`findbuch:Source`, German working word Quelle.

> A catalogue, inventory, database, edition, bibliography or portal in which entries stand.

A source is the container of entries and never the institution that publishes it. An institution whose finding aids are not yet identified is entered as a source named after it, until its finding aids are known.

A source needs a title, read from the document, and may give its licence and its `findbuch:landingPage`. It may name its kinds with `findbuch:sourceKind`, which is recommended and left out where nothing states the kind and naming one would be an inference.

#### Record

`findbuch:Record`, German working word Nachweis.

> The description one source gives of one thing, kept as that source gives it.

A record stands for the described thing as this source sees it, in the way a proxy does in the Europeana Data Model, but it makes no statement about which object that is. Its text fields are the statements of the source about the thing. A record is not the catalogue entry as a document. Where the entry stands is said by its source and its place of evidence. Two sources describing the same holding give two records.

A record names its source with `findbuch:inSource` and its place of evidence in that source with `findbuch:evidence`. Its texts are the `findbuch:quote` of the entry, required where the source has running entry text, and the fields `dcterms:title`, `dcterms:description`, `dcterms:identifier`, `dcterms:extent`, `dcterms:date` and `findbuch:holderText`, each a plain literal in the words of the source. A source that gives fields and no running text, as a database does, gives a record without a quote, and a record carries at least one of quote, title, description and identifier. A record does not say who asserts it, since it is by definition what the source says, and its closed shape rejects `findbuch:assertedBy`. It may give `findbuch:landingPage`, `findbuch:level`, `findbuch:objectKind`, `findbuch:transmission`, `findbuch:access` and `findbuch:selectionState` as the source gives them. A record may carry `skos:note` for working notes and open questions of the survey, which are never released without a grant, and `rdfs:seeAlso` for a further place where the entry is documented.

A record may sit within another record with `findbuch:within`, as the source orders it. The other record may lie in another source, as a portal entry may belong under the holding a finding aid describes, and the own place of evidence of a record still stays in its own source. This says nothing about how the originals are grouped. The status of a record concerns the capture. Confirmed means that a person compared the captured record with the source, rejected that it was captured wrongly, and neither says whether the source is right. A record may name the readings its capture rests on, such as the run of a parser that split the entry into fields.

#### Place of evidence

`findbuch:PlaceOfEvidence`, German working word Fundstelle.

> The exact spot in a source where something stands, with the day it was read.

It is free text in the terms of the source, such as a page, a record number or a field. It is not a selector that software can resolve.

It names its source with `findbuch:inSource`, the spot with `findbuch:locator` and the day with `findbuch:readOn`, and it may give the `findbuch:checksum` of the retrieved file. The place of evidence of a derived claim may lie in another source than its record.

#### Selection state of a record

`findbuch:selectionStateList`, German working word Auswahlstand.

> Whether the selection rule selected a record or the survey captured it as a candidate.

- `findbuch:selectionState-selected`, selected. The selection rule selected the entry.
- `findbuch:selectionState-candidate`, candidate. The selection rule did not select the entry, but the survey captured and judged it.

The list is open. A case that keeps finer states, such as a holding known only from a directory entry or a group kept as a search hint, adds them in a scheme that extends this one. The name avoids "scope", which archivists read as the scope and content element of ISAD(G).

#### Kind of source

`findbuch:sourceKindList`

> What kind of source a source is.

- `findbuch:sourceKind-findingAid`, finding aid. A catalogue, inventory or database by which a holder describes what it keeps.
- `findbuch:sourceKind-aggregator`, aggregator.
- `findbuch:sourceKind-edition`, edition.
- `findbuch:sourceKind-bibliography`, bibliography.
- `findbuch:sourceKind-report`, report or study.
- `findbuch:sourceKind-dataset`, dataset.

The list is open, and a case adds kinds of its own in a scheme that extends it. A source may have several kinds, such as a calendar of charters that is edition and finding aid at once.

#### Level of description

`findbuch:levelList`, German working word Beschreibungsebene.

> The level at which a record describes material, from the holding down to the single piece.

- `findbuch:level-holding`, holding.
- `findbuch:level-part`, part of a holding.
- `findbuch:level-unit`, file, volume or folder. A folder, box, volume or file described as one. It is one level among others and not the unit of description in general, which may stand at any level.
- `findbuch:level-piece`, single piece.

The list is open, and a case adds levels of its own in a scheme that extends it. Only the core levels are ordered, by `skos:broader`, and only between them do the shapes check that a record is not placed within a record of a narrower level. The level is given as the source gives it.

#### Object kind

`findbuch:objectKindList`

> What kind of object a record describes, as the source classifies it.

The list is open and has no values in the core, and a case adds the object kinds of its sources in a scheme that extends it. An object kind is given only where the source classifies the entry.

#### Form of transmission

`findbuch:transmissionList`, German working word Überlieferungsform.

> In which form a document is handed down, as far as the source states it.

- `findbuch:transmission-original`, original.
- `findbuch:transmission-draft`, draft.
- `findbuch:transmission-copy`, contemporary copy.
- `findbuch:transmission-laterCopy`, later handwritten copy. A copy written by hand long after the original. For example a copy of a medieval charter written in the nineteenth century.
- `findbuch:transmission-reproduction`, later reproduction. A photographic or technical reproduction, such as a photocopy.

It concerns the document. A record that passes on the metadata entry of another source is a link of the kind copy.

#### Access

`findbuch:accessList`

> Whether the material a record describes may be consulted, as far as the source states it.

- `findbuch:access-open`, open.
- `findbuch:access-restricted`, restricted.

#### In Turtle

The LLM agent that captured the record and the snapshot it stands in are explained in the next section, and the other snippets name these nodes in their fixture comment.

```turtle
ex:catalogue a findbuch:Source ;
    findbuch:sourceKind findbuch:sourceKind-findingAid ;
    dcterms:title "Katalog Nachlass Anna Beispiel" ;
    dcterms:license <https://creativecommons.org/publicdomain/zero/1.0/> ;
    findbuch:landingPage <https://example.org/catalogue/nl12> .

ex:agent a findbuch:LLMAgent ;
    findbuch:model "example-model-1" ;
    findbuch:promptChecksum "sha256:5555 (invented)" .

ex:snap a findbuch:Snapshot ;
    findbuch:manifestChecksum "sha256:0000 (invented)" .

ex:p1 a findbuch:PlaceOfEvidence ;
    findbuch:inSource ex:catalogue ;
    findbuch:locator "S. 3, Zusammenfassung" ;
    findbuch:readOn "2026-01-08"^^xsd:date ;
    findbuch:checksum "sha256:1111 (invented)" .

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
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot ex:snap .
```

A regional portal gives a letter of the estate as fields only, without running entry text. Its record has no quote, belongs under the holding record of the catalogue, carries a working note and names a second address of the entry.

<!-- fixture: ex:portal ex:r-estate ex:agent ex:snap -->
```turtle
ex:p-letter-portal a findbuch:PlaceOfEvidence ;
    findbuch:inSource ex:portal ;
    findbuch:locator "Objekt 0411" ;
    findbuch:readOn "2026-01-10"^^xsd:date .

ex:r-letter-portal-2 a findbuch:Record ;
    findbuch:inSource ex:portal ;
    findbuch:within ex:r-estate ;
    dcterms:identifier "0411" ;
    dcterms:title "Brief, Anna Beispiel an Carl Muster" ;
    dcterms:date "1922" ;
    findbuch:access findbuch:access-open ;
    findbuch:transmission findbuch:transmission-original ;
    skos:note "The catalogue lists no letter of 1922. Ask the archive." ;
    rdfs:seeAlso <https://example.org/portal/permalink/0411> ;
    findbuch:evidence ex:p-letter-portal ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot ex:snap .
```

The questions US-02, US-03 and US-13 of the [specification](specification.md#epics-and-user-stories) ask how a source orders the records of a holding, where an entry stands and which records name a holder.

### Claims, producers and decisions

The image database of the Musterbibliothek is read by a deterministic program under two rules, one selecting entries by a subject heading and one counting in the units the database uses. An archivist confirms the counting rule and leaves the selection rule a proposal, because it misses records that use another name form, so everything produced under the selection rule stays a proposal. In the catalogue an LLM agent proposed that a museum report and a catalogue entry describe one letter, and the archivist rejected this with the question the decision settles and an answer in words. Another time the archivist decided with a time of day, so that a correction on the same day can follow.

#### Claim

`findbuch:Claim`, German working word Angabe.

> Anything the survey states beyond copying an entry.

Every claim says who produced it, whether the source asserts it or the survey concluded it, where its evidence stands, and its current status. What a source says counts as content, what the survey concludes as information in the sense of symogih. A claim made by an agent is a proposal until a person decides.

A record is no claim, since a record copies an entry. Every claim says with `findbuch:assertedBy` whether the source asserts it or the survey concluded it. What the source asserts has a place of evidence, and where a source has several voices, `findbuch:assertingParty` says which of them asserts. A derived claim names its record with `findbuch:ofRecord` and may name the captured field it was read from with `findbuch:fromField`, and then it repeats the words it read in its `findbuch:quote`. A claim never overwrites another claim, contradicting claims stand side by side, and every claim may carry working notes in `skos:note`.

#### Producer

`findbuch:Producer`, German working word Urheber.

> Who produced a record, claim, rule, reading or decision in the survey: an LLM agent with the exact name of the LLM, a run of rules, or a person with a role.

A producer is someone working on the Findbuch and never a person the records are about.

A node is never both a person and an LLM agent or rule run, and never both an LLM agent and a rule run. The property `findbuch:producedBy` serves records, claims, rules, decisions and readings alike. On an entity it corresponds to `prov:wasAttributedTo` and on a reading, which is an activity, to `prov:wasAssociatedWith`, so it is a sub-property of neither.

#### LLM agent

`findbuch:LLMAgent`

> A session of an LLM agent, with the exact name of the LLM.

It names the LLM with `findbuch:model` and may give the `findbuch:promptChecksum` of the brief it started from.

#### Rule run

`findbuch:RuleRun`

> A run of a deterministic program that applied one or more rules.

Every record or claim a rule run produced names the rules it was produced by with `findbuch:byRule`.

#### Person

`findbuch:PersonProducer`

> A person who produces or decides in the survey, recorded by role.

A person is recorded with `findbuch:role` and institution and without a name. The model cannot verify that a node typed as a person is one. The shapes only reject a person node that carries what belongs to an LLM agent or a rule run, and the procedure must ensure that only a person is recorded as a person.

#### Decision

`findbuch:Decision`, German working word Entscheidung.

> The dated act by which a person confirms, doubts or rejects a record, a claim or a rule.

Only a person decides. Decisions accumulate, and the current status follows from the latest.

A decision names what it `findbuch:decides`, its `findbuch:verdict` and when it was `findbuch:decidedOn`, and it may state the `findbuch:question` it settles and its `findbuch:answer` in words. A record, claim or rule leaves the status proposal only if a person produced it, if the latest decision of a person gives that status, or, for confirmed, if a rule run produced it and all the rules it names are confirmed. A name-match statement is confirmed only through a person, and a check by another agent session does not decide. Decisions are ordered by their written value, so a decision with a date only counts as earlier than one with a time on that day. The value is always written with its datatype, `xsd:date` or `xsd:dateTime`.

#### Snapshot

`findbuch:Snapshot`, German working word Eingefrorener Stand.

> A frozen state of the register with the checksum of its manifest.

Every record, claim, reading and decision names the snapshots it belongs to.

A snapshot is identified by its `findbuch:manifestChecksum`, and an entry names it with `findbuch:inSnapshot`. The status of an entry is its current status, and the status it had in an earlier snapshot follows from the dated decisions. The register is written without `findbuch:inSnapshot`. The build creates the snapshot node with the checksum of the manifest it was built from and adds `findbuch:inSnapshot` to every entry, so the snippets show entries as the built graph holds them.

#### Who asserts

`findbuch:asserterList`

> Who asserts a claim, the source or the survey.

- `findbuch:asserter-source`, the source. The source says it. The claim has a place of evidence.
- `findbuch:asserter-survey`, the survey. The survey concluded, counted or measured it. The source does not say it.

#### Asserting party within a source

`findbuch:assertingPartyList`

> Who within a source asserts a claim the source asserts, such as a cataloguer, an editor or a community.

The list is open and has no values in the core. A case adds parties in a scheme that extends this one.

#### Status

`findbuch:statusList`

> How far a record, claim or rule holds, given as its current status and as the verdict of a decision.

- `findbuch:status-proposal`, proposal.
- `findbuch:status-confirmed`, confirmed.
- `findbuch:status-doubted`, doubted.
- `findbuch:status-rejected`, rejected.

The `findbuch:status` is the current one, and an earlier status follows from the dated decisions of persons.

#### In Turtle

An LLM agent needs exactly one model name, and a person at least one role and no model or prompt checksum. A rule needs its `findbuch:ruleText` and a status. A rule run needs nothing of its own, and every claim it produces names the rules it applied, so here the rule run that applied the confirmed rule produces a confirmed dating.

<!-- fixture: ex:r-estate ex:p1 ex:catalogue ex:agent ex:snap -->
```turtle
ex:expert a findbuch:PersonProducer ;
    findbuch:role "Archivist, Stadtarchiv Musterstadt" .

ex:run-dates a findbuch:RuleRun .

ex:d-estate a findbuch:Dating ;
    findbuch:ofRecord ex:r-estate ;
    findbuch:fromField dcterms:date ;
    findbuch:quote "1880–1925" ;
    findbuch:earliest "1880"^^xsd:gYear ;
    findbuch:latest "1925"^^xsd:gYear ;
    findbuch:evidence ex:p1 ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy ex:run-dates ;
    findbuch:byRule ex:rule-years ;
    findbuch:status findbuch:status-confirmed ;
    findbuch:inSnapshot ex:snap .

ex:rule-years a findbuch:Rule ;
    findbuch:ruleText "Read a date written as two years joined by a dash as the earliest and the latest year." ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-confirmed .

ex:dec-years a findbuch:Decision ;
    findbuch:decides ex:rule-years ;
    findbuch:verdict findbuch:status-confirmed ;
    findbuch:question "Does the rule read every date of the form 1880–1925 correctly?" ;
    findbuch:answer "Yes, checked on the entries of the estate." ;
    findbuch:producedBy ex:expert ;
    findbuch:decidedOn "2026-01-21T09:15:00"^^xsd:dateTime ;
    findbuch:inSnapshot ex:snap .
```

The questions US-11, US-12 and US-20 ask what persons decided, which entries rest on a rule nobody confirmed and who produced the entries of a snapshot.

## Building blocks

### Derivation

The entry of the estate states 53 writings without a qualifier, while the survey counts 55 records in the catalogue. The stated and the counted numbers differ, and both stay side by side, each in its own unit and each saying whether the source stated it or the survey counted it. The edition writes that the estate holds about 20 letters of Carl Muster, which is a quantity with precision approximate for a part of the holding. The catalogue dates the estate 1880–1925, which becomes a dating with two bounds. A newspaper clipping in the estate is dated only "vor 1900", so its dating has a latest bound and no earliest, and it lies within a span until 1900 and never within the years 1890 to 1900.

```text
   Record r-estate                         Quantity q-stated
     dcterms:extent "53 Schreiben" <-----    ofRecord r-estate, fromField dcterms:extent
                                             quote "53 Schreiben", value 53, countingUnit pieces
                                             assertedBy the source, evidence p1, status proposal
```

#### Quantity

`findbuch:Quantity`, German working word Mengenangabe.

> A number read from the extent a source states, with its counting unit and precision.

It repeats the words it was read from and may name the part of the holding it refers to. It is a reading of a text, or a count the survey made of its own records, and never a count of the material.

A quantity gives its `findbuch:value` and its `findbuch:countingUnit`. Its `findbuch:precision` is optional and left out where the source gives the number without a qualifier, since a default value would be an invention. What the number refers to, such as the letters of one writer within a holding, is said in words with `findbuch:refersTo`. Two differing statements of an extent are two quantities, each with its own asserter. The survey may also count what it captured, such as the records of a source in the catalogue. Such a quantity is asserted by the survey and counts records, never sheets or pieces it has not seen. Quantities in unlike units are never added.

#### Dating

`findbuch:Dating`, German working word Datierung.

> The earliest and latest date within which a source places the thing, read from its date text.

It bounds an uncertain date and does not describe a period of activity.

A dating gives `findbuch:earliest`, `findbuch:latest` or both. A dating with one bound says nothing about the other, and it lies within a span only as far as its known bound shows it. Each bound is an `xsd:gYear` or an `xsd:date` and is always written with its datatype, since a plain string could be either. A dating may carry a precision, as approximate for a source that writes ca., and may say with `findbuch:refersTo` what it dates, such as a postmark, a print or a run, where that differs from what the record describes.

#### Rule

`findbuch:Rule`, German working word Regel.

> The text of a rule by which records are selected or claims derived, with a status of its own.

A claim a rule run produced names its rules, so that the claims of a faulty rule can be found.

#### Counting unit

`findbuch:countingUnitList`, German working word Zähleinheit.

> The unit in which a quantity or a reach counts.

- `findbuch:countingUnit-records`, records.
- `findbuch:countingUnit-pieces`, pieces.
- `findbuch:countingUnit-sheets`, sheets.
- `findbuch:countingUnit-boxes`, boxes.

The list is open, and a case adds units of its own in a scheme that extends it.

#### Precision

`findbuch:precisionList`

> How exactly the number of a quantity or the bounds of a dating are meant.

- `findbuch:precision-exact`, exact.
- `findbuch:precision-approximate`, approximate. For a source that writes ca.
- `findbuch:precision-lowerBound`, at least.
- `findbuch:precision-upperBound`, at most.

Two differing statements of an extent are two quantities, each with its own asserter, and never one quantity with a precision.

#### In Turtle

<!-- fixture: ex:r-estate-ed ex:p15 ex:edition ex:agent ex:snap -->
```turtle
ex:q-ed-letters-2 a findbuch:Quantity ;
    findbuch:ofRecord ex:r-estate-ed ;
    findbuch:fromField findbuch:quote ;
    findbuch:quote "etwa 20 Briefe von Carl Muster" ;
    findbuch:value 20 ;
    findbuch:countingUnit findbuch:countingUnit-pieces ;
    findbuch:precision findbuch:precision-approximate ;
    findbuch:refersTo "letters of Carl Muster" ;
    findbuch:evidence ex:p15 ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot ex:snap .
```

<!-- fixture: ex:r-estate ex:agent ex:snap -->
```turtle
ex:q-estate-records a findbuch:Quantity ;
    findbuch:ofRecord ex:r-estate ;
    findbuch:value 55 ;
    findbuch:countingUnit findbuch:countingUnit-records ;
    findbuch:precision findbuch:precision-exact ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot ex:snap .
```

The questions US-04 and US-14 ask for the quantities of a record and for the records of a period.

### Relations

The image database of the Musterbibliothek indexes a miniature under its controlled term for Duke Mustermund, and its cataloguers assert that it depicts him. A register of narrative sources lists the work "Admonitio Mustermundi" under "Mustermund, Herzog" without saying whether the duke wrote it, is its subject or is only mentioned, so its statement names three meanings and stays open until a person decides. A research data repository describes a corpus "including the Vita Mustermundi", and the survey connects the dataset with the duke from the agreement of the name alone, which is a lead that only a person may confirm. The register of an edition gives an authority identifier for Carl Muster, so the source asserts that the local node for him matches that entry. For the duke the survey found two authority entries itself, so its reconciliation names both and stays open.

What a connection means, how the source evidences it and how well the identity is controlled are three independent axes.

#### Statement

`findbuch:Statement`, German working word Aussage.

> The connection of a record with a person, body, place or subject, with what the connection means, such as sender or addressee.

It records that a source or the survey makes this connection. It does not identify the person. That is the task of a reconciliation.

A statement names its local node with `findbuch:entity`, what the connection means with `findbuch:meaning`, how the source evidences it with `findbuch:evidenceType` and how well the identity is controlled with `findbuch:linkControl`. With one meaning it states that meaning. With several it is open, and its values are the candidates. Facts about the person or subject itself, such as dates of life, are excluded.

#### Reconciliation

`findbuch:Reconciliation`, German working word Abgleich mit Normdaten.

> The proposal that a local person, body, place or subject node corresponds to an entry in an authority file.

Several candidates may stand side by side. A confirmed reconciliation is still a claim and no identity statement in the logical sense.

It names the local node with `findbuch:entity` and each authority entry with `findbuch:candidate`. Confirming an open reconciliation confirms only that the match is among its candidates. Two authority files for one person are two reconciliations. The source asserts it when the source gives the identifier, and the survey asserts it when it found the candidates itself, and then it may stand without a record.

#### Meaning of a connection

`findbuch:meaningList`

> What the connection of a record with a person, body, place or subject means, such as sender, holder or subject.

The list is open and has no values in the model. A case adds its meanings in a scheme that extends it.

#### Type of evidence

`findbuch:evidenceTypeList`

> How the source evidences a connection.

- `findbuch:evidenceType-field`, structured field. The source has a field for this relation.
- `findbuch:evidenceType-index`, index or subject heading. The source lists the record under a heading or in a register, often without saying in what sense.
- `findbuch:evidenceType-text`, running text. The relation is read from a title, note or description.

The list is open, and a case adds types of its own in a scheme that extends it.

#### Control of the link

`findbuch:linkControlList`

> How well the identity of the person, body, place or subject in a connection is controlled.

- `findbuch:linkControl-authority`, authority identifier given by the source. The source gives an identifier of an authority file for the person, body, place or subject. Only on a statement the source asserts, since the source gives the identifier.
- `findbuch:linkControl-sourceTerm`, controlled term of the source. The source names the person, body, place or subject with a term it controls, such as a register heading.
- `findbuch:linkControl-nameMatch`, name match. Only the string agrees. A lead, never a confirmed identity without a person.

A printed name heading is a controlled term of the source where the source files its entries under it, as a register or index does. A name an agent reads in the text of an entry is a name match, however it is printed.

#### Local nodes

A local node stands for a person, body, place or subject within one case, and reconciliations and statements point to it. It has a type and a label and nothing else the model requires. The type is a class of schema.org, such as `schema:Person`, `schema:Organization`, `schema:Place` or `schema:CreativeWork`, or `skos:Concept` for a subject. The label is `schema:name`, `skos:prefLabel` or `rdfs:label`. The model declares no class of its own for local nodes, and the shapes reject a local node typed with a class of the model. Facts about the person or place, such as dates of life, stay out of the Findbuch.

#### In Turtle

<!-- fixture: ex:r-dataset ex:p8 ex:dataRepo ex:mustermund ex:agent ex:snap -->
```turtle
ex:st-dataset-subject a findbuch:Statement ;
    findbuch:ofRecord ex:r-dataset ;
    findbuch:fromField dcterms:description ;
    findbuch:quote "Vita Mustermundi" ;
    findbuch:entity ex:mustermund ;
    findbuch:meaning ex:meaning-subject, ex:meaning-mentioned ;
    findbuch:evidenceType findbuch:evidenceType-text ;
    findbuch:linkControl findbuch:linkControl-nameMatch ;
    findbuch:evidence ex:p8 ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot ex:snap .
```

<!-- fixture: ex:agent ex:snap -->
```turtle
ex:musterstadt a schema:Place ;
    schema:name "Musterstadt" .

ex:rec-musterstadt a findbuch:Reconciliation ;
    findbuch:entity ex:musterstadt ;
    findbuch:candidate auth:g-310, auth:g-311 ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot ex:snap .
```

The questions US-01, US-09, US-10 and US-15 ask for the records connected with a person, the connections whose meaning is open, those that rest on a name match alone and the matches with authority files.

### Digital forms

The regional portal serves a IIIF manifest of a letter that the catalogue describes, so the place of evidence of the representation lies in the portal while its record lies in the catalogue. The edition serves a transcription of the same letter and states no rights for it. A digitised volume contains a draft the catalogue lists, so its representation shows a larger unit than the record describes.

#### Representation

`findbuch:Representation`, German working word Digitale Repräsentation.

> The claim that a digital form of what a record describes can be reached at an address, such as an image, a manifest or a transcription.

It is the survey's statement about the resource. The resource itself is not part of the Findbuch.

It gives its `findbuch:address`, its `findbuch:form`, its `findbuch:contentKind`, the `findbuch:portion` it shows and the `findbuch:rights` stated for it. The internal structure of a manifest or file is excluded. Its place of evidence may lie in another source than its record, and like every claim the survey asserts it may have none.

#### Form of a representation

`findbuch:formList`

> In which form a digital representation is served.

- `findbuch:form-image`, single image.
- `findbuch:form-imageSet`, set of images.
- `findbuch:form-iiif`, IIIF manifest.
- `findbuch:form-mets`, METS file.
- `findbuch:form-repository`, repository object.
- `findbuch:form-text`, text. A transcription or edition text, for example TEI.

#### Kind of content

`findbuch:contentKindList`

> What a digital representation shows of the material, its image or its text.

- `findbuch:contentKind-facsimile`, facsimile.
- `findbuch:contentKind-transcription`, transcription.

A representation may have several kinds of content.

#### Portion shown by a representation

`findbuch:portionList`

> How much of what the record describes a representation shows.

- `findbuch:portion-whole`, the whole of what the record describes.
- `findbuch:portion-part`, a part of it.
- `findbuch:portion-containing`, a larger unit that contains it. For example a digitised volume in which the described letter fills two leaves.
- `findbuch:portion-unknown`, not determined.

The extent of the material is a different thing, which a record gives as its extent.

#### Rights statements of the Findbuch

`findbuch:rightsList`

> Statements the Findbuch makes about the rights of a representation where no licence is stated.

- `findbuch:rights-notStated`, rights not stated. No licence is stated for the representation.

The list holds only the value for a missing licence. A licence itself is given as an address or in the words of whoever serves the representation.

#### In Turtle

<!-- fixture: ex:r-letter-cat ex:p9 ex:portal ex:catalogue ex:agent ex:snap -->
```turtle
ex:rep-letter-images a findbuch:Representation ;
    findbuch:ofRecord ex:r-letter-cat ;
    findbuch:form findbuch:form-imageSet ;
    findbuch:contentKind findbuch:contentKind-facsimile ;
    findbuch:portion findbuch:portion-whole ;
    findbuch:address <https://example.org/portal/object/0410/images> ;
    findbuch:rights findbuch:rights-notStated ;
    findbuch:evidence ex:p9 ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot ex:snap .
```

The question US-07 asks which records lead to a digital representation and under which rights.

### Gaps of the survey

The catalogue states at its handover note that the letters were not handed over to the archive, which is an absence the source states. The survey searched the regional portal for Anna Beispiel without result and did not check the image database for her. These three empty cases stay apart, so that an unchecked source is not read as an empty one. What was searched for is always a node, a local person or a value of a list, such as letters as an object kind or facsimiles as a kind of content, and the words entered in a search are its query. A case says once per source that a kind of thing was not checked, as that no digital forms were looked for in the report of a museum, without one empty result per record. For each source the survey also says how much it took. In the image database it measured 211000 decorative units, of which a rule selected 242. In a register of narrative sources the rule selected 12 records from its register of persons, and nobody measured how many the register holds. The catalogue was read in full instead of by a rule, so its reach names no rule and says how it was read.

#### Empty result

`findbuch:EmptyResult`, German working word Leerfall.

> The record of a gap.

It keeps three cases apart: a source that was not checked, a search that found nothing, and an absence the source itself states. Only the third is a statement about the material.

It names its source with `findbuch:inSource`, what was searched for with `findbuch:searchedFor`, its `findbuch:emptyCase` and, for a search, its `findbuch:query`. It concerns the whole source or, with `findbuch:ofRecord`, a single record of that source. It is never the claim that something does not exist. A source counts as not checked only where an empty result says so, and a source the survey never listed is unknown to the graph.

#### Reach

`findbuch:Reach`, German working word Reichweite.

> How much of one source the survey took: how many entries the source has and how many the selection rule selected.

It describes the survey and not the holding.

It gives the `findbuch:population` of the source where the survey measured it and leaves it out otherwise, so whether a population is given shows on the reach itself. It gives the number `findbuch:selected` in its counting unit and names the rule, or, where the survey read the whole source instead of applying a rule, says in its query how the source was read. A reach may name the section of the source it covers through the locator of its place of evidence.

#### Empty case

`findbuch:emptyCaseList`, German working word Leerfall.

> Why a source yields nothing for what was searched for.

- `findbuch:emptyCase-notChecked`, not checked. The survey did not look at the source for it. Carries no query and no place of evidence, since nothing was looked at.
- `findbuch:emptyCase-noResult`, searched without result. The survey searched the source for it and found nothing.
- `findbuch:emptyCase-absenceStated`, absence stated by the source. The source itself states that it does not hold it.

#### In Turtle

<!-- fixture: ex:portal ex:catalogue ex:carl ex:agent ex:snap -->
```turtle
ex:empty-portal-carl a findbuch:EmptyResult ;
    findbuch:inSource ex:portal ;
    findbuch:searchedFor ex:carl ;
    findbuch:query "Muster, Carl" ;
    findbuch:emptyCase findbuch:emptyCase-noResult ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot ex:snap .

ex:reach-catalogue a findbuch:Reach ;
    findbuch:inSource ex:catalogue ;
    findbuch:query "Read the whole catalogue page by page." ;
    findbuch:countingUnit findbuch:countingUnit-records ;
    findbuch:population 55 ;
    findbuch:selected 54 ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot ex:snap .
```

The survey did not look for digital forms in the report of the museum at all. One empty result for the source says so, with the value of the list of forms as what was not looked for.

<!-- fixture: ex:report ex:agent ex:snap -->
```turtle
ex:empty-report-images a findbuch:EmptyResult ;
    findbuch:inSource ex:report ;
    findbuch:searchedFor findbuch:form-imageSet ;
    findbuch:emptyCase findbuch:emptyCase-notChecked ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot ex:snap .
```

The questions US-05 and US-08 ask where nothing was found and how much of each source was taken.

### Readings

The catalogue dates a draft "31. Mai 1892". An LLM agent is asked which day the entry names, answers in words and returns its raw output beside the answer, and the dating it proposes names this reading, so a person who decides sees the question and the answer and not only the result. A second agent session later reads the dating to check it. It finds the draft listed between letters of April 1892 and answers that the month may be misread, so the outcome of its reading doubts the dating. The outcome tells the person where to look first. It changes no status, and the dating stays a proposal until a person decides.

```text
   Reading 1 (agent) -- readingOf --> Record r-draft
      ^ question, answer, rawAnswer
      | basedOn
   Dating d-draft-read, status proposal  <-- readingOf -- Reading 2 (agent), outcome doubts
      ^
      | decides
   Decision (person), verdict confirmed, doubted or rejected  -->  sets the status of the dating
```

#### Reading

`findbuch:Reading`, German working word Lesevorgang.

> The trace of what an agent or a rule read and answered, with the question put and the answer given.

A reading of an existing claim may agree, doubt or contradict. It is a hint for the person, has no status and never changes one. Reading a source is not believing it, as in CRMinf.

A reading names what was read with `findbuch:readingOf`, which is a record, a claim or a place of evidence, the question with `findbuch:question`, the answer with `findbuch:answer` and the day with `findbuch:readOn`, and it may keep the unparsed output with `findbuch:rawAnswer`. A record or claim names the readings it rests on with `findbuch:basedOn`. A reading is never a decision, and no status rule looks at it or at its `findbuch:outcome`. A person does not read in this sense, since what a person judges is a decision. The shapes check that a reading has its producer, question and answer, and not that the answer is right or that the claim follows from it. The outcome is read from the answer of this one reading, so a disagreement between repeated runs of the same reading is not an outcome.

#### Outcome of a reading

`findbuch:outcomeList`, German working word Befund eines Lesevorgangs.

> What the answer of a reading says about the record or claim that was read.

- `findbuch:outcome-agrees`, agrees. The answer agrees with what was read.
- `findbuch:outcome-doubts`, doubts. The answer gives reason to doubt what was read, without contradicting it.
- `findbuch:outcome-contradicts`, contradicts. The answer contradicts what was read.

The list is closed. The outcome is a hint for the person who decides. It is never a status, and no status rule looks at it.

#### In Turtle

<!-- fixture: ex:r-draft ex:p2 ex:agent ex:snap -->
```turtle
ex:reading-draft-date a findbuch:Reading ;
    findbuch:readingOf ex:r-draft ;
    findbuch:question "Which day does the date of this entry name?" ;
    findbuch:answer "31 May 1892." ;
    findbuch:rawAnswer "{\"day\": \"1892-05-31\"}" ;
    findbuch:producedBy ex:agent ;
    findbuch:readOn "2026-01-12"^^xsd:date ;
    findbuch:inSnapshot ex:snap .

ex:d-draft-read a findbuch:Dating ;
    findbuch:ofRecord ex:r-draft ;
    findbuch:fromField dcterms:date ;
    findbuch:quote "31. Mai 1892" ;
    findbuch:earliest "1892-05-31"^^xsd:date ;
    findbuch:latest "1892-05-31"^^xsd:date ;
    findbuch:evidence ex:p2 ;
    findbuch:basedOn ex:reading-draft-date ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot ex:snap .

ex:reading-draft-check a findbuch:Reading ;
    findbuch:readingOf ex:d-draft-read ;
    findbuch:question "Does the dating agree with the place of the entry in the catalogue?" ;
    findbuch:answer "The catalogue lists the draft between letters of April 1892, so the month may be misread." ;
    findbuch:outcome findbuch:outcome-doubts ;
    findbuch:producedBy ex:agent ;
    findbuch:readOn "2026-01-15"^^xsd:date ;
    findbuch:inSnapshot ex:snap .
```

The question US-18 asks for the readings behind a claim, and US-19 for the claims a reading doubts or contradicts.

### Belonging together

Records belong together only through links. A museum report describes a letter of Carl Muster to Anna Beispiel, and the catalogue lists a draft of it. An agent proposed that both describe one object, an archivist rejected this, and a link of the kind same text records that they carry one text on two carriers. A postcard of Anna Beispiel is described in the catalogue and in the regional portal, and an archivist confirmed that both describe one physical card. The introduction of an edition describes the estate in words of its own, and a link of the kind same unit says that it is the same holding as the catalogue describes. The portal passes on the catalogue entry of the estate word for word, and a link of the kind copy keeps the two from counting as independent witnesses.

#### Link

`findbuch:Link`, German working word Verknüpfung.

> The claim that two records belong together, as descriptions of the same physical object, the same text or the same holding, or as an aggregator's copy of the other.

It is the only way records are connected. Nothing is merged.

A link names the records with `findbuch:links` and its kind with `findbuch:linkKind`. A link of the kind same object, same text or same unit may name more than two records, as a letter described in three sources needs one link and not three. A link of the kind copy names exactly two records of different sources and names with `findbuch:original` the record whose entry it passes on. A same unit lies in different sources. Contradicting links stand side by side, but records that a confirmed link puts on one carrier are not also confirmed as one text on different carriers.

#### Kind of link

`findbuch:linkKindList`

> In which sense two or more records belong together.

- `findbuch:linkKind-sameObject`, same object. The records describe the same physical object.
- `findbuch:linkKind-sameText`, same text. The records concern the same text on different carriers, such as a draft and the letter that was sent.
- `findbuch:linkKind-sameUnit`, same unit. Records in different sources describe the same unit of description, such as the same holding or the same file.
- `findbuch:linkKind-copy`, copy. One record is the entry of the other passed on to a second source, as an aggregator takes over the entries of a catalogue. The original names the record passed on. A copy is no independent witness. It concerns the metadata entry, while a handwritten or photographic copy of a document is a form of transmission.

The list is closed. Contradicting links stand side by side, but records confirmed as one object are not also confirmed as one text on different carriers.

#### In Turtle

<!-- fixture: ex:catalogue ex:portal ex:agent ex:expert ex:snap -->
```turtle
ex:p-card-cat a findbuch:PlaceOfEvidence ;
    findbuch:inSource ex:catalogue ;
    findbuch:locator "S. 8, Nr. 2/9" ;
    findbuch:readOn "2026-01-08"^^xsd:date .

ex:p-card-portal a findbuch:PlaceOfEvidence ;
    findbuch:inSource ex:portal ;
    findbuch:locator "Objekt 0420" ;
    findbuch:readOn "2026-01-10"^^xsd:date .

ex:r-card-cat a findbuch:Record ;
    findbuch:inSource ex:catalogue ;
    findbuch:quote "2/9. Anna Beispiel an Carl Muster, Postkarte, 12. Juli 1910" ;
    findbuch:evidence ex:p-card-cat ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot ex:snap .

ex:r-card-portal a findbuch:Record ;
    findbuch:inSource ex:portal ;
    findbuch:quote "Postkarte, Anna Beispiel an Carl Muster, 1910. Stadtarchiv Musterstadt" ;
    findbuch:evidence ex:p-card-portal ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot ex:snap .

ex:same-card a findbuch:Link ;
    findbuch:linkKind findbuch:linkKind-sameObject ;
    findbuch:links ex:r-card-cat, ex:r-card-portal ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-confirmed ;
    findbuch:inSnapshot ex:snap .

ex:dec-card a findbuch:Decision ;
    findbuch:decides ex:same-card ;
    findbuch:verdict findbuch:status-confirmed ;
    findbuch:answer "Both entries describe the one postcard." ;
    findbuch:producedBy ex:expert ;
    findbuch:decidedOn "2026-01-22"^^xsd:date ;
    findbuch:inSnapshot ex:snap .
```

<!-- fixture: ex:r-estate ex:r-estate-portal ex:agent ex:snap -->
```turtle
ex:copy-estate a findbuch:Link ;
    findbuch:linkKind findbuch:linkKind-copy ;
    findbuch:links ex:r-estate-portal, ex:r-estate ;
    findbuch:original ex:r-estate ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot ex:snap .
```

The questions US-06, US-16 and US-17 ask which records are one object, one text or one unit of description, and which only pass on another entry.

## Value lists and case schemes

A closed list is checked with `sh:in`, and a case cannot extend it. An open list has a core scheme, which may hold values or none. A case adds values in a scheme of its own that names the core scheme with `findbuch:extends`, and a value is accepted on an open-list property only if its scheme is the core scheme of that property or extends it, so a value of one list can never stand in for a value of another. Three open lists have no values in the model, and every case that uses them fills them, the object kinds of a record, the meanings of a statement and the asserting parties within a source. Where a case needs them, it also extends the kinds of source, the selection states, counting units, evidence types and levels. A case list lives in the case namespace and follows the naming rule of the model, and, as in the model, every list it adds carries a definition and every value whose label alone does not say what it means carries one too.

<!-- fixture: ex:catalogue ex:r-estate ex:agent ex:snap -->
```turtle
ex:objectKind-postcard a skos:Concept ;
    skos:inScheme ex:objectKindList ;
    skos:prefLabel "postcard"@en ;
    skos:definition "A card sent by post without an envelope."@en .

ex:p-card a findbuch:PlaceOfEvidence ;
    findbuch:inSource ex:catalogue ;
    findbuch:locator "S. 8, Nr. 2/10" ;
    findbuch:readOn "2026-01-08"^^xsd:date .

ex:r-card a findbuch:Record ;
    findbuch:inSource ex:catalogue ;
    findbuch:within ex:r-estate ;
    findbuch:objectKind ex:objectKind-postcard ;
    findbuch:quote "2/10. Postkarte an Anna Beispiel, ohne Datum" ;
    findbuch:evidence ex:p-card ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot ex:snap .
```
