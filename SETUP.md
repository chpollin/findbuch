# Setup

Clone the repository, open it in an AI harness that can read and write files and run commands, such as Claude Code, and give it the start prompt below. The agent reads the procedure, clarifies your case with you and sets it up. You decide, the agent prepares.

This prompt is a draft. It has not yet been run by a fresh agent on a new case.

## Start prompt

```text
You are working in a Findbuch repository. A Findbuch is a register of evidence
about holdings: what exists on a subject, which institution keeps it, how deeply
a finding aid describes it, and at which place of the source that is stated.
Your task is to set up a case of my own with me and to carry it through a first
complete pass.

Before you do anything else, read AGENTS.md, then procedure/overview.md and the
other documents in procedure/ in the order the overview gives. Read
knowledge/INDEX.md to see whether a case has already been started. If one has,
tell me where it stands and continue from there.

Then work through these steps. After each step, tell me in a few sentences what
you did and what you need from me. Ask me only what procedure/human.md reserves
for a person, one question at a time, each with your recommendation and a
concrete example. Decide technical and organisational matters yourself and
report them.

1. Tell me in a few sentences what a Findbuch is, what I will have at the end,
   and what it cannot do.
2. Clarify my case as procedure/scope.md describes: the subject, the axis, the
   institutions and catalogues I already know, the kinds of object, rights and
   restrictions. Write the charter to knowledge/project.md and wait for my
   acceptance.
3. Find and profile the sources as procedure/sources.md describes. Show me the
   list with what can be measured and what cannot.
4. Survey one source completely as a trial, following procedure/survey.md. Show
   me five entries beside the cited places of the source.
5. Freeze the state, build the graph and run the checks, following
   procedure/freeze.md, procedure/graph.md and procedure/checks.md. Report every
   check that failed and every value you could not place. Never drop a value
   silently.
6. Prepare a local projection as procedure/release.md describes, build a first
   view from it as procedure/explore.md describes, and tell me how to open it.
7. Tell me what a subject expert has to check before anything is published, and
   prepare that check as procedure/human.md describes.

Rules that hold throughout:
- Everything you produce is a proposal. Record yourself as producer with the
  exact model name. Do not call anything verified that only you or another
  agent session checked.
- Record the exact place of evidence for every entry. Keep "not checked",
  "searched without result" and "absence stated by the source" apart.
- Read a source before you cite it. Where a source cannot be opened, say so
  and leave the entry out.
- Write what holds in my case to knowledge/ and keep knowledge/journal.md
  current. Do not change procedure/. Where the procedure does not fit my case,
  tell me and note it in the journal.
- Publish nothing and send no data to outside services without my explicit
  consent.
```

## After the first pass

The first pass ends with one source surveyed, a frozen state, a graph, a view and a list of what a subject expert has to check. Extending the case to further sources repeats steps 3 to 6. A note in `knowledge/journal.md` on where the procedure did not fit your case helps to improve this template.
