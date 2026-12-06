---
title: Survey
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
version: "0.1.0"
generated-with: Claude Code (Claude Opus 5.5)
related: [overview, case-files, sources, derive, ../model]
---
# Survey

The agent of the survey role writes the captured layer, one record per metadata entry as the source gives it, with its place of evidence, producer and status. It interprets nothing, and everything read out of a record belongs to [Derive](derive.md). What a record holds is described in [model.md](../model.md#a-record-as-the-source-gives-it).

## Register yourself as producer

Before the first record, write your producer entry with the exact identifier of the LLM the harness reports, the checksum of the brief you started from and the session role survey. In the graph this becomes an LLM agent with `findbuch:llmName` and the checksum of the brief, shared by every session that works on the same LLM and brief. The checksum is the SHA-256 of the brief as the session received it, encoded as UTF-8 with line feeds, and the brief itself is kept in `register/raw/<producer_id>/brief.txt`. Every entry you write names this producer and has the status proposal, and you never set another status.

## Copy the entry as the source gives it

A record keeps the entry text unchanged, so that every later reading can be checked against it.

1. Copy the full text of the entry into the quote, without correcting, abbreviating or translating. A source that gives fields and no running entry text, as a database does, gives a record without a quote.
2. Copy the fields the entry has (title, description, identifier, extent, date, holder) each unchanged, and leave out a field the entry lacks. "ca. 120 Bl." stays as it stands, and its number is left to Derive. Where a printed entry has no field labels, splitting it into fields is already a reading. Keep the quote whole, and either leave the fields empty or let the record name with `findbuch:basedOn` the reading of the agent or rule program that split it. Where the holder stands only on the title page and holds for all entries, copy it into the holder text of every record and give the title page as a second place of evidence, since the graph keeps no holder on the source and a search by holder text would otherwise miss these records.
3. Place a record within another only where its source places the entry under that entry, and never because a group name looks like a heading. The other record may lie in another source, as a portal entry may belong under the holding a finding aid describes, and the record's own place of evidence stays in its own source.
4. Give the level as the source gives it and never more depth than the source gives. A remark that a holding contains correspondence describes the holding, and only a description of a single letter describes a single letter.
5. Give the object kind only where the source classifies the entry itself. A note that a letter was sent by fax describes a letter, and the fax stays a word in the description. An access statement of the entry is copied in its words into `dcterms:accessRights`, and a further field the source gives goes into a sub-property of `findbuch:field` the case declares.
6. Mark an entry the selection rule selected as selected. Capture an entry the rule did not select, and which may belong, as considered, with the reason in its working note, `skos:editorialNote`.

The check role compares a sample of records field by field with the place of evidence. A field that differs from the source, or a level beyond what the place shows, is an error.

## Record the exact place of evidence

A reference to a source as a whole cannot be checked without reading it all again, and an online finding aid changes.

1. Give the source and the entry's stable address where there is one.
2. Give the locator, such as section, page, folio, anchor, record number or field, and keep the printed page and the page of the file apart where they differ.
3. Give the day of reading, and the checksum of the file where you read from a downloaded file.
4. Where a source cannot be reached, record the last place reached and a gap for the rest.

Opening the address and reading the source are separate checks, and every report of the check role says which it did.

## Account for every position of a section

A section that is partly captured looks complete to every later reader. In the regional reference case the heading of a list of estates stated one total and the list held one title more, and a short name in the list corresponded to two estates elsewhere.

1. Before starting a section, write a reach with the section, its unit and the cut-off date, and the record of the section as `findbuch:ofRecord` where the section has one.
2. Go through the section position by position. Each position becomes a record, is matched to an existing record of the same source, is listed by its locator in the reach entry of the register as left out, with the scope or selection rule that excludes it, or gets a data note with the reason it stays open.
3. Your own count of positions is the number of entries in the source of the reach, and the records the rule selected are its entries taken. An entry captured as considered is never counted as taken, and the positions taken, considered, matched, left out and open add up to the entries in the source. The deepest level the section describes is the deepest level of the reach. The count the source states stays in the extent or quote of its record and becomes a quantity in Derive.
4. For a source closed to you after some position, record the last position reached and a gap not checked for the rest, which names the rest by `findbuch:refersTo`.

## By kind of case

In a regional or material-bound case the survey goes institution by institution and holding by holding. It captures the entry of each holding and, where the finding aid goes deeper, the entries of parts, files and single pieces, each placed within its parent. The accounting of sections is the main check of completeness, and an institution whose finding aids were not looked at stays a gap not checked.

In a person- or subject-bound case the survey runs the selection rule of each source and captures every selected entry and the candidates the probe brought up. The holder is copied as each source words it at its own date, so a dealer's catalogue gives the dealer and a biography that quotes a lost letter gives what it says about the whereabouts, possibly nothing. Material known only from such secondary sources is captured from the secondary source, and its relation to other records is left to Derive.

## Corrections go back to the survey

A correction made downstream in the graph or a view is lost at the next build and leaves the register and its derivatives disagreeing. A later role that finds an error in a record writes a data note, the survey role corrects the record and records the resolution, and the next snapshot carries the correction into graph, release and views.

## Show the first records

After the first source, the agent puts five records before the researcher, each beside its place of evidence opened in the source, and says which fields it left empty and why. The researcher judges whether the capture is faithful, and what the researcher finds wrong goes into the case journal and changes how the survey continues. The data notes the survey could not resolve from the sources go before the researcher as well.
