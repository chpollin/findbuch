---
title: Findbuch model, alignment with established vocabularies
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
related: [model, model-holdings, model-relations, model-method]
---
# Findbuch model, alignment with established vocabularies

This document names, for each term of the model, the closest term of an established vocabulary and the difference between them. The model keeps every term in its one namespace `findbuch:` and states these correspondences as alignment, so that a case writes one uniform vocabulary and an export into established vocabularies can be built from the alignment later. No such export exists yet.

## Basis and limits

The table rests on an audit of established vocabularies made on draft 0.5, which compared every class, property and value list of the model with the vocabularies the tables below name. Their specifications were read through text extraction and in part, not in full. No person with knowledge of these vocabularies has checked the correspondences. A difference stated here says how the Findbuch term is defined and where it departs from the standard term as far as the audit read it. It makes no claim about every use of the standard term.

In the model files a correspondence is stated in one of two ways.

- A subclass axiom where it holds as stated. Source, claim, snapshot and decision are subclasses of `prov:Entity`, producer of `prov:Agent`, LLM agent and rule run of `prov:SoftwareAgent`, person of `prov:Person`, reading of `prov:Activity` and rule of `prov:Plan`.
- `rdfs:seeAlso` with a comment naming the difference, for record, item, representation, place of evidence and snapshot and for the property `findbuch:producedBy`. `rdfs:seeAlso` entails nothing. Draft 0.5 used `skos:closeMatch` here, which is a mapping property for concepts and would have made the classes concepts.

The Dublin Core text fields of a record, `dcterms:title`, `dcterms:description`, `dcterms:identifier`, `dcterms:extent` and `dcterms:date`, are used directly and need no alignment. The terms added in draft 0.6, `findbuch:outcome` and `findbuch:outcomeList`, were not part of the audit.

## Same meaning

The Findbuch term means what the standard term means, within the restriction the table names, and an export maps it one to one.

| Findbuch term | Standard term | Difference |
|---|---|---|
| `findbuch:PersonProducer` | `prov:Person` | Restricted to persons who produced or decided something in the survey. |
| `findbuch:status` | `adms:status`, whose definition DCAT 3 quotes | The values come from the closed `findbuch:statusList`. |
| `findbuch:sourceKind` | `dcterms:type` | The values come from `findbuch:sourceKindList` or a case list that extends it. |
| `findbuch:landingPage` | `dcat:landingPage` | Also used on a record, for the page of one entry. |
| `findbuch:within` | `dcterms:isPartOf` | Restricted to two records of the same source, in the order the source gives. |
| `findbuch:decidedOn` | `dcterms:created` | Restricted to decisions, and always a typed date or date and time. |
| `findbuch:readingOf` | `prov:used` | Restricted to readings, whose objects are claims or places of evidence. |

## Similar

The standard term covers part of the meaning, or covers it with a different structure. An export needs a rule per term.

### Classes

| Findbuch term | Standard term | Difference |
|---|---|---|
| `findbuch:Source` | `dcat:Catalog`, a RiC-O record whose documentary form type is finding aid | Any source of metadata entries, including editions, bibliographies and reports. |
| `findbuch:Record` | `dcat:CatalogRecord`, `ore:Proxy` as EDM provider proxy | A record is a claim with status and need not stand for an object, while every ORE proxy does. |
| `findbuch:Item` | `edm:ProvidedCHO`, `rico:Instantiation` | An item carries no properties and exists only where a confirmed same-item claim names it. |
| `findbuch:Representation` | `edm:WebResource`, `rico:hasOrHadDigitalInstantiation` | A claim with status that a resource exists, attached to a record. |
| `findbuch:PlaceOfEvidence` | `oa:SpecificResource` | The locator is free text in the wording of the source, and no selector model is used. |
| `findbuch:Snapshot` | `prov:Bundle` | Membership is stated per claim or decision, and a claim may belong to several snapshots. |
| `findbuch:Claim` | `schema:Claim`, the assertion graph of a nanopublication, `prov:Entity` | Every claim carries asserter, producer, status and snapshots. |
| `findbuch:SameText` | `rico:FunctionalEquivalenceRelation` | A claim with status between records, never naming an item. |
| `findbuch:CopyOf` | `prov:wasQuotedFrom` as a reified relation | Concerns the metadata entry one source passes on from another. |
| `findbuch:Quantity` | `rico:Extent`, `schema:QuantitativeValue` | Derived from a record, with asserter and precision, and never added across units. |
| `findbuch:Dating` | `dcterms:PeriodOfTime`, `edm:TimeSpan`, `rico:Date` | Derived from the words of a record, and one bound may be missing. |
| `findbuch:Reconciliation` | an SSSOM mapping | Several candidates leave the match open until a person decides. |
| `findbuch:Producer` | `prov:Agent` | Restricted to producers in the survey, never the authors of sources. |
| `findbuch:LLMAgent` | `prov:SoftwareAgent` | A session of an LLM agent with its exact model identifier. |
| `findbuch:RuleRun` | `prov:SoftwareAgent`, `rico:Mechanism` | A deterministic program that names the rules it applied. |
| `findbuch:Reading` | `prov:Activity` | Keeps the question and the answer in words, and carries no status. |
| `findbuch:Rule` | `prov:Plan`, `rico:Rule`, the SSSOM curation rule | Has a status of its own, which status rules read. |
| `findbuch:Decision` | an annotation motivated by assessing, `schema:ClaimReview`, the belief adoption of CRMinf | Only a person decides, and the verdict is a status of the model. |
| `findbuch:Statement` | `rico:Relation`, an annotation for identifying or linking | Meaning, type of evidence and control of the link are three independent values, and several meanings leave it open. |

