# model

Draft 0.7 of the Findbuch model. LLM agents wrote it, no person with subject knowledge has validated it, and the namespace addresses are placeholders. All classes, properties and value lists share the namespace `findbuch:`, and the shapes have the prefix `fbs:`. [knowledge/model-alignment.md](../knowledge/model-alignment.md) lists the closest terms of established vocabularies. These files are canonical for every class, property, value list and definition, and the model documents in [knowledge/](../knowledge/INDEX.md) explain them pattern by pattern.

- `core.ttl` is the one vocabulary file, with the ontology header and all classes, properties and value lists, grouped into a core every case needs and building blocks a case adds. [knowledge/model.md](../knowledge/model.md) explains it.
- `core-shapes.ttl` is the one shapes file, which states what must be complete and checks the status rules and the conditions across nodes with SPARQL.
- `findbuch.context.jsonld` is the JSON-LD 1.1 context for delivering data of the model, with a term for every class and property.

Validation runs with inference none and with `core.ttl` loaded into the data graph, the shapes graph being `core-shapes.ttl`. A case does not change these files. How the model is developed and tested is described in [knowledge/model-method.md](../knowledge/model-method.md).
