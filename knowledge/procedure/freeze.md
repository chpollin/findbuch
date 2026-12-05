---
title: Freeze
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
# Freeze

The agent of the build role fixes a state of the register as a snapshot, so that every later step can prove from which data it was built and that nothing was lost or changed on the way. The register keeps changing while survey and derive run, and two people discussing a finding may otherwise look at different data without knowing it. The manifest format is given in [Formats](formats.md#manifest).

## Freeze a snapshot with a manifest

1. Copy `register/` into a new folder `snapshots/<snapshot_id>/` that is never changed afterwards.
2. Add the source acquisitions the register was read from, where the case downloaded them, such as exports, query responses or PDF files of finding aids.
3. Write `manifest.csv` with path, byte count and SHA-256 for every file. Hash text files with line feed as line ending. The repository fixes this in `.gitattributes`, so that a fresh clone gives the same checksums.
4. Compute the SHA-256 of `manifest.csv` and add it with the snapshot id, the date and the reason for freezing to the list of snapshots in `knowledge/data.md`. The checksum travels separately from the snapshot, because whoever can alter the snapshot can alter a checksum stored beside it.

The two kinds of case freeze different inputs. A person- or subject-bound case usually selects by queries and freezes the responses, so that a selection can be run again on the same input. A regional case usually reads finding aids page by page online, and the place of evidence with its read date stands in for an acquisition, unless the finding aid is a file whose rights allow keeping a copy.

## Verify the snapshot at the start of every step

Every step that reads a snapshot takes the manifest checksum as an explicit input from `knowledge/data.md` and never from the snapshot folder.

1. Compare the checksum with `manifest.csv` and stop on a difference.
2. Verify every listed file against its byte count and checksum and stop on a difference.
3. Reject a path that resolves outside the snapshot folder and a file listed twice. Report a file in the folder that the manifest does not list.

A test alters one byte of a listed file, adds a duplicate entry and adds a path outside the snapshot, and each must make the step stop.

## Write derived files safely

1. Write every output first into a temporary folder next to its target and move it into place only after its own check has passed, so that an interrupted run leaves no file that looks finished.
2. If the target exists, compare it byte by byte with the new result and stop when they differ.
3. Keep derived files that hold restricted material outside any versioned or synchronised folder, as [Formats](formats.md#layout-of-a-case) describes.

## What the person decides

The researcher decides which snapshot is the basis of a release, by naming its manifest checksum, and approves every change of a pinned checksum, since it means that an input changed.

## Limits

A snapshot proves which data a step read. Whether the data are right is the work of [Checks](checks.md).

## Result of this step

A snapshot exists with a manifest whose checksum is recorded in `knowledge/data.md`, and every later step reads it by that checksum.
