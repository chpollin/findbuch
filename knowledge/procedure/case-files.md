---
title: Case files
project:
  name: Findbuch
  repository: findbuch-template
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-05
updated: 2026-12-06
language: en
version: "0.2.0"
generated-with: Claude Code (Claude Opus 5.5)
related: [overview, ../model, ../model-holdings, ../model-relations]
---
# Case files

This document says where a case writes, what each kind of entry holds and who writes it. The fields of every entry the model knows are those of its class in [model.md](../model.md), [model-holdings.md](../model-holdings.md) and [model-relations.md](../model-relations.md), and this document names only what the procedure adds.

## Where the case lives

```text
knowledge/case/              the knowledge of the case, created in the first session
knowledge/case/sources/      one profile per source, <source_id>.md
register/                    the working data, written by the survey and derive roles
register/case-lists.ttl      the case lists as SKOS, the only place their values are written
register/acquisitions/       downloaded exports, query responses and files of sources, <source_id>/ each
register/raw/                unparsed output of LLM readings, where it is kept as a file
snapshots/<snapshot_id>/     frozen states of register/, each with its manifest
checks/                      the case catalogue and the record of check runs
release/                     one grant per audience
scripts/                     the code of the case for selection, derivation, build and checks, with its tests
build/                       the graph and the views, regenerated from a snapshot and never edited
```

A case whose register holds restricted material or personal data of living persons keeps the repository private, or keeps `register/` and `snapshots/` outside it and records their path in `knowledge/case/data.md`. `build/` is not committed. The agent never reads `tests/fixtures/`, which holds the template's test data and no example to copy.

## Knowledge documents of the case

