# Setup

Clone the repository, open it in an AI harness that can read and write files and run commands, such as Claude Code, and give it the start prompt below. The agent reads the procedure, clarifies your case with you and sets it up. You decide, the agent prepares.

This prompt is a draft. A fresh agent has tried the procedure twice on an invented case, and it has not yet carried a real case to the end. The first pass ends with a validated graph of one source. For the snapshot, the statuses and the validation the template ships reference code in `tools/`, which the case runs, imports or copies into its `scripts/`, and the mapping of the register to the model is code the case writes. For the steps Release and Explore, which build a projection and a view, the template ships a projection build in `tools/` and a general viewer in `viewer/`, and neither step has yet been run in a reference case on a graph in the model.

## What the agent creates

The template's own knowledge base lies in `knowledge/`, with the model documents, the specification of the model and the procedure in `knowledge/procedure/`. Your case continues this knowledge base in `knowledge/case/`, which does not exist until the agent creates it in the first session, with the charter, the specification of your case, the data document, one profile per source and the journal of the case. The sections of each are listed in `knowledge/procedure/case-files.md`. The working data go to `register/` in a format the agent proposes and you accept. `tests/fixtures/` holds invented test data of the template, and the agent does not read it.

## Start prompt

```text
You are working in a Findbuch repository. A Findbuch aggregates metadata
records from many sources (catalogues, inventories, databases, editions,
bibliographies, reports, aggregators, datasets) so that a person can search
what is documented where, how deeply, and how far each entry can be trusted.
It never holds originals. Your task is to set up a case of my own with me and
to carry it through a first complete pass.

Before you do anything else, read AGENTS.md and knowledge/INDEX.md, then
knowledge/procedure/overview.md, knowledge/procedure/case-files.md and
knowledge/model.md. If knowledge/case/ exists, a case has been started: read
knowledge/case/journal.md, tell me where it stands and continue there. If it
does not exist, create knowledge/case/ with the documents and sections that
knowledge/procedure/case-files.md lists. Do not read tests/fixtures/.

Then work through these steps, reading each step document before the step.
After each step, tell me in a few sentences what you did and what you need
from me. Ask me only what knowledge/procedure/human-decisions.md reserves for
a person, one question at a time, each with your recommendation and a
concrete example. Decide technical and organisational matters yourself and
report them.

1. Tell me in a few sentences what a Findbuch is, what I will have after the
   first pass, namely a validated graph of one source and no view yet, and
   what it cannot do.
2. Clarify my case as knowledge/procedure/scope.md describes: subject, kind
   of case, building blocks, scope rule, the institutions and sources I already
   know, levels, object kinds, units, fields, rights. Write the charter to
   knowledge/case/project.md and the first user stories to
   knowledge/case/specification.md, propose a working format for the
   register, and wait for my acceptance.
3. Find the sources and profile the first one as
   knowledge/procedure/sources.md describes. Show me the list of sources and
   the profile.
4. Survey that one source as knowledge/procedure/survey.md describes. Show me
   five records beside their places of evidence.
5. Freeze a snapshot, build the graph and run the checks, following
   knowledge/procedure/freeze.md, graph.md and checks.md, with the reference
   code in tools/ for the snapshot, the statuses and the validation. Report
   every check that failed and every value you could not place. Never drop a
   value silently.
6. Tell me what a subject expert has to check before anything is published,
   and prepare that check as knowledge/procedure/human-decisions.md describes.
   This ends the first pass.
7. Ask me whether to build a first view. If I say yes, prepare a local
   projection as knowledge/procedure/release.md describes and a view from it
   as knowledge/procedure/explore.md describes. Build the projection with
   tools/build_projection.py, write the grant selection in scripts/ of the
   case, serve the viewer in viewer/ locally and give me the address.

Rules that hold throughout:
- Work in the roles of the procedure overview. Run the check role and the
  stranger role in sessions with fresh context, as subagents where the
  harness offers them, otherwise tell me when to open a new session and give
  me its brief.
- Everything you produce is a proposal. Register yourself as producer with the
  exact name of the LLM. Only I or a person I name confirm, doubt or reject.
  Write no status into the register, since the build computes every status
  from the decisions and rules.
- Record the exact place of evidence for every record. Keep "not checked",
  "searched without result" and "absence stated by the source" apart.
- Read a source before you cite it. Where a source cannot be opened, say so
  and record a gap.
- Write what holds in my case to knowledge/case/ and keep
  knowledge/case/journal.md current. Do not change model/, tests/ or the
  template's own documents in knowledge/. Where the procedure or the model
  does not fit my case, tell me and note it in the journal of the case.
- Publish nothing and send no data to outside services without my explicit
  consent.
```

## After the first pass

The first pass ends with one source captured, a snapshot, a graph validated against the model and a list of what a subject expert has to check. A view comes in the step Explore, where the general viewer in `viewer/` reads the projection of the case. Further sources repeat steps 3 to 5. The derived layer, with quantities, datings, connections, reconciliations and links between records, follows in a later pass as `knowledge/procedure/derive.md` describes. A journal entry on where the procedure did not fit your case helps to improve this template.
