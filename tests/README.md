# tests

Two checks of model version 0.4 run from a fresh checkout. They need `rdflib` and `pyshacl`, which each script also declares as inline metadata.

- `check_example.py` validates the worked example against the shapes with inference `none` and the schema files in the data graph. It then applies planted errors, each to a fresh copy of the example, and counts one as caught only if the shape named for it reports a violation. A second group applies correct variations that version 0.3 rejected, such as a decimal quantity or rights given as text, and requires each to conform.
- `check_questions.py` runs the competency questions of `schema/requirements.md` as SPARQL queries over the worked example and compares each answer with the expected rows.

    python tests/check_example.py
    python tests/check_questions.py

Each script exits with 0 only if all its checks pass. The model is not checked with a reasoner, since it is an application profile for exchanging and mapping data and carries no logical axioms a reasoner could test. The checks show that the shapes behave as intended on invented data. They do not show that the model fits real sources, which no person with subject knowledge has yet judged.
