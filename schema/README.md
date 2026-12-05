# schema

Draft of the Findbuch model. Written by an LLM agent, not validated by a person. The namespaces are placeholders.

- `core.ttl` is Findbuch Core, which every case uses whatever its axis: finding aid, place of evidence, snapshot, the claim with its kinds description, quantity, empty result and reach, the producers, the rule and the decision, with the value lists for status, empty cases, counting units, precision, access and state of the population.
- `core-shapes.ttl` holds the SHACL shapes of the core. They state what must be complete.
- `holdings.ttl` is the extension for cases that ask what institutions keep and how deeply it is described. It adds the level of a description and the state of description with depth and coverage, and it uses RiC-O for holdings and holders.
- `relations.ttl` is the extension for cases that ask how descriptions connect things with a person, body, place or subject. It adds the statement with meaning, type of evidence and control of the link.

Each extension file carries its own value lists and shapes. A case does not change these files. It chooses the extensions it needs and adds its own vocabularies for object kinds and meanings, as `example/example.ttl` shows. A JSON-LD context for delivery to a view is not yet built.
