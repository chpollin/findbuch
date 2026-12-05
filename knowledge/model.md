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
updated: 2026-12-05
language: en
version: "0.1.0"
generated-with: Claude Code (Claude Opus 5.5)
template:
  name: Domain knowledge template
  version: "0.3"
  url: https://dhcraft.org/Promptotyping/templates/domain-knowledge.md
related: [model-holdings, model-relations, model-method, specification]
---
# Findbuch model

This document explains Findbuch Core, draft 0.5 of the model, one pattern at a time. Each pattern says in plain language what situation it records, gives the classes and value lists it uses with their definitions, and shows a JSON-LD snippet. The definitions are quoted from the files in [model/](../model/README.md), which are canonical, and `tests/check_definitions.py` fails when a quotation here differs from them. The extensions are explained in [model-holdings.md](model-holdings.md) and [model-relations.md](model-relations.md), and how the model is developed and tested in [model-method.md](model-method.md).

## How the model is built

Findbuch Core is an application profile with a small vocabulary of its own. It declares RDFS classes and properties, SKOS value lists and SHACL shapes, takes the text fields of a record from Dublin Core terms, and states its closeness to ORE, EDM, Web Annotation and PROV with `skos:closeMatch`, each with a comment naming the difference. It adds no logical axioms and assumes no reasoner. Validation runs with inference none and with the model files loaded into the data graph, so that SHACL class targets follow `rdfs:subClassOf` and no declared range makes a node an instance of a class. The namespaces `fb:`, `fbh:`, `fbr:` and `fbv:` are placeholders.

A Findbuch aggregates metadata records from many sources and never holds the originals. The model has two layers.

- The captured layer is the record, one metadata entry as the source gives it, with its full entry text and its fields as plain text, its source and its place of evidence. It interprets nothing, and its shape is closed, so a record carries no property the model does not name for records.
- The derived layer holds what an agent, a rule or a person read out of a record, such as a quantity, a dating, a statement connecting the record with a person and a reconciliation with an authority file. Each derived claim points to its record, may name the captured field it was read from and may repeat the exact wording.

Every claim says whether the source asserts it or the survey concluded it, who produced it and in which snapshots it stands. Whether a claim holds is said only by its status and by the decisions of persons.

Four terms collide with an established use of the same word. A source is always the source of metadata, while in German historical usage a Quelle often means the original. A record is always the metadata entry, while in archival usage and in RiC-O a record is the original document. An item is the physical object, while in OAI-PMH an item is the container of the metadata records about one resource. A copy claim concerns the metadata entry one source passes on from another, while a handwritten or photographic copy of a document is a form of transmission.

