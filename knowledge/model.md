# Glossary of the Findbuch model

The glossary gathers every class and every value list of `core.ttl`, `holdings.ttl` and `relations.ttl` of draft 0.5 with the definition and scope the files give. The ttl files are the canonical source, and a definition changed there is changed here. Where a file gives a German label, it stands after the heading as the German working word. Where it gives none, the glossary adds none.

Four terms collide with an established use of the same word, and their scope notes say so. A Source (Quelle) is always the source of metadata, while in German historical usage a Quelle often means the original. A Record is always the metadata entry, while in archival usage and in RiC-O a record is the original document. An Item is the physical object, while in OAI-PMH an item is the container of the metadata records about one resource. A copy claim concerns the metadata entry that one source passes on from another, while a copy in the sense of transmission is a handwritten or photographic copy of a document.

## Classes of Findbuch Core

### Source

German working word Quelle.

Anything that contains metadata entries about archival, library or museum material, such as a catalogue, inventory, database, edition, bibliography or report. It includes aggregators and sources that are not finding aids in the archival sense, and it excludes the material itself. In German historical usage Quelle often means the primary source, the original. In the model it is always the source of metadata.

### Record

German working word Nachweis.

One metadata entry from a source as the source gives it, captured on a given day. Its fields are kept as plain text and nothing in them is interpreted. Summaries the survey wrote itself are excluded, and what the survey reads out of a record is a derived claim that points to the record. A record is a kind of claim. Where a source gives fields and no entry text, as a database does, the wording of the record is its fields joined in the order the source shows them, and the wording is then this joined text and nothing else.

The status of a record concerns the capture. Confirmed means that a person compared the captured entry with the source, and rejected means that the entry was captured wrongly. Neither says whether the source is right.

In archival usage and in RiC-O a record is the original document, while in the model it is always the metadata entry. It is close to `ore:Proxy`, but ORE requires every proxy to stand for an object, and a Findbuch record need not.

### Item

German working word Objekt.

The physical object, the carrier, that two or more records describe according to a confirmed same-item claim. Only such a claim names an item, so an item always has at least two records. A single record needs no item, since the record is its own handle. An item carries no properties at all, not even a label, and everything known about it is what its records say. If the confirmation of the claim that names an item is withdrawn, the item node goes with it. In OAI-PMH an item is the container of the metadata records about one resource, while in the model it is the physical object. It is close to `edm:ProvidedCHO`, but a Findbuch item carries no properties and exists only where a confirmed same-item claim names it.

### Representation

German working word Digitale Repräsentation.

The claim that a digital stand-in for what a record describes exists in a named form at an address. It includes single images, image sets, IIIF manifests, METS files, repository objects and texts, and it excludes the internal structure of a manifest or file, which stays with that file. Its place of evidence may lie in another source than its record, since a portal can evidence the image of a letter that a catalogue describes, and like every claim the survey asserts it may have no place of evidence. A representation is a claim with status that a resource exists, attached to a record, and in this it differs from the close `edm:WebResource`.

### Place of evidence

German working word Fundstelle.

The exact place in a source where something stands, with the day it was read. A reference to the source as a whole is excluded. Whether the locator really points to the exact place is not checked by the shapes. It is close to `oa:SpecificResource`, but the locator is free text in the wording of the source and no selector model is used.

### Snapshot

German working word Eingefrorener Stand.

A frozen state of the survey, identified by the checksum of its manifest. A snapshot holds claims and may hold decisions. The status of a claim is its current status, and which status a claim had in an earlier snapshot follows from the dated decisions, not from the snapshot. It is close to `prov:Bundle`, but membership is stated per claim or decision, and a claim may belong to several snapshots.

### Claim

German working word Angabe.

The abstract superclass of everything the Findbuch says. Every claim names who asserts it, who produced it, its status and the snapshots it belongs to. A claim never overwrites another claim, and contradicting claims stand side by side.

### Same-item claim

German working word Gleichsetzung.

The claim that two or more records describe the same physical object. Only a confirmed same-item claim may name the item, and this is the only way records are said to belong to one object.

