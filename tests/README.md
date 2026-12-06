# tests

The checks of the template run from a fresh checkout. They need `rdflib` and, for two of them, `pyshacl`, which each script declares as inline metadata. Each exits with 0 only if all its checks pass and prints its counts. Run them one at a time, since the example check takes minutes.

    python -X utf8 tests/check_example.py
    python -X utf8 tests/check_questions.py
    python -X utf8 tests/check_context.py
    python -X utf8 tests/check_snippets.py
    python -X utf8 tests/check_definitions.py
    python -X utf8 tests/check_links.py

## What each check does

- `check_example.py` holds the model test and the data test of the SAMOD cycle in [knowledge/model-method.md](../knowledge/model-method.md). It validates the fixture against the shapes with inference none and the model file in the data graph. It then applies planted errors, each to a fresh copy of the fixture, and counts one as caught only if the shape named for it reports a violation whose focus node is the node the entry names. A second group applies correct variations and requires each to conform. Last, every class and property of the model must be used by the fixture or by a variation, where an abstract class counts as used through its subclasses. Several entries of both groups come from an independent review of draft 0.4, which found wrong datasets that passed and correct ones that were rejected.
- `check_questions.py` is the query test. It runs the competency questions of [knowledge/specification.md](../knowledge/specification.md) as SPARQL queries over the fixture and compares each answer with the expected rows. It also requires every class and property to be named in a query or in a user story.
- `check_context.py` converts the fixture to JSON-LD compacted with `model/findbuch.context.jsonld`, parses it back and requires a graph isomorphic to the fixture. It also requires that no key or type of the output still names a class or property of the Findbuch namespace by IRI and that every class and property the model file declares has a term.
- `check_snippets.py` and `check_definitions.py` keep the model documents in step with the model files, as the next section describes.
- `check_links.py` resolves every relative link and anchor in the Markdown files of the repository.

The model is not checked with a reasoner, since it is an application profile for exchanging and mapping data and carries no logical axioms beyond its subclass and sub-property relations. The checks show that the shapes behave as intended on invented data. They do not show that the model fits real sources, which no person with subject knowledge has yet judged.

## Snippets and definitions

