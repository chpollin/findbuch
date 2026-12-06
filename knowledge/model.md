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
version: "0.2.0"
generated-with: Claude Code (Claude Opus 5.5)
template:
  name: Domain knowledge template
  version: "0.3"
  url: https://dhcraft.org/Promptotyping/templates/domain-knowledge.md
related: [model-holdings, model-relations, model-alignment, model-method, specification]
---
# Findbuch model

This document explains Findbuch Core, draft 0.6 of the model, one pattern at a time. Each pattern says in plain language what situation it records, gives the classes and value lists it uses with their definitions, and shows a Turtle snippet. The definitions are quoted from the files in [model/](../model/README.md), which are canonical, and `tests/check_definitions.py` fails when a quotation here differs from them. The extensions are explained in [model-holdings.md](model-holdings.md) and [model-relations.md](model-relations.md), the correspondences with established vocabularies in [model-alignment.md](model-alignment.md), and how the model is developed and tested in [model-method.md](model-method.md).

## How the model is built

Findbuch Core is an application profile with a small vocabulary of its own. It declares RDFS classes and properties, SKOS value lists and SHACL shapes, and takes the text fields of a record from Dublin Core terms. It adds no logical axioms and assumes no reasoner. Validation runs with inference none and with the model files loaded into the data graph, so that SHACL class targets follow `rdfs:subClassOf` and no declared range makes a node an instance of a class.

The vocabulary has one namespace, `findbuch:`, for the core, both extensions and all value lists, and its address `https://example.org/findbuch/` is a placeholder. The holdings and relations extensions stay separate files in the same namespace. The naming rule keeps the four kinds of term apart. A class is written UpperCamel and a property lowerCamel, and neither has a hyphen or ends in List. A value list is its stem followed by List, and a value is the stem of its list, a hyphen and its name, so the property `findbuch:status`, the list `findbuch:statusList` and the value `findbuch:status-proposal` cannot share a name. The stem is the name of the property the list serves wherever the list serves one. The shapes have a prefix of their own, `fbs:`, with an address outside the vocabulary namespace.