### Same-text claim

German working word Textgleichheit.

The claim that two or more records concern the same text on different carriers, such as a draft and the letter that was sent. It never names an item, because the carriers differ. A confirmed same-text claim therefore never links only records that a confirmed same-item claim puts on one carrier.

### Same-unit claim

German working word Gleiche Verzeichnungseinheit.

The claim that two or more records in different sources describe the same unit of description, such as the same holding or the same file. It never names an item, since a unit of description may be a holding of many objects and two sources may cut it differently.

### Copy claim

German working word Übernommener Nachweis.

The claim that a record is the same metadata entry as a record of another source, passed on to it, as an aggregator takes over the entries of a catalogue. A copy is no independent witness, and counting the copy and its original as two sources that agree counts one entry twice. A handwritten or photographic copy of a document is a different thing, a form of transmission.

### Quantity

German working word Mengenangabe.

A number with its counting unit, derived from a record. Either the source states it or the survey counted it. Quantities in unlike units are never added, and a stated and a counted quantity that differ both stay. That a stated quantity repeats words of its record is intended, since the record is what was captured and the quantity what was derived.

### Dating

German working word Datierung.

An earliest and a latest date derived from the date a record gives in words. One of the two may be missing. A dating with one bound says nothing about the other, and it lies within a span only as far as its known bound shows it.

### Reconciliation

German working word Abgleich mit Normdaten.

The claim that a local person, body or place node is the same as an entry in an authority file. With one candidate it states a match. With several it is open, and its values are the candidates. Whether a match holds is said only by the status and by the decisions of persons, and confirming an open reconciliation confirms only that the match is among its candidates. Two authority files for one person are two reconciliations. The source asserts it when the source gives the identifier. The survey asserts it when it found the candidates itself, and then it may stand without a record.

### Empty result

German working word Leerfall.

The finding that a source was not checked for something, was searched for it without result, or itself states its absence. It is never the claim that something does not exist. A source counts as not checked only where an empty result says so, and a source the survey never listed is unknown to the graph.

### Reach

German working word Reichweite.

What the survey took from one source, meaning how many entries the source offers in one counting unit, how many a stated rule selected, and whether entries known beforehand were found. Where the survey read the whole source instead of applying a rule, the reach names no rule and says how the source was read. It is a statement of the Findbuch about itself, although the source may state the population. The coverage a finding aid has of a holding is excluded and belongs to the state of description.

### Producer

German working word Urheber.

Who produced a claim, a rule or a decision in the survey. The authors of the sources are excluded. A node is never both a person and an LLM agent or rule run, and never both an LLM agent and a rule run.

### LLM agent

A session of an LLM agent, with the exact model identifier. It is a kind of producer.

### Person

A person, recorded by role and institution. It is a kind of producer, and the class is `fb:PersonProducer`. The model cannot verify that a node typed as a person is one. The shapes only reject a person node that carries what belongs to an LLM agent or a rule run, and the procedure must ensure that only a person is recorded as a person.

### Rule run

A deterministic program that applied one or more rules. It is a kind of producer. Each claim it produced names the rules it was produced by with `fb:byRule`.

### Rule

German working word Regel.

A stated rule by which records are selected or claims are produced, with a status of its own.

### Decision

German working word Entscheidung.

The recorded judgement of a person on a claim or a rule, with its verdict and its date or time. Only persons decide. A claim or rule leaves the status proposal only if a person produced it, if the latest decision of a person gives that status, or, for confirmed, if a rule run produced it and all the rules it names with `fb:byRule` are confirmed. A name-match statement is confirmed only through a person. A check by another agent session does not decide. A decision with a time lets a person correct a decision on the same day. Decisions are ordered by their written value, so a decision with a date only counts as earlier than one with a time on that day. A decision may state the question it settles, besides its answer and purpose.

### Reading

German working word Lesevorgang.