### Properties

| Findbuch term | Standard term | Difference |
|---|---|---|
| `findbuch:assertedBy` | the extracted flag of GEDCOM X | Names the source or the survey as a value of a list. |
| `findbuch:assertingParty` | `prov:qualifiedAttribution` with `dcat:hadRole` | A value of a case list, given directly on the claim. |
| `findbuch:producedBy` | `prov:wasAttributedTo`, `prov:wasAssociatedWith` | One property serves claims, rules and decisions, which are entities, and readings, which are activities, so it is a sub-property of neither. |
| `findbuch:inSnapshot` | the inverse of `prov:hadMember` | Points from the claim to the snapshot. |
| `findbuch:evidence` | `prov:wasDerivedFrom` | Points to an exact place of evidence, never to a source as a whole. |
| `findbuch:wording` | `prov:value`, the quote of an `oa:TextQuoteSelector` | The full entry text on a record and the exact span on a derived claim. |
| `findbuch:byRule` | `prov:hadPlan` in a qualified association, the SSSOM curation rule | Given directly on the claim. |
| `findbuch:basedOn` | `prov:wasGeneratedBy` | Points from a claim to the readings it rests on. |
| `findbuch:ofRecord` | `prov:wasDerivedFrom`, `oa:hasTarget` | Restricted to the record a derived claim is attached to. |
| `findbuch:inSource` | `dcterms:isPartOf` on a record, `oa:hasSource` on a place | One property for both uses. |
| `findbuch:locator` | `oa:hasSelector`, `earl:pointer` | Free text in the wording of the source. |
| `findbuch:readOn` | `oa:sourceDate`, `prov:startedAtTime` | A day, without time. |
| `findbuch:checksum`, `findbuch:manifestChecksum` | `spdx:checksum` | A string with the algorithm as prefix, without a checksum node. |
| `findbuch:holderText` | `rico:hasOrHadHolder`, `schema:holdingArchive` | The holder as the source words it, never a node. |
| `findbuch:objectKind` | `rico:hasDocumentaryFormType`, `edm:type` | Values from a case list, given only where the source classifies. |
| `findbuch:transmission` | `rico:hasRecordState` | Values from the closed `findbuch:transmissionList`. |
| `findbuch:access` | `dcterms:accessRights`, `rico:conditionsOfAccess` | Only open or restricted, as far as the source states it. |
| `findbuch:copy`, `findbuch:original` | subject and object of `prov:wasQuotedFrom` | Parts of a copy claim with status. |
| `findbuch:form` | `dcterms:format`, `rico:hasRepresentationType` | Values from the closed `findbuch:formList`. |
| `findbuch:address` | `edm:isShownBy`, `edm:isShownAt`, `dcat:accessURL` | One property for every form of representation. |
| `findbuch:provider` | `dcterms:publisher` | Who serves the representation, often not the holder of the original. |
| `findbuch:rights` | `edm:rights`, `dcterms:license` | An IRI, the provider's words, or the value for rights not stated. |
| `findbuch:value` | `rico:quantity`, `schema:value` | A non-negative number of a quantity. |
| `findbuch:countingUnit` | `rico:hasUnitOfMeasurement`, `schema:unitCode` | Values from `findbuch:countingUnitList` or a case list, since sources count in units of their own. |
| `findbuch:earliest`, `findbuch:latest` | `dcat:startDate` and `dcat:endDate`, `edm:begin` and `edm:end` | A year or a day, and either may be missing. |
| `findbuch:entity` | the SSSOM subject, `oa:hasBody` | Always a local node of the case. |
| `findbuch:candidate` | the SSSOM object | Several candidates leave the reconciliation open. |
| `findbuch:emptyCase` | `earl:outcome` | Three cases, of which EARL's untested covers only not checked. |
| `findbuch:population` | `void:entities` | Counted in a counting unit of the source, which need not be entities. |
| `findbuch:role` | `prov:hadRole`, `dcat:hadRole` in a qualified relation | The role and institution of a person, given directly. |
| `findbuch:ruleText` | the SSSOM curation rule text | The wording of a rule of the survey. |
| `findbuch:decides` | `oa:hasTarget`, `schema:itemReviewed` | A claim or a rule of the model. |
| `findbuch:verdict` | `schema:reviewRating`, `earl:outcome` | A status of the model. |
| `findbuch:answer` | `oa:hasBody` with the value of a textual body | An answer in words, on a decision or a reading. |
| `findbuch:level` | `rico:hasRecordSetType` | Values from `findbuch:levelList` or a case list, as the source gives them. |

