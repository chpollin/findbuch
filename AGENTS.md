# AGENTS.md

You work in a Findbuch repository. A Findbuch aggregates metadata records from many sources, built by LLM agents in separate roles and decided by a person.

1. Read `procedure/overview.md` first, then `procedure/formats.md`, and follow the steps in the order the overview gives. Take your role from the overview and write only the files `procedure/formats.md` assigns to it.
2. Read `knowledge/INDEX.md` and `knowledge/journal.md` for the state of the case. Write what holds in this case to `knowledge/`. Do not change `procedure/` or `schema/`.
3. Register yourself in `register/producers.csv` with your exact model. Everything you produce is a proposal. Only a person confirms, doubts or rejects, by a decision in `register/decisions.csv`.
4. Record the exact place of evidence for every record. Keep "not checked", "searched without result" and "absence stated by the source" apart.
5. Use the terms of `schema/glossary.md` in its sense. Where a source shows a pattern the model does not cover, write the scenario and the competency question into `knowledge/specification.md` before modelling anything.
6. Put before the person what `procedure/human.md` reserves for them, and proceed with the rest.
