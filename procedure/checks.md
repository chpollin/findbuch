---
title: Checks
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
# Checks

Before a state of the graph is delivered, the agent runs checks that establish what the build does, what other agents found in it and what remains for subject experts to judge, and it records each result with the exact data and build it was observed on.

The rules were drawn from two reference cases. The Charlemagne case, a survey of how European collections describe one historical person, contributed the check mode of the build, the tests that corrupt the graph on purpose and the citation check. The Styrian case, a register of letters and personal documents in the holdings of Graz and Styria, contributed the case contract that binds each check to a research question, an expected source and the hashes of the artefacts, and the division of roles between sessions.

## Keep the three kinds of checking apart

### Rule

Order every check by its kind and report it under that kind. Verification tests a result against a formalised requirement. Agentic review is an examination by an LLM agent against named criteria. Scholarly validation is the judgement of subject experts whether the statements are warranted by the sources and fit the purpose. Call a review independent only by naming what it is independent of. Another agent session on the same LLM shares the blind spots of the first.

### Why the rule exists

The three rest on different grounds, and a report that merges them claims more than was checked. A passed test says that the build meets a requirement someone wrote down. A review by a second agent session adds evidence and no confirmation. In the Charlemagne case LLM readings of museum images followed the titles and descriptions given with them. They agreed with the museum's statement mostly where those texts named the person and far less often where they did not, and repeated runs of the same reading agreed on most objects. Agreement of that kind measures how consistent the reader is.

### What the agent does

