---
title: Survey
project:
  name: Findbuch
  repository: findbuch
method:
  name: Promptotyping
  url: https://dhcraft.org/Promptotyping/
status: draft
created: 2026-12-05
updated: 2026-12-05
language: en
---
# Survey

In the survey the agent of the survey role writes the captured layer. It reads the sources and writes one row of `register/records.csv` per metadata entry, as the source gives it, with its place of evidence, its producer and its status. It interprets nothing. Everything read out of a record belongs to [Derive](derive.md). The columns are given in [Formats](formats.md#records).

## Register yourself as producer

Before the first record, write your row to `register/producers.csv` with the kind `llm-agent`, the exact model identifier the harness reports, the checksum of the brief you started from and the session role `survey`. Every row you write names this `producer_id` and has the status `proposal`. Never set any other status.

## Copy the entry as the source gives it

A record keeps the entry text unchanged, so that every later reading can be checked against it.

1. Copy the full text of the entry into `wording`, without correcting, abbreviating or translating.
2. Copy the fields the entry has into `title`, `description`, `identifier`, `extent`, `date` and `holder`, each unchanged. Leave a column empty where the entry has no such field. Write "ca. 120 Bl." as it stands and leave its number to Derive.
3. Set `within` only where the same source places the entry under another entry, and never because a group name looks like a heading.
4. Set `level` as the source gives it. Never claim more depth than the source gives. A remark that a holding contains correspondence describes the holding, and only a description of a single letter describes a single letter.
5. Set `object_kind`, `transmission` and `access` only where the source classifies the entry itself. A note that a letter was sent by fax describes a letter, and the fax stays a word in `description`.
6. Set `selection` to `selected` when the selection rule selected the entry, and to `candidate` when you capture an entry the rule did not select because it may belong, and give the reason in `note`.

The check role compares a sample of records field by field with the place of evidence. A record whose fields differ from the source, or whose level exceeds what the place shows, is an error.

## Record the exact place of evidence

A reference to a source as a whole cannot be checked without reading it all again, and an online finding aid changes.

1. Give the source by `source_id` and the entry by its stable `address` where there is one.
2. Give the `locator`, such as section, page, folio, anchor, record number or field. Keep the printed page and the page of the PDF file apart where they differ.
3. Give `read_on`, and `file_checksum` where you read from a downloaded file.
4. Where a source cannot be reached, record the last place you reached and an empty result for the rest.

Opening the address and reading the source are separate checks, and every report of the check role says which of the two it did.

## Account for every position of a section

A section that is partly captured looks complete to every later reader. In the regional reference case the heading of a list of estates stated one total and the list held one title more, and a short name in the list corresponded to two estates elsewhere.

1. Before starting a section, write a reach row with the `section`, its counting unit and the cut-off date as `read_on`.
2. Go through the section position by position. Each position becomes a record, is matched to an existing record of the same source, or gets a data note with the reason it stays open.
3. Keep the count the source states and your own count apart. Your own count of positions is the `population` of the reach row and the records captured are `selected`. The count the source states stays in the wording of its record and becomes a quantity in Derive.
4. For a source closed to you after some position, record the last position reached and an empty result `not-checked` for the remainder.

## How the survey differs by kind of case

In a regional or material-bound case the survey goes institution by institution and holding by holding. It captures the entry of each holding, and where the finding aid goes deeper, the entries of parts, units and single pieces with `within` pointing upwards. The section accounting above is the main check of completeness. An institution whose finding aids were not looked at stays an empty result `not-checked`.

In a person- or subject-bound case the survey runs the selection rule of each source and captures every selected entry, plus the candidates the probe brought up. The holder is copied as each source words it at its own date, so a dealer's catalogue gives the dealer, an edition gives the holder it names, and a biography that quotes a lost letter gives what it says about the whereabouts, possibly nothing. Material known only from such secondary sources is captured from the secondary source with its place of evidence, and its relation to other records is left to Derive.

## Let one role write the captured layer

Only the survey role writes `records.csv`, `empty-results.csv`, `reach.csv`, `probe.csv` and `known-items.csv`. A correction made downstream in the graph or a view is lost at the next build and leaves the register and its derivatives disagreeing.

1. A later role that finds an error writes a data note with the record, the observation and its evidence.
2. The survey role corrects the record, records the resolution in the note, and the next snapshot carries the correction.
3. Graph, release and views are rebuilt from that snapshot.

## Show the first records

After the first source, the agent puts five records before the researcher, each beside its place of evidence opened in the source, and says which fields it left empty and why. The researcher judges whether the capture is faithful. Whatever the researcher finds wrong goes to the journal and changes how the survey continues.

## Result of this step

`register/records.csv` holds the captured records with wording, fields as worded, level, selection state, place of evidence, read date, producer and status `proposal`. Every surveyed section is accounted for in its reach row. Empty results are recorded. The data notes the survey could not resolve from the sources, and the five sample records, are before the researcher.
