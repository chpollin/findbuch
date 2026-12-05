# model

Draft 0.6 of the Findbuch model. LLM agents wrote it, no person with subject knowledge has validated it, and the namespace addresses are placeholders. Core, extensions and value lists share the namespace `findbuch:`, and the shapes have the prefix `fbs:`. [knowledge/model-alignment.md](../knowledge/model-alignment.md) lists the closest terms of established vocabularies. These files are canonical for every class, property, value list and definition, and the model documents in [knowledge/](../knowledge/INDEX.md) explain them pattern by pattern.

- `core.ttl` is Findbuch Core, which every case uses, with its classes, properties and value lists. [knowledge/model.md](../knowledge/model.md) explains it.
- `core-shapes.ttl` holds the SHACL shapes of the core, which state what must be complete and check the status rules and the conditions across nodes with SPARQL. Its prefixes node serves the SPARQL constraints of the extensions as well.
- `holdings.ttl` is the extension for levels and states of description, with its own value lists and shapes. [knowledge/model-holdings.md](../knowledge/model-holdings.md) explains it.
- `relations.ttl` is the extension for statements connecting records with persons, bodies, places and subjects, with its own value lists and shapes. [knowledge/model-relations.md](../knowledge/model-relations.md) explains it.
- `findbuch.context.jsonld` is the JSON-LD 1.1 context for delivering data of the model, with a term for every class and property.

Validation runs with inference none and with `core.ttl` and the chosen extensions loaded into the data graph, the shapes graph being `core-shapes.ttl` and the extension files. A case does not change these files. How the model is developed and tested is described in [knowledge/model-method.md](../knowledge/model-method.md).