One reading in which an LLM agent or a rule run looked at a record, a place of evidence or a representation and gave an answer to a question put to it, with the question, the answer and, where kept, the unparsed output. It is the trace behind a proposal, so that a person can check how the proposal arose, and a claim names the readings it rests on. A reading is not a claim and never a decision. It has no status, and no status rule looks at it. A person does not read in this sense, since what a person judges is a decision. The shapes check that a reading has its producer, question and answer, not that the answer is right or that the claim follows from it. It is a kind of `prov:Activity`.

## Class of the extension Holdings

### State of description

German working word Erschließungsstand.

How one source describes one holding, meaning down to which level (depth) and how much of the named holding it records (coverage). It belongs to the pair of source and holding record, so it lies in the source of that record. A property of the holding alone, such as "well described", is excluded.

## Class of the extension Relations

### Statement

German working word Aussage.

One connection of a record with a person, body, place or subject, derived from the text of the record. With one meaning it states that meaning. With several it is open, and its values are the candidates. What the connection means, how it is evidenced and how well the identity is controlled are three independent axes. Whether a meaning holds is said only by the status and by the decisions of persons. Facts about the person or subject itself, such as dates of life, are excluded.

## Value lists of Findbuch Core

A closed list is checked with `sh:in`, and a case cannot extend it. An open list has a core scheme, which may hold values or none. A case adds values in a scheme of its own that names the core scheme with `fb:extends`, and a value is accepted on an open-list property only if its scheme is the core scheme of that property or extends it. So a value of one list can never stand in for a value of another.

### Who asserts

Closed list `fbv:asserter`, the value of `fb:assertedBy`. It says whether the source says a claim or the survey concluded it.

- the source (`fbv:asserter-source`). The source says it, and the claim has a place of evidence.
- the survey (`fbv:asserter-survey`). The survey concluded, counted or measured it, and the source does not say it.

### Asserting party within a source

Open list `fbv:assertingParty`, without values in the core, the value of `fb:assertingParty` on a claim the source asserts. A case adds parties such as cataloguer, editor or community.

### Status

Closed list `fbv:status`, the value of `fb:status` on a claim and a rule and of `fb:verdict` on a decision. `fb:status` is the current status, and an earlier status follows from the dated decisions of persons.

- proposal (`fbv:status-proposal`), German Vorschlag.
- confirmed (`fbv:status-confirmed`), German bestätigt.
- doubted (`fbv:status-doubted`), German bezweifelt.
- rejected (`fbv:status-rejected`), German verworfen.

### Selection state of a record

German working word Auswahlstand.

Closed list `fbv:selectionState`, the value of `fb:selectionState`. It says whether the selection rule selected the record or the survey captured it as a candidate. The name avoids "scope", which archivists read as the scope and content element of ISAD(G).

- selected (`fbv:selectionState-selected`), German ausgewählt. The selection rule selected the entry.
- candidate (`fbv:selectionState-candidate`), German Kandidat. The selection rule did not select the entry, but the survey captured and judged it.

### Kind of source

Open list `fbv:sourceKind`, the value of `fb:sourceKind`. A source may have several kinds, such as a calendar of charters that is edition and finding aid at once, and a case adds kinds of its own.

- finding aid (`fbv:source-findingAid`), German Findmittel. A catalogue, inventory or database by which a holder describes what it keeps.
- aggregator (`fbv:source-aggregator`).
- edition (`fbv:source-edition`).
- bibliography (`fbv:source-bibliography`).
- report or study (`fbv:source-report`).
- dataset (`fbv:source-dataset`).

### Object kind

Open list `fbv:objectKind`, without values in the core, the value of `fb:objectKind` on a record, given only where the source classifies. A case adds the object kinds of its sources.

### Form of transmission

German working word Überlieferungsform.

Closed list `fbv:transmission`, the value of `fb:transmission` on a record, given only as far as the source states it. It concerns the document. A record that passes on the metadata entry of another source is a copy claim.

- original (`fbv:transmission-original`).
- draft (`fbv:transmission-draft`), German Entwurf.
- contemporary copy (`fbv:transmission-copy`), German zeitgenössische Abschrift.
- later handwritten copy (`fbv:transmission-laterCopy`), German spätere Abschrift, for example a copy of a medieval charter written in the nineteenth century.
- later reproduction (`fbv:transmission-reproduction`), German Kopie. A photographic or technical reproduction, such as a photocopy.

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

