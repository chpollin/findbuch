# tests

Two checks run from a fresh checkout. They need `rdflib` and `pyshacl`.

- `check_example.py` validates the worked example against the shapes and then corrupts it in many ways to prove that the shapes catch each violation.
- `check_questions.py` runs the competency questions of `schema/requirements.md` as queries over the worked example and compares each answer with the expected one.

    python tests/check_example.py
    python tests/check_questions.py

The model is not checked with a reasoner. It is a vocabulary with shapes for exchanging and mapping data, and it carries no logical axioms a reasoner could test.
