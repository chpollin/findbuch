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
updated: 2026-12-06
language: en
version: "0.2.0"
generated-with: Claude Code (Claude Opus 5.5)
template:
  name: Domain knowledge template
  version: "0.3"
  url: https://dhcraft.org/Promptotyping/templates/domain-knowledge.md
related: [model, model-method]
---
# Findbuch model, alignment with established vocabularies

This document names, for each term of the model, the closest term of an established vocabulary and the difference between them. The model keeps every term in its one namespace `findbuch:` and states these correspondences as alignment, so that a case writes one uniform vocabulary and an export into established vocabularies can be built from the alignment later. No such export exists yet.

## Basis and limits

The table rests on an audit of established vocabularies made on draft 0.5, which compared every class, property and value list of the model with the vocabularies the tables below name. Their specifications were read through text extraction and in part, not in full. No person with knowledge of these vocabularies has checked the correspondences. A difference stated here says how the Findbuch term is defined and where it departs from the standard term as far as the audit read it. It makes no claim about every use of the standard term.

In the model files a correspondence is stated in one of two ways.

- A subclass or sub-property axiom where it holds as stated. Source, record, claim, snapshot and decision are subclasses of `prov:Entity`, producer of `prov:Agent`, LLM agent and rule run of `prov:SoftwareAgent`, person of `prov:Person`, reading of `prov:Activity` and rule of `prov:Plan`. The property `findbuch:within` is a sub-property of `dcterms:isPartOf` and `findbuch:decidedOn` of `dcterms:created`. The vocabulary depends on PROV-O, Dublin Core and SKOS only, and states no axiom to RiC-O, ORE or EDM.
- `rdfs:seeAlso` with a comment naming the difference, for record, representation, place of evidence and snapshot and for the property `findbuch:producedBy`. `rdfs:seeAlso` entails nothing. Draft 0.5 used `skos:closeMatch` here, which is a mapping property for concepts and would have made the classes concepts.

The Dublin Core text fields of a record, `dcterms:title`, `dcterms:description`, `dcterms:identifier`, `dcterms:extent` and `dcterms:date`, are used directly and need no alignment. The terms added in draft 0.6, `findbuch:outcome` and `findbuch:outcomeList`, and in draft 0.7, `findbuch:Link`, `findbuch:linkKind`, `findbuch:linkKindList` and `findbuch:refersTo`, were not part of the audit. The sections on RiC-O 1.1 and on EDM below come from a later reading made on draft 0.7.

## Same meaning

The Findbuch term means what the standard term means, within the restriction the table names, and an export maps it one to one.

| Findbuch term | Standard term | Difference |
|---|---|---|
| `findbuch:PersonProducer` | `prov:Person` | Restricted to persons who produced or decided something in the survey. |
| `findbuch:status` | `adms:status`, whose definition DCAT 3 quotes | The values come from the closed `findbuch:statusList`. |
| `findbuch:sourceKind` | `dcterms:type` | The values come from `findbuch:sourceKindList` or a case list that extends it. |
| `findbuch:landingPage` | `dcat:landingPage` | Also used on a record, for the page of one entry. |
| `findbuch:within` | `dcterms:isPartOf`, stated as sub-property | Restricted to records, usually in the order the source gives, and the outer record may lie in another source. |
| `findbuch:decidedOn` | `dcterms:created`, stated as sub-property | Restricted to decisions, and always a typed date or date and time. |
| `findbuch:readingOf` | `prov:used` | Restricted to readings, whose objects are records, claims or places of evidence. |

## Similar

The standard term covers part of the meaning, or covers it with a different structure. An export needs a rule per term.

### Classes

