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

Freezing fixes a state of the register so that every later step, from the knowledge graph to the published interface, can prove from which exact data it was built and that nothing was lost or changed on the way.

The rules were drawn from the Styrian case, a register of letters and personal documents in the holdings of Graz and Styria.

## Start every processing step from a frozen state with a manifest

### Rule

Begin every processing step from an immutable state of the register that a manifest describes, with path, byte count and SHA-256 checksum for each file. Take the checksum of the manifest itself from a channel separate from the state. Reject paths outside the state and duplicate entries. Write derived private data atomically and outside any versioned or synchronised working tree, and accept an existing target only when it is byte-identical with the new result.

### Why the rule exists

The register keeps changing while the survey runs. A graph built from a state that changed during the build cannot be traced to any state, and two people discussing a finding may be looking at different data without knowing it. A manifest whose checksum travels with the state proves nothing, because whoever can alter the state can alter the manifest and its checksum together. A derived file inside a versioned or synchronised folder can be committed or uploaded by accident, and the private register would leave the survey system with it. A partly written file left by an interrupted run looks like a finished result.

### What the agent does

1. Copy the register files into a new folder that is not changed afterwards.
2. Write a manifest that lists each file with its relative path, byte count and SHA-256.
3. Compute the SHA-256 of the manifest and record it outside the state folder, for instance in the journal of the case or in the message that hands the state on.
4. At the start of every processing step, take the manifest checksum as an explicit input, compare it with the manifest, then verify every listed file against its byte count and checksum. Stop on any difference.
5. Reject a manifest entry whose path resolves outside the state folder and a file listed twice.
6. Write derived private data first to a temporary folder next to the target and rename it into place only after its own check has passed. Refuse a target inside a Git checkout or a synchronised folder.
7. If the target exists already, compare it byte by byte with the new result and stop when they differ.

### How compliance is checked

A test alters one byte of a listed file, adds a duplicate entry and adds an entry pointing outside the state, and each change must make the step stop. A second run of the step on the same state must leave an existing target untouched and succeed. The checksum of the manifest is supplied by the caller and is not read from the state folder.

### What the person decides

The person decides which frozen state is the basis for a release and records its manifest checksum as that decision.

### Limits

A file lying in the state folder without a manifest entry goes unnoticed, so an inventory of the folder against the manifest is a useful addition. A checksum file stored next to the manifest weakens the separate channel, because it can be changed together with the state. In the Styrian case the code refuses only targets inside a Git checkout, so a synchronised folder has to be excluded by the choice of location.

## Prove a conversion lossless by round trip

### Rule

Count a conversion of the register into another representation, such as a JSON-LD graph, as lossless only when a round trip from the target representation restores the source file byte for byte. Run the round trip through the standard processing of the target format and without network access.

### Why the rule exists

A conversion that silently drops a column, reorders rows, changes the type of a value or trims a leading zero from a shelfmark damages the evidence and stays invisible in the output. Comparing selected values misses what was not selected. Running the round trip through the standard processing of the format, JSON-LD expansion in the Styrian case, shows that the result survives the way other tools will read it, and the ban on network access keeps a remote context from changing what the graph means.

### What the agent does

1. Convert the frozen register so that the target keeps every sheet, column, row number and cell value in order, together with the checksums of the source file and the manifest.
2. Process the target with the standard algorithm of its format, with loading of external resources disabled.
3. Check that processing kept the number and identity of nodes and the cardinality of every property.
4. Rebuild the source tables from the processed result and serialise them in the form of the source file.
5. Compare the bytes with the source file. Stop on any difference.

### How compliance is checked

The round trip runs on every conversion. A test with a deliberately altered value in the target must fail it. A separate check confirms that every relation in the graph resolves to a node of the expected type and that every reference to a parent holding resolves.

### What the person decides

Nothing as a rule.

### Limits

The round trip proves that the target preserves the register. Whether the register is right, and whether the graph models the content semantically, are separate questions. A graph that keeps cells as literal values is lossless and still says little about persons, places or roles.

## Hash normalised bytes and verify inputs on every run

### Rule

Compute checksums of text inputs over normalised bytes with fixed line endings, and verify every input checksum against the files on every run.

### Why the rule exists

Version control and editors may convert line endings between operating systems. The same file then has different checksums on two machines, and a pinned input fails or, worse, gets re-pinned without anyone noticing a real change. A checksum recorded once and never compared again protects nothing.

### What the agent does

1. For text inputs kept under version control, replace carriage return and line feed with a single line feed before hashing.
2. Pin the expected checksum of each input in the build code or in a manifest.
3. At the start of every run, recompute the checksums and stop on any difference.

### How compliance is checked

The same build run on two machines with different line-ending settings accepts the same inputs. A test with an altered input must stop the run.

### What the person decides

The person approves a change of a pinned checksum, because it means the input has changed.

### Limits

Normalisation applies to text inputs that pass through version control. In the Styrian case the files of a frozen state are hashed as they lie on disk, since the state is copied once and never passes through version control.

## Count an artefact as checked only after a reproducible double build

### Rule

Count a built artefact as checked only when two independent builds from freshly copied and hashed sources, using the same hashed data state, give byte-identical results. Bind input and output checksums in a package manifest, and exclude unexpected files by an inventory check.

### Why the rule exists

A build that depends on leftovers in a working folder, on time or on the order of a directory listing gives a different artefact the next time, and a check made on one build says nothing about the next. A package without a manifest cannot show which data and which code produced it. A stray file in an output folder, such as an earlier version or a test file, is delivered along with the package.

### What the agent does

1. Pin the checksum of the data state the build reads.
2. Copy the source files of the build into a fresh temporary folder, hash them there and stop if a copy differs from its original.
3. Build the artefact from that copy. Repeat steps 2 and 3 in a second fresh folder.
4. Compare the two outputs byte by byte.
5. Write a package manifest that names the checksums of all inputs and all output files.
6. List every file in the output folder and stop on any file the manifest does not name.

### How compliance is checked

A record of the double build names the data checksum, the source checksums and both output checksums, and the two output checksums agree. The inventory check passes with an empty list of unexpected files.

### What the person decides

Nothing as a rule. Acceptance of the artefact follows in [Checks](checks.md) and [Release](release.md).

### Limits

A reproducible build proves that the artefact follows from its inputs. It says nothing about whether the artefact works or shows the right content. In the Styrian case the double build, the package manifest and the inventory check sit in separate tools, and this procedure combines them into one requirement.

## Result of this step

Before the graph is built, a frozen state exists with a manifest whose checksum is recorded outside the state. The conversion into the target representation has passed the byte-exact round trip, and the derived private data lie outside any versioned or synchronised folder. Every later build reads its inputs by pinned checksum.
