# tests

Three checks of model version 0.4 run from a fresh checkout. They need `rdflib` and `pyshacl`, which each script also declares as inline metadata. The first two are the data test and the query test of the SAMOD cycle described in `schema/method.md`, and the first also holds its model test.

- `check_example.py` validates the worked example against the shapes with inference `none` and the schema files in the data graph. It then applies planted errors, each to a fresh copy of the example, and counts one as caught only if the shape named for it reports a violation. A second group applies correct variations that version 0.3 rejected, such as a decimal quantity or rights given as text, and requires each to conform.
- `check_questions.py` runs the competency questions of `schema/requirements.md` as SPARQL queries over the worked example and compares each answer with the expected rows.
- `check_context.py` converts the worked example to JSON-LD compacted with `schema/findbuch.context.jsonld`, parses it back and requires a graph isomorphic to the example. It also requires that no key or type of the output still names a class or property of the Findbuch namespaces by IRI and that every class and property the schema files declare has a term.

    python tests/check_example.py
    python tests/check_questions.py
    python tests/check_context.py

Each script exits with 0 only if all its checks pass. The model is not checked with a reasoner, since it is an application profile for exchanging and mapping data and carries no logical axioms a reasoner could test. The checks show that the shapes behave as intended on invented data. They do not show that the model fits real sources, which no person with subject knowledge has yet judged.