| Findbuch term | Standard term | Difference |
|---|---|---|
| `findbuch:Source` | `dcat:Catalog`, a RiC-O record whose documentary form type is finding aid | Any source of metadata entries, including editions, bibliographies and reports. |
| `findbuch:Record` | `ore:Proxy` as EDM provider proxy | The described thing as one source describes it, with a status of its capture. It need not name the object it stands for, while every ORE proxy does. |
| `findbuch:Representation` | `edm:WebResource`, `rico:hasOrHadDigitalInstantiation` | A claim with status that a resource exists, attached to a record. |
| `findbuch:PlaceOfEvidence` | `oa:SpecificResource` | The locator is free text in the wording of the source, and no selector model is used. |
| `findbuch:Snapshot` | `prov:Bundle` | Membership is stated per entry, and an entry may belong to several snapshots. |
| `findbuch:Claim` | `schema:Claim`, the assertion graph of a nanopublication, `prov:Entity` | Every claim carries asserter, producer, status and snapshots. A record is no claim. |
| `findbuch:Link` | `rico:FunctionalEquivalenceRelation` for the kind same text, `prov:wasQuotedFrom` as a reified relation for the kind copy | One claim with status between records, whose kind says in which sense they belong together. |
| `findbuch:Quantity` | `rico:Extent`, `schema:QuantitativeValue` | Derived from a record, with asserter and optional precision, never added across units, and no subclass of `rico:Extent`. |
| `findbuch:Dating` | `dcterms:PeriodOfTime`, `edm:TimeSpan`, `rico:Date` | Derived from the words of a record, one bound may be missing, and no subclass of `rico:Date`. |
| `findbuch:Reconciliation` | an SSSOM mapping | Several candidates leave the match open until a person decides. |
| `findbuch:Producer` | `prov:Agent` | Restricted to producers in the survey, never the authors of sources. |
| `findbuch:LLMAgent` | `prov:SoftwareAgent` | A session of an LLM agent with its exact model identifier. |
| `findbuch:RuleRun` | `prov:SoftwareAgent`, and as a class `rico:Mechanism` | A deterministic program that names the rules it applied. |
| `findbuch:Reading` | `prov:Activity` | Keeps the question and the answer in words, and carries no status. |
| `findbuch:Rule` | `prov:Plan`, `rico:Rule`, the SSSOM curation rule | Has a status of its own, which status rules read. |
| `findbuch:Decision` | an annotation motivated by assessing, `schema:ClaimReview`, the belief adoption of CRMinf | Only a person decides, and the verdict is a status of the model. |
| `findbuch:Statement` | `rico:Relation` with `rico:isEvidencedBy` and `rico:relationCertainty`, an annotation for identifying or linking | Meaning, type of evidence and control of the link are three independent values, and several meanings leave it open. |

### Properties

