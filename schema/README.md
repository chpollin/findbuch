# schema

Draft of the Findbuch model. Written by an LLM agent, not validated by a person. The namespaces are placeholders.

A Findbuch aggregates metadata records from many sources and never holds the originals. The model therefore keeps four things apart: the source, the record captured from it, the item a record is about, and a digital representation of that item. An item is a thin node that only anchors identity, and records share one only through a confirmed same-item claim.

- `core.ttl` is Findbuch Core, which every case uses: source, record, item, representation, place of evidence, snapshot, the further claims same-item, quantity, empty result and reach, the producers, the rule and the decision, with the value lists that are the same for every case. Every claim says whether the source asserts it or the survey concluded it.
- `core-shapes.ttl` holds the SHACL shapes of the core. They state what must be complete.
- `holdings.ttl` is the extension for cases that ask what institutions keep and how deeply it is described. It adds the level of a record and the state of description with depth and coverage.
- `relations.ttl` is the extension for cases that ask how records connect items with a person, body, place or subject. It adds the statement with meaning, type of evidence and control of the link.

Each extension file carries its own value lists and shapes. A case does not change these files. It chooses the extensions it needs and adds its own vocabularies for object kinds, meanings, asserting parties and counting units, as `example/example.ttl` shows. A JSON-LD context for delivery to a view is not yet built.
