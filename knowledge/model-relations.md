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
updated: 2026-12-05
language: en
version: "0.1.0"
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

What a connection means, how the source evidences it and how well the identity is controlled are three independent axes. A connection may run through an intermediate thing, such as a work about the person.

### Statement

`fbr:Statement`, German working word Aussage.

> One connection of a record with a person, body, place or subject, derived from the text of the record. With one meaning it states that meaning. With several it is open, and its values are the candidates.

Whether a meaning holds is said only by the status and by the decisions of persons. Facts about the person or subject itself, such as dates of life, are excluded.

### Meaning of a connection

`fbv:meaning`

> Open and without values in the extension. A case adds its meanings in a scheme that extends this one.

Typical meanings are sender, holder or depicted.

### Type of evidence

`fbv:evidenceType`

> Open. A case adds types of its own in a scheme that extends this one.

- `fbv:evidence-field`, structured field. The source has a field for this relation.
- `fbv:evidence-index`, index or subject heading. The source lists the record under a heading or in a register, often without saying in what sense.
- `fbv:evidence-text`, running text. The relation is read from a title, note or description.

### Control of the link

`fbv:linkControl`

- `fbv:link-authority`, authority identifier given by the source. Only on a statement the source asserts, since the source gives the identifier.
- `fbv:link-sourceTerm`, controlled term of the source.
- `fbv:link-nameMatch`, name match. Only the string agrees. A lead, never a confirmed identity without a person.

### In JSON-LD

<!-- fixture: ex:r-dataset ex:p8 ex:dataRepo ex:mustermund ex:vita ex:agent ex:snap -->
```json-ld
{
  "@context": ["../model/findbuch.context.jsonld",
    {"ex": "https://example.org/findbuch/example/", "cv": "https://example.org/findbuch/example/vocab#"}],
  "@graph": [
    {"@id": "ex:st-dataset-subject", "@type": "Statement", "ofRecord": "ex:r-dataset",
     "fromField": "dcterms:description", "wording": "Vita Mustermundi", "entity": "ex:mustermund",
     "via": "ex:vita", "meaning": ["cv:meaning-subject", "cv:meaning-mentioned"],
     "evidenceType": "fbv:evidence-text", "linkControl": "fbv:link-nameMatch", "evidence": "ex:p8",
     "assertedBy": "fbv:asserter-survey", "producedBy": "ex:agent", "status": "fbv:status-proposal",
     "inSnapshot": "ex:snap"}
  ]
}
```

The questions US-01, US-09 and US-10 of the [specification](specification.md#epics-and-user-stories) ask for the records connected with a person, the connections whose meaning is open and those that rest on a name match alone.