The agent creates these documents in the first session, with the sections listed, and fills them as the steps proceed. Each follows the convention summarised in [INDEX.md](../INDEX.md#convention), with `status: draft` until the researcher accepts it.

- `project.md`, the charter from [Scope](scope.md), with the sections Subject and purpose, Kind of case and extensions, Scope rule (the rule, the five tested entries with their places of evidence and results, the entries it leaves open, what is out of scope on purpose), Routes of custody, Levels, object kinds and counting units, Rights and restrictions, Persons and roles (by role, and which session takes which role), Acceptance (date and words of the researcher).
- `specification.md`, with the sections User stories and competency questions (each with a stable id such as US-01, and whether a question of the model's [specification](../specification.md) answers it), Decisions on scope and rules (dated, each with its decision), Patterns the model does not cover (as [Overview](overview.md#when-a-source-shows-a-pattern-the-model-does-not-cover) describes).
- `data.md`, with the sections Working format and location, Fixed numbers of the survey (how many statements of each profile are re-checked and how many entries read in full), Case lists (which lists the case supplies or extends, a link to `register/case-lists.ttl`, and the dated decisions that adopted values), Mapping to the model (for a table format), Base address, Snapshots (id, manifest checksum, date, reason, and the projections built from it with audience, grant version and output checksum).
- `sources/<source_id>.md`, one profile per source, with the sections [Sources](sources.md#profile-every-source) gives.
- `journal.md`, with `## Open` first and dated entries below, as the [convention](../INDEX.md#convention) prescribes. A place where the procedure did not fit the case is an entry of its own, so that the template can learn from it.

## Choosing the working format

The case chooses how the register is written and records the choice in `knowledge/case/data.md`. Tables, one file per kind of entry, are easy for people to read and correct, and need a mapping to the model and a build that converts them. JSON-LD files with the shared context `model/findbuch.context.jsonld` are in the terms of the model from the start and validate against the shapes directly, and are harder to review by hand. Text files of the register use UTF-8 and line feed as line ending, since the snapshot checksums depend on it.

## How a case declares its namespace

A case keeps its data and its own value lists in one namespace with a short prefix, and records prefix and address in `knowledge/case/data.md` under Base address. The Styrian case uses `styria:` and the Charlemagne case `charlemagne:`, each with an address of its own, and the template's tests use the invented `musterland:`. The vocabulary of the model keeps its prefix `findbuch:`, and a case never declares terms in it. A case list follows the naming rule of the model, a list is its stem followed by List and a value is the stem, a hyphen and its name, as in `musterland:objectKindList` and `musterland:objectKind-letter`.

The case lists are written once, as SKOS in `register/case-lists.ttl`, so that they are frozen with the register and the build reads them as they are. Each list and value has a label, every list a definition, every value whose label alone does not say what it means a definition too, and each value names one worked record with `skos:example`. `knowledge/case/data.md` describes the lists and links the file, and no other document repeats the values.

In Turtle the case declares its prefix at the head of every file, beside the prefix of the model. The snippet below adds an object kind as `register/case-lists.ttl` would, and a record that uses it as the built graph holds it. The register is written without `findbuch:inSnapshot`, and the build creates the snapshot node from the manifest checksum recorded in `knowledge/case/data.md` and adds `findbuch:inSnapshot` to every claim, reading and decision.

<!-- fixture: musterland:catalogue musterland:agent musterland:snap -->
```turtle
@prefix findbuch:   <https://example.org/findbuch/> .
@prefix musterland: <https://example.org/musterland/> .

musterland:objectKindList a skos:ConceptScheme ;
    findbuch:extends findbuch:objectKindList ;
    skos:prefLabel "Object kinds of the Musterland case"@en ;
    skos:definition "What kind of object a record of a Musterland source describes, as the source classifies it."@en .

musterland:objectKind-telegram a skos:Concept ;
    skos:inScheme musterland:objectKindList ;
    skos:prefLabel "telegram"@en ;
    skos:definition "A message sent by telegraph and delivered on a printed form."@en ;
    skos:example musterland:r-telegram .

musterland:p-telegram a findbuch:PlaceOfEvidence ;
    findbuch:inSource musterland:catalogue ;
    findbuch:locator "S. 11, Nr. 2/30" ;
    findbuch:readOn "2026-01-08"^^xsd:date .

musterland:r-telegram a findbuch:Record ;
    findbuch:inSource musterland:catalogue ;
    findbuch:objectKind musterland:objectKind-telegram ;
    findbuch:wording "2/30. Telegramm an Anna Beispiel, 1915" ;
    findbuch:evidence musterland:p-telegram ;
    findbuch:assertedBy findbuch:asserter-source ;
    findbuch:producedBy musterland:agent ;
    findbuch:status findbuch:status-proposal ;
    findbuch:inSnapshot musterland:snap .
```

In JSON-LD the case gives the shared context of the model and, after it, a context of its own that declares the case prefix. The path of the shared context is resolved against the address of the file that names it, so a file in `register/` names `../model/findbuch.context.jsonld` as below, and a build may write the content of the context in place of the reference so that its output stands alone. The shared context declares the prefixes `findbuch:`, `dcterms:`, `schema:`, `rdfs:`, `skos:` and `xsd:`, which local nodes and dates need, and it names every class and property of the model as a short term. It writes values of `readOn` as `xsd:date` and the values of list properties and of `searchedFor` as IRIs. The bounds of a dating and the date of a decision allow two datatypes each, so the context leaves them as they are written, and a case writes them as typed values with `@value` and `@type`. A plain string there fails the shapes, which is intended, since a plain string could be a year or a day. This is how a case delivers the same entry with its identifier and date as fields and a dating derived from the date.

<!-- fixture: musterland:catalogue musterland:agent musterland:snap -->
```json-ld
{
  "@context": ["../model/findbuch.context.jsonld", {"musterland": "https://example.org/musterland/"}],
  "@graph": [
    {"@id": "musterland:p-telegram", "@type": "PlaceOfEvidence", "inSource": "musterland:catalogue",
     "locator": "S. 11, Nr. 2/30", "readOn": "2026-01-08"},
    {"@id": "musterland:r-telegram", "@type": "Record", "inSource": "musterland:catalogue",
     "identifier": "2/30", "date": "1915", "wording": "2/30. Telegramm an Anna Beispiel, 1915",
     "evidence": "musterland:p-telegram", "assertedBy": "findbuch:asserter-source",
     "producedBy": "musterland:agent", "status": "findbuch:status-proposal", "inSnapshot": "musterland:snap"},
    {"@id": "musterland:d-telegram", "@type": "Dating", "ofRecord": "musterland:r-telegram",
     "fromField": "dcterms:date", "wording": "1915",
     "earliest": {"@value": "1915", "@type": "xsd:gYear"}, "latest": {"@value": "1915", "@type": "xsd:gYear"},
     "evidence": "musterland:p-telegram", "assertedBy": "findbuch:asserter-source",
     "producedBy": "musterland:agent", "status": "findbuch:status-proposal", "inSnapshot": "musterland:snap"}
  ]
}
```

`tests/check_snippets.py` validates both snippets against the shapes, as it does the snippets of the model documents.

## What each kind of entry holds

These rules hold for every entry, whatever the format.

- A missing value is left empty and means only that there is no value. Not checked and nothing found are empty results.
- Identifiers are local to the case and never reused. A source has a short slug, a record the slug of its source and a running number, and the other entries a prefix for their kind.
- Dates follow ISO 8601, and times are given in UTC. A day of reading or of a decision is the UTC day, as are the snapshot ids.
- The status is proposal, confirmed, doubted or rejected. Every entry an LLM agent writes is a proposal. A rule run writes confirmed only when every rule it applied is confirmed, and never for a statement whose link rests on a name match. Every other change of status is a decision of a person.

The entries of the model carry the fields of their class. The procedure adds the entries and fields below, and none of them goes into the graph. Each stays where it is named, and a table format lists the columns concerned as kept outside the graph in its mapping. Where the graph carries a trace of one, the entry says which term.

- Producer. The role of the session in the case (survey, derive, check, build or stranger), and for a rule run the rules it applied. Both stay in the producer entry of the register. In the graph each session is a producer node of its own, and the rules of a rule run appear on its claims as `findbuch:byRule`.
- Rule. Whether it selects records or produces claims, and the path of the code or the exact query that implements it. Both stay in the rule entry of the register and in the profile of the source, and the graph carries the rule as `findbuch:ruleText`.
- Record. An internal note of the survey, such as why a candidate was captured. It stays in the register, and since the shape of a record is closed no build can carry it into the graph or a release.
- Reach. The section of the source it covers, the request or file that yields the population, the input checksum, the probe state (misses found, none found, not checked) and, for none found, the second route and its size. They stay in the reach entry of the register and in the profile of the source.
- Probe finding. The reach, whether it is a miss or a false hit, the entry as the source identifies and labels it, the kind of reason from the case's list, the evidence, producer and status. It stays in the register and the profile of the source.
- Known item. The source, the entry as the source identifies and labels it, the result expected under the current selection rule, why it is known, producer and status. It stays in the register, and the graph carries only the counts `findbuch:knownItemsExpected` and `findbuch:knownItemsFound` on the reach.
- Data note. The entry it concerns, the observation, its evidence, who raised it and when, and the resolution with its date. It stays in the register.
- Manifest. Path, byte count and SHA-256 of every file of a snapshot. It stays in the snapshot folder, and the graph carries its checksum as `findbuch:manifestChecksum` of the snapshot node.
- Grant. What it admits (a record, a field or a kind of claim), the purposes it may serve (display, search, facets, statistics), the decision that granted it and a note on what it leaves out. It stays in `release/`.
- Case catalogue entry. The user story, the competency question with its concrete parameter, the expected record or claim ids, the expected answer in words, the places of evidence that support it, who set the expectation, and status. It stays in `checks/`.
- Check run. Its time and kind (verification, agentic review, scholarly validation, stranger use), the case catalogue entry it checks, the snapshot and build checksums it ran on, its result (pass, fail, blocked, not run), the ids missing, additional and duplicate against the expected set, producer and note. It stays in `checks/`.

An entity, a local person, body, place or subject that statements and reconciliations point to, is an entry of the model and goes into the graph, typed with a class of schema.org or as `skos:Concept`, with a label and no facts about it, as [model.md](../model.md#local-nodes) describes.

## Who writes what

Each kind of entry has exactly one role that writes it. The other roles read it and send corrections as data notes, and the owning role resolves them.

- Each session writes its own producer entry before anything else and changes no other. The role that records a person's first decision adds the person, and the role that runs a rule adds the rule run and the rule.
- The survey role writes records, places of evidence, empty results, reaches, probe findings and known items, and the researcher adopts known items one by one.
- The derive role writes the derived claims, readings and entities.
- The survey role writes `register/case-lists.ttl`, the derive role sends a value it needs as a data note, and the researcher adopts each value.
- The check role writes data notes, the case catalogue and the check runs.
- The build role writes snapshots, manifests, the build and the grant proposals, which the researcher accepts entry by entry.
- Any role records a decision, and only in the words of the person who took it.
