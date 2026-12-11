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
updated: 2026-12-11
language: en
version: "0.6.1"
model-version: "0.9.1"
generated-with: Claude Code (Claude Opus 5.5)
template:
  name: Domain knowledge template
  version: "0.3"
  url: https://dhcraft.org/Promptotyping/templates/domain-knowledge.md
related: [model-alignment, model-method, specification]
---
# Findbuch model

This document explains draft 0.9.1 of the Findbuch model one pattern at a time. The field `version` above counts revisions of this document, and `model-version` names the model draft it describes. Each pattern says in plain language what situation it records, gives the classes and value lists it uses with their definitions and scope notes, and shows a Turtle snippet. The definitions and scope notes are quoted in English from [model/core.ttl](../model/README.md), which is canonical and gives each of them in German as well, and `tests/check_definitions.py` fails when a quotation here differs from it. The correspondences with established vocabularies are in [model-alignment.md](model-alignment.md), and how the model is developed and tested is in [model-method.md](model-method.md).

## Overview

```text
                         Source
                           ^
                           | inSource
                           |
   PlaceOfEvidence <---- Record <------ within (a Record of the same source)
         ^      evidence   ^  ^
         |                 |  | links, original, whole
         | evidence        |  +--------------------- Link
         |                 | ofRecord
         +------------- Claim: Quantity, Dating, Connection, Reconciliation,
                           |   Representation, Gap, Reach, Link
                           | fromReading
                           v
                        Reading ---- readingOf ---> Record, Claim or PlaceOfEvidence

   Decision ---- decides ---> Record, Claim or Rule
   every entry ---- producedBy ---> Producer: LLMAgent, RuleProgram or PersonProducer
   Record, Claim ---- byRule ---> Rule
   the graph describes one Snapshot
```

The core is what every case needs. It holds the sources, their records and places of evidence, the claims with their producers, the decisions and the snapshot, and the rules, reaches and gaps, since every source states how much of it the survey took and by which rule, and an unchecked source must not read as an empty one. In classes these are `findbuch:Source`, `findbuch:Record`, `findbuch:PlaceOfEvidence`, `findbuch:Claim`, `findbuch:Producer` with `findbuch:LLMAgent`, `findbuch:RuleProgram` and `findbuch:PersonProducer`, `findbuch:Decision`, `findbuch:Snapshot`, `findbuch:Rule`, `findbuch:Reach` and `findbuch:Gap`. A case adds the building blocks it needs.

- Derivation. `findbuch:Quantity` and `findbuch:Dating`.
- Relations. `findbuch:Connection` and `findbuch:Reconciliation`.
- Digital forms. `findbuch:Representation`.
- Readings. `findbuch:Reading`.
- Belonging together. `findbuch:Link`.

All terms stand in one vocabulary file and are checked by one shapes file. A building block a case does not use costs it nothing.

## How the model is built

The Findbuch model is an application profile with a small vocabulary of its own. It declares RDFS classes and properties, SKOS value lists and SHACL shapes, and takes the text fields of a record from Dublin Core terms. It states no axioms beyond domain, range, subclass and sub-property statements and assumes no reasoner. Validation runs with inference none and with the model file loaded into the data graph, so that SHACL class targets follow `rdfs:subClassOf` and no declared domain or range makes a node an instance of a class. One shape reads the declared domains the other way round and rejects a property of the model on a node of another class of the model, such as a holder text on a quantity.

The vocabulary has one namespace, `findbuch:`, for all classes, properties and value lists, and its address is `https://chpollin.github.io/findbuch#`, so `findbuch:Record` is `https://chpollin.github.io/findbuch#Record`. The ontology is `https://chpollin.github.io/findbuch`, the namespace address without the hash, and every class, property, list and value names it with `rdfs:isDefinedBy`. The ontology header gives title, description, licence, version, prior version, preferred prefix and dates. A draft has no version address, because a file cannot name the commit that contains it and a draft gets no release tag. The prior version of draft 0.9.1 is `core.ttl` at the last commit of draft 0.9. From the first release, 1.0, the header also gives a version address, `core.ttl` at the release tag of the repository. The specification page at `https://chpollin.github.io/findbuch/` gives every term a section whose anchor is its name, so every term address leads to its section. Every value without a broader value is a top concept of its list. The shapes graph has a header of its own with title, version and licence. Every class and property has an English and a German label, and every list and value an English and a German preferred label. The naming rule keeps the four kinds of term apart. A class is written UpperCamel and a property lowerCamel, and neither has a hyphen or ends in List. A value list is its stem followed by List, and a value is the stem of its list, a hyphen and its name, so the property `findbuch:status`, the list `findbuch:statusList` and the value `findbuch:status-proposal` cannot share a name. The stem is the name of the property the list serves wherever the list serves one, and `findbuch:asserterList`, which serves `findbuch:assertedBy`, is the one list whose stem names the value and not the property. The shapes have a prefix of their own, `fbs:`, with the address `https://chpollin.github.io/findbuch/shapes#` outside the vocabulary namespace.

The model is bilingual for interfaces. Every definition and scope note stands in English and in German, and the German text uses the German labels as its terms. This document quotes the English text, since the knowledge documents are English, and the specification page shows both. A value whose preferred label in a language is longer than 18 characters, too long for an entry in a legend, has a short label, `skos:altLabel`, in that language, as `findbuch:gapKind-absenceStated` has stated absence and Fehlanzeige. Another term may have one too, as `findbuch:PersonProducer` has Human and Mensch. Where a term has a short label in a language, an interface shows it as the word for the term, and the label otherwise. A short label is shorter than the label of its language, and in that language no other term has it as a label or short label and no kind of local node, such as person, is called by it, so that every word of an interface names one thing. SKOS does not allow a short label equal to the preferred label, so a language whose label is short enough has none.

