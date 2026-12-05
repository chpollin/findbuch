# Glossary of the Findbuch model

The glossary gathers every class and every value list of `core.ttl`, `holdings.ttl` and `relations.ttl` with the definition and scope the files give. The ttl files are the canonical source, and a definition changed there is changed here. Where a file gives a German label, it stands after the heading as the German working word. Where it gives none, the glossary adds none.

Three terms collide with an established use of the same word, and their scope notes say so. A Source (Quelle) is always the source of metadata, while in German historical usage a Quelle often means the original. A Record is always the metadata entry, while in archival usage and in RiC-O a record is the original document. An Item is the physical object, while in OAI-PMH an item is the container of the metadata records about one resource.

## Classes of Findbuch Core

### Source

German working word Quelle.

Anything that contains metadata entries about archival, library or museum material, such as a catalogue, inventory, database, edition, bibliography or report. It includes aggregators and sources that are not finding aids in the archival sense, and it excludes the material itself. In German historical usage Quelle often means the primary source, the original. In the model it is always the source of metadata.

### Record

German working word Nachweis.

One metadata entry from a source as the source gives it, captured on a given day. Its fields are kept as plain text and nothing in them is interpreted. Summaries the survey wrote itself are excluded, and what the survey reads out of a record is a derived claim that points to the record. A record is a kind of claim. In archival usage and in RiC-O a record is the original document, while in the model it is always the metadata entry. It is close to `ore:Proxy`, but ORE requires every proxy to stand for an object, and a Findbuch record need not.

### Item

German working word Objekt.

The physical object, the carrier, that one or more records describe. Only a confirmed same-item claim names an item. An item carries no properties at all, not even a label, and everything known about it is what its records say. In OAI-PMH an item is the container of the metadata records about one resource, while in the model it is the physical object. It is close to `edm:ProvidedCHO`, but a Findbuch item carries no properties and exists only where a confirmed same-item claim names it.

### Representation

German working word Digitale Repräsentation.

The evidenced existence of a digital stand-in for what a record describes, in a named form, at an address. It includes single images, image sets, IIIF manifests, METS files, repository objects and texts, and it excludes the internal structure of a manifest or file, which stays with that file. A representation is a claim with evidence and status that a resource exists, attached to a record, and in this it differs from the close `edm:WebResource`.

### Place of evidence

German working word Fundstelle.

The exact place in a source where something stands, with the day it was read. A reference to the source as a whole is excluded. It is close to `oa:SpecificResource`, but the locator is free text in the wording of the source and no selector model is used.

### Snapshot

German working word Eingefrorener Stand.

A frozen state of the survey, identified by the checksum of its manifest. It is close to `prov:Bundle`, but membership is stated per claim, and a claim may belong to several snapshots.

### Claim

German working word Angabe.

The abstract superclass of everything the Findbuch says. Every claim names who asserts it, who produced it, its status and the snapshots it belongs to. A claim never overwrites another claim, and contradicting claims stand side by side.

### Same-item claim

German working word Gleichsetzung.

The claim that two or more records describe the same physical object. Only a confirmed same-item claim may name the item, and this is the only way records are said to belong to one object.

### Same-text claim

German working word Textgleichheit.

The claim that two or more records concern the same text on different carriers, such as a draft and the letter that was sent. It never names an item, because the carriers differ.

### Quantity

German working word Mengenangabe.

A number with its counting unit, derived from a record. Either the source states it or the survey counted it. Quantities in unlike units are never added, and a stated and a counted quantity that differ both stay. That a stated quantity repeats words of its record is intended, since the record is what was captured and the quantity what was derived.

### Dating

German working word Datierung.

An earliest and a latest date derived from the date a record gives in words.

### Reconciliation

German working word Abgleich mit Normdaten.

The claim that a local person, body or place node is the same as an entry in an authority file, with one or more candidate entries. The source asserts it when the source gives the identifier, and the survey asserts it when it found the candidates itself.

### Empty result

German working word Leerfall.

The record that a source was not checked, was searched without result, or itself states an absence. It is never the claim that something does not exist.

### Reach

German working word Reichweite.

