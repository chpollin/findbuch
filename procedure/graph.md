---
title: Graph
project:
  name: Findbuch
  repository: findbuch
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-05
updated: 2026-12-05
language: en
---
# Graph

From a frozen state of the register the agent builds a knowledge graph in which every connection between a described unit and the subject, every decision about it and every rule behind it is a node of its own that can be cited, checked and decided.

The rules were drawn from two reference cases. The Charlemagne case, a survey of how European collections describe one historical person, contributed the single statement as unit, the evidence types, the closed register of producers, rules with status and the separation of identifiers from terms. The Styrian case, a register of letters and personal documents in the holdings of Graz and Styria, contributed the holding layer, quantities and coverage, and delivery per audience. The core schema below combines both and has not yet been implemented in one shared build.

## Build the graph in layers

### Rule

Build the graph in six layers and keep each kind of statement in its layer. Treat the layering as a proposal that the first shared implementation still has to prove.

| Layer | Holds |
| --- | --- |
| Source | the source with provider, kind, citation address and terms, each acquisition or snapshot with request or file, retrieval date, release or revision and checksum, and the locator, meaning the field, page or anchor at which a statement stands |
| Holding | the holder institution that keeps the material, the provider of the description as a separate party, the holding, the description unit, and a parent link only where the source evidences the parent |
| Statement | the statement that connects a unit with the subject, the decisions about it, their producers and the assignment rules that govern them |
| Identity | identifiers of the subject and of other entities, identity statements between identifiers, terms of the sources and the relations of terms to entities |
| Quantity and coverage | quantities as statements of their own with value, unit, reference object, precision and kind, and statements of coverage with their counting unit and denominator |
| Delivery | a projection per audience and purpose, and the grants that allow a field, a unit or a relation to appear in it |

### Why the rule exists

When these kinds of statement share one record, each later question has to untangle them again. In the Charlemagne case the first data file folded source, acquisition, population, selection and the link to the subject into one group per source, so that a citation of a single link lacked its source wording, its field and the state of the source, and the rules that gave links their meaning lived in interface code. In both cases a holding institution and the provider of its description were different organisations, and a provider's address said nothing about where an object is kept. In the Styrian case a documented parent identifier establishes the hierarchy of units, and a group name in a finding aid remains a label of the source, because a name alone does not show which units belong under it.

### What the agent does