| Findbuch term | Standard term | Difference |
|---|---|---|
| `findbuch:assertedBy` | the extracted flag of GEDCOM X | Names the source or the survey as a value of a list. |
| `findbuch:assertingParty` | `prov:qualifiedAttribution` with `dcat:hadRole` | A value of a case list, given directly on the claim. |
| `findbuch:producedBy` | `prov:wasAttributedTo`, `prov:wasAssociatedWith` | One property serves claims, rules and decisions, which are entities, and readings, which are activities, so it is a sub-property of neither. |
| `findbuch:inSnapshot` | the inverse of `prov:hadMember` | Points from the claim to the snapshot. |
| `findbuch:evidence` | `prov:wasDerivedFrom` | Points to an exact place of evidence, never to a source as a whole. |
| `findbuch:quote` | `prov:value`, the quote of an `oa:TextQuoteSelector` | The full entry text on a record and the exact span on a derived claim. |
| `findbuch:byRule` | `prov:hadPlan` in a qualified association, the SSSOM curation rule | Given directly on the claim. |
| `findbuch:basedOn` | `prov:wasGeneratedBy` | Points from a claim to the readings it rests on. |
| `findbuch:ofRecord` | `prov:wasDerivedFrom`, `oa:hasTarget` | Restricted to the record a derived claim is attached to or an empty result concerns. |
| `findbuch:inSource` | `dcterms:isPartOf` on a record, `oa:hasSource` on a place | One property for both uses. |
| `findbuch:locator` | `oa:hasSelector`, `earl:pointer` | Free text in the wording of the source. |
| `findbuch:readOn` | `oa:sourceDate`, `prov:startedAtTime` | A day, without time. |
| `findbuch:checksum`, `findbuch:manifestChecksum` | `spdx:checksum` | A string with the algorithm as prefix, without a checksum node. |
| `findbuch:holderText` | `rico:hasOrHadHolder`, `schema:holdingArchive` | The holder as the source words it, never a node. |
| `findbuch:objectKind` | `rico:hasDocumentaryFormType`, `edm:type` | Values from a case list, given only where the source classifies. |
| `findbuch:transmission` | `rico:hasRecordState` | Values from the closed `findbuch:transmissionList`. |
| `findbuch:access` | `dcterms:accessRights`, `rico:conditionsOfAccess` | Only open or restricted, as far as the source states it. |
| `findbuch:links`, `findbuch:original` | subject and object of `prov:wasQuotedFrom` for a copy | Parts of a link with status. |
| `findbuch:form` | `dcterms:format` | Values from the closed `findbuch:formList`. |
| `findbuch:address` | `edm:isShownBy`, `edm:isShownAt`, `dcat:accessURL` | One property for every form of representation. |
| `findbuch:rights` | `edm:rights`, `dcterms:license` | An IRI, the words of whoever serves the representation, or the value for rights not stated. |
| `findbuch:value` | `rico:quantity`, `schema:value` | A non-negative number of a quantity. |
| `findbuch:countingUnit` | `rico:hasUnitOfMeasurement`, `schema:unitCode` | Values from `findbuch:countingUnitList` or a case list, since sources count in units of their own. |
| `findbuch:earliest`, `findbuch:latest` | `dcat:startDate` and `dcat:endDate`, `edm:begin` and `edm:end` | A year or a day, and either may be missing. |
| `findbuch:entity` | the SSSOM subject, `oa:hasBody` | Always a local node of the case. |
| `findbuch:candidate` | the SSSOM object | Several candidates leave the reconciliation open. |
| `findbuch:emptyCase` | `earl:outcome` | Three cases, of which EARL's untested covers only not checked. |
| `findbuch:population` | `void:entities` | Counted in a counting unit of the source, which need not be entities. |
| `findbuch:role` | `prov:hadRole`, `dcat:hadRole` in a qualified relation | The role and institution of a person, given directly. |
| `findbuch:ruleText` | the SSSOM curation rule text | The wording of a rule of the survey. |
| `findbuch:decides` | `oa:hasTarget`, `schema:itemReviewed` | A record, a claim or a rule of the model. |
| `findbuch:verdict` | `schema:reviewRating`, `earl:outcome` | A status of the model. |
| `findbuch:answer` | `oa:hasBody` with the value of a textual body | An answer in words, on a decision or a reading. |
| `findbuch:level` | `rico:hasRecordSetType` | Values from `findbuch:levelList` or a case list, as the source gives them. |

### Value lists

| Findbuch term | Standard term | Difference |
|---|---|---|
| `findbuch:asserterList` | the distinction of extracted and conclusion in GEDCOM X | Two values, the source and the survey. |
| `findbuch:transmissionList` | the record states of RiC-O | Five forms, from original to later reproduction. |
| `findbuch:formList` | media types | Six forms of a digital stand-in. |
| `findbuch:emptyCaseList` | the outcome values of EARL | Adds searched without result and absence stated by the source. |
| `findbuch:countingUnitList` | the units of measurement of RiC-O, UN/CEFACT unit codes | Open, since sources count in units of their own. |
| `findbuch:levelList` | the record set types of RiC-O, as the section on RiC-O says value by value | Four core levels, ordered by `skos:broader`, and open for a case. |

## None

The audit found no standard term that covers the Findbuch term. The note names what comes nearest where the audit named anything.