What the survey took from one source, meaning how many entries the source offers in one counting unit, how many a stated rule selected, and whether entries known beforehand were found. It is a statement of the Findbuch about itself, although the source may state the population. The coverage a finding aid has of a holding is excluded and belongs to the state of description.

### Producer

German working word Urheber.

Who produced a claim, a rule or a decision in the survey. The authors of the sources are excluded. A node is never both a person and an LLM agent or rule run.

### LLM agent

A session of an LLM agent, with the exact model identifier. It is a kind of producer.

### Person

A person, recorded by role and institution. It is a kind of producer, and the class is `fb:PersonProducer`.

### Rule run

A deterministic program that applied one or more rules. It is a kind of producer.

### Rule

German working word Regel.

A stated rule by which records are selected or claims are produced, with a status of its own.

### Decision

German working word Entscheidung.

The recorded judgement of a producer on a claim or a rule, with its verdict and date. A claim or rule leaves the status proposal only if a person produced it, if the latest decision of a person gives that status, or, for confirmed, if a rule run produced it whose rules are all confirmed. A check by another agent session does not decide.

## Class of the extension Holdings

### State of description

German working word Erschließungsstand.

How one source describes one holding, meaning down to which level (depth) and how much of the named holding it records (coverage). It belongs to the pair of source and holding record, so it lies in the source of that record. A property of the holding alone, such as "well described", is excluded.

## Class of the extension Relations

### Statement

German working word Aussage.

One connection of a record with a person, body, place or subject, derived from the text of the record. What the connection means, how it is evidenced and how well the identity is controlled are three independent axes. Facts about the person or subject itself, such as dates of life, are excluded.

## Value lists of Findbuch Core

A closed list is checked with `sh:in`, and a case cannot extend it. An open list names the values the core offers, and a case adds values of its own in its own scheme. A value from a closed list can never stand in for a value of an open list.

### Who asserts

Closed list `fbv:asserter`, the value of `fb:assertedBy`. It says whether the source says a claim or the survey concluded it.

- the source (`fbv:asserter-source`). The source says it, and the claim has a place of evidence.
- the survey (`fbv:asserter-survey`). The survey concluded, counted or measured it, and the source does not say it.

### Status

Closed list `fbv:status`, the value of `fb:status` on a claim and a rule and of `fb:verdict` on a decision.

- proposal (`fbv:status-proposal`), German Vorschlag.
- confirmed (`fbv:status-confirmed`), German bestätigt.
- doubted (`fbv:status-doubted`), German bezweifelt.
- rejected (`fbv:status-rejected`), German verworfen.

### Scope of a record

Closed list `fbv:scope`, the value of `fb:scope`. It says whether the selection rule selected the record or the survey captured it as a candidate.

- selected (`fbv:scope-selected`), German ausgewählt. The selection rule selected the entry.
- candidate (`fbv:scope-candidate`), German Kandidat. The selection rule did not select the entry, but the survey captured and judged it.

### Kind of source

Closed list `fbv:sourceKind`, the value of `fb:sourceKind`.

- finding aid (`fbv:source-findingAid`), German Findmittel. A catalogue, inventory or database by which a holder describes what it keeps.
- aggregator (`fbv:source-aggregator`).
- edition (`fbv:source-edition`).
- bibliography (`fbv:source-bibliography`).
- report or study (`fbv:source-report`).
- dataset (`fbv:source-dataset`).

### Form of transmission

German working word Überlieferungsform.

Closed list `fbv:transmission`, the value of `fb:transmission` on a record, given only as far as the source states it.

- original (`fbv:transmission-original`).
- draft (`fbv:transmission-draft`), German Entwurf.
- contemporary copy (`fbv:transmission-copy`), German Abschrift.
- later reproduction (`fbv:transmission-reproduction`), German Kopie.

### Form of a representation

Closed list `fbv:form`, the value of `fb:form`.

- single image (`fbv:form-image`).
- set of images (`fbv:form-imageSet`).
- IIIF manifest (`fbv:form-iiif`).
- METS file (`fbv:form-mets`).
- repository object (`fbv:form-repository`).
- text (`fbv:form-text`). A transcription or edition text, for example TEI.

### Kind of content

Closed list `fbv:contentKind`, the value of `fb:contentKind`. A representation may have several values.

- facsimile (`fbv:content-facsimile`).
- transcription (`fbv:content-transcription`).

