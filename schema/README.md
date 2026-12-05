# schema

Draft 0.4 of the Findbuch model. LLM agents wrote it, and no person with subject knowledge has validated it. The namespaces are placeholders.

Findbuch Core is an application profile with a small vocabulary of its own. It declares RDFS classes and properties, SKOS value lists and SHACL shapes, and it takes the text fields of a record from Dublin Core terms. It adds no logical axioms and assumes no reasoner. Its closeness to ORE, EDM, Web Annotation and PROV is stated with `skos:closeMatch`, each with a comment naming the difference.

A Findbuch aggregates metadata records from many sources and never holds the originals. The model has two layers.

- The captured layer is the record, one metadata entry as the source gives it. It keeps the full entry text and its fields as plain text, together with its source and its place of evidence, and interprets nothing.
- The derived layer holds what an agent, a rule or a person read out of a record, such as a quantity, a dating, a statement connecting the record with a person and a reconciliation with an authority file. Each derived claim points to its record, may name the field it was read from and may repeat the exact wording.

Records belong together only through claims. A same-item claim says that records describe one physical object, and only a confirmed one names the item, which carries no properties. A same-text claim says that records concern one text on different carriers, such as a draft and the sent letter. Every claim says whether the source asserts it or the survey concluded it, who produced it and in which snapshots it stands. Its status leaves proposal only through a person, through the latest decision of a person, or through a rule run whose rules are all confirmed.

- `core.ttl` is Findbuch Core, which every case uses. It holds source, record, item, representation, place of evidence and snapshot, the claims quantity, dating, reconciliation, same-item, same-text, empty result and reach, the producers, the rule and the decision, and the value lists that are the same for every case.
- `core-shapes.ttl` holds the SHACL shapes of the core. They state what must be complete and check the status rules and the cross-node conditions with SPARQL.
- `holdings.ttl` is the extension for cases that ask what institutions keep and how deeply it is described. It adds the level of a record and the state of description with depth and coverage.
- `relations.ttl` is the extension for cases that ask how records connect with a person, body, place or subject. It adds the statement with meaning, type of evidence and control of the link.
- `requirements.md` states purpose, scope, users and the competency questions as user stories.
- `scenarios.md` tells each case of the worked example as a motivating scenario and names the questions and the planted errors that test it.
- `glossary.md` gives every class and value list with its definition and scope from the ttl files.
- `method.md` describes how the model is developed with SAMOD, which file plays which part, how the model, data and query tests run, and where the work deviates from the method.
- `findbuch.context.jsonld` is the JSON-LD 1.1 context for delivering data of the model, with a term for every class and property.

Validation runs with inference `none` and with the schema files loaded into the data graph, so that SHACL class targets follow `rdfs:subClassOf` and no declared range makes a node an instance of a class. Each extension file carries its own value lists and shapes. A case does not change these files. It chooses the extensions it needs and adds its own schemes for object kinds, meanings, asserting parties and, where it needs them, counting units, evidence types and levels, as `example/example.ttl` shows. `tests/check_context.py` checks that the JSON-LD context carries the worked example without loss.
