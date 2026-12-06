---
title: Freeze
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
version: "0.1.1"
generated-with: Claude Code (Claude Opus 5.5)
related: [overview, case-files, graph]
---
# Freeze

The agent of the build role fixes a state of the register as a snapshot, so that every later step can prove from which data it was built and that nothing was lost or changed on the way. The register keeps changing while survey and derive run, and two people discussing a finding may otherwise look at different data without knowing it.

## Freeze a snapshot with a manifest

1. Copy `register/` into a new folder `snapshots/<snapshot_id>/`, named by the UTC time of freezing to the second such as `2026-12-05T103015Z`, so that two snapshots frozen in the same minute get different names, and never change it afterwards. The time in the name is the time the build writes as `dcterms:created` of the snapshot, as an `xsd:dateTime` with Z, and no decision in the register may be dated later.
2. Check that the source acquisitions the register was read from, such as exports, query responses or files of finding aids, are in the copy. From the moment of download they lie in `register/acquisitions/<source_id>/`, so the copy of the register includes them.
3. Write the manifest with path, byte count and SHA-256 of every file. Hash text files with line feed as line ending, which `.gitattributes` fixes, so that a fresh clone gives the same checksums.
4. Record the SHA-256 of the manifest with the snapshot id, the date and the reason for freezing in the list of snapshots in `knowledge/case/data.md`. The checksum travels apart from the snapshot, because whoever can alter the snapshot can alter a checksum stored beside it. The register is written without a snapshot node, and the build adds one to the graph with this checksum and the time of freezing, as [Graph](graph.md#build-and-validate) describes.

`python -X utf8 tools/freeze_snapshot.py freeze register snapshots` carries out steps 1 and 3, names the folder by the UTC time, writes the manifest as `manifest.json` in the snapshot folder and prints its checksum for step 4. A case runs it, imports it or copies it into its `scripts/`.

A person- or subject-bound case usually selects by queries and freezes the responses, so that a selection can be run again on the same input. A regional case usually reads finding aids page by page online, and the place of evidence with its day of reading stands in for an acquisition, unless the finding aid is a file whose rights allow keeping a copy.

## Verify the snapshot at the start of every step

Every step that reads a snapshot takes the manifest checksum from `knowledge/case/data.md`, never from the snapshot folder.

1. Compare the checksum with the manifest and stop on a difference.
2. Verify every listed file against its byte count and checksum and stop on a difference.
3. Reject a path that resolves outside the snapshot folder and a file listed twice, and report a file in the folder that the manifest does not list.

A test alters one byte of a listed file, adds a duplicate entry and adds a path outside the snapshot, and each must make the step stop. `tools/freeze_snapshot.py verify` refuses each of these and also a missing file, and `node` verifies the snapshot before it writes the snapshot node. `tests/check_snapshot.py` holds the tests on an invented register.

## Write derived files safely

1. Write every output into a temporary folder next to its target and move it into place only after its own check has passed, so that an interrupted run leaves no file that looks finished.
2. If the target exists, compare it byte by byte with the new result and stop when they differ.
3. Keep derived files that hold restricted material outside any versioned or synchronised folder, as [Case files](case-files.md#where-the-case-lives) describes.

The researcher decides which snapshot is the basis of a release, by naming its manifest checksum, and approves every change of a pinned checksum, since it means that an input changed. A snapshot proves which data a step read, and whether the data are right is the work of [Checks](checks.md).
