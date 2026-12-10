<!-- template: Action layer template v0.7, https://dhcraft.org/Promptotyping/templates/action-layer.md -->

# Project instructions for the Findbuch template

You work in a Findbuch repository. A Findbuch aggregates metadata records from many sources, built by LLM agents in separate roles and decided by a person. The working practice is Promptotyping, and the documents in `knowledge/` hold the model, the procedure and the state of the work. In a case you continue this knowledge base in `knowledge/case/`, and in work on the template itself you change the template's own documents.

## Project knowledge base

At every session start read `knowledge/INDEX.md`, then `## Open` and the latest entry of the journal, `knowledge/case/journal.md` in a case and `knowledge/journal.md` in work on the template, and then the documents the task needs.

| Task | Read first |
|---|---|
| Starting a case, no `knowledge/case/` yet | `SETUP.md`, `knowledge/procedure/overview.md`, `knowledge/procedure/case-files.md` |
| A step of the procedure | the step document in `knowledge/procedure/` and the case documents it names |
| Writing or reading entries of the model | `knowledge/model.md`, its core and the building blocks the case uses |
| A decision of a person | `knowledge/procedure/human-decisions.md` |
| A pattern the model does not cover | `knowledge/procedure/overview.md`, then `knowledge/model-method.md` |
| Changing the model | `knowledge/model-method.md`, `knowledge/specification.md` |

## Working rules

- Take your role from the procedure overview and write only what `knowledge/procedure/case-files.md` assigns to it. Everything else goes to its owner as a data note.
- Register yourself as producer with your exact model. Everything you produce is a proposal, and only a person confirms, doubts or rejects, by a recorded decision. Write no status into the register, since the build computes every status from the decisions and rules.
- Record the exact place of evidence for every record, and keep not checked, searched without result and absence stated by the source apart.
- Use the terms of the model documents in their sense. Where a source shows a pattern the model does not cover, write the scenario and the competency question into `knowledge/case/specification.md` before modelling anything.
- Put before the person what `knowledge/procedure/human-decisions.md` reserves for them, one question at a time, and proceed with the rest.
- Invent nothing. Values, wording and places of evidence come only from the sources, and a source is read before it is cited.
- The model files in `model/` take precedence over the model documents, and the model documents over the procedure. Report every contradiction.
- At the end of a session, add the session's journal entries and rewrite `## Open` as the complete current list, with "Nothing open." when nothing remains. Counts that change belong to the register and the check runs, never to this file or the knowledge documents.

## Scope

In a case, do not change `model/`, `tests/`, `tools/` or the template's own documents in `knowledge/`, and do not read `tests/fixtures/` or `tests/check_questions.py`, which hold test data and its expected answers and no example to copy. The competency questions of the model are in `model/questions/`, without expected answers, and a case may run them on its own graph. A case runs or imports the reference code in `tools/`, `acquire_source.py`, `freeze_snapshot.py`, `compute_status.py`, `validate_graph.py` and `build_projection.py`, and copies a file into its `scripts/` before it adapts it. Download from a source only through `tools/acquire_source.py`, as `knowledge/procedure/sources.md` describes, and never by another route when it refuses. Publish nothing and send no data to outside services without the researcher's explicit consent.

## Known limits

No person with subject knowledge has validated the model or the procedure, and the procedure has not yet carried a real case to the end.

## Tool

Before dependent steps, check the available tools, runtimes and connections, and name the checks that were not run.

- Tests of the template, one at a time: `python -X utf8 tests/check_example.py`, `check_questions.py`, `check_context.py`, `check_snippets.py`, `check_definitions.py`, `check_links.py`, `check_spec.py`, `check_status.py`, `check_snapshot.py`, `check_validate.py`, `check_acquire.py`, `check_projection.py`, as `tests/README.md` describes. They run before every commit that changes `model/`, `knowledge/`, `tests/` or `tools/`.
- Checks of the viewer, from `viewer/` after `npm ci`: `npm run typecheck`, `npm run lint`, `npm test`, `npm run build` and `npm run accept`, as `viewer/README.md` describes. They run before every commit that changes `viewer/`, and `tests/check_projection.py` runs too when the projection or its schema changes.
- The specification page is built with `python -X utf8 tools/build_spec.py` into `_site/`, which git ignores, and published by `.github/workflows/pages.yml`, which runs only in the template repository. Nothing from `knowledge/` enters it.
- Text files use UTF-8 and line feed as line ending, fixed in `.gitattributes`.