### Extent of a representation

Closed list `fbv:extent`, the value of `fb:extent`. It says how much of what the record describes the representation shows. The extent of the material is a different thing, which a record gives as `dcterms:extent`.

- the whole of what the record describes (`fbv:extent-whole`).
- a part of it (`fbv:extent-part`).
- a larger unit that contains it (`fbv:extent-containing`), for example a digitised volume in which the described letter fills two leaves.
- not determined (`fbv:extent-unknown`).

### Rights not stated

The single concept `fbv:rights-notStated`, which belongs to no scheme. It is the value of `fb:rights` when the provider of a representation states no licence. Otherwise `fb:rights` gives the licence as an IRI or in the provider's words.

### Empty case

German working word Leerfall.

Closed list `fbv:emptyCase`, the value of `fb:emptyCase`.

- not checked (`fbv:empty-notChecked`).
- searched without result (`fbv:empty-noResult`).
- absence stated by the source (`fbv:empty-absenceStated`).

### State of the population

Closed list `fbv:populationState`, the value of `fb:populationState` on a reach.

- measured (`fbv:population-measured`).
- not measured (`fbv:population-notMeasured`).

### Counting unit

German working word Zähleinheit.

Open list `fbv:unit`, the value of `fb:countingUnit` on a quantity and a reach. A case adds units of its own in its own scheme, since sources count in units of their own.

- records (`fbv:unit-records`).
- pieces (`fbv:unit-pieces`).
- sheets (`fbv:unit-sheets`).
- boxes (`fbv:unit-boxes`).

### Precision of a quantity

Closed list `fbv:precision`, the value of `fb:precision`.

- exact (`fbv:precision-exact`).
- approximate (`fbv:precision-approximate`).
- at least (`fbv:precision-minimum`).

### Access

Closed list `fbv:access`, the value of `fb:access` on a record, given only as far as the source states it.

- open (`fbv:access-open`).
- restricted (`fbv:access-restricted`).

## Value lists of the extension Holdings

### Level of description

German working word Beschreibungsebene.

Open list `fbv:level`, the value of `fbh:level` on a record, as the source gives it, and of `fbh:depth` on a state of description, as the deepest level down to which the source describes the holding. A case adds levels of its own in its own scheme. Each value below is narrower than the one before it.

- holding (`fbv:level-holding`), German Bestand.
- part of a holding (`fbv:level-part`), German Teilbestand.
- unit (`fbv:level-unit`), German Einheit. A folder, box, volume or file described as one.
- single piece (`fbv:level-piece`), German Einzelstück.

### Coverage

German working word Abdeckung.

Closed list `fbv:coverage`, the value of `fbh:coverage`. It says how much of a holding a source describes. It is a different thing from `dcterms:coverage`, which names the spatial or temporal topic of a resource.

- complete (`fbv:coverage-complete`).
- selection (`fbv:coverage-selection`). The state of description then says in words what the selecting source records.
- not stated (`fbv:coverage-unknown`).

## Value lists of the extension Relations

### Type of evidence

Open list `fbv:evidenceType`, the value of `fbr:evidenceType` on a statement. A case adds types of its own in its own scheme.

- structured field (`fbv:evidence-field`). The source has a field for this relation.
- index or subject heading (`fbv:evidence-index`). The source lists the record under a heading or in a register, often without saying in what sense.
- running text (`fbv:evidence-text`). The relation is read from a title, note or description.

### Control of the link

Closed list `fbv:linkControl`, the value of `fbr:linkControl` on a statement.

- authority identifier given by the source (`fbv:link-authority`).
- controlled term of the source (`fbv:link-sourceTerm`).
- name match (`fbv:link-nameMatch`). Only the string agrees. It is a lead and never a confirmed identity without a person.

## Lists a case supplies

Three lists have no values in the model, and every case that uses them fills them in a scheme of its own. They are the object kinds of a record (`fb:objectKind`), given only where the source classifies, the meanings of a statement (`fbr:meaning`), and the asserting parties within a source (`fb:assertingParty`), such as cataloguer, editor or community. Where a case needs them, it also extends the open lists of counting units, evidence types and levels. The worked example shows such schemes under the prefix `cv:`.