### Portion shown by a representation

Closed list `fbv:portion`, the value of `fb:portion`. It says how much of what the record describes the representation shows. The extent of the material is a different thing, which a record gives as `dcterms:extent`.

- the whole of what the record describes (`fbv:portion-whole`).
- a part of it (`fbv:portion-part`).
- a larger unit that contains it (`fbv:portion-containing`), for example a digitised volume in which the described letter fills two leaves.
- not determined (`fbv:portion-unknown`).

### Rights statements of the Findbuch

Closed list `fbv:rights` with the single value rights not stated (`fbv:rights-notStated`). It is the value of `fb:rights` when the provider of a representation states no licence. Otherwise `fb:rights` gives the licence as an IRI, in the provider's words, or both.

### Empty case

German working word Leerfall.

Closed list `fbv:emptyCase`, the value of `fb:emptyCase`.

- not checked (`fbv:empty-notChecked`). It carries no query and no place of evidence, since nothing was looked at.
- searched without result (`fbv:empty-noResult`).
- absence stated by the source (`fbv:empty-absenceStated`).

### State of the population

Closed list `fbv:populationState`, the value of `fb:populationState` on a reach.

- measured (`fbv:population-measured`).
- not measured (`fbv:population-notMeasured`).

### Counting unit

German working word Zähleinheit.

Open list `fbv:unit`, the value of `fb:countingUnit` on a quantity and a reach. A case adds units of its own, since sources count in units of their own.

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

Open list `fbv:level`, the value of `fbh:level` on a record, as the source gives it, and of `fbh:depth` on a state of description, as the deepest level down to which the source describes the holding. A case adds levels of its own. Only the core levels are ordered, each value below being narrower than the one before it, and only between core levels do the shapes check that a depth is not shallower than the level of its holding record and that a record is not placed within a record of a narrower level.

- holding (`fbv:level-holding`), German Bestand.
- part of a holding (`fbv:level-part`), German Teilbestand.
- file, volume or folder (`fbv:level-unit`), German Akte, Band oder Mappe. A folder, box, volume or file described as one. It is one level among others and not the unit of description in general, which may stand at any level.
- single piece (`fbv:level-piece`), German Einzelstück.

### Coverage

German working word Abdeckung.

Closed list `fbv:coverage`, the value of `fbh:coverage`. It says how much of a holding a source describes. It is a different thing from `dcterms:coverage`, which names the spatial or temporal topic of a resource.

- complete (`fbv:coverage-complete`).
- selection (`fbv:coverage-selection`). The state of description then says in words what the selecting source records.
- not stated (`fbv:coverage-unknown`).

## Value lists of the extension Relations

### Meaning of a connection

Open list `fbv:meaning`, without values in the extension, the value of `fbr:meaning` on a statement. A case adds its meanings, such as sender, holder or depicted.

### Type of evidence

Open list `fbv:evidenceType`, the value of `fbr:evidenceType` on a statement. A case adds types of its own.

- structured field (`fbv:evidence-field`). The source has a field for this relation.
- index or subject heading (`fbv:evidence-index`). The source lists the record under a heading or in a register, often without saying in what sense.
- running text (`fbv:evidence-text`). The relation is read from a title, note or description.

### Control of the link

Closed list `fbv:linkControl`, the value of `fbr:linkControl` on a statement.

- authority identifier given by the source (`fbv:link-authority`). Only on a statement the source asserts, since the source gives the identifier.
- controlled term of the source (`fbv:link-sourceTerm`).
- name match (`fbv:link-nameMatch`). Only the string agrees. It is a lead and never a confirmed identity without a person.

## Case schemes

Three open lists have no values in the model, and every case that uses them fills them in a scheme of its own that extends the core scheme. They are the object kinds of a record, the meanings of a statement and the asserting parties within a source. Where a case needs them, it also extends the open lists of kinds of source, counting units, evidence types and levels. The worked example shows such schemes under the prefix `cv:`.
