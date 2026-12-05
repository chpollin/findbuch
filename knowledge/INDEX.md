---
title: Index
project:
  name: Findbuch
  repository: findbuch
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: stub
created: 2026-12-05
updated: 2026-12-05
language: en
---
# Index

The knowledge base of the case set up in this repository. An agent reads this file first to see whether a case has been started and where it stands, then `journal.md` for what is open.

## State of the case

No case has been started. [The first agent replaces this line with the subject of the case, its kind, the step reached and the latest snapshot.]

## Documents

- [project.md](project.md), the charter of the case from procedure/scope.md
- [specification.md](specification.md), the user stories, competency questions, decisions and scenarios of the case
- [data.md](data.md), the register, its mapping to the model, the case's own lists and the snapshots
- [sources/](sources/), one profile per source, from the template [sources/source-profile.md](sources/source-profile.md)
- [journal.md](journal.md), what is open and how the case reached its state

## Reading order

For orientation, `INDEX.md`, `journal.md` and `project.md`. For survey and derive, add `data.md` and the profiles of the sources concerned. For checks and release, add `specification.md`.

## Terms

The terms of the model are defined in [schema/glossary.md](../schema/glossary.md) and those of the procedure in [procedure/terms.md](../procedure/terms.md). Terms that only this case uses are defined in `data.md` with its own lists.