Every fenced block marked `turtle` or `json-ld` in `knowledge/model*.md`, `knowledge/procedure/case-files.md` and `README.md` is a snippet. A Turtle snippet may use the prefixes that [knowledge/model.md](../knowledge/model.md#how-the-model-is-built) lists without declaring them, and the check puts them in front of it. A JSON-LD snippet names the shared context by the path `../model/findbuch.context.jsonld`, which is right for a file in `register/` because a context path resolves against the address of the file that names it, and the check replaces this reference by the content of the file wherever the snippet stands. The snippet declares the case prefix in a context of its own. A snippet that cannot stand alone names the fixture nodes it rests on in a comment on the line directly above its fence.

    <!-- fixture: ex:catalogue ex:agent -->

The check builds a graph from the model file, the case value lists of the fixture (every concept and concept scheme under `ex:`) and the triples whose subject is a named fixture node, validates it with and without the snippet, and fails on every violation the snippet adds. Comparing with and without keeps the incomplete fixture nodes from counting. To show that it can fail, it then removes the producers of the snippet's nodes and requires a new violation.

`check_definitions.py` reads the model documents for term entries, a line that starts with a compact IRI in backticks followed by a blockquote, and for list items that start with the compact IRI of a value. Every class and every value list must have an entry whose blockquote equals its `skos:definition`, and every value a list item with its English label, its definition where it has one, and its scope notes. The scope notes of every class must appear in the documents word for word, and every property must be named in them. Every class and property must carry an English and a German label, a definition and `rdfs:isDefinedBy` naming the ontology, and every value list and value a German preferred label beside its English one. An entry that names nothing the model declares fails as well. The check also tests the naming rule of the model, so that no class, property, value list and value can share a name.

## The fixture

`fixtures/example.ttl` holds invented data for model version 0.8. No person, institution, identifier or number in it is real, and case agents do not read it. Its nine cases follow patterns met in the reference cases, and together they instantiate every class except the abstract claim and producer, use every value list, and use every property except `findbuch:rawAnswer`, which the correct variation "reading with a raw answer" exercises. Each place of evidence serves one entry. The data and the value lists of the invented case share the case namespace `ex:`, each case scheme names the core scheme it extends, and the case declares one field of its own, a former shelfmark. One snapshot node, one LLM agent, one rule program and one person stand for the producers, and every status follows from the decisions as the model defines it.

1. A catalogue describes an estate. The record keeps the entry text with title, date, extent and holder as worded, and beside it stand a stated quantity without precision, a counted quantity that differs from it, a dating and a connection of the role holder. The survey read the whole catalogue by a rule that says so, and its reach names the estate record and the single piece as the deepest level the catalogue describes.
2. A museum report describes a sent letter, and the catalogue holds its draft. A person rejected the agent's proposal that both describe the same thing, stating the question and giving an answer, and a link of the kind same text, with a working note, records that they carry one text. A digitised volume that contains the draft stands beside it as a representation.
3. The catalogue states that the letters were not handed over. A curriculum vitae is listed as a photocopy, and a letter as a later handwritten copy whose date the catalogue sets in square brackets, which a dating with precision inferred keeps. A newspaper clipping that the selection rule did not select stands as a considered record with a working note, an access statement and a dating that has only a latest date. The portal gave no result for a person, the image database was not checked for her, the index of works was not checked for forms at all, and the catalogue page of the curriculum vitae links no image, a gap about one record. A parish archive known only by its name stands as a placeholder source with a gap not checked and no reach.
4. An image database gives a miniature as fields without entry text, indexed under a controlled term, with a reach in a unit of the case and a gap not checked for the records the database did not serve. The reach in the index of works names its section through its place of evidence. A rule program produced the record, the connection and the reaches, and each names its rules, one of which a person confirmed and one of which a person doubted.
5. A register lists a work under a person without saying in what role, so the connection names three roles and is open. A reconciliation with two authority candidates is open too, and it rests on a reading in which the agent was asked which authority entries may denote the person.
6. The description of a dataset names a work about the person, and the survey concludes the connection from a name match. The connection rests on a reading that keeps the agent's question and answer. The survey also reconciles a person with an authority file without a record.
7. A letter is described in the catalogue, the edition and a portal. The portal record gives fields only, among them the former shelfmark, and a link of the kind part of places it under the estate the catalogue describes. The edition record names a further address and a postmark, which a dating refers to. A person confirmed one link of the kind same thing across the three records. The register of the edition gives an authority identifier, captured as a record, so the source asserts the reconciliation. Two digital representations stand beside the records. A second agent session checked two claims by reading them. Its reading of the stated quantity of the estate doubts it, and its reading of the confirmed link agrees, and neither changes a status.
8. The introduction of the edition describes the estate in words of its own, and a person confirmed, with a time of day, a link of the kind same thing with the catalogue record. The edition also states about 20 letters of one writer, a quantity with precision approximate that refers to a part of the holding.
9. The portal passes on the catalogue entry of the estate word for word, and a link of the kind copy records that the two are one entry and names the original.

## Errors the shapes leave uncaught

Some wrong data from the review stay uncaught on purpose, since [knowledge/model-method.md](../knowledge/model-method.md#limits-of-the-rules) leaves them to the procedure and to people.

- A derived claim whose quote does not occur in its record, such as "54 Schreiben" read from a record that says "53 Schreiben".
- A place of evidence whose locator does not lead to the entry.
- A node typed as a person that is in truth an LLM session but carries nothing of an agent.
- A reading whose answer is wrong, or a claim that does not follow from the readings it rests on.

Others are no errors under the definitions of draft 0.8.

- A claim that stood as proposal in an earlier graph and stands confirmed in a later one. Each graph describes one snapshot, and its statuses follow from the decisions that snapshot holds.
- An LLM agent that marks its own reconciliation with one candidate as decided. The flag no longer exists, and a reconciliation with one candidate is a proposed match until a person decides.