1. Classify each check before running it as verification, agentic review or scholarly validation.
2. For verification, name the requirement and the code that tests it.
3. For agentic review, name the criteria, the reviewer, the LLM and its exact model name, and what the reviewer was given and not given.
4. For scholarly validation, prepare the material as [Human decisions](human.md#what-a-subject-expert-checks) describes and record the expert's judgement as a decision of its own.
5. In every report, state which kinds were run and which were not.

### How compliance is checked

Every reported check names its kind. No report calls a result validated on the basis of verification or agentic review. Every agentic review names its LLM.

### What the person decides

The researcher decides which requirements count as formalised for the case and who validates.

### Limits

Verification can only test what has been written down as a requirement. A wrong requirement passes its test.

## Rebuild the graph and refuse every violated invariant

### Rule

Treat the graph and its projections as build artefacts from versioned snapshots. Give the build a check mode that rebuilds everything and compares every projection with the saved state. Make every invariant of the model a check that refuses the build, and give each such check a test that corrupts the graph on purpose and expects the refusal.

### Why the rule exists

A graph edited by hand cannot be reproduced, and a check that has never failed may not be able to fail. In the Charlemagne case the build refuses a missing or doubled record, a record without statement, an undefined evidence type, party or meaning, an identity statement that touches a term, a project equivalence that is no proposal, and a decision that breaks the producer rules, and a test damages the graph once per rule and expects the rejection. In the same case the checksums of snapshots differed between the working tree and the commit, because files had been written with other line endings than git stored, so that a fresh clone would have produced other checksums. The Styrian case built its local package twice from fresh source directories and compared the bytes, and rebuilt the register from the expanded graph and compared it byte for byte with the source file.

### What the agent does

1. Build the graph only from snapshots named in a manifest with their checksums, as [Freeze](freeze.md) describes.
2. Fix line endings in the repository, for instance with `.gitattributes` and `eol=lf`, before the first checksum is recorded, and compare the checksum of each snapshot with the committed file.
3. Implement a check mode that rebuilds graph and projections into memory and compares them with the saved files.
4. Write each invariant of [Graph](graph.md) as a check that raises an error and stops the build.
5. For each invariant, write a test that takes a valid graph, breaks exactly that invariant and expects the error.
6. Where the graph wraps a register, rebuild the register from the graph and compare it with the source.

### How compliance is checked

The check mode passes on a fresh checkout. Every invariant has a corruption test. A build from two fresh directories gives the same bytes.

### What the person decides

Nothing as a rule. Report every invariant that has no corruption test yet.

### Limits

A rebuild proves reproducibility. It does not prove that the snapshots hold what the sources hold.

## Make every statement citable

### Rule

Give every statement a citation with fixed mandatory parts. Name every gap, hold it in a versioned exception list, and let a test fail on every gap that is not on the list.

### Why the rule exists

A register of evidence is used by citing it, and a citation with a missing part cannot be checked. In the Charlemagne case a citation names the record with title, identifier and address, the source with licence, terms and credit, the field and verbatim value, the asserting party, the source's own statement identifier where one exists, the state of the source at retrieval, the selection rule, the status, the meaning and link state, and the producer where the case or an agent made the statement. One statement lacked its verbatim value because the saved search returned no highlight for it, and it stands in the exception list with that reason.

### What the agent does

1. Define the mandatory parts of a citation for the case and record them in `knowledge/`.
2. Implement a citation export per statement, per selection and per record, as JSON and as CSV.
3. Let the export exit with an error when a mandatory part is missing, unless the gap stands in the exception list.
4. Give each entry of the exception list the statement, the missing parts and the reason.
5. Run a test that cites every statement and compares the set of gaps with the exception list.

### How compliance is checked

The test over all statements passes. A citation with an unlisted gap fails the export.

### What the person decides

Present the exception list. The researcher decides whether a statement with a gap is delivered at all.

### Limits

A complete citation says where a statement can be checked. It does not say that it was.

## Bind every technical check to a case contract

### Rule

Give every technical check a story identifier, a case identifier and an expected source with an exact locator, and bind it by hash to the input data, the delivered artefact and the case catalogue. Compare sets of identifiers, never counts alone. A hash mismatch blocks the case. A missing single proof gives "not run". A collective report does not count as single proof.

### Why the rule exists

A check that is not bound to the artefact it ran on says nothing about the artefact that is delivered. Two lists of the same length can hold different hits. In the Styrian case the expected result of an institution filter is the set of holding identifiers whose holder may be visible under the release rules, determined independently from the versioned graph and compared with every rendered hit, because equal counts can hide exchanged hits. A browser report is accepted per case only when it carries both checksums and both case identifiers.

### What the agent does

1. Keep a suite file that names each artefact with path, version and checksum, among them the input graph, the delivered build and the case catalogue.
2. Give each case a unique technical case identifier, the story it serves, its level and at least one expected source with artefact and locator.
3. Before a run, compare every artefact with its checksum. Block every case that depends on an artefact that is missing or differs.
4. Compare the identifiers a check finds with the expected identifiers as sets, and report missing, additional and duplicate identifiers separately.
5. Accept a browser observation only as a report per case that carries the hashes of input and build and the case identifiers. Mark a case without such a report as not run.
6. Record for each run the time in UTC, the hashes of suite and runner, the expected and the actually read artefact hashes, and per case the status and the results of each comparison.

### How compliance is checked

The runner reports success only when every case passed. A suite with an artefact of a wrong hash ends with blocked cases. A collective report leaves its cases at "not run".

### What the person decides

A change to an expected value needs a decision recorded before the next run, by the person responsible for the case catalogue.

### Limits

A case contract proves that a delivered value matches its expected source. Opening the link, reading the source and judging whether a person finds the way are separate checks with their own evidence.

## Take expectations from outside the rule that produced the output

### Rule

Derive the expected result of a check from a source that the rule under test did not produce, for instance the source itself, an independently written query or a case catalogue. Never derive it from the output of the same rule.

### Why the rule exists

A check that counts what a rule produced repeats the rule. The Styrian case's records report a check of access restrictions that passed while restriction labels were wrong, because the check counted the labels the faulty rule had itself assigned, including wording that matched although the source stated that there was no restriction. Its records also report a test whose expected value was wrong while the application was right.

### What the agent does

1. For each check, name where its expected value comes from.
2. Where the expected value comes from code, write that code independently of the code under test, and do not import from it.
3. Include negative cases whose wording resembles the pattern under test, such as a statement that a restriction does not exist.
4. When a check fails, establish first whether the application or the expected value is wrong, and record which.
5. Keep the earlier run's evidence when a corrected expectation leads to a new run, and give the new run its own record.

### How compliance is checked

Every check names the origin of its expected value. A review of the test code finds no import of the rule under test into the code that computes the expectation.

### What the person decides

Present every case in which a failing check was resolved by changing the expected value, with the reason.

### Limits

An independent expectation can be wrong as well. Agreement of two independent routes makes an error less likely and does not exclude it.

## Start scholarly validation at the case catalogue

### Rule

Treat expected answers set by an agent as making the checks that use them circular. Put the case catalogue, the research questions with expected answers and places of evidence, first in line for scholarly validation.

### Why the rule exists

As long as an agent wrote the expected answers, every passed check measures agreement between agents. In the Styrian case the case catalogue was prepared in a separate agent session, with question, reference object, expected answer and place of evidence per case, and every technical check binds to it. Its validation by a subject expert would turn all checks bound to it from agreement between agents into agreement with a judgement.

### What the agent does

1. Write the case catalogue as described in [Human decisions](human.md#what-a-subject-expert-checks), with the producer of every expected answer.
2. Mark expected answers set by an agent as proposals.
3. Present the case catalogue to the subject expert before entries are sampled, with each expected answer beside its place of evidence.
4. Record the expert's judgement per case as a decision of its own.

### How compliance is checked

Every case of the catalogue names the producer of its expected answer. A report on checks states how many of its cases rest on validated expected answers, by naming them.

### What the person decides

The subject expert judges each case of the catalogue.

### Limits

A validated catalogue covers the questions it holds. Questions nobody wrote down remain unchecked.

## Divide the work among sessions by role

### Rule

Let one session write the register, a second check the export and release it for a stated purpose, a third build, and further sessions check the result in the browser. A data release replaces neither the browser check nor the rights check.

### Why the rule exists

A session that checks its own output shares its own assumptions. In the Styrian case the register, the data check with its release for a purpose, the integration build, the case catalogue and the browser checks lay with different sessions. A data release for a new export stated explicitly that build, interface check and acceptance on that state were still open, and a release for a local audience did not cover a public one, which needs its own grant per field, unit and purpose.

### What the agent does

1. Name the session for each role at the start of a phase and record it in `knowledge/`.
2. Let the checking session state the purpose and audience for which it releases an export, with the manifest hash.
3. Let the building session record input hashes, audience, rule state and output hash for every artefact.
4. Let the browser sessions record per observation the time in UTC, browser, window size, entry point, data manifest, graph and the hash of every opened file.
5. Report a data release, a browser check and a rights check as three separate results.

### How compliance is checked

Every release names its purpose, audience and manifest hash. No artefact is reported as accepted while its browser check or rights check is missing.

### What the person decides

The purpose and audience of every release, and the rights for every field, unit and relation that leaves the private audience, as [Release](release.md) describes.

### Limits

Separate sessions on the same LLM remain one kind of reviewer. Their separation prevents a session from confirming itself and does not replace a person.

## Result of this step

The graph rebuilds from its snapshots in check mode, and every invariant has a refusal and a corruption test. Every statement is citable or stands with its reason in the exception list. Every technical check is bound by hash to its input, its artefact and its case catalogue, with results per case. The report names for each check its kind and the origin of its expectation, and the case catalogue with the producers of its expected answers is before the subject expert.
