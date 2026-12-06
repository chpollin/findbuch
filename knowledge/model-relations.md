---
title: Findbuch model, relations extension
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
related: [model, model-holdings, specification]
---
# Findbuch model, relations extension

This document explains the extension `model/relations.ttl` for cases that ask how records connect with a person, body, place or subject. It adds the statement, a derived claim that points to its record, to the local node it concerns and, where it can, to the field it was read from. The conventions of the snippets are those of [model.md](model.md#how-the-model-is-built).

## How a record connects with a person or subject

The image database of the Musterbibliothek indexes a miniature under its controlled term for Duke Mustermund, and its cataloguers assert that it depicts him. A register of narrative sources lists the work "Admonitio Mustermundi" under "Mustermund, Herzog" without saying whether the duke wrote it, is its subject or is only mentioned, so its statement names three meanings and stays open until a person decides. A research data repository describes a corpus "including the Vita Mustermundi", and the survey connects the dataset with the duke through the work about him from the agreement of the name alone, which is a lead that only a person may confirm. The edition of the correspondence names Anna Beispiel as sender in a field of its own.

What a connection means, how the source evidences it and how well the identity is controlled are three independent axes. A connection may run through an intermediate thing, such as a work about the person. The person and the intermediate thing are local nodes, each typed with a class of schema.org or as `skos:Concept` and with a label, as [model.md](model.md#local-nodes) describes.

### Statement

`findbuch:Statement`, German working word Aussage.

> One connection of a record with a person, body, place or subject, derived from the text of the record. With one meaning it states that meaning. With several it is open, and its values are the candidates.

Whether a meaning holds is said only by the status and by the decisions of persons. Facts about the person or subject itself, such as dates of life, are excluded.

### Meaning of a connection

`findbuch:meaningList`

> What the connection of a record with a person, body, place or subject means, such as sender, holder or subject.

The list is open and has no values in the extension. A case adds its meanings in a scheme that extends it.

### Type of evidence

`findbuch:evidenceTypeList`

> How the source evidences a connection.

- `findbuch:evidenceType-field`, structured field. The source has a field for this relation.
- `findbuch:evidenceType-index`, index or subject heading. The source lists the record under a heading or in a register, often without saying in what sense.
- `findbuch:evidenceType-text`, running text. The relation is read from a title, note or description.

The list is open, and a case adds types of its own in a scheme that extends it.

### Control of the link

`findbuch:linkControlList`

> How well the identity of the person, body, place or subject in a connection is controlled.

- `findbuch:linkControl-authority`, authority identifier given by the source. The source gives an identifier of an authority file for the person, body, place or subject. Only on a statement the source asserts, since the source gives the identifier.
- `findbuch:linkControl-sourceTerm`, controlled term of the source. The source names the person, body, place or subject with a term it controls, such as a register heading.
- `findbuch:linkControl-nameMatch`, name match. Only the string agrees. A lead, never a confirmed identity without a person.

A printed name heading is a controlled term of the source where the source files its entries under it, as a register or index does. A name an agent reads in the text of an entry is a name match, however it is printed.

### In Turtle

<!-- fixture: musterland:r-dataset musterland:p8 musterland:dataRepo musterland:mustermund musterland:vita musterland:agent musterland:snap -->
```turtle
musterland:st-dataset-subject a findbuch:Statement ;
    findbuch:ofRecord musterland:r-dataset ;
    findbuch:fromField dcterms:description ;
    findbuch:wording "Vita Mustermundi" ;
    findbuch:entity musterland:mustermund ;
    findbuch:via musterland:vita ;
    findbuch:meaning musterland:meaning-subject, musterland:meaning-mentioned ;
    findbuch:evidenceType findbuch:evidenceType-text ;
    findbuch:linkControl findbuch:linkControl-nameMatch ;
    findbuch:evidence musterland:p8 ;
    findbuch:assertedBy findbuch:asserter-survey ;
    findbuch:producedBy musterland:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot musterland:snap .
```

The questions US-01, US-09 and US-10 of the [specification](specification.md#epics-and-user-stories) ask for the records connected with a person, the connections whose meaning is open and those that rest on a name match alone.
