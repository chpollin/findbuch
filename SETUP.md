# Setup

Clone the repository, open it in an AI harness that can read and write files and run commands, such as Claude Code, and give it the start prompt below. The agent reads the procedure, clarifies your case with you and sets it up. You decide, the agent prepares.

This prompt is a draft. A fresh agent has tried the procedure once, and this version takes up its findings. It has not yet carried a real case to the end.

## Start prompt

```text
You are working in a Findbuch repository. A Findbuch aggregates metadata
records from many sources (catalogues, inventories, databases, editions,
bibliographies, reports, aggregators, datasets) so that a person can search
what is documented where, how deeply, and how far each entry can be trusted.
It never holds originals. Your task is to set up a case of my own with me and
to carry it through a first complete pass.

Before you do anything else, read AGENTS.md, then procedure/overview.md, then
procedure/formats.md and the step documents in the order the overview gives.
Read knowledge/INDEX.md and knowledge/journal.md to see whether a case has
already been started. If one has, tell me where it stands and continue there.

Then work through these steps. After each step, tell me in a few sentences
what you did and what you need from me. Ask me only what procedure/human.md
reserves for a person, one question at a time, each with your recommendation
and a concrete example. Decide technical and organisational matters yourself
and report them.

1. Tell me in a few sentences what a Findbuch is, what I will have after the
   first pass, and what it cannot do.
2. Clarify my case as procedure/scope.md describes: subject, kind of case,
   extensions, scope rule, the institutions and sources I already know,
   levels, object kinds, counting units, rights. Write the charter to
   knowledge/project.md and the first user stories to
   knowledge/specification.md, and wait for my acceptance.
3. Find the sources and profile the first one as procedure/sources.md
   describes. Show me the list of sources and the profile.
4. Survey that one source as procedure/survey.md describes. Show me five
   records beside their places of evidence.
5. Freeze a snapshot, build the graph and run the checks, following
   procedure/freeze.md, procedure/graph.md and procedure/checks.md. Report
   every check that failed and every value you could not place. Never drop a
   value silently.
6. Prepare a local projection as procedure/release.md describes, build a
   first view from it as procedure/explore.md describes, serve it locally and
   give me the address.
7. Tell me what a subject expert has to check before anything is published,
   and prepare that check as procedure/human.md describes.

Rules that hold throughout:
- Work in the roles of procedure/overview.md. Run the check role and the
  stranger role in sessions with fresh context, as subagents where the
  harness offers them, otherwise tell me when to open a new session and give
  me its brief.
- Everything you produce is a proposal. Register yourself as producer with the
  exact model name. Only I or a person I name confirm, doubt or reject.
- Record the exact place of evidence for every record. Keep "not checked",
  "searched without result" and "absence stated by the source" apart.
- Read a source before you cite it. Where a source cannot be opened, say so
  and record an empty result.
- Write the working data in the formats of procedure/formats.md, what holds in
  my case to knowledge/, and keep knowledge/journal.md current. Do not change
  procedure/ or schema/. Where the procedure or the model does not fit my
  case, tell me and note it in the journal.
- Publish nothing and send no data to outside services without my explicit
  consent.
```

## After the first pass

The first pass ends with one source captured, a snapshot, a graph, a local view and a list of what a subject expert has to check. Further sources repeat steps 3 to 6. The derived layer, with quantities, datings, statements, reconciliations and claims between records, follows in a later pass as `procedure/derive.md` describes. A journal entry on where the procedure did not fit your case helps to improve this template.
