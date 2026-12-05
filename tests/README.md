# tests

Three checks of model version 0.5 run from a fresh checkout. They need `rdflib` and `pyshacl`, which each script also declares as inline metadata. The first two are the data test and the query test of the SAMOD cycle described in `schema/method.md`, and the first also holds its model test. They take minutes, and copies of one script are not run in parallel.

- `check_example.py` validates the worked example against the shapes with inference `none` and the schema files in the data graph. It then applies planted errors, each to a fresh copy of the example, and counts one as caught only if the shape named for it reports a violation whose focus node is the node the entry names. A second group applies correct variations and requires each to conform. Several entries of both groups come from an independent review of draft 0.4, which found wrong datasets that passed and correct ones that were rejected.
- `check_questions.py` runs the competency questions of `schema/requirements.md` as SPARQL queries over the worked example and compares each answer with the expected rows.
- `check_context.py` converts the worked example to JSON-LD compacted with `schema/findbuch.context.jsonld`, parses it back and requires a graph isomorphic to the example. It also requires that no key or type of the output still names a class or property of the Findbuch namespaces by IRI and that every class and property the schema files declare has a term.

    python -X utf8 tests/check_example.py
    python -X utf8 tests/check_questions.py
    python -X utf8 tests/check_context.py

Each script exits with 0 only if all its checks pass and prints its counts. The model is not checked with a reasoner, since it is an application profile for exchanging and mapping data and carries no logical axioms a reasoner could test. The checks show that the shapes behave as intended on invented data. They do not show that the model fits real sources, which no person with subject knowledge has yet judged.

## Errors the shapes leave uncaught

Some wrong data from the review stay uncaught on purpose, since `schema/method.md` leaves them to the procedure and to people.

- A derived claim whose wording does not occur in its record, such as "54 Schreiben" read from a record that says "53 Schreiben".
- A place of evidence whose locator does not lead to the entry.
- A node typed as a person that is in truth an LLM session but carries nothing of an agent.

Others are no errors under the definitions of draft 0.5.

- A claim that stands confirmed in a snapshot while the deciding decision belongs only to a later snapshot. The status is the current status, and the earlier one follows from the dated decisions.
- An LLM agent that marks its own reconciliation with one candidate as decided. The flag no longer exists, and a reconciliation with one candidate is a proposed match until a person decides.

Two further cases from the review are wrong and stay uncaught, because no decision about them has been taken.

- A statement the survey concluded that gives as control of its link an authority identifier given by the source.
- Two records that persons confirmed both as one item and as one text on different carriers.