The data of a case and the value lists of the case live in one case namespace with a short prefix. In the snippets and the test data the prefix `ex:` stands for this case namespace. It belongs to an invented case and has the address `https://example.org/case/`, and it is a placeholder in every snippet. A real case replaces it with a prefix named after the case, such as `styria:`, and never writes `ex:` into its own data. The lists of the invented case follow the same naming rule as the model, as in `ex:objectKindList` and `ex:objectKind-letter`. A value of a case list lies in the case namespace and never in a core list. A case file states nothing about a term of the `findbuch:` namespace and declares no subclass of a class of the model, since the questions and the build find the nodes of a class by their type without inference and would miss the instances of such a subclass. The shapes reject a case field or a case subclass that tries. A case adds fields to records only, and a claim carries the properties the model names for it, `skos:note` and `rdfs:seeAlso`. How a real case declares its prefix is described in [Case files](procedure/case-files.md#how-a-case-declares-its-namespace).

The model keeps its own terms and names the closest established term for each of them as an alignment. Where a class is a subclass of a PROV-O class, as a claim and a reading are each a `prov:Entity` and a place of evidence a `prov:Location`, the axiom is stated, and so are the sub-properties `findbuch:producedBy` of `prov:wasAttributedTo`, `findbuch:within` of `dcterms:isPartOf` and `findbuch:decidedOn` of `dcterms:created`. Every other correspondence is given with `rdfs:seeAlso`, which entails nothing, and a comment names the difference.

A Findbuch aggregates metadata records from many sources and never holds the originals. The record is the captured layer. Its text fields keep the words of the source, and its values from lists are the survey's mapping of what the source gives. A record carries no property the model does not name for records, except the fields its case declares. Everything the survey reads out of a record is a derived claim that points to it.

Three terms collide with an established use of the same word. A source is always the source of metadata, while in German historical usage a Quelle often means the original. A record is a metadata record in the library sense, the captured entry. In archival usage, and in RiC-O, a record is the document itself, a finding aid is a record whose documentary form is that of a finding aid, and reading the entries of a finding aid as record parts that describe a separate node is this model's own reading of RiC-O. A link of the kind copy concerns the metadata entry one source passes on from another, while a handwritten or photographic copy of a document stays words of the entry.

The snippets are Turtle, because Turtle shows a pattern more readably than JSON-LD. They use the prefixes `findbuch:`, `ex:`, `auth:` (`https://example.org/authority/`), `schema:`, `skos:`, `dcterms:`, `rdfs:` and `xsd:` without declaring them. A snippet that rests on nodes of the test data names them in a comment above it, and `tests/check_snippets.py` validates every snippet against the shapes, as [tests/README.md](../tests/README.md#snippets-and-definitions) describes. The snippets show the built state. The register of a case carries no status, the build computes the status of every record, claim and rule from the decisions and the rules, and a status written into the register is a build error. How a case delivers the same data as JSON-LD is shown once, in [Case files](procedure/case-files.md#how-a-case-declares-its-namespace).

## Core

### A record as the source gives it

The catalogue of the estate of Anna Beispiel opens with an entry for the estate as a whole, which reads "NL 12. Nachlass Anna Beispiel, 1880–1925. 53 Schreiben. Stadtarchiv Musterstadt". The survey keeps this text unchanged as the quote of a record, copies identifier, title, date, extent and holder as the entry words them, maps the level the catalogue gives to the level list, and records the page where the entry stands and the day it was read. The date and the extent stay strings of words and become a dating and a quantity only as derived claims. Every piece of the estate is captured the same way and placed within this record, because the catalogue lists it there. The survey read the whole catalogue, so its reach names the rule to take every entry.

```text
   Source "Katalog Nachlass Anna Beispiel"  <---- inSource ---- Reach (byRule, deepestLevel)
      ^
      | inSource
   Record  ---- evidence ---->  PlaceOfEvidence "S. 3, Zusammenfassung", read on 2026-01-08
      |  quote, dcterms:title, dcterms:identifier, dcterms:date, dcterms:extent, holderText, fields of the case
      |  level, objectKind, selectionState, skos:note, rdfs:seeAlso, landingPage, fromReading
      +---- within ---->  a record of the same source
```

#### Source

`findbuch:Source`, German label Quelle.

> A finding aid, an aggregator, an edition, a bibliography, a report or study, or a dataset in which entries stand.

A source is the container of entries and never the institution that publishes it. Where the finding aids of an institution are not yet identified, a source of the kind findbuch:sourceKind-placeholder stands for them, titled with the name of the institution, until they are known.

A source needs a title, read from the document, and may give its `findbuch:landingPage`, its licence as an address with `dcterms:license` and a statement of rights in words with `dcterms:rights`. A printed source may give its publisher with `dcterms:publisher` and its year with `dcterms:issued`, both in the words of its title page. It may name its kinds with `findbuch:sourceKind`, which is recommended and left out where nothing states the kind and naming one would be an inference. Every source has at least one reach, or a gap not checked that names nothing, where the survey has only listed the source, and never both. A placeholder source has no reach.

#### Record

`findbuch:Record`, German label Nachweis.

> The captured entry of one source, a metadata record in the library sense, standing for the thing the entry describes without a statement of which object that is. It is no record in the archival sense.

Its text fields are the words of the source. Its values from lists, level, object kind and selection state, are the survey's mapping of what the source gives, and the status of the record covers them. Two sources describing the same holding give two records.

A record stands for the described thing as this source sees it, in the way a proxy does in the Europeana Data Model. It names its source with `findbuch:inSource` and its place of evidence in that source with `findbuch:evidence`. Its texts are the `findbuch:quote` of the entry, required where the source has running entry text, and the fields `dcterms:title`, `dcterms:description`, `dcterms:identifier`, `dcterms:extent`, `dcterms:date`, `dcterms:accessRights` and `findbuch:holderText`, each a plain literal in the words of the source. The identifier is that of the entry in its source. A shelfmark the holder uses, where the source gives one beside it, is a field of the case. A source that gives fields and no running text, as a database does, gives a record without a quote, and a record carries at least one of quote, title, description and identifier. A record does not say who asserts it, since it is by definition what the source says, and the shapes reject `findbuch:assertedBy` on it.

It may give `findbuch:level`, `findbuch:objectKind` and `findbuch:selectionState`. The level and the object kind are given only where the source gives them, and the word the source uses for its level may be kept in a field of the case. A record may carry `skos:note` for working notes and open questions of the survey, which are never released without a grant. `findbuch:landingPage` is the address at which the source itself shows the entry, and `rdfs:seeAlso` any further address where the entry is documented, such as the address of a statement about it in a linked data service. A record may name with `findbuch:fromReading` the readings its capture rests on, such as the reading of a parser that split printed entries into fields.

A record may sit within another record of the same source with `findbuch:within`, as the source orders it. Where a source places its entry under a record of another source, as a portal names the holding a finding aid describes, that placement is a link of the kind part of. A portal entry may do both, sit within a group of the portal and belong through a link under the holding of the finding aid. Neither says anything about how the originals are grouped. The status of a record concerns the capture and its mapping. Confirmed means that a person compared the captured record with the source, rejected that it was captured wrongly, and neither says whether the source is right.

#### Fields of the case

The property `findbuch:field` is a text field of an entry in the words of the source, and `findbuch:holderText` is one. A case that captures a column of its sources the model does not name, such as the shelfmark of the holder or the word the source uses for its level, declares it in its case namespace as a sub-property of `findbuch:field`, with a label and a definition, and writes it as a plain literal on the record. The shapes accept such a field only where it is declared as a direct sub-property, since no inference runs, and reject a field declared in a namespace the model uses, which are those of the model, Dublin Core, RDFS, SKOS, PROV-O, schema.org, RiC-O, OWL and XML Schema. Within the model only `findbuch:holderText` is a field. A derived claim may name a field of the case as the field it was read from. A field of the case never carries an address, a value of a list or an interpretation, which belong to claims.

#### Place of evidence

`findbuch:PlaceOfEvidence`, German label Fundstelle.

> The exact spot in a source where something stands, with the day it was read.

It is free text in the terms of the source, such as a page, a record number or a field. It is not a selector that software can resolve.

It names its source with `findbuch:inSource`, the spot with `findbuch:locator` and the day with `findbuch:readOn`, and it may give the `findbuch:checksum` of the retrieved file. The place of evidence of a derived claim may lie in another source than its record.

#### Selection state of a record

`findbuch:selectionStateList`, German label Auswahlstand.

> Whether the selection rule selected a record or the survey captured it to consider it.

- `findbuch:selectionState-selected`, selected. The selection rule selected the entry.
- `findbuch:selectionState-considered`, considered. The selection rule did not select the entry, but the survey captured and judged it.

Open. A case that keeps finer states, such as a holding known only from a directory entry or a group kept as a search hint, adds them in a scheme that extends this one. The name avoids "scope", which archivists read as the scope and content element of ISAD(G).

#### Kind of source

`findbuch:sourceKindList`

> What kind of source a source is.

- `findbuch:sourceKind-findingAid`, finding aid. A catalogue, inventory or database by which a holder describes what it keeps.
- `findbuch:sourceKind-aggregator`, aggregator. A portal or union catalogue that gathers entries from other sources.
- `findbuch:sourceKind-edition`, edition.
- `findbuch:sourceKind-bibliography`, bibliography.
- `findbuch:sourceKind-report`, report or study.
- `findbuch:sourceKind-dataset`, dataset.
- `findbuch:sourceKind-placeholder`, placeholder for the finding aids of an institution. Stands for the finding aids of an institution that are not yet identified, titled with the name of the institution until they are known.

Open. A case adds kinds of its own in a scheme that extends this one. A source may have several kinds, such as a calendar of charters that is edition and finding aid at once.

#### Level of description

`findbuch:levelList`, German label Beschreibungsebene.

> The level at which a record describes material, from a group of holdings down to the single piece.

- `findbuch:level-holdingGroup`, group of holdings. A group of holdings or a collecting area that contains holdings.
- `findbuch:level-holding`, fonds or collection.
- `findbuch:level-part`, part of a holding. A group within a holding, such as a series, a section or the letters of one correspondent.
- `findbuch:level-file`, file, volume or folder. A folder, volume or file described as one. It is one level among others and not the unit of description in general, which may stand at any level.
- `findbuch:level-piece`, item. A single piece described as one, such as a letter or a certificate.

Closed and ordered by skos:broader, which here gives the rank of the levels and does not say that one value is part of another. It holds levels of description only. A kind of entry, such as a directory entry or an enclosure, is an object kind or a value of a case list. The shapes check that a record is not placed within a record of a narrower level, and that the part of a link of the kind part of is not of a broader level than its whole. The level is the survey's mapping of the level the source gives.

#### Object kind

`findbuch:objectKindList`

> What kind of object or entry a record describes, as the source classifies it.

Open and without values in the core. A case adds the object kinds of its sources in a scheme that extends this one. An object kind is given only where the source classifies the entry. Whether a document is an original, a draft or a later copy stays in the words of the entry, or in a case list where a case needs to search by it.

#### In Turtle

The LLM agent that captured the record and the snapshot the graph describes are explained in the next section, and the other snippets name these nodes in their fixture comment. The rule the reach names is the rule of the test data to take every entry. The reach counts the entries within the holding, without the entry of the holding itself.

<!-- fixture: ex:readAll -->
```turtle
ex:catalogue a findbuch:Source ;
    findbuch:sourceKind findbuch:sourceKind-findingAid ;
    dcterms:title "Katalog Nachlass Anna Beispiel" ;
    dcterms:license <https://creativecommons.org/publicdomain/zero/1.0/> ;
    findbuch:landingPage <https://example.org/catalogue/nl12> .

ex:agent a findbuch:LLMAgent ;
    findbuch:llmName "example-model-1" ;
    findbuch:checksum "sha256:5555 (invented)" .

ex:snap a findbuch:Snapshot ;
    findbuch:checksum "sha256:0000 (invented)" ;
    dcterms:created "2026-01-25T12:00:00Z"^^xsd:dateTime .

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
    findbuch:status findbuch:status-proposal .

ex:reach-catalogue a findbuch:Reach ;
    findbuch:inSource ex:catalogue ;
    findbuch:ofRecord ex:r-estate ;
    findbuch:byRule ex:readAll ;
    findbuch:unit findbuch:unit-records ;
    findbuch:entriesInSource 55 ;
    findbuch:entriesTaken 54 ;
    findbuch:deepestLevel findbuch:level-piece ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .
```

A regional portal gives a letter of the estate as fields only, without running entry text, among them the shelfmark under which the archive keeps the letter, which the case declares as a field of its own. The portal names the shelfmark of the estate, so a link of the kind part of places the record under the holding record of the catalogue. The record carries a working note, the address at which the portal shows it and the address of a statement about it in a linked data service.

<!-- fixture: ex:portal ex:r-estate ex:agent -->
```turtle
ex:holderShelfmark rdfs:subPropertyOf findbuch:field ;
    rdfs:label "shelfmark of the holder"@en ;
    skos:definition "The shelfmark under which the holder keeps the material, as the source gives it."@en .

ex:p-letter-portal a findbuch:PlaceOfEvidence ;
    findbuch:inSource ex:portal ;
    findbuch:locator "Objekt 0411" ;
    findbuch:readOn "2026-01-10"^^xsd:date .

ex:r-letter-portal-2 a findbuch:Record ;
    findbuch:inSource ex:portal ;
    dcterms:identifier "0411" ;
    dcterms:title "Brief, Anna Beispiel an Carl Muster" ;
    dcterms:date "1922" ;
    dcterms:accessRights "frei zugänglich" ;
    ex:holderShelfmark "NL 12, 2/18" ;
    skos:note "The catalogue lists no letter of 1922. Ask the archive." ;
    findbuch:landingPage <https://example.org/portal/object/0411> ;
    rdfs:seeAlso <https://example.org/lod/statement/0411> ;
    findbuch:evidence ex:p-letter-portal ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .

ex:part-letter-portal a findbuch:Link ;
    findbuch:linkKind findbuch:linkKind-partOf ;
    findbuch:links ex:r-letter-portal-2, ex:r-estate ;
    findbuch:whole ex:r-estate ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .
```

A printed catalogue whose entries carry no field labels is split into fields by a parser, a rule program, in one reading of a whole section. The reading reads the place of evidence of the section, needs no question, since nobody asked the parser one, and keeps the answer of the parser. Every record it produced names the reading and the rule it applied.

<!-- fixture: ex:catalogue ex:parser ex:readAll -->
```turtle
ex:p-section-3 a findbuch:PlaceOfEvidence ;
    findbuch:inSource ex:catalogue ;
    findbuch:locator "S. 10–12, Nr. 3/1–3/40" ;
    findbuch:readOn "2026-01-08"^^xsd:date .

ex:reading-section-3 a findbuch:Reading ;
    findbuch:readingOf ex:p-section-3 ;
    findbuch:answer "Split the entries 3/1 to 3/40 at the full stops after number, names and date." ;
    findbuch:producedBy ex:parser ;
    findbuch:readOn "2026-01-08"^^xsd:date .

ex:p-3-1 a findbuch:PlaceOfEvidence ;
    findbuch:inSource ex:catalogue ;
    findbuch:locator "S. 10, Nr. 3/1" ;
    findbuch:readOn "2026-01-08"^^xsd:date .

ex:r-3-1 a findbuch:Record ;
    findbuch:inSource ex:catalogue ;
    dcterms:identifier "3/1" ;
    dcterms:title "Anna Beispiel an Carl Muster" ;
    dcterms:date "4. März 1901" ;
    findbuch:quote "3/1. Anna Beispiel an Carl Muster. 4. März 1901." ;
    findbuch:evidence ex:p-3-1 ;
    findbuch:fromReading ex:reading-section-3 ;
    findbuch:byRule ex:readAll ;
    findbuch:producedBy ex:parser ;
    findbuch:status findbuch:status-proposal .
```

The questions US-02, US-03, US-13, US-16 and US-21 of the [specification](specification.md#epics-and-user-stories) ask how a source orders the records of a holding, where an entry stands, which records describe material of an institution, which records one source places under another, and which fields a case adds.

### Claims, producers and decisions

The image database of the Musterbibliothek is read by a deterministic program under two rules, one selecting entries by a subject heading and one counting in the units the database uses. An archivist confirms the counting rule and doubts the selection rule, because it misses records that use another name form, so everything produced under the selection rule stays a proposal. In the catalogue an LLM agent proposed that a museum report and a catalogue entry describe one letter, and the archivist rejected this with the question the decision settles and an answer in words. A dating that a rule program derived under a rule the archivist confirmed holds as confirmed by rule until a person decides on the dating itself.

#### Claim

`findbuch:Claim`, German label Angabe.

> A statement of the survey with a producer, an asserter and a status of its own, about a record, a source, a local node or several records.

Every claim says who produced it, whether the source asserts it or the survey concluded it, and its current status. A claim the source asserts has a place of evidence, its own or that of its record. A claim made by an agent is a proposal until a person decides. A claim carries the properties the model names for it, skos:note and rdfs:seeAlso, and no field of a case. The class is abstract, so every claim is typed with one of its subclasses, and the shapes reject a node typed only as a claim.

Every claim says with `findbuch:assertedBy` whether the source asserts it or the survey concluded it. The value is a kind and names no agent. Where a source has several voices, `findbuch:assertingParty` says which of them asserts. A derived claim names its record with `findbuch:ofRecord` and may name the captured field it was read from with `findbuch:fromField`, and then it repeats the words it read in its `findbuch:quote`. A quote repeats the words of the source unchanged. A value the survey composed from several fields, such as an identifier joined with a label, is never a quote, and no shape can tell the difference. A claim never overwrites another claim, contradicting claims stand side by side, and every claim may carry working notes in `skos:note` and further addresses in `rdfs:seeAlso`. A node that names a record with `findbuch:ofRecord`, records with `findbuch:links` or a local node with `findbuch:entity` must be typed as a claim of the model.

#### Producer

`findbuch:Producer`, German label Erzeuger.

> Who produced a record, claim, rule, reading or decision in the survey, an LLM agent, a rule program or a person recorded by function.

A producer is someone working on the Findbuch. It is never a person the records are about, and never the person, family or body that formed the material, which a connection names in the role findbuch:role-creator. The class is abstract, so every producer is an LLM agent, a rule program or a person working on the survey, and the shapes reject a node typed only as a producer.

A node is never both a person and an LLM agent or rule program, and never both an LLM agent and a rule program. The property `findbuch:producedBy` serves records, claims, rules, decisions and readings alike, all of which are entities in the sense of PROV-O, and it is a sub-property of `prov:wasAttributedTo`. The session role in which a producer worked, such as surveyor or checker, has no term in the graph.

#### LLM agent

`findbuch:LLMAgent`, German label LLM-Agent.

> An LLM working under one brief for the survey, identified by the name of the LLM and the checksum of the brief.

Several sessions on the same LLM with the same brief are one LLM agent.

It names its LLM with `findbuch:llmName` and its brief with `findbuch:checksum`, and both are required. A changed brief is a new LLM agent.

#### Rule program

`findbuch:RuleProgram`, German label Regelprogramm.

> A deterministic program of rules in a given version, identified by the checksum of that version.

It gives the `findbuch:checksum` of its version. Every record or claim a rule program produced names the rules it was produced by with `findbuch:byRule`.

#### Person

`findbuch:PersonProducer`, German label Bearbeitende Person.

> A person who produces or decides in the survey, recorded by function.

A person is recorded with `findbuch:function` and institution and without a name. The model cannot verify that a node typed as a person is one. The shapes only reject a person node that carries what belongs to an LLM agent or a rule program, and the procedure must ensure that only a person is recorded as a person.

#### Decision

`findbuch:Decision`, German label Entscheidung.

> The dated record of a person's verdict on one or more records, claims or rules.

Only a person decides. Decisions accumulate, and the status of each node they decide follows from the latest.

A decision names what it `findbuch:decides`, one node or several that share the verdict, its `findbuch:verdict`, which is confirmed, doubted or rejected, and when it was `findbuch:decidedOn`, and it may state the `findbuch:question` it settles and its `findbuch:answer` in words. The time is an `xsd:dateTime` in UTC written with Z and without fractions of a second, which the shapes check by a pattern, so that decisions on the same day are ordered and a written value sorts as its time. No decision is dated after the time the snapshot was frozen, and the shapes reject one that is, so a graph with a decision names its snapshot. A node that decides is typed as a decision. Two decisions of persons on one node at the same time must agree, unless a later decision of a person on that node settles it. A check by another agent session does not decide.

The status of a record, claim or rule is a function of the decisions. It is the verdict of the latest decision of a person on it. Without such a decision a quantity or dating that a rule program derived under rules a person has all confirmed is confirmed by rule, and everything else is a proposal. The route by rule is open only to quantities and datings, since a derivation rule can be checked against the words it reads, while a selection rule says nothing about how faithfully an entry was captured, and a rule never confirms a rule. The build sets every status, and the shapes check that the status in the graph is the one the decisions and rules give.

#### Snapshot

`findbuch:Snapshot`, German label Eingefrorener Stand.

> A frozen state of the register, identified by the checksum of its manifest and dated by the time it was frozen.

A graph describes one snapshot and names it once. The status an entry had in an earlier snapshot follows from the decisions dated before that snapshot was frozen.

A snapshot gives the `findbuch:checksum` of its manifest and `dcterms:created`, the time in UTC when it was frozen, written with Z. The register is written without a snapshot node, and the build adds it to the graph it builds. No entry names its snapshot.

#### Who asserts

`findbuch:asserterList`

> Who asserts a claim, the source or the survey.

- `findbuch:asserter-source`, the source. The source in which the record or the place of evidence of the claim stands says it. The claim has a place of evidence, its own or that of its record.
- `findbuch:asserter-survey`, the survey. The survey concluded, counted or measured it. The source does not say it.

Closed.

#### Asserting party within a source

`findbuch:assertingPartyList`

> Who within a source asserts a claim the source asserts, such as a cataloguer, an editor or a community.

Open and without values in the core. A case adds parties in a scheme that extends this one.

#### Status

`findbuch:statusList`

> How far a record, claim or rule holds, given as its status and as the verdict of a decision.

- `findbuch:status-proposal`, proposal. No person has decided on it, and it is not confirmed by rule. Never the verdict of a decision.
- `findbuch:status-confirmed`, confirmed. A person decided that it holds, for a record that it was captured correctly from the source, for a claim the source asserts that it was read correctly from the source, for a claim the survey concluded that the conclusion is accepted, and for a rule that it may be applied.
- `findbuch:status-confirmedByRule`, confirmed by rule. A rule program derived the quantity or dating under rules a person has all confirmed, and no person has decided on it. It says nothing about the record the claim is read from. Set only by the build. Never the verdict of a decision and never the status of a record, connection, reconciliation, link, gap, reach, representation or rule.
- `findbuch:status-doubted`, doubted. A person decided that there is reason to question it without settling the question, for a record its capture, for a claim the source asserts its reading, for a claim the survey concluded the conclusion, and for a rule its application.
- `findbuch:status-rejected`, rejected. A person decided that it does not hold, for a record that it was captured wrongly, for a claim the source asserts that it was read wrongly, for a claim the survey concluded that the conclusion is wrong, and for a rule that it must not be applied.

Closed. Only confirmed, doubted and rejected are verdicts of a person. Proposal and confirmed by rule follow where no person has decided. No value says whether the source itself is right.

#### In Turtle

An LLM agent needs exactly one LLM name and one checksum of its brief, a rule program one checksum of its version, and a person at least one function and neither. A rule needs its `findbuch:ruleText` and a status. Every claim a rule program produces names the rules it applied. Here the archivist confirmed the rule, so the dating the rule program derived under it is confirmed by rule.

<!-- fixture: ex:r-estate ex:p1 ex:catalogue ex:agent ex:snap -->
```turtle
ex:expert a findbuch:PersonProducer ;
    findbuch:function "Archivist, Stadtarchiv Musterstadt" .

ex:program-dates a findbuch:RuleProgram ;
    findbuch:checksum "sha256:7777 (invented)" .

ex:d-estate-read a findbuch:Dating ;
    findbuch:ofRecord ex:r-estate ;
    findbuch:fromField dcterms:date ;
    findbuch:quote "1880–1925" ;
    findbuch:earliest "1880"^^xsd:gYear ;
    findbuch:latest "1925"^^xsd:gYear ;
    findbuch:evidence ex:p1 ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy ex:program-dates ;
    findbuch:byRule ex:rule-years ;
    findbuch:status findbuch:status-confirmedByRule .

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
    findbuch:decidedOn "2026-01-21T09:15:00Z"^^xsd:dateTime .
```

The questions US-11, US-12 and US-20 ask what persons decided, which entries rest on a rule nobody confirmed and which snapshot a graph describes and who produced its entries, and US-23 asks which quantities and datings hold by rule and which by a person.

### Rules, reaches and gaps

Every record and claim a rule program produces names its rules, and reading a source in full is a rule too. For each source the survey says how much it took. In the image database it measured 211000 decorative units, of which it took 242 by its selection rule. In a register of narrative sources it took 12 records from the register of persons, and nobody measured how many the register holds. The catalogue was read in full, and its reach concerns the holding of the estate, counts the 55 entries within it and says that the catalogue describes it down to the single piece.

What the survey did not find is a gap. The catalogue states at its handover note that the letters were not handed over to the archive, which is an absence the source states. The survey searched the regional portal for Anna Beispiel without result and did not check the image database for her. These three kinds of gap stay apart, so that an unchecked source is not read as an empty one. What a gap concerns is a concept, such as letters as an object kind or facsimiles as a kind of content, a whole concept scheme, such as the list of forms when no digital form was looked for, or a local node, such as a person. The words entered in a search are its query. A case says once per source that a kind of thing was not checked, as that no digital forms were looked for in the index of works, without one gap per record. Where the image database stopped serving records, a gap not checked names the part not reached in words. A parish archive is known by name only, so it is a source of the kind placeholder with one gap not checked that names nothing.

#### Rule

`findbuch:Rule`, German label Regel.

> A procedure stated in words by which records are selected or claims derived, with a status of its own.

A record or claim a rule program produced names its rules, so that the entries of a faulty rule can be found. Reading a source in full is a selection rule too. Only a person decides on a rule.

A rule gives its `findbuch:ruleText`. Where the survey selects by a query, the rule text gives the query. A rule a derived claim names is a derivation rule, which says how words of the source become the claim, and the selection rule by which its record was taken stays with the record and its reach.

#### Reach

`findbuch:Reach`, German label Reichweite.

> How much of one source the survey took, what is elsewhere called coverage, given by the rules it took by, the number of entries the source has, the number the survey took and the depth to which the source describes them.

It describes the survey and the source and not the holding. With findbuch:ofRecord it concerns the entries within one holding of the source, without the entry of the holding itself, and with findbuch:refersTo a part of the source named in words. A count of the survey stands on a reach and never in a quantity.

A reach names its rules with `findbuch:byRule`, which may be the rule to read the source in full. It gives `findbuch:entriesInSource`, the number of entries the source has, or for a selection by query the number of hits the source reports for the query, where the survey knows it, and leaves it out otherwise, so whether the total is known shows on the reach itself. It gives `findbuch:entriesTaken` in its unit, may give `findbuch:deepestLevel`, the depth of description down to which the source describes what the reach covers, and may name the part of the source it covers with `findbuch:refersTo`. Both numbers count entries, as whole numbers. A measure of the holding in another unit, such as shelf metres, is a quantity the source states. Its record and place of evidence lie in its own source.

#### Gap

`findbuch:Gap`, German label Erhebungslücke.

> The claim that the survey has nothing from a source for something, with the reason.

Only the stated absence is a statement about the material. Not checked and searched without result describe the survey. A gap not checked that names nothing, no record and no part says that the source was not checked at all, and a gap about one person, kind or part says nothing about the rest of the source.

A gap names its source with `findbuch:inSource` and its `findbuch:gapKind`, and a search may give its `findbuch:query`. What it is about is named in one way for each kind of thing. A part of the source is named in words with `findbuch:refersTo`, a kind of thing with `findbuch:concerns`, as a concept or a whole concept scheme, and a local person, family, body, place or subject node with `findbuch:entity`, and the shapes reject one node named both ways. A single entry of the source is named with `findbuch:ofRecord`. A gap that names none of them concerns the whole source, and its record and place of evidence lie in its own source. Only a gap not checked may name neither a kind nor a local node. A stated absence names the kind of thing with `findbuch:concerns` and a named body or person with `findbuch:entity`. A search without result that names the list of forms on the whole source says that every entry taken was looked through for it. A gap is never the claim that something does not exist. A source counts as not checked only where a gap says so, and a source the survey never listed is unknown to the graph.

#### Kind of gap

`findbuch:gapKindList`, German label Art der Erhebungslücke.

> Why the survey has nothing from a source for what a gap is about.

- `findbuch:gapKind-notChecked`, not checked. The survey did not look at the source, or at the part of it that the gap names in words, for it. Carries no query and no place of evidence, since nothing was looked at.
- `findbuch:gapKind-noResult`, searched without result. The survey searched the source for it and found nothing.
- `findbuch:gapKind-absenceStated`, absence stated by the source. The source itself states that it does not hold it.

Closed.

#### In Turtle

<!-- fixture: ex:portal ex:carl ex:agent -->
```turtle
ex:gap-portal-carl a findbuch:Gap ;
    findbuch:inSource ex:portal ;
    findbuch:entity ex:carl ;
    findbuch:query "Muster, Carl" ;
    findbuch:gapKind findbuch:gapKind-noResult ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .
```

The survey did not look for digital forms in the report of the museum at all. One gap for the source says so, with the list of forms as what was not looked for.

<!-- fixture: ex:report ex:agent -->
```turtle
ex:gap-report-forms a findbuch:Gap ;
    findbuch:inSource ex:report ;
    findbuch:concerns findbuch:formList ;
    findbuch:gapKind findbuch:gapKind-notChecked ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .
```

The questions US-05, US-08 and US-22 ask where nothing was found, how much of each source was taken and which sources were only listed.

## Building blocks

### Derivation

The entry of the estate states 53 writings without a qualifier, which becomes a quantity the source asserts. The 55 entries the survey counted within the estate stand on the reach of the catalogue and never in a quantity, since a count of entries describes the survey and not the holding. The edition writes that the estate holds about 20 letters of Carl Muster, which is a quantity with precision approximate for a part of the holding. The catalogue dates the estate 1880–1925, which becomes a dating with two bounds and, since the estate is a group, gives the span of its material. A newspaper clipping in the estate is dated only "vor 1900", so its dating has a latest bound and no earliest, and it lies within a span until 1900 and never within the years 1890 to 1900. The catalogue dates a later copy of a letter "[1895]", where the square brackets mark the year as inferred by the catalogue, and a curriculum vitae "1878?", where the question mark questions the year.

```text
   Record r-estate                         Quantity q-stated
     dcterms:extent "53 Schreiben" <-----    ofRecord r-estate, fromField dcterms:extent
                                             quote "53 Schreiben", value 53, unit pieces
                                             assertedBy the source, evidence p1, status proposal
```

#### Quantity

`findbuch:Quantity`, German label Mengenangabe.

> A number with its unit, read from an extent a source states.

It repeats the words of the source, is always asserted by the source and may say which part of the holding its number refers to. A number of entries the survey counts, or the source states for itself, stands on a reach.

A quantity gives its `findbuch:value` and its `findbuch:unit`, which counts, as pieces or sheets do, or measures, as shelf metres do. Its `findbuch:precision` is optional and left out where the source gives the number without a qualifier, since a default value would be an invention. What the number refers to, such as the letters of one writer within a holding, is said in words with `findbuch:refersTo`. Two differing statements of an extent are two quantities, each with its own place of evidence. Quantities in unlike units are never added.

#### Dating

`findbuch:Dating`, German label Datierung.

> The earliest and latest date a source gives for what a record describes or for the thing findbuch:refersTo names, read from its date text. For a single piece the two dates enclose its one date and are the same where the source gives that date exactly, and for a group they span the dates of its material.

It does not describe a period of activity of a person or body. A date the source gives as approximate, such as um 1870, has that year as both bounds and the precision approximate, so a query shows the precision beside the bounds.

A dating gives `findbuch:earliest`, `findbuch:latest` or both. A dating with one bound says nothing about the other, and it lies within a span only as far as its known bound shows it. Each bound is an `xsd:gYear` or an `xsd:date` and is always written with its datatype, since a plain string could be either, and with a four-digit year, as in 0800. A dating may carry a precision, exact, approximate for a source that writes ca. or um, or questioned by the source for a date the source marks with a question mark. Whether the source marks the date as inferred, as square brackets do, is said separately with `findbuch:inferredBySource`, which is only ever true and left out otherwise, since a source may mark a date as both inferred and approximate, as in "[ca. 1895]". A dating names with `findbuch:refersTo` what it dates only where that is something other than what the record describes, such as a postmark, a print or a run. A minimum or maximum is no precision of a dating, since its bounds already say it.

#### Unit

`findbuch:unitList`, German label Einheit.

> The unit in which a quantity counts or measures, or a reach counts entries.

- `findbuch:unit-records`, records. Entries of a source, counted one per entry as the survey captures each entry as one record. Only on a reach, since a count of entries describes the survey and the source and not the holding.
- `findbuch:unit-pieces`, pieces.
- `findbuch:unit-sheets`, sheets.
- `findbuch:unit-boxes`, boxes.
- `findbuch:unit-shelfMetres`, shelf metres. A length of shelving, a measure and no count. Only on a quantity.

Open. A case adds units of its own in a scheme that extends this one, such as a unit in which a database counts its entries.

#### Precision

`findbuch:precisionList`

> How exactly the number of a quantity or the bounds of a dating are meant.

- `findbuch:precision-exact`, exact. The source states the number or date as exact.
- `findbuch:precision-approximate`, approximate. For a source that writes ca. or um.
- `findbuch:precision-lowerBound`, at least. Only on a quantity.
- `findbuch:precision-upperBound`, at most. Only on a quantity.
- `findbuch:precision-uncertain`, questioned by the source. A date the source itself questions, as a question mark does. Only on a dating.

Closed. Two differing statements of an extent are two quantities, each with its place of evidence, and never one quantity with a precision.

#### In Turtle

<!-- fixture: ex:r-estate-ed ex:p15 ex:edition ex:agent -->
```turtle
ex:q-ed-letters-2 a findbuch:Quantity ;
    findbuch:ofRecord ex:r-estate-ed ;
    findbuch:fromField findbuch:quote ;
    findbuch:quote "etwa 20 Briefe von Carl Muster" ;
    findbuch:value 20 ;
    findbuch:unit findbuch:unit-pieces ;
    findbuch:precision findbuch:precision-approximate ;
    findbuch:refersTo "letters of Carl Muster" ;
    findbuch:evidence ex:p15 ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .
```

<!-- fixture: ex:r-copy ex:p14 ex:catalogue ex:agent -->
```turtle
ex:d-copy-read a findbuch:Dating ;
    findbuch:ofRecord ex:r-copy ;
    findbuch:fromField dcterms:date ;
    findbuch:quote "[1895]" ;
    findbuch:earliest "1895"^^xsd:gYear ;
    findbuch:latest "1895"^^xsd:gYear ;
    findbuch:inferredBySource true ;
    findbuch:evidence ex:p14 ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .
```

<!-- fixture: ex:r-cv ex:p12 ex:catalogue ex:agent -->
```turtle
ex:d-cv-read a findbuch:Dating ;
    findbuch:ofRecord ex:r-cv ;
    findbuch:fromField dcterms:date ;
    findbuch:quote "1878?" ;
    findbuch:earliest "1878"^^xsd:gYear ;
    findbuch:latest "1878"^^xsd:gYear ;
    findbuch:precision findbuch:precision-uncertain ;
    findbuch:evidence ex:p12 ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .
```

The questions US-04 and US-14 ask for the quantities of a record and for the records of a period.

### Relations

The image database of the Musterbibliothek indexes a miniature under its controlled term for Duke Mustermund, and its cataloguers assert that it depicts him. A register of narrative sources lists the work "Admonitio Mustermundi" under "Mustermund, Herzog" without saying whether the duke wrote it, is its subject or is only mentioned, so three connections of the same record and node stand side by side, one per role, until a person confirms one and rejects the others. A research data repository describes a corpus "including the Vita Mustermundi", and the survey connects the dataset with the duke from the agreement of the name alone, which is a lead that only a person may confirm. The register of an edition gives an authority identifier for Carl Muster, so the source asserts that the local node for him matches that entry. For the duke the survey found two authority entries itself, so two reconciliations stand side by side, each naming the register entry and the miniature as the records it rests on. The Stadtarchiv Musterstadt is known to the authority file only through the city it belongs to, so its reconciliation says that the archive is a part of the candidate. The catalogue names the Stadtarchiv Musterstadt as holder of the estate once, at the record of the holding, and that connection holds for every record within it.

The role of a connection, the basis on which the source makes it and how well the identity of its local node is controlled are three independent axes.

#### Connection

`findbuch:Connection`, German label Verbindung.

> The claim that a person, family, body, place or subject stands in one role to what a record describes, such as sender or addressee.

It identifies the entity locally and not against an authority file, which is the task of a reconciliation. findbuch:assertedBy concerns the connection the source makes, findbuch:identityControl the identity of the local node. Where the source leaves the role open, several connections of the same record and node stand side by side, each with one role, and a person confirms one and rejects the others.

A connection names its local node with `findbuch:entity`, exactly one role with `findbuch:role`, the kind of passage it rests on with `findbuch:basis`, which is optional, and how well the identity of the node is controlled with `findbuch:identityControl`. A record within another record may have a holder connection of its own, and it then takes that holder and not the holder of the record it stands within. A holder the source states for the whole source, as a title page names the archive whose finding aid it is, is read from running text. Facts about the person or subject itself, such as dates of life, are excluded.

#### Reconciliation

`findbuch:Reconciliation`, German label Abgleich.

> The claim that a local person, family, body, place or subject node corresponds to an entry in an authority file or to another local node, as the same entity or as a part of it.

It names one candidate. Several candidates are several reconciliations of the same node, which stand side by side. The node counts as identified once a person has confirmed one of them, and the other candidates that are not rejected stay beside it without keeping the node open, as two authority files for one person are two confirmed reconciliations. There is one reconciliation per local node and candidate, however many records connect with the node. A confirmed reconciliation is still a claim and no identity statement in the logical sense.

It names the local node with `findbuch:entity`, exactly one authority entry or other local node with `findbuch:candidate` and how closely they match with `findbuch:matchKind`. The candidate is never the local node itself and never a record, and a local node that stands as candidate has a type and a label like every local node. Two authority files for one person are two reconciliations. The source asserts it when the source gives the identifier, and the survey asserts it when it found the candidate itself, and then it may stand without a record. As a claim about a local node it may name with `findbuch:ofRecord` several records as the entries it rests on.

#### Role in a connection

`findbuch:roleList`, German label Rolle in einer Verbindung.

> The role in which a person, family, body, place or subject stands to what a record describes.

- `findbuch:role-holder`, holder. The person, family or body that keeps the material according to the source. A record takes as its holders those of the nearest record on its path of findbuch:within, itself included, whose holder connection is not rejected, and through a link of the kind part of, while the link is not rejected, those of the whole.
- `findbuch:role-creator`, creator of the holding. The person, family or body that formed a holding.
- `findbuch:role-sender`, sender.
- `findbuch:role-addressee`, addressee.
- `findbuch:role-subject`, subject. What the record describes is about the person, family, body, place or subject.

Open. A case adds further roles in a scheme that extends this one. A link of the kind same thing or copy passes no holder on, since two sources may name different holders for one thing.

#### Basis of a connection

`findbuch:basisList`

> The kind of passage of the source on which a connection rests.

- `findbuch:basis-field`, structured field. The source has a field for this relation.
- `findbuch:basis-index`, index or subject heading. The source lists the record under a heading or in a register, often without saying in what sense.
- `findbuch:basis-text`, running text. The relation is read from a title, note or description, or from a statement for the whole source, such as a title page or an imprint.

Open. A case adds types of its own in a scheme that extends this one.

#### Control of identity

`findbuch:identityControlList`

> How well the identity of the local node in a connection is controlled.

- `findbuch:identityControl-authority`, authority identifier given by the source. The source gives an identifier of an authority file for the person, family, body, place or subject. Only on a connection the source asserts, since the source gives the identifier.
- `findbuch:identityControl-sourceTerm`, controlled term of the source. The source names the person, family, body, place or subject with a term it controls, such as a register heading. A source that names the institution keeping the material it describes, as a finding aid names its own holder, names it with a controlled term.
- `findbuch:identityControl-nameMatch`, name match. Only the string agrees. A lead, never confirmed without a person.

Closed. It concerns the local node of the case and not an authority file, which a reconciliation matches. A printed name heading is a controlled term of the source where the source files its entries under it, as a register or index does. A name an agent reads in the text of an entry is a name match, however it is printed.

#### Kind of match

`findbuch:matchKindList`, German label Art des Abgleichs.

> Whether a local node is the entity a candidate names or a part of it.

- `findbuch:matchKind-same`, same entity. The local node and the candidate name the same entity.
- `findbuch:matchKind-partOf`, part of the candidate. The local node is a part of the entity the candidate names, as the archive of an abbey is part of the abbey. For a body that an authority file knows only through the body it belongs to.

Closed.

#### Local nodes

A local node stands for a person, family, body, place or subject within one case, and connections, reconciliations and gaps point to it. It has a type and a label and nothing else the model requires. The type is a class of a vocabulary outside the model, such as `schema:Person`, `schema:Organization`, `schema:Place` or `schema:CreativeWork`, `skos:Concept` for a subject, and for a family `rico:Family` of RiC-O, since schema.org has no class for a family. The label is `schema:name`, `skos:prefLabel` or `rdfs:label`. The model declares no class of its own for local nodes, and the shapes reject a local node without a type outside the model or typed with a class of the model. Facts about the person or place, such as dates of life, stay out of the Findbuch.

#### In Turtle

<!-- fixture: ex:r-dataset ex:p8 ex:dataRepo ex:mustermund ex:agent -->
```turtle
ex:st-dataset-subject a findbuch:Connection ;
    findbuch:ofRecord ex:r-dataset ;
    findbuch:fromField dcterms:description ;
    findbuch:quote "Vita Mustermundi" ;
    findbuch:entity ex:mustermund ;
    findbuch:role findbuch:role-subject ;
    findbuch:basis findbuch:basis-text ;
    findbuch:identityControl findbuch:identityControl-nameMatch ;
    findbuch:evidence ex:p8 ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .
```

The family that formed the estate is a local node typed with the RiC-O class for a family, and the survey connects it with the holding record.

<!-- fixture: ex:r-estate ex:agent -->
```turtle
ex:family-beispiel a <https://www.ica.org/standards/RiC/ontology#Family> ;
    rdfs:label "Familie Beispiel" .

ex:st-family a findbuch:Connection ;
    findbuch:ofRecord ex:r-estate ;
    findbuch:entity ex:family-beispiel ;
    findbuch:role findbuch:role-creator ;
    findbuch:identityControl findbuch:identityControl-nameMatch ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .
```

The survey found two entries of a gazetteer that may denote Musterstadt, so it writes two reconciliations, one per candidate.

<!-- fixture: ex:agent -->
```turtle
ex:musterstadt a schema:Place ;
    schema:name "Musterstadt" .

ex:rec-musterstadt-310 a findbuch:Reconciliation ;
    findbuch:entity ex:musterstadt ;
    findbuch:candidate auth:g-310 ;
    findbuch:matchKind findbuch:matchKind-same ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .

ex:rec-musterstadt-311 a findbuch:Reconciliation ;
    findbuch:entity ex:musterstadt ;
    findbuch:candidate auth:g-311 ;
    findbuch:matchKind findbuch:matchKind-same ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .
```

The questions US-01, US-09, US-10, US-13 and US-15 ask for the records connected with a person, the connections whose role is open, those that rest on a name match alone, the material of an institution and the matches with authority files.

### Digital forms

The regional portal serves a IIIF manifest of a letter that the catalogue describes, so the place of evidence of the representation lies in the portal while its record lies in the catalogue. The edition serves a transcription of the same letter and states no rights for it, so its representation gives none. A digitised volume contains a draft the catalogue lists, so its representation shows a larger unit than the record describes.

#### Representation

`findbuch:Representation`, German label Digitale Repräsentation.

> The claim that a digital form of what a record describes can be reached at an address, such as an image, a manifest or a transcription.

It is the survey's statement about the resource. The resource itself is not part of the Findbuch.

It gives its `findbuch:address`, its `findbuch:form`, its `findbuch:contentKind`, and where known the `findbuch:portion` it shows and, where rights are stated, the `findbuch:rights`, as the address of a licence or in the words of whoever serves it. Where the portion is not determined or no licence is stated, the property is left out. The internal structure of a manifest or file is excluded. Its place of evidence may lie in another source than its record, and like every claim the survey asserts it may have none.

#### Form of a representation

`findbuch:formList`

> In which form a digital representation is served.

- `findbuch:form-image`, single image.
- `findbuch:form-imageSet`, set of images.
- `findbuch:form-iiif`, IIIF manifest.
- `findbuch:form-mets`, METS file.
- `findbuch:form-repository`, repository object. An object page of a repository that serves the files of a digitised item together, without a manifest.
- `findbuch:form-text`, text. A text file or text page, for example TEI or plain text. The form says how the resource is served. Whether the text transcribes the material is its kind of content.

Closed.

#### Kind of content

`findbuch:contentKindList`

> What a digital representation shows of the material, its image or its text.

- `findbuch:contentKind-facsimile`, facsimile.
- `findbuch:contentKind-transcription`, transcription.

Closed. A representation may have several kinds of content.

#### Portion shown by a representation

`findbuch:portionList`

> How much of what the record describes a representation shows.

- `findbuch:portion-whole`, the whole of what the record describes.
- `findbuch:portion-part`, a part of it.
- `findbuch:portion-containing`, a larger unit that contains it. For example a digitised volume in which the described letter fills two leaves.

Closed. A portion not determined is left out. The extent of the material is a different thing, which a record gives as its extent.

#### In Turtle

<!-- fixture: ex:r-letter-cat ex:p9 ex:portal ex:catalogue ex:agent -->
```turtle
ex:rep-letter-images a findbuch:Representation ;
    findbuch:ofRecord ex:r-letter-cat ;
    findbuch:form findbuch:form-imageSet ;
    findbuch:contentKind findbuch:contentKind-facsimile ;
    findbuch:portion findbuch:portion-whole ;
    findbuch:address <https://example.org/portal/object/0410/images> ;
    findbuch:evidence ex:p9 ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .
```

The question US-07 asks which records lead to a digital representation and under which rights.

### Readings

The catalogue dates a draft "31. Mai 1892". An LLM agent is asked which day the entry names, answers in words and returns its raw output beside the answer, and the dating it proposes names this reading, so a person who decides sees the question and the answer and not only the result. A second agent session later reads the dating to check it. It finds the draft listed between letters of April 1892 and answers that the month may be misread, so the outcome of its reading doubts the dating. The outcome tells the person where to look first. It changes no status, and the dating stays a proposal until a person decides.

```text
   Reading 1 (agent) -- readingOf --> Record r-draft
      ^ question, answer, rawAnswer
      | fromReading
   Dating d-draft-read, status proposal  <-- readingOf -- Reading 2 (agent), outcome doubts
      ^
      | decides
   Decision (person), verdict confirmed, doubted or rejected  -->  sets the status of the dating
```

#### Reading

`findbuch:Reading`, German label Leseprotokoll.

> The trace of what an LLM agent or a rule program read and answered, with the question put, where an LLM agent was asked one, and the answer given, either in reading entries out into records or claims or in checking an existing claim.

A reading of an existing claim may agree, doubt or contradict. It is a hint for the person, has no status and never changes one. One reading may cover a section of a source, as when a parser splits printed entries into fields.

A reading names what was read with `findbuch:readingOf`, which is a record, a claim or a place of evidence, the question with `findbuch:question`, and the answer with `findbuch:answer`, and it may name the day with `findbuch:readOn` and keep the unparsed output with `findbuch:rawAnswer`. A reading by an LLM agent needs its question, and a reading by a rule program may go without one. A record or claim names the readings it rests on with `findbuch:fromReading`. A reading is never a decision, and no status rule looks at it or at its `findbuch:outcome`. A person does not read in this sense, since what a person judges is a decision. The shapes check that a reading has its producer and answer, and not that the answer is right or that the claim follows from it. The outcome is read from the answer of this one reading, so a disagreement between repeated runs of the same reading is not an outcome. Repeated runs are several readings with the same `findbuch:readingOf`, producer and question, and a grouping query gives their number and their distinct answers.

#### Outcome of a reading

`findbuch:outcomeList`, German label Befund eines Leseprotokolls.

> What the answer of a reading says about the record or claim that was read.

- `findbuch:outcome-agrees`, agrees. The answer agrees with what was read.
- `findbuch:outcome-doubts`, doubts. The answer gives reason to doubt what was read, without contradicting it.
- `findbuch:outcome-contradicts`, contradicts. The answer contradicts what was read.

Closed. A hint for the person who decides. It is never a status, and no status rule looks at it.

#### In Turtle

<!-- fixture: ex:r-draft ex:p2 ex:agent -->
```turtle
ex:reading-draft-date a findbuch:Reading ;
    findbuch:readingOf ex:r-draft ;
    findbuch:question "Which day does the date of this entry name?" ;
    findbuch:answer "31 May 1892." ;
    findbuch:rawAnswer "{\"day\": \"1892-05-31\"}" ;
    findbuch:producedBy ex:agent ;
    findbuch:readOn "2026-01-12"^^xsd:date .

ex:d-draft-read a findbuch:Dating ;
    findbuch:ofRecord ex:r-draft ;
    findbuch:fromField dcterms:date ;
    findbuch:quote "31. Mai 1892" ;
    findbuch:earliest "1892-05-31"^^xsd:date ;
    findbuch:latest "1892-05-31"^^xsd:date ;
    findbuch:evidence ex:p2 ;
    findbuch:fromReading ex:reading-draft-date ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .

ex:reading-draft-check a findbuch:Reading ;
    findbuch:readingOf ex:d-draft-read ;
    findbuch:question "Does the dating agree with the place of the entry in the catalogue?" ;
    findbuch:answer "The catalogue lists the draft between letters of April 1892, so the month may be misread." ;
    findbuch:outcome findbuch:outcome-doubts ;
    findbuch:producedBy ex:agent ;
    findbuch:readOn "2026-01-15"^^xsd:date .
```

The question US-18 asks for the readings behind a claim, and US-19 for the claims a reading doubts or contradicts.

### Belonging together

Records of different sources belong together only through links. A museum report describes a letter of Carl Muster to Anna Beispiel, and the catalogue lists a draft of it. An agent proposed that both describe one thing, an archivist rejected this, and a link of the kind same text records that they carry one text on two carriers. A postcard of Anna Beispiel is described in the catalogue and in the regional portal, and an archivist confirmed that both describe one physical card. The introduction of an edition describes the estate in words of its own, and a link of the kind same thing says that it is the same holding as the catalogue describes. The portal passes on the catalogue entry of the estate word for word, and a link of the kind copy keeps the two from counting as independent witnesses. Another portal entry belongs under the estate, which a link of the kind part of says, as the first section shows.

#### Link

`findbuch:Link`, German label Verknüpfung.

> The claim that two or more records belong together, as descriptions of the same thing or the same text, as an aggregator's copy of another entry, or as part and whole across sources.

It is the only way records of different sources are connected. Nothing is merged.

A link names the records with `findbuch:links` and its kind with `findbuch:linkKind`. A link of the kind same thing or same text may name more than two records, as a letter described in three sources needs one link and not three. A link of the kind copy names exactly two records of different sources and names with `findbuch:original` the record whose entry it passes on. A link of the kind part of names its whole with `findbuch:whole`, which lies in another source than the other records of the link. Two records confirmed as the same thing are not also confirmed as the same text on different carriers.

#### Kind of link

`findbuch:linkKindList`

> In which sense two or more records belong together.

- `findbuch:linkKind-sameThing`, same thing. The records describe the same thing, a single piece or a group such as a holding or a file. The levels of the records say whether a piece or a group is meant.
- `findbuch:linkKind-sameText`, same text. The records concern the same text on different carriers, such as a draft and the letter that was sent.
- `findbuch:linkKind-copy`, copy. One record is the entry of the other passed on to a second source, as an aggregator takes over the entries of a catalogue. The original names the record passed on. A copy is no independent witness. It concerns the metadata entry and not a copy of the document.
- `findbuch:linkKind-partOf`, part of. The other linked records belong under the record the whole names, which lies in another source, as a portal entry belongs under the holding a finding aid describes. Placement within one source is findbuch:within. A part is never of a broader level than its whole.

Closed. Contradicting links stand side by side, but two records confirmed as one thing are not also confirmed as one text on different carriers.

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
    findbuch:status findbuch:status-proposal .

ex:r-card-portal a findbuch:Record ;
    findbuch:inSource ex:portal ;
    findbuch:quote "Postkarte, Anna Beispiel an Carl Muster, 1910. Stadtarchiv Musterstadt" ;
    findbuch:evidence ex:p-card-portal ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .

ex:same-card a findbuch:Link ;
    findbuch:linkKind findbuch:linkKind-sameThing ;
    findbuch:links ex:r-card-cat, ex:r-card-portal ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-confirmed .

ex:dec-card a findbuch:Decision ;
    findbuch:decides ex:same-card ;
    findbuch:verdict findbuch:status-confirmed ;
    findbuch:answer "Both entries describe the one postcard." ;
    findbuch:producedBy ex:expert ;
    findbuch:decidedOn "2026-01-22T10:00:00Z"^^xsd:dateTime .
```

<!-- fixture: ex:r-estate ex:r-estate-portal ex:agent -->
```turtle
ex:copy-estate a findbuch:Link ;
    findbuch:linkKind findbuch:linkKind-copy ;
    findbuch:links ex:r-estate-portal, ex:r-estate ;
    findbuch:original ex:r-estate ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy ex:agent ;
    findbuch:status findbuch:status-proposal .
```

The questions US-06, US-16 and US-17 ask which records are one thing or one text, which records one source places under a record of another, and which only pass on another entry.

## Value lists and case schemes

A closed list is checked with `sh:in`, a case cannot extend it, and its scope note says Closed. A value lies in exactly one list. The closed lists are the levels, the control of identity, the kinds of match, the forms, kinds of content and portions of a representation, the kinds of gap, the outcomes of a reading and the kinds of link, besides who asserts, the status and the precision. An open list has a core scheme, which may hold values or none. A case adds values in a scheme of its own that names exactly one core scheme with `findbuch:extends`, and only an open core scheme, and a value is accepted on an open-list property only if its scheme is the core scheme of that property or extends it, so a value of one list can never stand in for a value of another. A value counts as a core value only if it lies in the `findbuch:` namespace, so a case value cannot enter a core list by naming the core scheme, and a case scheme never lies in the `findbuch:` namespace. Two open lists have no values in the model, and every case that uses them fills them, the object kinds of a record and the asserting parties within a source. Where a case needs them, it also extends the kinds of source, the selection states, units, roles and bases. A case list lives in the case namespace and follows the naming rule of the model, and, as in the model, every list it adds carries a definition and every value whose label alone does not say what it means carries one too.

<!-- fixture: ex:catalogue ex:r-estate ex:agent -->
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
    findbuch:status findbuch:status-proposal .
```