### Value lists

| Findbuch term | Standard term | Difference |
|---|---|---|
| `findbuch:asserterList` | the distinction of extracted and conclusion in GEDCOM X | Two values, the source and the survey. |
| `findbuch:transmissionList` | the record states of RiC-O | Five forms, from original to later reproduction. |
| `findbuch:formList` | the representation types of RiC-O, media types | Six forms of a digital stand-in. |
| `findbuch:emptyCaseList` | the outcome values of EARL | Adds searched without result and absence stated by the source. |
| `findbuch:countingUnitList` | the units of measurement of RiC-O, UN/CEFACT unit codes | Open, since sources count in units of their own. |
| `findbuch:levelList` | the record set types fonds, series and file of RiC-O | Four core levels, ordered by `skos:broader`, and open for a case. |

## None

The audit found no standard term that covers the Findbuch term. The note names what comes nearest where the audit named anything.

- Classes. `findbuch:SameItem`, which EDM expresses only structurally, through proxies that stand for one object. `findbuch:SameUnit`. `findbuch:EmptyResult`, where EARL's untested covers only the case not checked. `findbuch:Reach`, where `void:entities` and a DQV quality measurement each cover one aspect. `findbuch:DescriptionState`.
- Properties. `findbuch:fromField`, `findbuch:selectionState`, `findbuch:links`, `findbuch:item`, `findbuch:contentKind`, `findbuch:portion`, `findbuch:precision`, `findbuch:searchedFor`, `findbuch:query`, `findbuch:populationState`, `findbuch:selected`, `findbuch:knownItemsExpected`, `findbuch:knownItemsFound`, `findbuch:model`, `findbuch:promptChecksum`, `findbuch:question`, `findbuch:purpose`, `findbuch:rawAnswer`, `findbuch:extends`, `findbuch:depth`, `findbuch:coverage`, which is not `dcterms:coverage`, `findbuch:selection`, `findbuch:via`, `findbuch:meaning`, `findbuch:evidenceType` and `findbuch:linkControl`.
- Value lists. `findbuch:assertingPartyList`, `findbuch:statusList`, where the belief values of CRMinf, the outcomes of EARL and the ratings of schema.org differ, `findbuch:selectionStateList`, `findbuch:sourceKindList`, where the DCMI types cover only the dataset, `findbuch:objectKindList`, `findbuch:contentKindList`, `findbuch:portionList`, `findbuch:rightsList`, `findbuch:populationStateList`, `findbuch:precisionList`, `findbuch:accessList`, `findbuch:coverageList`, `findbuch:meaningList`, `findbuch:evidenceTypeList` and `findbuch:linkControlList`.