The data of a case and the value lists of the case live in one case namespace with a short prefix. The invented case of the tests and snippets is Musterland, with the prefix `musterland:`, and its lists follow the same naming rule, as in `musterland:objectKindList` and `musterland:objectKind-letter`. How a real case declares its prefix is described in [Case files](procedure/case-files.md#how-a-case-declares-its-namespace).

The model keeps its own terms and names the closest established term for each of them as an alignment. Where a class is a subclass of a PROV-O class, as a claim is a `prov:Entity` and a reading a `prov:Activity`, the axiom is stated. Every other correspondence is given with `rdfs:seeAlso`, which entails nothing, and a comment names the difference. An export into established vocabularies can be built from these alignments later.

A Findbuch aggregates metadata records from many sources and never holds the originals. The model has two layers.

- The captured layer is the record, one metadata entry as the source gives it, with its full entry text and its fields as plain text, its source and its place of evidence. It interprets nothing, and its shape is closed, so a record carries no property the model does not name for records.
- The derived layer holds what an agent, a rule or a person read out of a record, such as a quantity, a dating, a statement connecting the record with a person and a reconciliation with an authority file. Each derived claim points to its record, may name the captured field it was read from and may repeat the exact wording.

Every claim says whether the source asserts it or the survey concluded it, who produced it and in which snapshots it stands. Whether a claim holds is said only by its status and by the decisions of persons.

Four terms collide with an established use of the same word. A source is always the source of metadata, while in German historical usage a Quelle often means the original. A record is always the metadata entry, while in archival usage and in RiC-O a record is the original document. An item is the physical object, while in OAI-PMH an item is the container of the metadata records about one resource. A copy claim concerns the metadata entry one source passes on from another, while a handwritten or photographic copy of a document is a form of transmission.

The snippets are Turtle, because Turtle shows a pattern more readably than JSON-LD. They use the prefixes `findbuch:`, `musterland:`, `auth:` (`https://example.org/authority/`), `schema:`, `skos:`, `dcterms:`, `rdfs:` and `xsd:` without declaring them. A snippet that rests on nodes of the test data names them in a comment above it, and `tests/check_snippets.py` validates every snippet against the shapes, as [tests/README.md](../tests/README.md#snippets-and-definitions) describes. How a case delivers the same data as JSON-LD is shown once, in [Case files](procedure/case-files.md#how-a-case-declares-its-namespace).

## A record as the source gives it

The catalogue of the estate of Anna Beispiel opens with an entry for the estate as a whole, which reads "NL 12. Nachlass Anna Beispiel, 1880–1925. 53 Schreiben. Stadtarchiv Musterstadt". The survey keeps this text unchanged as the wording of a record, copies identifier, title, date, extent and holder as the entry words them, gives the level the catalogue gives, and records the page where the entry stands and the day it was read. It interprets nothing, so the date and the extent stay strings of words and become a dating and a quantity only in the derived layer. Every piece of the estate is captured the same way and placed within this record, because the catalogue lists it there.

### Source

`findbuch:Source`, German working word Quelle.

> Anything that contains metadata entries about archival, library or museum material: a catalogue, inventory, database, edition, bibliography or report.

It includes aggregators and sources that are not finding aids in the archival sense, and it excludes the material itself.

### Record

`findbuch:Record`, German working word Nachweis.

> One metadata entry from a source as the source gives it, captured on a given day. Its fields are kept as plain text and nothing in them is interpreted.

A record excludes summaries the survey wrote itself, and what the survey reads out of a record is a derived claim that points to it. Where a source gives fields and no entry text, as a database does, the wording of the record is its fields joined in the order the source shows them, and nothing else. The status of a record concerns the capture. Confirmed means that a person compared the captured entry with the source, rejected that the entry was captured wrongly, and neither says whether the source is right. A record may name the readings its capture rests on, such as the run of a parser that split the entry into fields. It corresponds in part to `ore:Proxy`, but ORE requires every proxy to stand for an object, and a Findbuch record need not. A record may sit within another record of the same source, as the source orders it, and this says nothing about how the originals are grouped.

### Place of evidence

`findbuch:PlaceOfEvidence`, German working word Fundstelle.

> The exact place in a source where something stands, with the day it was read.

A reference to the source as a whole is excluded, and whether the locator really points to the exact place is not checked by the shapes. It corresponds in part to `oa:SpecificResource`, but the locator is free text in the wording of the source and no selector model is used.

### Snapshot

`findbuch:Snapshot`, German working word Eingefrorener Stand.

> A frozen state of the survey, identified by the checksum of its manifest.

A snapshot holds claims and may hold decisions. The status of a claim is its current status, and the status it had in an earlier snapshot follows from the dated decisions. It corresponds in part to `prov:Bundle`, but membership is stated per claim or decision, and a claim may belong to several snapshots. The register is written without `findbuch:inSnapshot`. The build creates the snapshot node with the checksum of the manifest it was built from and adds `findbuch:inSnapshot` to every claim, reading and decision, so the snippets show entries as the built graph holds them.

### Claim

`findbuch:Claim`, German working word Angabe.

> Abstract superclass of everything the Findbuch says. Every claim names who asserts it, who produced it, its status and the snapshots it belongs to.

A claim never overwrites another claim, and contradicting claims stand side by side.

### Who asserts

`findbuch:asserterList`

> Who asserts a claim, the source or the survey.

- `findbuch:asserter-source`, the source. The source says it. The claim has a place of evidence.
- `findbuch:asserter-survey`, the survey. The survey concluded, counted or measured it. The source does not say it.

### Asserting party within a source

`findbuch:assertingPartyList`

> Who within a source asserts a claim the source asserts, such as a cataloguer, an editor or a community.

The list is open and has no values in the core. A case adds parties in a scheme that extends this one.

### Selection state of a record

`findbuch:selectionStateList`, German working word Auswahlstand.

> Whether the selection rule selected a record or the survey captured it as a candidate.

- `findbuch:selectionState-selected`, selected. The selection rule selected the entry.
- `findbuch:selectionState-candidate`, candidate. The selection rule did not select the entry, but the survey captured and judged it.

The name avoids "scope", which archivists read as the scope and content element of ISAD(G).

### Kind of source

`findbuch:sourceKindList`

> What kind of source a source is.

- `findbuch:sourceKind-findingAid`, finding aid. A catalogue, inventory or database by which a holder describes what it keeps.
- `findbuch:sourceKind-aggregator`, aggregator.
- `findbuch:sourceKind-edition`, edition.
- `findbuch:sourceKind-bibliography`, bibliography.
- `findbuch:sourceKind-report`, report or study.
- `findbuch:sourceKind-dataset`, dataset.

The list is open, and a case adds kinds of its own in a scheme that extends it. A source may have several kinds, such as a calendar of charters that is edition and finding aid at once.

### Object kind

`findbuch:objectKindList`

> What kind of object a record describes, as the source classifies it.

The list is open and has no values in the core, and a case adds the object kinds of its sources in a scheme that extends it. An object kind is given only where the source classifies the entry.

### Form of transmission

`findbuch:transmissionList`, German working word Überlieferungsform.

> In which form a document is handed down, as far as the source states it.

- `findbuch:transmission-original`, original.
- `findbuch:transmission-draft`, draft.
- `findbuch:transmission-copy`, contemporary copy.
- `findbuch:transmission-laterCopy`, later handwritten copy. A copy written by hand long after the original. For example a copy of a medieval charter written in the nineteenth century.
- `findbuch:transmission-reproduction`, later reproduction. A photographic or technical reproduction, such as a photocopy.

It concerns the document. A record that passes on the metadata entry of another source is a copy claim.

### Access

`findbuch:accessList`

> Whether the material a record describes may be consulted, as far as the source states it.

- `findbuch:access-open`, open.
- `findbuch:access-restricted`, restricted.

### In Turtle

A source needs at least one kind and a title, and may give its licence and landing page. The LLM agent that captured the record and the snapshot it stands in are explained in the next section and under [Snapshot](#snapshot), and the other snippets name these three nodes in their fixture comment.

```turtle
musterland:catalogue a findbuch:Source ;
    findbuch:sourceKind findbuch:sourceKind-findingAid ;
    dcterms:title "Katalog Nachlass Anna Beispiel" ;
    dcterms:license <https://creativecommons.org/publicdomain/zero/1.0/> ;
    findbuch:landingPage <https://example.org/catalogue/nl12> .

musterland:agent a findbuch:LLMAgent ;
    findbuch:model "example-model-1" ;
    findbuch:promptChecksum "sha256:5555 (invented)" .

musterland:snap a findbuch:Snapshot ;
    findbuch:manifestChecksum "sha256:0000 (invented)" .

musterland:p1 a findbuch:PlaceOfEvidence ;
    findbuch:inSource musterland:catalogue ;
    findbuch:locator "S. 3, Zusammenfassung" ;
    findbuch:readOn "2026-01-08"^^xsd:date .

musterland:r-estate a findbuch:Record ;
    findbuch:inSource musterland:catalogue ;
    findbuch:level findbuch:level-holding ;
    findbuch:selectionState findbuch:selectionState-selected ;
    dcterms:identifier "NL 12" ;
    dcterms:title "Nachlass Anna Beispiel" ;
    dcterms:date "1880–1925" ;
    dcterms:extent "53 Schreiben" ;
    findbuch:holderText "Stadtarchiv Musterstadt" ;
    findbuch:wording "NL 12. Nachlass Anna Beispiel, 1880–1925. 53 Schreiben. Stadtarchiv Musterstadt" ;
    findbuch:evidence musterland:p1 ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy musterland:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot musterland:snap .
```

The questions US-02 and US-13 of the [specification](specification.md#epics-and-user-stories) ask for records by holding and by holder text.

## Who produced a claim and who decided

The image database of the Musterbibliothek is read by a deterministic program under two rules, one selecting entries by a subject heading and one counting in the units the database uses. An archivist confirms the counting rule and leaves the selection rule a proposal, because it misses records that use another name form, so everything produced under the selection rule stays a proposal. In the catalogue an LLM agent proposed that a museum report and a catalogue entry describe one letter, and the archivist rejected this with the question the decision settles and an answer in words. Another time the archivist decided with a time of day, so that a correction on the same day can follow.

### Producer

`findbuch:Producer`, German working word Urheber.

> Who produced a claim, a rule or a decision in the survey.

The authors of the sources are excluded. A node is never both a person and an LLM agent or rule run, and never both an LLM agent and a rule run. The property `findbuch:producedBy` serves claims, rules, decisions and readings alike. On a claim it corresponds to `prov:wasAttributedTo` and on a reading, which is an activity, to `prov:wasAssociatedWith`, so it is a sub-property of neither.

### LLM agent

`findbuch:LLMAgent`

> A session of an LLM agent, with the exact model identifier.

It may give the checksum of the prompt or brief it started from.

### Person

`findbuch:PersonProducer`

> A person, recorded by role and institution.

The model cannot verify that a node typed as a person is one. The shapes only reject a person node that carries what belongs to an LLM agent or a rule run, and the procedure must ensure that only a person is recorded as a person.

### Rule run

`findbuch:RuleRun`

> A deterministic program that applied one or more rules. Each claim it produced names the rules it was produced by with findbuch:byRule.

### Rule

`findbuch:Rule`, German working word Regel.

> A stated rule by which records are selected or claims are produced, with a status of its own.

### Decision

`findbuch:Decision`, German working word Entscheidung.

> The recorded judgement of a person on a claim or a rule, with its verdict and its date or time.

Only persons decide. A claim or rule leaves the status proposal only if a person produced it, if the latest decision of a person gives that status, or, for confirmed, if a rule run produced it and all the rules it names are confirmed. A name-match statement is confirmed only through a person, and a check by another agent session does not decide. Decisions are ordered by their written value, so a decision with a date only counts as earlier than one with a time on that day. The value is always written with its datatype, `xsd:date` or `xsd:dateTime`. A decision may state the question it settles besides its answer and purpose.

### Status

`findbuch:statusList`

> How far a claim or a rule holds, given as its current status and as the verdict of a decision.

- `findbuch:status-proposal`, proposal.
- `findbuch:status-confirmed`, confirmed.
- `findbuch:status-doubted`, doubted.
- `findbuch:status-rejected`, rejected.

The status is the current one, and an earlier status follows from the dated decisions of persons.

### In Turtle

An LLM agent needs exactly one model identifier, and a person at least one role and no model or prompt checksum. A rule needs its text and a status. A rule run needs nothing of its own, and every claim it produces names the rules it applied, so here the rule run that applied the confirmed rule produces a confirmed dating.

<!-- fixture: musterland:r-estate musterland:p1 musterland:catalogue musterland:agent musterland:snap -->
```turtle
musterland:expert a findbuch:PersonProducer ;
    findbuch:role "Archivist, Stadtarchiv Musterstadt" .

musterland:run-dates a findbuch:RuleRun .

musterland:d-estate a findbuch:Dating ;
    findbuch:ofRecord musterland:r-estate ;
    findbuch:fromField dcterms:date ;
    findbuch:wording "1880–1925" ;
    findbuch:earliest "1880"^^xsd:gYear ;
    findbuch:latest "1925"^^xsd:gYear ;
    findbuch:evidence musterland:p1 ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy musterland:run-dates ;
    findbuch:byRule musterland:rule-years ;
    findbuch:status findbuch:status-confirmed ;
    findbuch:inSnapshot musterland:snap .

musterland:rule-years a findbuch:Rule ;
    findbuch:ruleText "Read a date written as two years joined by a dash as the earliest and the latest year." ;
    findbuch:producedBy musterland:agent ;
    findbuch:status findbuch:status-confirmed .

musterland:dec-years a findbuch:Decision ;
    findbuch:decides musterland:rule-years ;
    findbuch:verdict findbuch:status-confirmed ;
    findbuch:question "Does the rule read every date of the form 1880–1925 correctly?" ;
    findbuch:answer "Yes, checked on the entries of the estate." ;
    findbuch:producedBy musterland:expert ;
    findbuch:decidedOn "2026-01-21T09:15:00"^^xsd:dateTime ;
    findbuch:inSnapshot musterland:snap .
```

The questions US-11 and US-12 ask what persons decided and which claims rest on a rule nobody confirmed.

## Readings behind a proposal

The catalogue dates a draft "31. Mai 1892". An LLM agent is asked which day the entry names, answers in words and returns its raw output beside the answer, and the dating it proposes names this reading, so a person who decides sees the question and the answer and not only the result. A second agent session later reads the dating to check it. It finds the draft listed between letters of April 1892 and answers that the month may be misread, so the outcome of its reading doubts the dating. The outcome tells the person where to look first. It changes no status, and the dating stays a proposal until a person decides.

### Reading

`findbuch:Reading`, German working word Lesevorgang.

> One reading in which an LLM agent or a rule run looked at a claim or a place of evidence and gave an answer to a question put to it.

A reading is the trace behind a proposal, and a claim, a record included, names the readings it rests on. A reading of an existing claim is a check of that claim by an agent, and its outcome may say whether the answer agrees with the claim, doubts it or contradicts it. A reading is not a claim and never a decision, it has no status, and no status rule looks at it or at its outcome. A person does not read in this sense, since what a person judges is a decision. The shapes check that a reading has its producer, question and answer, and not that the answer is right or that the claim follows from it. It may keep the unparsed output beside the answer in words. The outcome is read from the answer of this one reading, so a disagreement between repeated runs of the same reading is not an outcome.

### Outcome of a reading

`findbuch:outcomeList`, German working word Befund eines Lesevorgangs.

> What the answer of a reading says about the claim or record that was read.

- `findbuch:outcome-agrees`, agrees. The answer agrees with what was read.
- `findbuch:outcome-doubts`, doubts. The answer gives reason to doubt what was read, without contradicting it.
- `findbuch:outcome-contradicts`, contradicts. The answer contradicts what was read.

The list is closed. The outcome is a hint for the person who decides. It is never a status, and no status rule looks at it.

### In Turtle

<!-- fixture: musterland:r-draft musterland:p2 musterland:agent musterland:snap -->
```turtle
musterland:reading-draft-date a findbuch:Reading ;
    findbuch:readingOf musterland:r-draft ;
    findbuch:question "Which day does the date of this entry name?" ;
    findbuch:answer "31 May 1892." ;
    findbuch:rawAnswer "{\"day\": \"1892-05-31\"}" ;
    findbuch:producedBy musterland:agent ;
    findbuch:readOn "2026-01-12"^^xsd:date ;
    findbuch:inSnapshot musterland:snap .

musterland:d-draft-read a findbuch:Dating ;
    findbuch:ofRecord musterland:r-draft ;
    findbuch:fromField dcterms:date ;
    findbuch:wording "31. Mai 1892" ;
    findbuch:earliest "1892-05-31"^^xsd:date ;
    findbuch:latest "1892-05-31"^^xsd:date ;
    findbuch:evidence musterland:p2 ;
    findbuch:basedOn musterland:reading-draft-date ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy musterland:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot musterland:snap .

musterland:reading-draft-check a findbuch:Reading ;
    findbuch:readingOf musterland:d-draft-read ;
    findbuch:question "Does the dating agree with the place of the entry in the catalogue?" ;
    findbuch:answer "The catalogue lists the draft between letters of April 1892, so the month may be misread." ;
    findbuch:outcome findbuch:outcome-doubts ;
    findbuch:producedBy musterland:agent ;
    findbuch:readOn "2026-01-15"^^xsd:date ;
    findbuch:inSnapshot musterland:snap .
```

The question US-18 asks for the readings behind a claim, and US-19 for the claims a reading doubts or contradicts.

## Quantities and datings

The entry of the estate states 53 writings, while the survey counts 55 records and 110 sheets. The stated and the counted numbers differ, and all three stay side by side, each in its own unit and each saying whether the source stated it or the survey counted it. The entry dates the estate 1880–1925, which becomes a dating with two bounds. A newspaper clipping in the estate is dated only "vor 1900", so its dating has a latest bound and no earliest, and it lies within a span until 1900 and never within the years 1890 to 1900.

### Quantity

`findbuch:Quantity`, German working word Mengenangabe.

> A number with its counting unit, derived from a record. Either the source states it or the survey counted it.

Quantities in unlike units are never added, and a stated and a counted quantity that differ both stay. That a stated quantity repeats words of its record is intended, since the record is what was captured and the quantity what was derived.

### Dating

`findbuch:Dating`, German working word Datierung.

> An earliest and a latest date derived from the date a record gives in words. One of the two may be missing.

A dating with one bound says nothing about the other, and it lies within a span only as far as its known bound shows it. Each bound is an `xsd:gYear` or an `xsd:date` and is always written with its datatype, since a plain string could be either.

### Counting unit

`findbuch:countingUnitList`, German working word Zähleinheit.

> The unit in which a quantity or a reach counts.

- `findbuch:countingUnit-records`, records.
- `findbuch:countingUnit-pieces`, pieces.
- `findbuch:countingUnit-sheets`, sheets.
- `findbuch:countingUnit-boxes`, boxes.

The list is open, and a case adds units of its own in a scheme that extends it.

### Precision of a quantity

`findbuch:precisionList`

> How exactly the number of a quantity is meant.

- `findbuch:precision-exact`, exact.
- `findbuch:precision-approximate`, approximate.
- `findbuch:precision-minimum`, at least.

### In Turtle

<!-- fixture: musterland:r-estate musterland:p1 musterland:catalogue musterland:agent musterland:snap -->
```turtle
musterland:q-estate-stated a findbuch:Quantity ;
    findbuch:ofRecord musterland:r-estate ;
    findbuch:fromField dcterms:extent ;
    findbuch:wording "53 Schreiben" ;
    findbuch:value 53 ;
    findbuch:countingUnit findbuch:countingUnit-pieces ;
    findbuch:precision findbuch:precision-exact ;
    findbuch:evidence musterland:p1 ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy musterland:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot musterland:snap .

musterland:q-estate-boxes a findbuch:Quantity ;
    findbuch:ofRecord musterland:r-estate ;
    findbuch:value 4 ;
    findbuch:countingUnit findbuch:countingUnit-boxes ;
    findbuch:precision findbuch:precision-exact ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy musterland:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot musterland:snap .
```

The questions US-04 and US-14 ask for the quantities of a record and for the records of a period.

## What was not found and how much was taken

The catalogue states at its handover note that the letters were not handed over to the archive, which is an absence the source states. The survey searched the regional portal for Anna Beispiel without result and did not check the image database for her. These three empty cases stay apart, so that an unchecked source is not read as an empty one. What was searched for is always a node, a local person or a value of a case list such as letters as an object kind, and the words entered in the search are its query. For each source the survey also says how much it took. In the image database it measured 211000 decorative units, of which a rule selected 242, and of three entries known beforehand it found two. In a register of narrative sources the rule selected 12 records, and nobody measured how many the register holds. The catalogue was read in full instead of by a rule, so its reach names no rule and says how it was read.

### Empty result

`findbuch:EmptyResult`, German working word Leerfall.

> The finding that a source was not checked for something, was searched for it without result, or itself states its absence.

It is never the claim that something does not exist. A source counts as not checked only where an empty result says so, and a source the survey never listed is unknown to the graph.

### Reach

`findbuch:Reach`, German working word Reichweite.

> What the survey took from one source: how many entries the source offers in one counting unit, how many a stated rule selected, and whether entries known beforehand were found.

Where the survey read the whole source instead of applying a rule, the reach names no rule and says how the source was read. It is a statement of the Findbuch about itself, although the source may state the population, and it excludes the coverage a finding aid has of a holding, which is the state of description.

### Empty case

`findbuch:emptyCaseList`, German working word Leerfall.

> Why a source yields nothing for what was searched for.

- `findbuch:emptyCase-notChecked`, not checked. The survey did not look at the source for it. Carries no query and no place of evidence, since nothing was looked at.
- `findbuch:emptyCase-noResult`, searched without result. The survey searched the source for it and found nothing.
- `findbuch:emptyCase-absenceStated`, absence stated by the source. The source itself states that it does not hold it.

### State of the population

`findbuch:populationStateList`

> Whether the survey measured how many entries a source offers in a counting unit.

- `findbuch:populationState-measured`, measured.
- `findbuch:populationState-notMeasured`, not measured.

### In Turtle

<!-- fixture: musterland:portal musterland:catalogue musterland:carl musterland:agent musterland:snap -->
```turtle
musterland:empty-portal-carl a findbuch:EmptyResult ;
    findbuch:inSource musterland:portal ;
    findbuch:searchedFor musterland:carl ;
    findbuch:query "Muster, Carl" ;
    findbuch:emptyCase findbuch:emptyCase-noResult ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy musterland:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot musterland:snap .

musterland:reach-catalogue a findbuch:Reach ;
    findbuch:inSource musterland:catalogue ;
    findbuch:query "Read the whole catalogue page by page." ;
    findbuch:countingUnit findbuch:countingUnit-records ;
    findbuch:populationState findbuch:populationState-measured ;
    findbuch:population 55 ;
    findbuch:selected 54 ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy musterland:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot musterland:snap .
```

The questions US-05 and US-08 ask where nothing was found and how much of each source was taken.

## Records that belong together

Records belong together only through claims. A museum report describes a letter of Carl Muster to Anna Beispiel, and the catalogue lists a draft of it. An agent proposed that both describe one object, an archivist rejected this, and a same-text claim records that they carry one text on two carriers. A postcard of Anna Beispiel is described in the catalogue and in the regional portal, and an archivist confirmed that both describe one physical card, so the same-item claim names an item, which carries nothing, since everything about it is what its records say. The introduction of an edition describes the estate in words of its own, and a same-unit claim says that it is the same holding as the catalogue describes. The portal passes on the catalogue entry of the estate word for word, and a copy claim keeps the two from counting as independent witnesses.

### Same-item claim

`findbuch:SameItem`, German working word Gleichsetzung.

> The claim that two or more records describe the same physical object.

Only a confirmed same-item claim may name the item, and this is the only way records are said to belong to one object.

### Item

`findbuch:Item`, German working word Objekt.

> The physical object, the carrier, that two or more records describe according to a confirmed same-item claim.

Only a confirmed same-item claim names an item, so an item always has at least two records. A single record needs no item, since the record is its own handle. An item carries no properties at all, not even a label, and if the confirmation of the claim that names it is withdrawn, the item node goes with it. It corresponds in part to `edm:ProvidedCHO`, but a Findbuch item carries no properties and exists only where a confirmed same-item claim names it.

### Same-text claim

`findbuch:SameText`, German working word Textgleichheit.

> The claim that two or more records concern the same text on different carriers, such as a draft and the letter that was sent.

It never names an item, because the carriers differ, and a confirmed same-text claim never links only records that a confirmed same-item claim puts on one carrier.

### Same-unit claim

`findbuch:SameUnit`, German working word Gleiche Verzeichnungseinheit.

> The claim that two or more records in different sources describe the same unit of description, such as the same holding or the same file.

It never names an item, since a unit of description may be a holding of many objects and two sources may cut it differently.

### Copy claim

`findbuch:CopyOf`, German working word Übernommener Nachweis.

> The claim that a record is the same metadata entry as a record of another source, passed on to it, as an aggregator takes over the entries of a catalogue.

A copy is no independent witness, and counting the copy and its original as two sources that agree counts one entry twice.

### In Turtle

<!-- fixture: musterland:catalogue musterland:portal musterland:agent musterland:expert musterland:snap -->
```turtle
musterland:p-card-cat a findbuch:PlaceOfEvidence ;
    findbuch:inSource musterland:catalogue ;
    findbuch:locator "S. 8, Nr. 2/9" ;
    findbuch:readOn "2026-01-08"^^xsd:date .

musterland:p-card-portal a findbuch:PlaceOfEvidence ;
    findbuch:inSource musterland:portal ;
    findbuch:locator "Objekt 0420" ;
    findbuch:readOn "2026-01-10"^^xsd:date .

musterland:r-card-cat a findbuch:Record ;
    findbuch:inSource musterland:catalogue ;
    findbuch:wording "2/9. Anna Beispiel an Carl Muster, Postkarte, 12. Juli 1910" ;
    findbuch:evidence musterland:p-card-cat ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy musterland:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot musterland:snap .

musterland:r-card-portal a findbuch:Record ;
    findbuch:inSource musterland:portal ;
    findbuch:wording "Postkarte, Anna Beispiel an Carl Muster, 1910. Stadtarchiv Musterstadt" ;
    findbuch:evidence musterland:p-card-portal ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy musterland:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot musterland:snap .

musterland:item-card a findbuch:Item .

musterland:same-card a findbuch:SameItem ;
    findbuch:links musterland:r-card-cat, musterland:r-card-portal ;
    findbuch:item musterland:item-card ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy musterland:agent ;
    findbuch:status findbuch:status-confirmed ;
    findbuch:inSnapshot musterland:snap .

musterland:dec-card a findbuch:Decision ;
    findbuch:decides musterland:same-card ;
    findbuch:verdict findbuch:status-confirmed ;
    findbuch:answer "Both entries describe the one postcard." ;
    findbuch:producedBy musterland:expert ;
    findbuch:decidedOn "2026-01-22"^^xsd:date ;
    findbuch:inSnapshot musterland:snap .
```

The questions US-06, US-16 and US-17 ask which records are one object, one text or one unit of description, and which only pass on another entry.

## Authority files

The register of an edition gives an authority identifier for Carl Muster, so the source asserts that the local node for him matches that entry. For the duke of the register of narrative sources the survey found two authority entries itself, so its reconciliation names both and stays open until a person decides. The survey also looked Anna Beispiel up in an authority file without any record and found one entry, which is a reconciliation without a record.

### Reconciliation

`findbuch:Reconciliation`, German working word Abgleich mit Normdaten.

> The claim that a local person, body or place node is the same as an entry in an authority file. With one candidate it states a match. With several it is open, and its values are the candidates.

Whether a match holds is said only by the status and by the decisions of persons, and confirming an open reconciliation confirms only that the match is among its candidates. Two authority files for one person are two reconciliations. The source asserts it when the source gives the identifier, and the survey asserts it when it found the candidates itself, and then it may stand without a record.

### Local nodes

A local node stands for a person, body, place or subject within one case, and reconciliations and statements point to it. It has a type and a label and nothing else the model requires. The type is a class of schema.org, such as `schema:Person`, `schema:Organization`, `schema:Place` or `schema:CreativeWork`, or `skos:Concept` for a subject. The label is `schema:name`, `skos:prefLabel` or `rdfs:label`. The model declares no class of its own for local nodes, and the shapes reject a local node typed with a class of the model. Facts about the person or place, such as dates of life, stay out of the Findbuch.

### In Turtle

<!-- fixture: musterland:agent musterland:snap -->
```turtle
musterland:musterstadt a schema:Place ;
    schema:name "Musterstadt" .

musterland:rec-musterstadt a findbuch:Reconciliation ;
    findbuch:entity musterland:musterstadt ;
    findbuch:candidate auth:g-310, auth:g-311 ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy musterland:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot musterland:snap .
```

The question US-15 asks which local persons are matched with which authority entries and which matches are open.

## Digital representations

The regional portal serves a IIIF manifest of a letter that the catalogue describes, so the place of evidence of the representation lies in the portal while its record lies in the catalogue. The edition serves a transcription of the same letter and states no rights for it. A digitised volume contains a draft the catalogue lists, so its representation shows a larger unit than the record describes.

### Representation

`findbuch:Representation`, German working word Digitale Repräsentation.

> The claim that a digital stand-in for what a record describes exists in a named form at an address.

It includes single images, image sets, IIIF manifests, METS files, repository objects and texts, and it excludes the internal structure of a manifest or file. Its place of evidence may lie in another source than its record, and like every claim the survey asserts it may have none. It corresponds in part to `edm:WebResource`, but a Findbuch representation is a claim with status that a resource exists, attached to a record. Its provider is often not the holder of the original.

### Form of a representation

`findbuch:formList`

> In which form a digital representation is served.

- `findbuch:form-image`, single image.
- `findbuch:form-imageSet`, set of images.
- `findbuch:form-iiif`, IIIF manifest.
- `findbuch:form-mets`, METS file.
- `findbuch:form-repository`, repository object.
- `findbuch:form-text`, text. A transcription or edition text, for example TEI.

### Kind of content

`findbuch:contentKindList`

> What a digital representation shows of the material, its image or its text.

- `findbuch:contentKind-facsimile`, facsimile.
- `findbuch:contentKind-transcription`, transcription.

A representation may have several kinds of content.

### Portion shown by a representation

`findbuch:portionList`

> How much of what the record describes a representation shows.

- `findbuch:portion-whole`, the whole of what the record describes.
- `findbuch:portion-part`, a part of it.
- `findbuch:portion-containing`, a larger unit that contains it. For example a digitised volume in which the described letter fills two leaves.
- `findbuch:portion-unknown`, not determined.

The extent of the material is a different thing, which a record gives as its extent.

### Rights statements of the Findbuch

`findbuch:rightsList`

> Statements the Findbuch makes about the rights of a representation where the provider gives no licence.

- `findbuch:rights-notStated`, rights not stated. The provider of the representation states no licence.

The list holds only the value for a missing licence. A licence itself is given as an IRI or in the provider's words.

### In Turtle

<!-- fixture: musterland:r-letter-cat musterland:p9 musterland:portal musterland:catalogue musterland:agent musterland:snap -->
```turtle
musterland:rep-letter-images a findbuch:Representation ;
    findbuch:ofRecord musterland:r-letter-cat ;
    findbuch:form findbuch:form-imageSet ;
    findbuch:contentKind findbuch:contentKind-facsimile ;
    findbuch:portion findbuch:portion-whole ;
    findbuch:address <https://example.org/portal/object/0410/images> ;
    findbuch:provider "Kulturportal Musterland" ;
    findbuch:rights findbuch:rights-notStated ;
    findbuch:evidence musterland:p9 ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy musterland:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot musterland:snap .
```

The question US-07 asks which records lead to a digital representation and under which rights.

## Value lists and case schemes

A closed list is checked with `sh:in`, and a case cannot extend it. An open list has a core scheme, which may hold values or none. A case adds values in a scheme of its own that names the core scheme with `findbuch:extends`, and a value is accepted on an open-list property only if its scheme is the core scheme of that property or extends it, so a value of one list can never stand in for a value of another. Three open lists have no values in the model, and every case that uses them fills them, the object kinds of a record, the meanings of a statement and the asserting parties within a source. Where a case needs them, it also extends the kinds of source, counting units, evidence types and levels. A case list lives in the case namespace and follows the naming rule of the model, and, as in the model, every list it adds carries a definition and every value whose label alone does not say what it means carries one too.

<!-- fixture: musterland:catalogue musterland:r-estate musterland:agent musterland:snap -->
```turtle
musterland:objectKind-postcard a skos:Concept ;
    skos:inScheme musterland:objectKindList ;
    skos:prefLabel "postcard"@en ;
    skos:definition "A card sent by post without an envelope."@en .

musterland:p-card a findbuch:PlaceOfEvidence ;
    findbuch:inSource musterland:catalogue ;
    findbuch:locator "S. 8, Nr. 2/10" ;
    findbuch:readOn "2026-01-08"^^xsd:date .

musterland:r-card a findbuch:Record ;
    findbuch:inSource musterland:catalogue ;
    findbuch:within musterland:r-estate ;
    findbuch:objectKind musterland:objectKind-postcard ;
    findbuch:wording "2/10. Postkarte an Anna Beispiel, ohne Datum" ;
    findbuch:evidence musterland:p-card ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy musterland:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot musterland:snap .
```
