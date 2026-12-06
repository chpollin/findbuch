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
version: "0.3.0"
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

The correspondences have two different bases, and the document keeps them apart.

- Checked against the text. The PROV-O terms in the section on PROV-O were checked for draft 0.8 against the definitions of the PROV-O recommendation of 2013, which were read for every PROV-O term named there. The SKOS documentation properties were checked against sections 7.3 and 7.5 of the SKOS Reference.
- Unchecked. Every other correspondence comes from an audit made on draft 0.5, which read the specifications through text extraction and in part, and from a later partial reading of RiC-O 1.1 and EDM made on draft 0.7. They are listed under [Unchecked correspondences](#unchecked-correspondences) and stay hypotheses until someone reads the specification in question in full. No person with knowledge of these vocabularies has checked any correspondence.

A difference stated here says how the Findbuch term is defined and where it departs from the standard term as far as the reading went. It makes no claim about every use of the standard term.

## What the vocabulary depends on

The model file states axioms to two vocabularies only, PROV-O and Dublin Core terms. It uses SKOS for its value lists, definitions, scope notes and editorial notes, RDFS for classes, properties, labels and further addresses, and OWL only for the ontology header and its version. It names `ore:Proxy`, `oa:SpecificResource`, `edm:WebResource` and `prov:Bundle` with `rdfs:seeAlso`, which entails nothing, so ORE, Web Annotation and EDM are referenced and not depended on. It states no axiom to RiC-O, ORE, EDM, DCAT, ADMS or schema.org. A case adds schema.org, RiC-O or SKOS classes for its local nodes, and the shapes require only that their type lies outside the model.

## PROV-O

These axioms and correspondences were checked against the PROV-O definitions. A subclass axiom is stated where the Findbuch class falls under the PROV-O definition as read.

| Findbuch term | PROV-O term | Basis in the definition |
|---|---|---|
| `findbuch:Source`, `findbuch:Record`, `findbuch:Claim`, `findbuch:Decision`, `findbuch:Snapshot`, `findbuch:Reading` | subclass of `prov:Entity` | An entity is a physical, digital, conceptual or other kind of thing with some fixed aspects. A reading is the trace of what was read and answered, and so an entity with fixed aspects. Draft 0.7 made it a `prov:Activity`. |
| `findbuch:PlaceOfEvidence` | subclass of `prov:Location` | PROV-O allows a location to be a non-geographic place such as a directory, row or column, expressed by an address or a similar description. The place is named by `findbuch:evidence` and not by `prov:atLocation`, since `prov:atLocation` gives the location of the entity itself. |
| `findbuch:Producer` | subclass of `prov:Agent` | An agent bears some form of responsibility for an entity. |
| `findbuch:LLMAgent`, `findbuch:RuleProgram` | subclass of `prov:SoftwareAgent` | PROV-O defines a software agent as running software. Both are now identified by a configuration, the prompt or the version, and not by one run, so the fit is close and not exact. |
| `findbuch:PersonProducer` | subclass of `prov:Person` | Person agents are people. |
| `findbuch:Rule` | subclass of `prov:Plan` | A plan is an entity that represents a set of actions or steps intended by one or more agents. |
| `findbuch:producedBy` | sub-property of `prov:wasAttributedTo` | Attribution ascribes an entity to an agent, with domain `prov:Entity` and range `prov:Agent`. Everything `findbuch:producedBy` serves, records, claims, rules, decisions and readings, is now an entity. |
| `findbuch:Snapshot` | `prov:Bundle`, by `rdfs:seeAlso` | A bundle is a named set of provenance descriptions and itself an entity. The graph that describes a snapshot is not declared as a named graph, so no subclass axiom is stated. |
| `findbuch:evidence` | `prov:wasDerivedFrom`, no axiom | Derivation transforms one entity into another. A place of evidence is where the evidence stands, and the claim is not transformed from it, so no sub-property axiom is stated. |

Draft 0.7 stated `findbuch:readingOf` as the same as `prov:used`. That line is gone, since `prov:used` has the domain `prov:Activity` and a reading is now an entity.

## Dublin Core terms and SKOS

| Findbuch term | Standard term | Correspondence |
|---|---|---|
| `findbuch:within` | `dcterms:isPartOf`, stated as sub-property | Restricted to records of the same source, in the order the source gives. |
| `findbuch:decidedOn` | `dcterms:created`, stated as sub-property | Restricted to decisions, and always a typed day or a time in UTC. |
| the text fields of a record | `dcterms:title`, `dcterms:description`, `dcterms:identifier`, `dcterms:extent`, `dcterms:date`, `dcterms:accessRights` | Used directly, each a plain literal in the words of the source. |
| the time a snapshot was frozen | `dcterms:created` | Used directly on the snapshot node. |
| working notes of the survey | `skos:editorialNote` | Used directly. The SKOS Reference declares every documentation property an annotation property without domain or range, so its use on a record or claim is consistent with it. The Reference gives no prose definition of the editorial note and refers to the SKOS Primer for one, which was not read. |

## Unchecked correspondences

These correspondences come from the earlier audits and were not re-read for draft 0.8. Each entry names the term, the candidate in the standard and the difference as the audit saw it. Three lines of the earlier alignment were moved here because the audit's claim of the same meaning does not hold as stated.

- The status, `findbuch:status`, and `adms:status`. Earlier listed as the same meaning. The ADMS status describes the state of an asset in its life cycle, as far as the audit read it, while the Findbuch status says how far a record or claim holds after the decisions of persons. Both are statuses of something, and that is all they share for certain.
- The object kind, `findbuch:objectKind`, and `edm:type`. Earlier listed as similar. EDM gives a small fixed set of media types for the provided object, as far as the audit read it, while an object kind is the documentary kind a source names, from a case list. The better candidate is `rico:hasDocumentaryFormType`.
- The level holding and the RiC record set types Fonds and Collection. The earlier text called the level holding narrower than both. A holding in the sense of the model may be a fonds or a collection, so each of the two is narrower than the level holding, which is the reverse. The level file is close to File, the level part is at most related to Series, the level group of holdings has no evident counterpart, and the level single piece has no record set type.

Classes.

| Findbuch term | Candidates and difference |
|---|---|
| `findbuch:Source` | `dcat:Catalog`, or a RiC-O record resource with the documentary form type finding aid. Any source of metadata entries, including editions, bibliographies and reports. |
| `findbuch:Record` | `ore:Proxy` as EDM provider proxy, named by `rdfs:seeAlso`. It need not name the object it stands for, while every ORE proxy does. |
| `findbuch:Representation` | `edm:WebResource`, named by `rdfs:seeAlso`, and `rico:hasOrHadDigitalInstantiation`. A claim with status that a resource exists, attached to a record. |
| `findbuch:PlaceOfEvidence` | `oa:SpecificResource`, named by `rdfs:seeAlso`. The locator is free text, and no selector model is used. |
| `findbuch:Claim` | `schema:Claim`, the assertion graph of a nanopublication. Every claim carries asserter, producer and status. |
| `findbuch:Link` | `rico:FunctionalEquivalenceRelation` for the kind same text, `prov:wasQuotedFrom` as a reified relation for the kind copy. EDM expresses the kind same thing only structurally, through proxies of one object, and the kind part of comes near `dcterms:isPartOf` between records of different sources. |
| `findbuch:Quantity` | `rico:Extent`, `schema:QuantitativeValue`. Derived from a record, with asserter and optional precision, and never added across units. |
| `findbuch:Dating` | `dcterms:PeriodOfTime`, `edm:TimeSpan`, `rico:Date`. Derived from the words of a record, and one bound may be missing. |
| `findbuch:Reconciliation` | An SSSOM mapping. Several candidates leave the match open until a person decides. |
| `findbuch:Decision` | An annotation motivated by assessing, `schema:ClaimReview`. Only a person decides, and the verdict is a status of the model. |
| `findbuch:Connection` | `rico:Relation` with `rico:isEvidencedBy`, an annotation for identifying or linking. Role, basis and control of identity are three independent values, and several roles leave it open. |
| `findbuch:Gap` | EARL's untested covers only the kind not checked. |
| `findbuch:Reach` | `void:entities` and a DQV quality measurement each cover one aspect. |
| `findbuch:LLMAgent`, `findbuch:RuleProgram` | `rico:Mechanism` as a class. |
| `findbuch:PersonProducer` | `rico:Person`, restricted to persons working in the survey. |
| `findbuch:Rule` | `rico:Rule`, the SSSOM curation rule. |

Properties.

| Findbuch term | Candidates and difference |
|---|---|
| `findbuch:assertedBy` | The extracted flag of GEDCOM X. Names the source or the survey as a kind. |
| `findbuch:assertingParty` | `prov:qualifiedAttribution` with `dcat:hadRole`. A value of a case list, given directly on the claim. |
| `findbuch:quote` | `prov:value`, the quote of an `oa:TextQuoteSelector`. |
| `findbuch:byRule` | `prov:hadPlan` in a qualified association. |
| `findbuch:basedOn` | No PROV-O property fits as read, since `prov:wasGeneratedBy` has an activity as its object and a reading is an entity. |
| `findbuch:ofRecord` | `oa:hasTarget`. |
| `findbuch:inSource` | `dcterms:isPartOf` on a record, `oa:hasSource` on a place. |
| `findbuch:locator` | `oa:hasSelector`, `earl:pointer`. Free text in the wording of the source. |
| `findbuch:readOn` | `oa:sourceDate`. A day, without time. |
| `findbuch:checksum` | `spdx:checksum`. A string with the algorithm as prefix, without a checksum node. |
| `findbuch:holderText`, and a connection of the role holder | `rico:hasOrHadHolder`, `schema:holdingArchive`. |
| `findbuch:sourceKind` | `dcterms:type`. |
| `findbuch:landingPage` | `dcat:landingPage`, also used on a record. |
| `findbuch:level`, `findbuch:deepestLevel` | `rico:hasRecordSetType`. |
| `findbuch:links`, `findbuch:original` | Subject and object of `prov:wasQuotedFrom` for a copy. |
| `findbuch:form` | `dcterms:format`. |
| `findbuch:address` | `edm:isShownBy`, `edm:isShownAt`, `dcat:accessURL`. |
| `findbuch:rights` | `edm:rights`, `dcterms:license`. |
| `findbuch:value` | `rico:quantity`, `schema:value`. |
| `findbuch:unit` | `rico:hasUnitOfMeasurement`, `schema:unitCode`. |
| `findbuch:earliest`, `findbuch:latest` | `dcat:startDate` and `dcat:endDate`, `edm:begin` and `edm:end`. |
| `findbuch:entity` | The SSSOM subject, `oa:hasBody`. |
| `findbuch:candidate` | The SSSOM object. |
| `findbuch:gapKind` | `earl:outcome`. |
| `findbuch:entriesInSource` | `void:entities`. Counted in a unit of the source, which need not be entities. |
| `findbuch:function` | `prov:hadRole`, `dcat:hadRole` in a qualified relation. |
| `findbuch:role` | The relation types of RiC-O, such as the holder and the creator relation, `rico:hasCreator`. |
| `findbuch:ruleText` | The SSSOM curation rule text. |
| `findbuch:decides` | `oa:hasTarget`, `schema:itemReviewed`. |
| `findbuch:verdict` | `schema:reviewRating`, `earl:outcome`. |
| `findbuch:answer` | `oa:hasBody` with the value of a textual body. |

Value lists.

| Findbuch term | Candidates and difference |
|---|---|
| `findbuch:asserterList` | The distinction of extracted and conclusion in GEDCOM X. |
| `findbuch:formList` | Media types. |
| `findbuch:gapKindList` | The outcome values of EARL, to which it adds searched without result and absence stated by the source. |
| `findbuch:unitList` | The units of measurement of RiC-O, UN/CEFACT unit codes. |
| `findbuch:levelList` | The record set types of RiC-O, as discussed above. |
| `findbuch:roleList` | The relation types of RiC-O. |

The audits found no standard term near these terms: `findbuch:fromField`, `findbuch:field`, `findbuch:selectionState`, `findbuch:linkKind`, `findbuch:whole`, `findbuch:contentKind`, `findbuch:portion`, `findbuch:precision`, `findbuch:refersTo`, `findbuch:searchedFor`, `findbuch:query`, `findbuch:entriesTaken`, `findbuch:llmName`, `findbuch:question`, `findbuch:rawAnswer`, `findbuch:readingOf`, `findbuch:outcome`, `findbuch:extends`, `findbuch:basis`, `findbuch:identityControl`, and the lists `findbuch:assertingPartyList`, `findbuch:statusList`, `findbuch:selectionStateList`, `findbuch:sourceKindList`, `findbuch:objectKindList`, `findbuch:contentKindList`, `findbuch:portionList`, `findbuch:precisionList`, `findbuch:basisList`, `findbuch:identityControlList`, `findbuch:outcomeList` and `findbuch:linkKindList`.

## RiC-O 1.1 and EDM

This section rests on a reading of RiC-O 1.1 and EDM made on draft 0.7 through text extraction and in part, and nobody with knowledge of either has checked it.

A Findbuch record is a metadata record in the library sense. In RiC-O a finding aid and its entries are themselves records, record resources that describe a separate node for the described thing, and a record in the archival sense is the document. A Findbuch record keeps the entry and stands for the thing without such a node, so no Findbuch class is a subclass of a RiC-O class. The RiC-O properties about the described material, such as holder, extent, dates, level, inclusion, access, sender and addressee, are export targets on a described node. They are never stated on a Findbuch record or claim. The derived claims are not subclasses of `rico:Extent`, `rico:Date`, `rico:Instantiation` or `rico:Relation`, because a claim can be rejected.

A Findbuch record follows the provider-proxy pattern of the Europeana Data Model. It stands for the described thing as one provider describes it, and its Dublin Core fields are the statements of that source. `ore:Proxy` is not reused, because a proxy must name its object with `ore:proxyFor`, and a Findbuch record makes no statement about which object it describes. The EDM class closest to a physical object is `edm:PhysicalThing` and not `edm:ProvidedCHO`, which matters only for an export. EDM has no status, no decision, no producer below the provider, no place of evidence, no gap and no reach.