1. Map every column or field of the frozen register to one layer, and record the mapping in `knowledge/`.
2. Create a node for the holder and a separate node for the provider of each description. Do not derive the holder from the provider.
3. Create a parent link between two units only where the source gives a parent identifier or states the hierarchy. Keep a group name without such evidence as the source's wording on the unit.
4. Record quantities as described in [Survey](survey.md#record-a-quantity-as-a-statement-of-its-own) and keep them in their own layer.
5. Build projections for delivery only from the graph, as [Release](release.md) describes.

### How compliance is checked

Every node belongs to one layer. Every parent link names the evidence for it. Every holding names a holder, and where the description comes from another party, a provider. The build refuses a node type that no layer defines.

### What the person decides

Present the mapping of the register to the layers with one worked unit traced through all six. The researcher decides where the case departs from the layering.

### Limits

The layering is a proposal. In the Styrian case the graph is so far a lossless wrapper around the rows of the register, which keeps the original columns and values and from which the register can be rebuilt byte for byte, while the meaning of material, quantities and access lives in the code of the projection. In the Charlemagne case every statement points at the one target entity, and whether a record really concerns that entity is not validated. A decision by a person is not yet implemented as a node of its own there. Neither case has implemented all six layers.

## Make every connection with the subject a statement of its own

### Rule

Represent every connection between a description unit and the subject as a statement node. The statement names the source field, the verbatim wording of the source, the asserting party, the meaning, the link state, the status and the state of the source at retrieval. Where a part is missing, the statement names the gap and never fills it.

The link state says how controlled the connection is, in four degrees. The record carries an authority identifier for the subject. The record carries a term of the source's own vocabulary. A register or index of the source lists the record. Only a name string matched by a rule of the case connects the record.

The state of the source at retrieval is the file, its checksum and the record revision or the release of the source.

### Why the rule exists

A connection that lives only as a key on a record cannot be cited, doubted or decided. In the Charlemagne case one catalogue's evidence was an English paraphrase written by the project and not the wording of the source, another catalogue's evidence repeated the selection rule for every record, and for most sources the retrieval date and checksum stood in another file under differing key names. A record with two selecting properties was one record with two connections, and the first data file could not tell them apart.

### What the agent does

1. Create one statement per connection. A record connected through two fields or two properties gets two statements.
2. Copy the field name and the verbatim value from the frozen snapshot. Never paraphrase the value.
3. Name the asserting party from the closed vocabulary of the case, for instance the cataloguer, the editors, a community, the provider of an authority file, or the case itself where a rule of the case made the connection.
4. Set the link state from a rule per selection, so that it can be recomputed and never depends on a reading.
5. Record the source's own statement identifier where the source has one.
6. Set the status. A connection the source states itself carries "stated by the source" with its party. A connection a rule of the case derived carries "proposal".
7. Where a part cannot be filled from the snapshot, write the gap into the statement, for instance "not recorded", and add the statement to the exception list described in [Checks](checks.md#make-every-statement-citable).

### How compliance is checked

The build refuses a statement without source field, asserting party, meaning, link state, status or source state, unless its gap is named. A record without any statement fails the build. The citation check described in [Checks](checks.md#make-every-statement-citable) runs over every statement.

### What the person decides

Present one worked statement per source with all parts, for the researcher to judge whether a reader could cite it. The researcher decides whether a paraphrase may ever stand in place of the source's wording.

### Limits

A statement records what a source says and how the case reads it. It does not establish that the source is right.

## Keep evidence type, asserting party and meaning apart

### Rule

Give every statement three independent properties, each from a closed vocabulary. The evidence type says how the source expresses the connection. The asserting party says who made it. The meaning says what the connection claims about the subject. Every value of each vocabulary has a worked record. A build with an unknown value fails, and the unknown value is reported, never dropped.

### Why the rule exists

The three vary independently, and folding them together loses distinctions a reader needs. In the Charlemagne case a controlled subject term in a manuscript catalogue and a typed statement in a knowledge base differ in evidence type and share the meaning "depicted". A museum record, a knowledge base statement and a catalogue subject field had been shown as one relation "depicts", and a register that listed works by the person and works that only mention him gave both the same key. A value outside a fixed list that is dropped without a message makes a filter find almost nothing, which the Styrian case's records report for material values.

### What the agent does

1. Draft the three vocabularies from the sources actually profiled. In the Charlemagne case the evidence types were a controlled subject term, a register link, an entity statement, a descriptive field, a lexical match, an editorial classification and an index heading. The meanings are set by the case.
2. Give every value a definition and one worked record with its identifier and verbatim value.
3. Where the data cannot decide between two meanings, record both as candidates and mark the meaning as undecided. Do not choose one.
4. Make the build refuse a value outside the vocabulary and print the value and the statement it came from.

### How compliance is checked

Every statement carries one evidence type, one asserting party and at least one meaning, each from its vocabulary. A test feeds the build a statement with an unknown value and expects the refusal. Every vocabulary value has its worked record.

### What the person decides

The researcher adopts the vocabulary of meanings and decides the undecided cases, on the basis of worked records and counts. A new value in any vocabulary needs the researcher's adoption.

### Limits

A vocabulary drafted from the sources at hand may not fit a source added later. In the Charlemagne case one meaning of the working scope had no worked record yet when it was adopted.

## Record every decision as a node with a registered producer

### Rule

Record every decision about a statement or a candidate as a node of its own that names a producer from a closed register. The register has three classes, LLM agent, person and rule. A decision by an LLM agent records the exact model name, the hash of its prompt and its raw answer, and stays a proposal or a doubt. When repeated runs of the same reading diverge, the decision is doubted. Two equal readings remain a proposal. Only a person whose expertise reaches as far as the decision, or a validated deterministic rule, confirms, and the confirmation is a node of its own that overwrites nothing.

### Why the rule exists

Who decided must stay apart from what a source stated, or a reading by an agent becomes indistinguishable from a cataloguer's statement. In the Charlemagne case an agent classified candidates from their metadata and neither the model nor the prompt was recorded, so the register of producers had to give both as "not recorded", and an earlier reading of the same candidates was not saved per unit at all and could not be used. Image readings by an LLM agent of museum objects were repeated, and the readings of some objects differed between runs.

### What the agent does

1. Keep a register of producers in the build. A producer enters the graph only through a change to that register.
2. For each decision record the statement or candidate it judges, the question, the answer, the date, the status and the producer.
3. For an LLM agent record the exact model name, the hash of the prompt and the raw answer or a reference to it. Where these were not recorded, write "not recorded" and do not reconstruct them.
4. Record each run of a repeated reading as a decision of its own with its run and the stability of the reading, meaning single, same or different. Set the status to doubted where runs differ.
5. Record a person's decision beside the agent's, with the person's role, the date and the purpose. It may confirm or reject.

### How compliance is checked

The build refuses a decision whose producer is missing from the register or whose class lies outside the three, an LLM decision with the status confirmed, and an LLM decision without model name, prompt hash or raw answer. Each of these refusals has a test that corrupts the graph on purpose.

### What the person decides

Confirmation and rejection of judged statements and candidates, presented with the reading, its raw answer and the place of the source beside it.

### Limits

Stability of a reading is a property of the reading and says nothing about its correctness. Agreement of two runs of the same LLM is no confirmation, because both share the same blind spots. In the Charlemagne case no decision by a person is yet recorded as a node.

## Make every assignment rule a node with a status

### Rule

Represent every rule that assigns a meaning, a link state or a class to statements as a named node with its status, its reason and the number of statements it governs. A doubted rule stays applied until it is decided, and the build can produce each of its readings with counts before the decision. The decision stands at the rule node with the date and the words of the deciding person. A confirmed rule confirms the rule and never the single statements it produces.

### Why the rule exists

A rule hidden in code changes many statements at once without leaving a trace in the data. In the Charlemagne case two independent LLM readers given a sample of statements without the graph's meanings disagreed with several rules of the build, among them whether a match in a museum's subject field is a string match or the museum's own vocabulary, and whether a caption in an edition's index names the person as issuer. Each rule became a node with the status doubted. Each statement it governed named it, both readings could be built with their counts, and the researcher decided on the counts.

### What the agent does

1. Give every assignment rule a name, a sentence that states it, its reason and its status.
2. Let every statement the rule changes name the rule.
3. When a rule is doubted, keep applying it, and implement the proposed reading beside it so that the build can print the counts of each reading without writing the graph.
4. Put the decision as a question that a yes answers for the proposed reading, with one worked record and the counts of both readings.
5. Record the decision at the rule node with the date and the words of the deciding person, and keep the other readings buildable.
6. Leave the status of the statements the rule produces unchanged by the rule's confirmation.

### How compliance is checked

Every rule node has a name, status, reason and the count of statements it governs. A test builds every reading of every doubted rule. A test confirms that the statements of a confirmed rule keep their own status.

### What the person decides

Every doubted rule, on the basis of the counts for each reading and a worked record.

### Limits

A confirmed rule can still produce wrong single statements. Their confirmation needs a decision on each statement, or a rule validated against cases with known answers.

## Keep identifiers apart from terms

### Rule

Model an identifier that denotes the entity and a term that denotes something concerning the entity as different node types. A feast, a narrative cycle, a name string, or a street or institution named after the entity is a term. Between a term and the entity there are only relations with a meaning, never identity. The build refuses an identity statement that touches a term. Identity is never expressed as `owl:sameAs`.

### Why the rule exists

A term that is treated as an identifier makes everything said about the term hold for the entity. In the Charlemagne case a story database grouped stories under a class named after the person, which denotes a narrative tradition, and a chant database listed chants under the person's feast, which commemorates him. An identity statement between either and the person would be a category error. Name strings in titles and subject fields also named later persons, objects and streets. `owl:sameAs` claims that every statement about one identifier holds of the other, so applied between a keyword and a person, or between two authority records that differ on dates, it lets contradictions spread.

### What the agent does

1. Create an identifier node for every identifier of an authority file, vocabulary or knowledge base that denotes the entity, with scheme, value and kind.
2. Create a term node for every heading, class, feast, name string or similar of a source that concerns the entity without denoting it.
3. Record each identity statement between two identifiers in the direction its party states it, with the relation in the party's own vocabulary, the field and record that document it, the date of the check and the status. A statement the case would make itself is a proposal.
4. Link a term to the entity only by a relation with a meaning, for instance commemorates or is about, with the status proposal.
5. Make the build refuse an identity statement with a term at either end.

### How compliance is checked

A test inserts an identity statement between a term and an identifier and expects the build to refuse it. No node of the graph uses `owl:sameAs`. Every identity statement made by the case carries the status proposal.

### What the person decides

The researcher chooses the relation the case uses for its own identity statements, for instance `skos:exactMatch` or `skos:closeMatch`, and decides each equivalence the case would assert itself.

### Limits

A join across sources through identity statements is only as strong as the weakest statement on its path. A path through a proposal of the case gives a joined result that is itself a proposal.

## Reuse established vocabularies

### Rule

Express naming, licence, part and whole, and provenance with established vocabularies, among them schema.org, DCMI Metadata Terms, SKOS and PROV-O. Check Records in Contexts for the holding layer. Introduce project terms only for what the procedure itself introduces, meaning statement, decision, producer, rule, status, link state and meaning, give each as a SKOS concept with definition and status, and keep them under a placeholder base until it is decided where they resolve.

### Why the rule exists

A graph in a vocabulary of its own can be read only with its documentation, and a base address that is published too early cannot be withdrawn. The Charlemagne case used schema.org, DCMI Metadata Terms, PROV-O and SKOS for the established parts and gave its own terms a placeholder base under a reserved top-level domain until the researcher decided where identifiers resolve.

### What the agent does

1. For every property of the graph, look for an established term that means the same, and use it.
2. For a project term, write its definition, its status and the reason no established term fits.
3. Use a base under a reserved top-level domain such as `.invalid` until the researcher decides on a resolvable base.
4. For the holding layer, compare the classes with Records in Contexts and record where they correspond and where they do not.

### How compliance is checked

The graph parses as RDF. Every project term is a SKOS concept with definition and status. No identifier of the graph uses a resolvable base before the decision.

### What the person decides

The base under which identifiers resolve, and whether the holding layer adopts Records in Contexts.

### Limits

The correspondence with Records in Contexts is a suggestion that neither reference case has checked in full.

## Set the parameters of the case before the first build

### Rule

Record the parameters of the case in `knowledge/` before the first build and let the build read them from there. The parameters are the scope rule, the subject, the levels of description, the vocabulary of meanings, the roles of persons and places, the rights and the counting units.

### Why the rule exists

The procedure is the same for every case, and these parameters are what differ. The subject can be one entity, as in the Charlemagne case, many entities, or a class of material in a region, as in the Styrian case, and the graph changes shape with it. A parameter set only in code changes without a trace when the code changes.

### What the agent does

1. Take the scope rule and the subject from the charter in `knowledge/project.md`, as [Scope](scope.md) describes.
2. Take the levels of description and the counting units from the sources, as [Sources](sources.md) and [Survey](survey.md) describe.
3. Draft the vocabulary of meanings and the roles of persons and places from the profiled sources, with a worked record per value.
4. Take the rights per source from the profiles.
5. Write the parameters to one place in `knowledge/` and let the build refuse a run when a parameter is missing.

### How compliance is checked

The build reads every parameter from the case knowledge and fails when one is missing. Changing a parameter changes the build output and is recorded in the journal.

### What the person decides

The scope rule, the subject, the vocabulary of meanings and the roles, each with worked records.

### Limits

Roles of persons and places are recorded only as far as a source states them. A role inferred from the form of a catalogue is a proposal and is marked as inferred.

## Result of this step

A graph built from a frozen state exists beside the register, with every connection to the subject as a statement carrying field, verbatim value, asserting party, meaning, link state, status and source state, or a named gap. Decisions stand as nodes with registered producers, assignment rules as nodes with status and counts, identifiers apart from terms. The case parameters, the vocabularies with their worked records and the mapping of the register to the layers are recorded in `knowledge/`, and the doubted rules and undecided meanings are before the researcher with counts for each reading.