- Classes. A link of the kind same object, which EDM expresses only structurally, through proxies that stand for one object, and of the kind same unit. `findbuch:EmptyResult`, where EARL's untested covers only the case not checked. `findbuch:Reach`, where `void:entities` and a DQV quality measurement each cover one aspect.
- Properties. `findbuch:fromField`, `findbuch:selectionState`, `findbuch:linkKind`, `findbuch:contentKind`, `findbuch:portion`, `findbuch:precision`, `findbuch:refersTo`, `findbuch:searchedFor`, `findbuch:query`, `findbuch:selected`, `findbuch:model`, `findbuch:promptChecksum`, `findbuch:question`, `findbuch:rawAnswer`, `findbuch:outcome`, `findbuch:extends`, `findbuch:meaning`, `findbuch:evidenceType` and `findbuch:linkControl`.
- Value lists. `findbuch:assertingPartyList`, `findbuch:statusList`, where the belief values of CRMinf, the outcomes of EARL and the ratings of schema.org differ, `findbuch:selectionStateList`, `findbuch:sourceKindList`, where the DCMI types cover only the dataset, `findbuch:objectKindList`, `findbuch:contentKindList`, `findbuch:portionList`, `findbuch:rightsList`, `findbuch:precisionList`, `findbuch:accessList`, `findbuch:meaningList`, `findbuch:evidenceTypeList`, `findbuch:linkControlList`, `findbuch:outcomeList` and `findbuch:linkKindList`.

## RiC-O 1.1

This section rests on a reading of RiC-O 1.1 made on draft 0.7 through text extraction and in part, and nobody with knowledge of RiC-O has checked it. The model states no RiC-O axiom, so that its vocabulary depends on PROV-O, Dublin Core and SKOS only.

In RiC-O a finding aid and its entries are themselves records, record resources that describe a separate node for the described thing. A Findbuch record is neither that entry as a document nor the identified thing. It is the thing as one source sees it, so no Findbuch class is a subclass of a RiC-O class.

| Findbuch term | RiC-O term | Correspondence |
|---|---|---|
| `findbuch:Source` | `rico:RecordResource` with the documentary form type Finding Aid | For a source of the kind finding aid. |
| `findbuch:LLMAgent`, `findbuch:RuleRun` | `rico:Mechanism` | As classes. |
| `findbuch:PersonProducer` | `rico:Person` | Restricted to persons working in the survey. |
| `findbuch:Rule` | `rico:Rule` | A rule of the survey with a status of its own. |
| `findbuch:Reading` | `rico:Activity` | Keeps question and answer in words. |
| the values of `findbuch:countingUnitList` | `rico:UnitOfMeasurement` | At the level of values. |
| the values of `findbuch:transmissionList` | `rico:RecordState` | At the level of values. |

The core levels correspond to the RiC record set types in the manner of SKOS mapping properties. The level holding is narrower than Fonds and than Collection, the level unit is close to File, the level part is at most related to Series, and the level single piece has no record set type.

The RiC-O properties about the described material, such as holder, extent, dates, state, level, inclusion, access, sender and addressee, are export targets on a described node. They are never stated on a Findbuch record or claim. The derived claims are not subclasses of `rico:Extent`, `rico:Date`, `rico:Instantiation` or `rico:Relation`, because a claim can be rejected.

## EDM

A Findbuch record follows the provider-proxy pattern of the Europeana Data Model. It stands for the described thing as one provider describes it, and its Dublin Core fields are the statements of that source. `ore:Proxy` is not reused, because a proxy must name its object with `ore:proxyFor`, and a Findbuch record makes no statement about which object it describes. Under this reading `findbuch:within` as a sub-property of `dcterms:isPartOf` is how EDM itself states the hierarchy a provider gives. The EDM class closest to a physical object is `edm:PhysicalThing` and not `edm:ProvidedCHO`, which matters only for an export now that the model has no item. EDM has no status, no decision, no producer below the provider, no place of evidence, no empty result and no reach.
