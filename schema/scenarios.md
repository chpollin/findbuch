# Motivating scenarios of the Findbuch model

Each scenario below tells one case of the worked example `example/example.ttl` in plain language, names the competency questions of [requirements.md](requirements.md) it motivates and lists the example nodes and the planted errors that test it. Every name, institution, identifier and number is invented, as in the example. The planted errors and the correct variations carry the names under which `tests/check_example.py` reports them. The query of a question runs in `tests/check_questions.py` for one concrete person, holding, period or institution, and the scenario says which.

The scenarios were written by an LLM agent from the example. No person with archival or library subject knowledge has reviewed them.

## Scenario 1. A catalogue describes an estate down to the single piece

The catalogue of the estate of Anna Beispiel describes the estate as a whole and every piece in it. Its entry for the estate reads "NL 12. Nachlass Anna Beispiel, 1880–1925. 53 Schreiben. Stadtarchiv Musterstadt". The survey keeps this text as the catalogue gives it. Out of it the survey reads that the catalogue states 53 writings, that the estate runs from 1880 to 1925 and that the Stadtarchiv Musterstadt holds it. Counting the entries itself, the survey finds 55 records and 110 sheets. The stated and the counted numbers differ, and all three stay side by side, each in its own unit. The survey also records that the catalogue describes this holding completely and down to the single piece.

The example holds the record `ex:r-estate` with its place of evidence `ex:p1`, the state of description `ex:state1`, the quantities `ex:q-stated`, `ex:q-counted` and `ex:q-sheets`, the dating `ex:d-estate` and the statement `ex:st-holder`.

The scenario motivates these questions.

- Question 2, since the estate record is the holding under which the catalogue places the pieces of scenarios 2, 3 and 7. The query runs for the estate.
- Question 3, through the state of description of the estate.
- Question 4, through the stated and the two counted quantities.
- Question 13, through the captured holder text. The query runs for the Stadtarchiv Musterstadt.
- Question 14 from the other side. The query asks for the years 1890 to 1900, and the dating 1880 to 1925 reaches beyond them, so the estate must not appear.

Planted errors on these nodes are "record without place of evidence", "record field as IRI instead of text", "cycle in fb:within", "claim without asserter", "source-asserted quantity without evidence", "unknown status", "person who is the subject of a letter used as producer", "derived field given as text", "agent alone doubts a claim", "state of description in another source than its record", "state of description on a record without level", "selection without words", "quantity without unit", "status value used as counting unit", "negative quantity", "dating without bounds" and "dating given as a plain string". The correct variations "quantity value as xsd:decimal", "claim in two snapshots" and "claim produced and confirmed by a person" must be accepted.

## Scenario 2. A sent letter and its draft are one text on two carriers

The annual report of the Museum Musterstadt describes a letter of Carl Muster to Anna Beispiel from 1892, which the museum keeps. The catalogue of the estate lists a draft of a letter from Carl Muster to Anna Beispiel dated 31 May 1892. An LLM agent proposed that both entries describe the same object. An archivist rejected this and wrote that the report describes the sent letter and the catalogue the draft, which are the same text on two carriers. A same-text claim records what holds instead. The rejected same-item claim stays in the graph with its status rejected, and the decision of the archivist stands beside it.

The example holds the records `ex:r-report` and `ex:r-draft` with their places of evidence `ex:p4` and `ex:p2`, the datings `ex:d-report` and `ex:d-draft`, the same-item claim `ex:same1`, the decision `ex:dec4` and the same-text claim `ex:text1`.

The scenario motivates these questions.

- Question 6, through the rejected same-item claim, which names no item, and the proposed same-text claim.
- Question 11, through the decision of the archivist, which gives an answer and no purpose.
- Question 14, since both records are dated 1892 and fall within the years 1890 to 1900 that the query asks for.
- Question 2, since the draft is a single piece within the estate.

Planted errors on these nodes are "same-item claim with one record", "same-text claim names an item", "same-text claim confirmed without a person", "record cites a place of evidence in another source", "record placed within a record of another source", "source without kind" and "source without title", the last two on the report as a source. The correct variation "later decision of a person changes the status" must be accepted.

## Scenario 3. What the catalogue does not hold, and what was not found

The catalogue states at the place where it records the handover that the letters were not handed over to the archive. The survey records this as an absence the source states. The estate contains a curriculum vitae that the catalogue lists as a photocopy. A newspaper clipping about a lecture by Carl Muster does not meet the selection rule of the survey, but the survey captured and judged it as a candidate, and the catalogue marks it as restricted. The survey searched the portal for Anna Beispiel without result and did not check the image database for her. These three kinds of empty result stay apart, so that an unchecked source is not read as an empty one.

The example holds the empty results `ex:empty-stated`, `ex:empty-search` and `ex:empty-open`, the records `ex:r-cv` and `ex:r-clipping` and the places of evidence `ex:p3` and `ex:p11`.

The scenario motivates these questions.

- Question 5, through the three empty results. The query runs for Anna Beispiel and for letters as an object kind.
- Question 2, through the curriculum vitae as a selected record and the clipping as a candidate.

Planted errors on these nodes are "scope value outside its list", "level taken from a closed list", "search without result lacks its query" and "stated absence asserted by the survey". The correct variation "level from a case scheme" must be accepted.

## Scenario 4. An image database indexes a miniature under a controlled term

