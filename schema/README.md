# schema

Draft of the Findbuch model. Written by an LLM agent, not validated by a person. The namespace is a placeholder.

- `findbuch.ttl` is the core ontology. It reuses RiC-O for holdings and institutions and PROV-O for producers, and adds claims, places of evidence, state of description, quantities, empty results, rules and decisions.
- `vocabularies.ttl` holds the SKOS value lists that are the same for every case.
- `shapes.ttl` holds the SHACL shapes that state what must be complete.

A case does not change these files. It adds its own vocabularies for object kinds and meanings, as `example/example.ttl` shows. A JSON-LD context for delivery to a view is not yet built.
