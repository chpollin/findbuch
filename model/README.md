# model

Draft 0.9.1 of the Findbuch model. LLM agents wrote it, and no person with subject knowledge has validated it. All classes, properties and value lists share the namespace `findbuch:`, which is `https://chpollin.github.io/findbuch#`, and the ontology is `https://chpollin.github.io/findbuch`. Each term resolves to its section of the specification page that `tools/build_spec.py` builds from these files. The shapes have the prefix `fbs:` with the namespace `https://chpollin.github.io/findbuch/shapes#`. [knowledge/model-alignment.md](../knowledge/model-alignment.md) lists the closest terms of established vocabularies. These files are canonical for every class, property, value list and definition. Labels, definitions and scope notes stand in English and German, and a short label for interfaces, `skos:altLabel`, where a label is too long for a legend. The model documents in [knowledge/](../knowledge/INDEX.md) explain them pattern by pattern.

- `core.ttl` is the one vocabulary file, with the ontology header and all classes, properties and value lists, grouped into a core every case needs and building blocks a case adds. [knowledge/model.md](../knowledge/model.md) explains it.
- `core-shapes.ttl` is the one shapes file, which states what must be complete, checks with SPARQL that every status follows from the decisions and the conditions across nodes, and closes a record to the fields the model names and the fields a case declares.
- `findbuch.context.jsonld` is the JSON-LD 1.1 context for delivering data of the model, with a term for every class and property.
- `viewer.schema.json` is the JSON Schema of the projection a case build writes for the viewer with `tools/build_projection.py`. It is not part of the model, and [knowledge/viewer-contract.md](../knowledge/viewer-contract.md) explains it.
- `questions/` holds the competency questions of [knowledge/specification.md](../knowledge/specification.md) as SPARQL queries, one file per question, each with its question and parameters in its header. A case runs them on its own graph, binding the parameters to its own nodes.

Validation runs with inference none and with `core.ttl` loaded into the data graph, the shapes graph being `core-shapes.ttl`, and with literal normalisation of rdflib switched off, as [knowledge/procedure/checks.md](../knowledge/procedure/checks.md) explains. A large case graph may be validated in partitions, as [knowledge/procedure/graph.md](../knowledge/procedure/graph.md#build-and-validate) describes. A case does not change these files. How the model is developed and tested is described in [knowledge/model-method.md](../knowledge/model-method.md).

## Binding the parameters of a question

The header of every query names its parameters, each with a line that starts `# Parameter ?name:`, or says `# Parameters: none.` A case binds them without changing `model/`, in one of two ways.

- It runs the query file as it is and passes the values as initial bindings, as rdflib does with `graph.query(text, initBindings={"person": node})`.
- It copies the query into its own folder and adds a `VALUES` clause for the parameters.

SPARQL ignores a binding whose name does not occur in the query, so a misnamed parameter returns the unfiltered rows without an error. `tests/check_questions.py` therefore checks that every parameter it binds is declared in the header and occurs in the query, and that a bound run returns other rows than the unbound one. A case that binds parameters applies the same two checks. Question 19 matches the classes of the model through `rdfs:subClassOf`, so the queried graph must contain `core.ttl`.
