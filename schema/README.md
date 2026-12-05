# schema

Draft 0.5 of the Findbuch model. LLM agents wrote it, and no person with subject knowledge has validated it. The namespaces are placeholders.

Findbuch Core is an application profile with a small vocabulary of its own. It declares RDFS classes and properties, SKOS value lists and SHACL shapes, and it takes the text fields of a record from Dublin Core terms. It adds no logical axioms and assumes no reasoner. Its closeness to ORE, EDM, Web Annotation and PROV is stated with `skos:closeMatch`, each with a comment naming the difference.

A Findbuch aggregates metadata records from many sources and never holds the originals. The model has two layers.

- The captured layer is the record, one metadata entry as the source gives it. It keeps the full entry text and its fields as plain text, together with its source and its place of evidence, and interprets nothing. Its shape is closed, so a record carries no property the model does not name for records.
- The derived layer holds what an agent, a rule or a person read out of a record, such as a quantity, a dating, a statement connecting the record with a person and a reconciliation with an authority file. Each derived claim points to its record, may name the captured field it was read from and may repeat the exact wording.

Records belong together only through claims. A same-item claim says that records describe one physical object, and only a confirmed one names the item, which carries no properties and therefore always has at least two records. A same-text claim says that records concern one text on different carriers, such as a draft and the sent letter. A same-unit claim says that records in different sources describe one unit of description, such as a holding. A copy claim says that a record passes on the entry of a record in another source, so that the two are not counted as independent witnesses.

Every claim says whether the source asserts it or the survey concluded it, who produced it and in which snapshots it stands. A reconciliation with one candidate and a statement with one meaning state a match or a meaning, and with several values they are open. Whether a claim holds is said only by its status and by the decisions of persons, and only persons decide. Its status leaves proposal only through a person, through the latest decision of a person, or through a rule run under rules that are all confirmed. The status is the current one, and an earlier status follows from the dated decisions.

A claim may name the readings it rests on. A reading records that an LLM agent or a rule run looked at a record, a place of evidence or a representation, with the question it was asked and the answer it gave, so that a person who decides on the proposal sees how it arose. A reading is a trace, not a claim and never a decision, and it carries no status.

- `core.ttl` is Findbuch Core, which every case uses. It holds source, record, item, representation, place of evidence and snapshot, the claims quantity, dating, reconciliation, same-item, same-text, same-unit, copy, empty result and reach, the producers, the rule, the decision and the reading, and the value lists that are the same for every case.
- `core-shapes.ttl` holds the SHACL shapes of the core. They state what must be complete and check the status rules and the cross-node conditions with SPARQL.
- `holdings.ttl` is the extension for cases that ask what institutions keep and how deeply it is described. It adds the level of a record and the state of description with depth and coverage.
- `relations.ttl` is the extension for cases that ask how records connect with a person, body, place or subject. It adds the statement with meaning, type of evidence and control of the link.
- `requirements.md` states purpose, scope, users, the competency questions as user stories and the requirements that motivate the terms no question uses.
- `scenarios.md` tells each case of the worked example as a motivating scenario and names the questions and the planted errors that test it.
- `glossary.md` gives every class and value list with its definition and scope from the ttl files.
- `method.md` describes how the model is developed with SAMOD, which file plays which part, how the model, data and query tests run, where the work deviates from the method and where the rules end.
- `findbuch.context.jsonld` is the JSON-LD 1.1 context for delivering data of the model, with a term for every class and property.

Validation runs with inference `none` and with the schema files loaded into the data graph, so that SHACL class targets follow `rdfs:subClassOf` and no declared range makes a node an instance of a class. Each extension file carries its own value lists and shapes. A case does not change these files. It chooses the extensions it needs and adds its own schemes for object kinds, meanings, asserting parties and, where it needs them, kinds of source, counting units, evidence types and levels. Each such scheme names the core scheme it extends with `fb:extends`, and a value is accepted on an open-list property only if its scheme is that core scheme or extends it, as `example/example.ttl` shows. `tests/check_context.py` checks that the JSON-LD context carries the worked example without loss.

## Limits of the rules

The shapes catch typical errors of agents, such as a missing place of evidence, a value from the wrong list, a status no person gave or a record that carries an interpretation. They do not make data trustworthy. What they deliberately leave unchecked, the procedure and the people who decide must ensure.

- That a derived wording really occurs in its record. The shapes check that a derived claim names a field its record has, and leave the comparison of the wording with the record text to the person who confirms the claim.
- That a place of evidence is exact. The shapes check that it lies in the right source and has a locator and a reading day, and leave it to a person to open the place and find the entry there.
- That a producer typed as a person is a person. The shapes reject a person node that carries the model or prompt checksum of an LLM agent or is typed as an agent or rule run, and the procedure must ensure that only a person is recorded as a person, since every status rule trusts persons.
- That a reading is right. The shapes check that a reading names its producer, what it read, the question and the answer, and leave it to the person who decides to judge whether the answer is right and whether the claim follows from it.
- That the questions are the right ones. The competency questions and the tests show that the model answers its own questions, and only the review by people with subject knowledge can show that these are the questions a case needs.