The image database of the Musterbibliothek indexes a miniature under its controlled term for Duke Leopold, and its cataloguers assert that the miniature depicts him. A deterministic program selected the entry by a rule on the subject heading and counted in the decorative units the database itself uses. The database is known to hold 211000 such units, of which the rule selected 242, and of three entries known beforehand it found two. In the register of narrative sources the same rule selected 12 records, but nobody measured how many the register holds. The program applied two rules. An archivist confirmed the counting rule and left the selection rule a proposal, because it misses records that use another name form. Everything the program produced under the selection rule therefore stays a proposal.

The example holds the record `ex:r-miniature` with its place of evidence `ex:p6`, the statement `ex:st-depicted`, the reaches `ex:reach1` and `ex:reach2`, the rules `ex:nameRule` and `ex:unitRule`, the rule run `ex:parser` and the decisions `ex:dec2` and `ex:dec3`.

The scenario motivates these questions.

- Question 1, through the miniature that depicts the duke. The query runs for Duke Leopold.
- Question 8, through the measured and the unmeasured reach.
- Question 11, through the two decisions on the rules, each with its purpose.
- Question 12, since the statement and both reaches were produced under the unconfirmed selection rule.

Planted errors on these nodes are "unconfirmed rule confirms a claim", "measured reach without population", "unmeasured reach with population", "reach without rule", "selected greater than population", "known items found greater than expected" and "rule run without rule". The correct variations "reach whose population the source states" and "rule run whose rules are all confirmed confirms a claim" must be accepted.

## Scenario 5. A register lists a work under a person without saying in what sense

The register of narrative sources lists the work "Admonitio Leopoldi" under "Leopold, Herzog". The register does not say whether the duke wrote the work, is its subject or is only mentioned in it, so the three meanings stay candidates until a person decides. The survey found two entries in an authority file that may be the duke and left the choice between them open.

The example holds the record `ex:r-work` with its place of evidence `ex:p7`, the statement `ex:st-register` and the reconciliation `ex:rec-leopold`.

The scenario motivates these questions.

- Question 1, through the three candidate meanings. The query runs for Duke Leopold.
- Question 9, since the meaning of the statement is undecided.
- Question 15, through the undecided reconciliation with two candidates.

Planted errors on these nodes are "record without wording" and "undecided meaning with one value". The correct variations "evidence type from a case scheme" and "undecided reconciliation with one candidate" must be accepted.

## Scenario 6. A dataset description names a work about the person

A research data repository describes an annotated corpus "including the Vita Leopoldi". The survey connects the dataset with Duke Leopold through the work about him, and it does so from the agreement of the name alone. Such a connection is a lead. A rule may not confirm it, only a person.

The example holds the record `ex:r-dataset` with its place of evidence `ex:p8` and the statement `ex:st-match`.

The scenario motivates these questions.

- Question 1, through the mention by way of the work. The query runs for Duke Leopold.
- Question 10, since the statement rests on a name match the survey concluded.

Planted errors on these nodes are "rule set to confirmed by nobody confirms a name-match statement", "rule confirmed by a person confirms a name-match statement" and "statement without evidence type". The correct variation "survey-asserted statement without place of evidence" must be accepted.

## Scenario 7. One letter in three sources, with digital representations

A letter of Anna Beispiel to Carl Muster of 3 May 1921 is described in the catalogue of the estate, in the edition of their correspondence and in the regional culture portal. An archivist confirmed that the three entries describe one physical letter, so the same-item claim names an item. The item carries nothing, since everything about it is what its records say. The edition names Anna Beispiel as the sender and gives an authority identifier for Carl Muster in its register, so the source asserts that reconciliation. The portal serves a IIIF manifest of the letter, the edition a transcription whose rights it does not state. A METS file of a digitised volume contains the draft of scenario 2, so the representation shows a larger unit that contains what the record describes.

The example holds the item `ex:item-letter17`, the records `ex:r-letter-cat`, `ex:r-letter-ed` and `ex:r-letter-portal` with their places of evidence `ex:p2`, `ex:p5` and `ex:p9`, the dating `ex:d-letter`, the same-item claim `ex:same2`, the decision `ex:dec1`, the statement `ex:st-sender`, the reconciliation `ex:rec-carl` with its place of evidence `ex:p10`, and the representations `ex:rep-iiif`, `ex:rep-text` and `ex:rep-volume`. The last of these is attached to the draft record of scenario 2.

The scenario motivates these questions.

- Question 6, through the confirmed same-item claim and the item it names.
- Question 7, through the three representations with their form, content, extent and rights.
- Question 11, through the confirming decision of the archivist.
- Question 13, since the portal gives the Stadtarchiv Musterstadt as holder.
- Question 15, through the decided reconciliation the source asserts.
- Question 2, since the catalogue record of the letter is a single piece within the estate.
- Question 1 in kind, through the statement naming Anna Beispiel as sender. The query in the test runs for Duke Leopold and does not cover this statement.

Planted errors on these nodes are "same-item claim with status proposal names an item", "later rejection by a person leaves the status confirmed", "two persons disagree on the same day", "decision with literal strings as target and verdict", "item with a label", "statement about an item", "agent confirms its own claim", "agent alone rejects a claim", "node typed both LLM agent and person confirms its own claim", "decided meaning with two values", "asserter value used as meaning", "source-asserted reconciliation without evidence", "decided reconciliation with two candidates", "representation without rights" and "representation without extent". The correct variations "rights as text" and "several content kinds on one representation" must be accepted.

## Nodes the scenarios share

The sources, the snapshot `ex:snap`, the LLM agent `ex:agent`, the archivist `ex:expert` and the case value lists under `cv:` serve all scenarios. The planted error "llm agent without model" tests the agent.