The snippets use the shared context `model/findbuch.context.jsonld` and invented identifiers under `ex:` and `cv:`. A snippet that rests on nodes of the test data names them in a comment above it, and `tests/check_snippets.py` validates every snippet against the shapes, as [tests/README.md](../tests/README.md#snippets-and-definitions) describes. Values typed as dates or years are written with their datatype, since the context does not coerce `earliest`, `latest` and `decidedOn`.

## A record as the source gives it

The catalogue of the estate of Anna Beispiel describes the estate as a whole and every piece in it. One entry reads "2/9. Anna Beispiel an Carl Muster, Postkarte, 12. Juli 1910". The survey keeps this text unchanged as the wording of a record, copies identifier and date as the entry words them, places the record within the record of the estate because the catalogue lists it there, and records the page where the entry stands and the day it was read. It interprets nothing, so the date stays a string of words and becomes a dating only in the derived layer.

### Source

`fb:Source`, German working word Quelle.

> Anything that contains metadata entries about archival, library or museum material: a catalogue, inventory, database, edition, bibliography or report.

It includes aggregators and sources that are not finding aids in the archival sense, and it excludes the material itself.

### Record

`fb:Record`, German working word Nachweis.

> One metadata entry from a source as the source gives it, captured on a given day. Its fields are kept as plain text and nothing in them is interpreted.

A record excludes summaries the survey wrote itself, and what the survey reads out of a record is a derived claim that points to it. Where a source gives fields and no entry text, as a database does, the wording of the record is its fields joined in the order the source shows them, and nothing else. The status of a record concerns the capture. Confirmed means that a person compared the captured entry with the source, rejected that the entry was captured wrongly, and neither says whether the source is right. A record is close to `ore:Proxy`, but ORE requires every proxy to stand for an object, and a Findbuch record need not. A record may sit within another record of the same source, as the source orders it, and this says nothing about how the originals are grouped.

### Place of evidence

`fb:PlaceOfEvidence`, German working word Fundstelle.

> The exact place in a source where something stands, with the day it was read.

A reference to the source as a whole is excluded, and whether the locator really points to the exact place is not checked by the shapes. It is close to `oa:SpecificResource`, but the locator is free text in the wording of the source and no selector model is used.

### Snapshot

`fb:Snapshot`, German working word Eingefrorener Stand.

> A frozen state of the survey, identified by the checksum of its manifest.

A snapshot holds claims and may hold decisions. The status of a claim is its current status, and the status it had in an earlier snapshot follows from the dated decisions. It is close to `prov:Bundle`, but membership is stated per claim or decision, and a claim may belong to several snapshots.

### Claim

`fb:Claim`, German working word Angabe.

> Abstract superclass of everything the Findbuch says. Every claim names who asserts it, who produced it, its status and the snapshots it belongs to.

A claim never overwrites another claim, and contradicting claims stand side by side.

### Who asserts

`fbv:asserter`

- `fbv:asserter-source`, the source. The source says it. The claim has a place of evidence.
- `fbv:asserter-survey`, the survey. The survey concluded, counted or measured it. The source does not say it.

### Asserting party within a source

`fbv:assertingParty`

> Open and without values in the core. A case adds parties in a scheme that extends this one.

Typical parties are cataloguer, editor or community, given only on a claim the source asserts.

### Selection state of a record

`fbv:selectionState`, German working word Auswahlstand.

- `fbv:selectionState-selected`, selected. The selection rule selected the entry.
- `fbv:selectionState-candidate`, candidate. The selection rule did not select the entry, but the survey captured and judged it.

The name avoids "scope", which archivists read as the scope and content element of ISAD(G).

### Kind of source

`fbv:sourceKind`

> Open. A case adds kinds of its own in a scheme that extends this one.

- `fbv:source-findingAid`, finding aid. A catalogue, inventory or database by which a holder describes what it keeps.
- `fbv:source-aggregator`, aggregator.
- `fbv:source-edition`, edition.
- `fbv:source-bibliography`, bibliography.
- `fbv:source-report`, report or study.
- `fbv:source-dataset`, dataset.

A source may have several kinds, such as a calendar of charters that is edition and finding aid at once.

### Object kind

`fbv:objectKind`

> Open and without values in the core. A case adds the object kinds of its sources in a scheme that extends this one.

An object kind is given only where the source classifies the entry.

### Form of transmission

`fbv:transmission`, German working word Überlieferungsform.

> Concerns the document. A record that passes on the metadata entry of another source is a copy claim (fb:CopyOf).

- `fbv:transmission-original`, original.
- `fbv:transmission-draft`, draft.
- `fbv:transmission-copy`, contemporary copy.
- `fbv:transmission-laterCopy`, later handwritten copy. For example a copy of a medieval charter written in the nineteenth century.
- `fbv:transmission-reproduction`, later reproduction. A photographic or technical reproduction, such as a photocopy.

It is given only as far as the source states it.

### Access

`fbv:access`

- `fbv:access-open`, open.
- `fbv:access-restricted`, restricted.

It is given only as far as the source states it.

### In JSON-LD

<!-- fixture: ex:catalogue ex:r-estate ex:agent ex:snap -->
```json-ld
{
  "@context": ["../model/findbuch.context.jsonld",
    {"ex": "https://example.org/findbuch/example/", "cv": "https://example.org/findbuch/example/vocab#"}],
  "@graph": [
    {"@id": "ex:p-postcard", "@type": "PlaceOfEvidence", "inSource": "ex:catalogue",
     "locator": "S. 8, Nr. 2/9", "readOn": "2026-01-08"},
    {"@id": "ex:r-postcard", "@type": "Record", "inSource": "ex:catalogue", "within": "ex:r-estate",
     "level": "fbv:level-piece", "selectionState": "fbv:selectionState-selected",
     "identifier": "2/9", "date": "12. Juli 1910", "objectKind": "cv:kind-letter",
     "wording": "2/9. Anna Beispiel an Carl Muster, Postkarte, 12. Juli 1910",
     "evidence": "ex:p-postcard", "assertedBy": "fbv:asserter-source",
     "producedBy": "ex:agent", "status": "fbv:status-proposal", "inSnapshot": "ex:snap"}
  ]
}
```

The questions US-02 and US-13 of the [specification](specification.md#epics-and-user-stories) ask for records by holding and by holder text.

## Who produced a claim and who decided

The image database of the Musterbibliothek is read by a deterministic program under two rules, one selecting entries by a subject heading and one counting in the units the database uses. An archivist confirms the counting rule and leaves the selection rule a proposal, because it misses records that use another name form, so everything produced under the selection rule stays a proposal. In the catalogue an LLM agent proposed that a museum report and a catalogue entry describe one letter, and the archivist rejected this with the question the decision settles and an answer in words. Another time the archivist decided with a time of day, so that a correction on the same day can follow.

### Producer

`fb:Producer`, German working word Urheber.

> Who produced a claim, a rule or a decision in the survey.

The authors of the sources are excluded. A node is never both a person and an LLM agent or rule run, and never both an LLM agent and a rule run.

### LLM agent

`fb:LLMAgent`

> A session of an LLM agent, with the exact model identifier.

It may give the checksum of the prompt or brief it started from.

### Person

`fb:PersonProducer`

> A person, recorded by role and institution.

The model cannot verify that a node typed as a person is one. The shapes only reject a person node that carries what belongs to an LLM agent or a rule run, and the procedure must ensure that only a person is recorded as a person.

### Rule run

`fb:RuleRun`

> A deterministic program that applied one or more rules. Each claim it produced names the rules it was produced by with fb:byRule.

### Rule

`fb:Rule`, German working word Regel.

> A stated rule by which records are selected or claims are produced, with a status of its own.

### Decision

`fb:Decision`, German working word Entscheidung.

> The recorded judgement of a person on a claim or a rule, with its verdict and its date or time.

Only persons decide. A claim or rule leaves the status proposal only if a person produced it, if the latest decision of a person gives that status, or, for confirmed, if a rule run produced it and all the rules it names are confirmed. A name-match statement is confirmed only through a person, and a check by another agent session does not decide. Decisions are ordered by their written value, so a decision with a date only counts as earlier than one with a time on that day. A decision may state the question it settles besides its answer and purpose.

### Status

`fbv:status`

- `fbv:status-proposal`, proposal.
- `fbv:status-confirmed`, confirmed.
- `fbv:status-doubted`, doubted.
- `fbv:status-rejected`, rejected.

It is the value of the status of a claim and a rule and of the verdict of a decision. The status is the current one, and an earlier status follows from the dated decisions of persons.

### In JSON-LD

<!-- fixture: ex:agent ex:expert ex:snap -->
```json-ld
{
  "@context": ["../model/findbuch.context.jsonld", {"ex": "https://example.org/findbuch/example/"}],
  "@graph": [
    {"@id": "ex:rule-years", "@type": "Rule", "producedBy": "ex:agent", "status": "fbv:status-confirmed",
     "ruleText": "Read a date written as two years joined by a dash as the earliest and the latest year."},
    {"@id": "ex:dec-years", "@type": "Decision", "decides": "ex:rule-years", "verdict": "fbv:status-confirmed",
     "question": "Does the rule read every date of the form 1880–1925 correctly?",
     "answer": "Yes, checked on the entries of the estate.", "producedBy": "ex:expert",
     "decidedOn": {"@value": "2026-01-21T09:15:00", "@type": "xsd:dateTime"}, "inSnapshot": "ex:snap"}
  ]
}
```

The questions US-11 and US-12 ask what persons decided and which claims rest on a rule nobody confirmed.

## Readings behind a proposal

A register lists a work under "Mustermund, Herzog", and an authority file has two entries that may denote this duke. The LLM agent is asked which entries fit and answers that two do and that the record does not decide between them. The reconciliation it proposes names this reading, so a person who decides sees the question and the answer and not only the result.

### Reading

`fb:Reading`, German working word Lesevorgang.

> One reading in which an LLM agent or a rule run looked at a record, a place of evidence or a representation and gave an answer to a question put to it.

A reading is the trace behind a proposal, and a claim names the readings it rests on. It is not a claim and never a decision, it has no status, and no status rule looks at it. A person does not read in this sense, since what a person judges is a decision. The shapes check that a reading has its producer, question and answer, and not that the answer is right or that the claim follows from it. It may keep the unparsed output beside the answer in words.

### In JSON-LD

<!-- fixture: ex:r-draft ex:p2 ex:agent ex:snap -->
```json-ld
{
  "@context": ["../model/findbuch.context.jsonld", {"ex": "https://example.org/findbuch/example/"}],
  "@graph": [
    {"@id": "ex:reading-draft-date", "@type": "Reading", "producedBy": "ex:agent", "readingOf": "ex:r-draft",
     "readOn": "2026-01-12", "question": "Which day does the date of this entry name?",
     "answer": "31 May 1892.", "rawAnswer": "{\"day\": \"1892-05-31\"}", "inSnapshot": "ex:snap"},
    {"@id": "ex:d-draft-read", "@type": "Dating", "ofRecord": "ex:r-draft", "fromField": "dcterms:date",
     "wording": "31. Mai 1892", "earliest": {"@value": "1892-05-31", "@type": "xsd:date"},
     "latest": {"@value": "1892-05-31", "@type": "xsd:date"}, "evidence": "ex:p2",
     "basedOn": "ex:reading-draft-date", "assertedBy": "fbv:asserter-source",
     "producedBy": "ex:agent", "status": "fbv:status-proposal", "inSnapshot": "ex:snap"}
  ]
}
```

The question US-18 asks for the readings behind a claim.

## Quantities and datings

The entry of the estate states 53 writings, while the survey counts 55 records and 110 sheets. The stated and the counted numbers differ, and all three stay side by side, each in its own unit and each saying whether the source stated it or the survey counted it. The entry dates the estate 1880–1925, which becomes a dating with two bounds. A newspaper clipping in the estate is dated only "vor 1900", so its dating has a latest bound and no earliest, and it lies within a span until 1900 and never within the years 1890 to 1900.

### Quantity

`fb:Quantity`, German working word Mengenangabe.

> A number with its counting unit, derived from a record. Either the source states it or the survey counted it.

Quantities in unlike units are never added, and a stated and a counted quantity that differ both stay. That a stated quantity repeats words of its record is intended, since the record is what was captured and the quantity what was derived.

### Dating

`fb:Dating`, German working word Datierung.

> An earliest and a latest date derived from the date a record gives in words. One of the two may be missing.

A dating with one bound says nothing about the other, and it lies within a span only as far as its known bound shows it.

### Counting unit

`fbv:unit`, German working word Zähleinheit.

> Open. A case adds units of its own in a scheme that extends this one.

- `fbv:unit-records`, records.
- `fbv:unit-pieces`, pieces.
- `fbv:unit-sheets`, sheets.
- `fbv:unit-boxes`, boxes.

### Precision of a quantity

`fbv:precision`

- `fbv:precision-exact`, exact.
- `fbv:precision-approximate`, approximate.
- `fbv:precision-minimum`, at least.

### In JSON-LD

<!-- fixture: ex:r-estate ex:p1 ex:catalogue ex:agent ex:snap -->
```json-ld
{
  "@context": ["../model/findbuch.context.jsonld", {"ex": "https://example.org/findbuch/example/"}],
  "@graph": [
    {"@id": "ex:q-estate-stated", "@type": "Quantity", "ofRecord": "ex:r-estate", "fromField": "dcterms:extent",
     "wording": "53 Schreiben", "value": 53, "countingUnit": "fbv:unit-pieces",
     "precision": "fbv:precision-exact", "evidence": "ex:p1", "assertedBy": "fbv:asserter-source",
     "producedBy": "ex:agent", "status": "fbv:status-proposal", "inSnapshot": "ex:snap"},
    {"@id": "ex:q-estate-boxes", "@type": "Quantity", "ofRecord": "ex:r-estate", "value": 4,
     "countingUnit": "fbv:unit-boxes", "precision": "fbv:precision-exact", "assertedBy": "fbv:asserter-survey",
     "producedBy": "ex:agent", "status": "fbv:status-proposal", "inSnapshot": "ex:snap"}
  ]
}
```

The questions US-04 and US-14 ask for the quantities of a record and for the records of a period.

## What was not found and how much was taken

The catalogue states at its handover note that the letters were not handed over to the archive, which is an absence the source states. The survey searched the regional portal for Anna Beispiel without result and did not check the image database for her. These three empty cases stay apart, so that an unchecked source is not read as an empty one. For each source the survey also says how much it took. In the image database it measured 211000 decorative units, of which a rule selected 242, and of three entries known beforehand it found two. In a register of narrative sources the rule selected 12 records, and nobody measured how many the register holds. The catalogue was read in full instead of by a rule, so its reach names no rule and says how it was read.

### Empty result

`fb:EmptyResult`, German working word Leerfall.

> The finding that a source was not checked for something, was searched for it without result, or itself states its absence.

It is never the claim that something does not exist. A source counts as not checked only where an empty result says so, and a source the survey never listed is unknown to the graph.

### Reach

`fb:Reach`, German working word Reichweite.

> What the survey took from one source: how many entries the source offers in one counting unit, how many a stated rule selected, and whether entries known beforehand were found.

Where the survey read the whole source instead of applying a rule, the reach names no rule and says how the source was read. It is a statement of the Findbuch about itself, although the source may state the population, and it excludes the coverage a finding aid has of a holding, which is the state of description.

### Empty case

`fbv:emptyCase`, German working word Leerfall.

- `fbv:empty-notChecked`, not checked. Carries no query and no place of evidence, since nothing was looked at.
- `fbv:empty-noResult`, searched without result.
- `fbv:empty-absenceStated`, absence stated by the source.

### State of the population

`fbv:populationState`

- `fbv:population-measured`, measured.
- `fbv:population-notMeasured`, not measured.

### In JSON-LD

<!-- fixture: ex:portal ex:catalogue ex:carl ex:agent ex:snap -->
```json-ld
{
  "@context": ["../model/findbuch.context.jsonld", {"ex": "https://example.org/findbuch/example/"}],
  "@graph": [
    {"@id": "ex:empty-portal-carl", "@type": "EmptyResult", "inSource": "ex:portal", "searchedFor": "ex:carl",
     "emptyCase": "fbv:empty-noResult", "query": "Muster, Carl", "assertedBy": "fbv:asserter-survey",
     "producedBy": "ex:agent", "status": "fbv:status-proposal", "inSnapshot": "ex:snap"},
    {"@id": "ex:reach-catalogue", "@type": "Reach", "inSource": "ex:catalogue",
     "query": "Read the whole catalogue page by page.", "countingUnit": "fbv:unit-records",
     "populationState": "fbv:population-measured", "population": 55, "selected": 54,
     "assertedBy": "fbv:asserter-survey", "producedBy": "ex:agent", "status": "fbv:status-proposal",
     "inSnapshot": "ex:snap"}
  ]
}
```

The questions US-05 and US-08 ask where nothing was found and how much of each source was taken.

## Records that belong together

Records belong together only through claims. A museum report describes a letter of Carl Muster to Anna Beispiel, and the catalogue lists a draft of it. An agent proposed that both describe one object, an archivist rejected this, and a same-text claim records that they carry one text on two carriers. A postcard of Anna Beispiel is described in the catalogue and in the regional portal, and an archivist confirmed that both describe one physical card, so the same-item claim names an item, which carries nothing, since everything about it is what its records say. The introduction of an edition describes the estate in words of its own, and a same-unit claim says that it is the same holding as the catalogue describes. The portal passes on the catalogue entry of the estate word for word, and a copy claim keeps the two from counting as independent witnesses.

### Same-item claim

`fb:SameItem`, German working word Gleichsetzung.

> The claim that two or more records describe the same physical object.

Only a confirmed same-item claim may name the item, and this is the only way records are said to belong to one object.

### Item

`fb:Item`, German working word Objekt.

> The physical object, the carrier, that two or more records describe according to a confirmed same-item claim.

Only a confirmed same-item claim names an item, so an item always has at least two records. A single record needs no item, since the record is its own handle. An item carries no properties at all, not even a label, and if the confirmation of the claim that names it is withdrawn, the item node goes with it. It is close to `edm:ProvidedCHO`, but a Findbuch item carries no properties and exists only where a confirmed same-item claim names it.

### Same-text claim

`fb:SameText`, German working word Textgleichheit.

> The claim that two or more records concern the same text on different carriers, such as a draft and the letter that was sent.

It never names an item, because the carriers differ, and a confirmed same-text claim never links only records that a confirmed same-item claim puts on one carrier.

### Same-unit claim

`fb:SameUnit`, German working word Gleiche Verzeichnungseinheit.

> The claim that two or more records in different sources describe the same unit of description, such as the same holding or the same file.

It never names an item, since a unit of description may be a holding of many objects and two sources may cut it differently.

### Copy claim

`fb:CopyOf`, German working word Übernommener Nachweis.

> The claim that a record is the same metadata entry as a record of another source, passed on to it, as an aggregator takes over the entries of a catalogue.

A copy is no independent witness, and counting the copy and its original as two sources that agree counts one entry twice.

### In JSON-LD

<!-- fixture: ex:catalogue ex:portal ex:agent ex:expert ex:snap -->
```json-ld
{
  "@context": ["../model/findbuch.context.jsonld", {"ex": "https://example.org/findbuch/example/"}],
  "@graph": [
    {"@id": "ex:p-card-cat", "@type": "PlaceOfEvidence", "inSource": "ex:catalogue",
     "locator": "S. 8, Nr. 2/9", "readOn": "2026-01-08"},
    {"@id": "ex:p-card-portal", "@type": "PlaceOfEvidence", "inSource": "ex:portal",
     "locator": "Objekt 0420", "readOn": "2026-01-10"},
    {"@id": "ex:r-card-cat", "@type": "Record", "inSource": "ex:catalogue", "evidence": "ex:p-card-cat",
     "wording": "2/9. Anna Beispiel an Carl Muster, Postkarte, 12. Juli 1910",
     "assertedBy": "fbv:asserter-source", "producedBy": "ex:agent", "status": "fbv:status-proposal",
     "inSnapshot": "ex:snap"},
    {"@id": "ex:r-card-portal", "@type": "Record", "inSource": "ex:portal", "evidence": "ex:p-card-portal",
     "wording": "Postkarte, Anna Beispiel an Carl Muster, 1910. Stadtarchiv Musterstadt",
     "assertedBy": "fbv:asserter-source", "producedBy": "ex:agent", "status": "fbv:status-proposal",
     "inSnapshot": "ex:snap"},
    {"@id": "ex:item-card", "@type": "Item"},
    {"@id": "ex:same-card", "@type": "SameItem", "links": ["ex:r-card-cat", "ex:r-card-portal"],
     "item": "ex:item-card", "assertedBy": "fbv:asserter-survey", "producedBy": "ex:agent",
     "status": "fbv:status-confirmed", "inSnapshot": "ex:snap"},
    {"@id": "ex:dec-card", "@type": "Decision", "decides": "ex:same-card", "verdict": "fbv:status-confirmed",
     "answer": "Both entries describe the one postcard.", "producedBy": "ex:expert",
     "decidedOn": {"@value": "2026-01-22", "@type": "xsd:date"}, "inSnapshot": "ex:snap"}
  ]
}
```

The questions US-06, US-16 and US-17 ask which records are one object, one text or one unit of description, and which only pass on another entry.

## Authority files

The register of an edition gives an authority identifier for Carl Muster, so the source asserts that the local node for him matches that entry. For the duke of the register of narrative sources the survey found two authority entries itself, so its reconciliation names both and stays open until a person decides. The survey also looked Anna Beispiel up in an authority file without any record and found one entry, which is a reconciliation without a record.

### Reconciliation

`fb:Reconciliation`, German working word Abgleich mit Normdaten.

> The claim that a local person, body or place node is the same as an entry in an authority file. With one candidate it states a match. With several it is open, and its values are the candidates.

Whether a match holds is said only by the status and by the decisions of persons, and confirming an open reconciliation confirms only that the match is among its candidates. Two authority files for one person are two reconciliations. The source asserts it when the source gives the identifier, and the survey asserts it when it found the candidates itself, and then it may stand without a record.

### In JSON-LD

<!-- fixture: ex:carl ex:agent ex:snap -->
```json-ld
{
  "@context": ["../model/findbuch.context.jsonld",
    {"ex": "https://example.org/findbuch/example/", "auth": "https://example.org/authority/"}],
  "@graph": [
    {"@id": "ex:rec-carl-second", "@type": "Reconciliation", "entity": "ex:carl",
     "candidate": ["auth:q-310", "auth:q-311"], "assertedBy": "fbv:asserter-survey",
     "producedBy": "ex:agent", "status": "fbv:status-proposal", "inSnapshot": "ex:snap"}
  ]
}
```

The question US-15 asks which local persons are matched with which authority entries and which matches are open.

## Digital representations

The regional portal serves a IIIF manifest of a letter that the catalogue describes, so the place of evidence of the representation lies in the portal while its record lies in the catalogue. The edition serves a transcription of the same letter and states no rights for it. A digitised volume contains a draft the catalogue lists, so its representation shows a larger unit than the record describes.

### Representation

`fb:Representation`, German working word Digitale Repräsentation.

> The claim that a digital stand-in for what a record describes exists in a named form at an address.

It includes single images, image sets, IIIF manifests, METS files, repository objects and texts, and it excludes the internal structure of a manifest or file. Its place of evidence may lie in another source than its record, and like every claim the survey asserts it may have none. It is close to `edm:WebResource`, but a Findbuch representation is a claim with status that a resource exists, attached to a record. Its provider is often not the holder of the original.

### Form of a representation

`fbv:form`

- `fbv:form-image`, single image.
- `fbv:form-imageSet`, set of images.
- `fbv:form-iiif`, IIIF manifest.
- `fbv:form-mets`, METS file.
- `fbv:form-repository`, repository object.
- `fbv:form-text`, text. A transcription or edition text, for example TEI.

### Kind of content

`fbv:contentKind`

- `fbv:content-facsimile`, facsimile.
- `fbv:content-transcription`, transcription.

A representation may have several kinds of content.

### Portion shown by a representation

`fbv:portion`

- `fbv:portion-whole`, the whole of what the record describes.
- `fbv:portion-part`, a part of it.
- `fbv:portion-containing`, a larger unit that contains it. For example a digitised volume in which the described letter fills two leaves.
- `fbv:portion-unknown`, not determined.

The extent of the material is a different thing, which a record gives as its extent.

### Rights statements of the Findbuch

`fbv:rights`

> Holds only the value for a missing licence. A licence itself is given as an IRI or in the provider's words.

- `fbv:rights-notStated`, rights not stated. The provider of the representation states no licence.

### In JSON-LD

<!-- fixture: ex:r-letter-cat ex:p9 ex:portal ex:catalogue ex:agent ex:snap -->
```json-ld
{
  "@context": ["../model/findbuch.context.jsonld", {"ex": "https://example.org/findbuch/example/"}],
  "@graph": [
    {"@id": "ex:rep-letter-images", "@type": "Representation", "ofRecord": "ex:r-letter-cat",
     "form": "fbv:form-imageSet", "contentKind": "fbv:content-facsimile", "portion": "fbv:portion-whole",
     "address": "https://example.org/portal/object/0410/images", "provider": "Kulturportal Musterland",
     "rights": "fbv:rights-notStated", "evidence": "ex:p9", "assertedBy": "fbv:asserter-source",
     "producedBy": "ex:agent", "status": "fbv:status-proposal", "inSnapshot": "ex:snap"}
  ]
}
```

The question US-07 asks which records lead to a digital representation and under which rights.

## Value lists and case schemes

A closed list is checked with `sh:in`, and a case cannot extend it. An open list has a core scheme, which may hold values or none. A case adds values in a scheme of its own that names the core scheme with `fb:extends`, and a value is accepted on an open-list property only if its scheme is the core scheme of that property or extends it, so a value of one list can never stand in for a value of another. Three open lists have no values in the model, and every case that uses them fills them, the object kinds of a record, the meanings of a statement and the asserting parties within a source. Where a case needs them, it also extends the kinds of source, counting units, evidence types and levels.

<!-- fixture: ex:catalogue ex:r-estate ex:agent ex:snap -->
```json-ld
{
  "@context": ["../model/findbuch.context.jsonld",
    {"ex": "https://example.org/findbuch/example/", "cv": "https://example.org/findbuch/example/vocab#"}],
  "@graph": [
    {"@id": "cv:postalKind", "@type": "ConceptScheme", "extends": "fbv:objectKind",
     "prefLabel": {"@value": "Postal object kinds of the example case", "@language": "en"}},
    {"@id": "cv:kind-postcard", "@type": "Concept", "inScheme": "cv:postalKind",
     "prefLabel": {"@value": "postcard", "@language": "en"}},
    {"@id": "ex:p-card", "@type": "PlaceOfEvidence", "inSource": "ex:catalogue",
     "locator": "S. 8, Nr. 2/10", "readOn": "2026-01-08"},
    {"@id": "ex:r-card", "@type": "Record", "inSource": "ex:catalogue", "within": "ex:r-estate",
     "objectKind": "cv:kind-postcard", "wording": "2/10. Postkarte an Anna Beispiel, ohne Datum",
     "evidence": "ex:p-card", "assertedBy": "fbv:asserter-source", "producedBy": "ex:agent",
     "status": "fbv:status-proposal", "inSnapshot": "ex:snap"}
  ]
}
```
