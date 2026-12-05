# Motivating scenarios of the Findbuch model

Each scenario below tells one case of the worked example `example/example.ttl` of draft 0.5 in plain language, names the competency questions of [requirements.md](requirements.md) it motivates and lists the example nodes and the planted errors that test it. Every name, institution, identifier and number is invented, as in the example. The planted errors and the correct variations carry the names under which `tests/check_example.py` reports them. The query of a question runs in `tests/check_questions.py` for one concrete person, holding, period or institution, and the scenario says which.

The scenarios were written by an LLM agent from the example. No person with archival or library subject knowledge has reviewed them.

## Scenario 1. A catalogue describes an estate down to the single piece

The catalogue of the estate of Anna Beispiel describes the estate as a whole and every piece in it. Its entry for the estate reads "NL 12. Nachlass Anna Beispiel, 1880–1925. 53 Schreiben. Stadtarchiv Musterstadt". The survey keeps this text as the catalogue gives it. Out of it the survey reads that the catalogue states 53 writings, that the estate runs from 1880 to 1925 and that the Stadtarchiv Musterstadt holds it. Counting the entries itself, the survey finds 55 records and 110 sheets. The stated and the counted numbers differ, and all three stay side by side, each in its own unit. The survey also records that the catalogue describes this holding completely and down to the single piece. It read the whole catalogue page by page instead of applying a selection rule, so its reach of the catalogue names no rule and says how the catalogue was read.

The example holds the record `ex:r-estate` with its place of evidence `ex:p1`, the state of description `ex:state1`, the quantities `ex:q-stated`, `ex:q-counted` and `ex:q-sheets`, the dating `ex:d-estate`, the statement `ex:st-holder` and the reach `ex:reach3`.

The scenario motivates these questions.

- Question 2, since the estate record is the holding under which the catalogue places the pieces of scenarios 2, 3 and 7. The query runs for the estate.
- Question 3, through the state of description of the estate.
- Question 4, through the stated and the two counted quantities.
- Question 8, through the reach of a catalogue read in full.
- Question 13, through the captured holder text. The query runs for the Stadtarchiv Musterstadt.
- Question 14 from the other side. The query asks for the years 1890 to 1900 and for the span until 1900, and the dating 1880 to 1925 reaches beyond both, so the estate must not appear.

Planted errors on these nodes are "record without place of evidence", "record field as IRI instead of text", "cycle in fb:within", "claim without asserter", "source-asserted quantity without evidence", "unknown status", "person who is the subject of a letter used as producer", "derived field given as text", "derived field that is no captured field", "source-asserted quantity evidenced in another source than its record", "agent alone doubts a claim", "state of description in another source than its record", "state of description on a record without level", "selection without words", "counting unit used as depth", "depth shallower than the level of the holding record", "quantity without unit", "status value used as counting unit", "level used as counting unit", "negative quantity", "dating without bounds", "dating given as a plain string" and "reach without rule and without words on how the source was read". The correct variations "quantity value as xsd:decimal", "claim in two snapshots", "claim produced and confirmed by a person" and "reach of a source read in full without rule" must be accepted.

## Scenario 2. A sent letter and its draft are one text on two carriers

The annual report of the Museum Musterstadt describes a letter of Carl Muster to Anna Beispiel from 1892, which the museum keeps. The catalogue of the estate lists a draft of a letter from Carl Muster to Anna Beispiel dated 31 May 1892. An LLM agent proposed that both entries describe the same object. An archivist rejected this. The decision states the question it settles, whether both entries describe the same physical letter, and answers that the report describes the sent letter and the catalogue the draft, which are the same text on two carriers. A same-text claim records what holds instead. The rejected same-item claim stays in the graph with its status rejected, and the decision of the archivist stands beside it. A METS file of a digitised volume contains the draft, so its representation shows a larger unit that contains what the record describes.

The example holds the records `ex:r-report` and `ex:r-draft` with their places of evidence `ex:p4` and `ex:p2`, the datings `ex:d-report` and `ex:d-draft`, the same-item claim `ex:same1`, the decision `ex:dec4`, the same-text claim `ex:text1` and the representation `ex:rep-volume`.

The scenario motivates these questions.

- Question 6, through the rejected same-item claim, which names no item, and the proposed same-text claim.
- Question 7, through the representation of the volume.
- Question 11, through the decision of the archivist, which gives an answer and no purpose.
- Question 14, since both records are dated 1892 and fall within both spans the query asks for.
- Question 2, since the draft is a single piece within the estate.

Planted errors on these nodes are "same-item claim with one record", "same-text claim names an item", "same-text claim confirmed without a person", "record cites a place of evidence in another source", "record placed within a record of another source", "record carries a property of a representation", "record field typed as a date instead of plain text", "record carries an interpreted link to a person", "derived field the record does not have", "dating with earliest after latest", "decision by an LLM agent", "representation without portion", "source without kind" and "source without title", the last two on the report as a source. The correct variations "later decision of a person changes the status", "rights as text", "one digitised volume as representation of three records" and "record with two holder texts" must be accepted.

## Scenario 3. What the catalogue does not hold, and what was not found

The catalogue states at the place where it records the handover that the letters were not handed over to the archive. The survey records this as an absence the source states. The estate contains a curriculum vitae that the catalogue lists as a photocopy and a later handwritten copy of a letter. A newspaper clipping about a lecture by Carl Muster does not meet the selection rule of the survey, but the survey captured and judged it as a candidate. The catalogue marks it as restricted and dates it only as before 1900, so its dating has a latest date and no earliest. The survey searched the portal for Anna Beispiel without result and did not check the image database for her. These three kinds of empty result stay apart, so that an unchecked source is not read as an empty one.

The example holds the empty results `ex:empty-stated`, `ex:empty-search` and `ex:empty-open`, the records `ex:r-cv`, `ex:r-copy` and `ex:r-clipping`, the dating `ex:d-clipping` and the places of evidence `ex:p3`, `ex:p11`, `ex:p12` and `ex:p14`.

The scenario motivates these questions.

- Question 5, through the three empty results. The query runs for Anna Beispiel and for letters as an object kind.
- Question 2, through the curriculum vitae and the later copy as selected records and the clipping as a candidate.
- Question 14, since the clipping lies within the span until 1900 but not within the years 1890 to 1900, whose start its dating cannot reach.

Planted errors on these nodes are "selection state value outside its list", "object kind taken from the meaning scheme", "level taken from a closed list", "holding placed within a single piece", "search without result lacks its query", "stated absence asserted by the survey" and "unchecked source with a query and a place of evidence". The correct variations "level from a case scheme", "later handwritten copy", "dating with only a latest date", "dating of a circa date as a span" and "record with only its entry text" must be accepted.

## Scenario 4. An image database indexes a miniature under a controlled term

The image database of the Musterbibliothek indexes a miniature under its controlled term for Duke Leopold, and its cataloguers assert that the miniature depicts him. A deterministic program selected the entry by a rule on the subject heading and counted in the decorative units the database itself uses. The survey measured that the database holds 211000 such units, of which the rule selected 242, and of three entries known beforehand it found two. In the register of narrative sources the same rule selected 12 records, but nobody measured how many the register holds. Every claim the program produced names the rules it was produced by. An archivist confirmed the counting rule and left the selection rule a proposal, because it misses records that use another name form. Everything produced under the selection rule therefore stays a proposal.

The example holds the record `ex:r-miniature` with its place of evidence `ex:p6`, the statement `ex:st-depicted`, the reaches `ex:reach1` and `ex:reach2`, the rules `ex:nameRule` and `ex:unitRule`, the rule run `ex:parser` and the decisions `ex:dec2` and `ex:dec3`.

The scenario motivates these questions.

- Question 1, through the miniature that depicts the duke. The query runs for Duke Leopold.
- Question 8, through the measured and the unmeasured reach. The first names both rules.
- Question 11, through the two decisions on the rules, each with its purpose.
- Question 12, since the record, the statement and both reaches name the unconfirmed selection rule.

Planted errors on these nodes are "unconfirmed rule confirms a claim", "rule run confirms a claim under an unconfirmed rule it names", "claim of a rule run without rule", "rule run typed also as LLM agent", "measured reach without population", "unmeasured reach with population", "selected greater than population", "negative counts in a reach", "known items found greater than expected" and "known items found without known items expected". The correct variations "reach whose population the source states" and "rule run whose rules are all confirmed confirms a claim" must be accepted.

## Scenario 5. A register lists a work under a person without saying in what sense

The register of narrative sources lists the work "Admonitio Leopoldi" under "Leopold, Herzog". The register does not say whether the duke wrote the work, is its subject or is only mentioned in it, so the statement names three meanings and stays open until a person decides. The survey found two entries in an authority file that may be the duke, so its reconciliation names both and stays open. The reconciliation rests on a reading of the record by the LLM agent, which keeps the question the agent was asked and its answer that two entries fit and the record does not decide between them. The rule run of scenario 4 captured the record and read the statement under the selection rule.

The example holds the record `ex:r-work` with its place of evidence `ex:p7`, the statement `ex:st-register`, the reconciliation `ex:rec-leopold` and the reading `ex:reading-leopold`.

The scenario motivates these questions.

- Question 1, through the three candidate meanings. The query runs for Duke Leopold.
- Question 9, since the statement has several meanings.
- Question 12, since the record and the statement name the unconfirmed selection rule.
- Question 15, through the open reconciliation with two candidates.
- Question 18, through the reading behind the reconciliation.

Planted errors on these nodes are "record without wording", "empty record wording", "empty source title" and "reading carrying a status". The correct variations "evidence type from a case scheme", "reconciliation with one candidate proposed by an agent", "entry listed under two sections of a bibliography" and "reading with a raw answer" must be accepted.

## Scenario 6. A dataset description names a work about the person

A research data repository describes an annotated corpus "including the Vita Leopoldi". The survey connects the dataset with Duke Leopold through the work about him, and it does so from the agreement of the name alone. Such a connection is a lead. A rule may not confirm it, only a person. The statement rests on a reading of the record by the LLM agent, so a person who decides on it sees what the agent was asked and that it found only the name to agree. Since the survey concluded the connection, it cannot carry the control of an authority identifier given by the source. Independently of any record, the survey looked Anna Beispiel up in an authority file and found one entry, so it records a reconciliation without a record.

The example holds the record `ex:r-dataset` with its place of evidence `ex:p8`, the statement `ex:st-match`, the reading `ex:reading-dataset` and the reconciliation `ex:rec-anna`.

The scenario motivates these questions.

- Question 1, through the mention by way of the work. The query runs for Duke Leopold.
- Question 10, since the statement rests on a name match the survey concluded.
- Question 15, through the reconciliation the survey found itself.
- Question 18, through the reading behind the statement. The query runs for every claim that names a reading.

Planted errors on these nodes are "rule set to confirmed by nobody confirms a name-match statement", "rule confirmed by a person confirms a name-match statement", "statement without evidence type", "authority link control on a survey-asserted statement", "survey-asserted claim with an asserting party", "reconciliation with a name instead of a node", "reading produced by a person" and "reading without question". The correct variations "survey-asserted statement without place of evidence" and "claim resting on two readings" must be accepted.

## Scenario 7. One letter in three sources, with digital representations

A letter of Anna Beispiel to Carl Muster of 3 May 1921 is described in the catalogue of the estate, in the edition of their correspondence and in the regional culture portal. An archivist confirmed that the three entries describe one physical letter, so the same-item claim names an item. The item carries nothing, since everything about it is what its records say. Entries confirmed as one physical letter cannot also be confirmed as one text on two carriers. The edition names Anna Beispiel as the sender. Its register gives an authority identifier for Carl Muster, which the survey captures as a record of its own, so the source asserts that reconciliation. The portal serves a IIIF manifest of the letter, which the catalogue describes, and the edition serves a transcription whose rights it does not state.

The example holds the item `ex:item-letter17`, the records `ex:r-letter-cat`, `ex:r-letter-ed`, `ex:r-letter-portal` and `ex:r-register-carl` with their places of evidence `ex:p13`, `ex:p5`, `ex:p9` and `ex:p10`, the dating `ex:d-letter`, the same-item claim `ex:same2`, the decision `ex:dec1`, the statement `ex:st-sender`, the reconciliation `ex:rec-carl`, and the representations `ex:rep-iiif` and `ex:rep-text`.

The scenario motivates these questions.

- Question 6, through the confirmed same-item claim and the item it names.
- Question 7, through the two representations with their form, content, portion and rights. The place of evidence of the IIIF manifest lies in the portal, while its record lies in the catalogue.
- Question 11, through the confirming decision of the archivist.
- Question 13, since the portal gives the Stadtarchiv Musterstadt as holder.
- Question 15, through the reconciliation the source asserts.
- Question 2, since the catalogue record of the letter is a single piece within the estate.
- Question 1 in kind, through the statement naming Anna Beispiel as sender. The query in the test runs for Duke Leopold and does not cover this statement.

Planted errors on these nodes are "same-item claim with status proposal names an item", "later rejection by a person leaves the status confirmed", "two decisions of persons with the same date disagree", "decision with literal strings as target and verdict", "item with a label", "statement about an item", "item that no confirmed same-item claim names", "record bound to two different items", "records confirmed both as one item and as one text", "agent confirms its own claim", "agent alone rejects a claim", "node typed both LLM agent and person confirms its own claim", "person node that carries the model of an LLM agent", "asserter value used as meaning", "counting unit used as meaning", "statement with a name instead of a node", "source-asserted reconciliation without evidence", "representation without rights" and "status concept given as rights". The correct variations "rights as an IRI and in the provider's words", "several content kinds on one representation", "person corrects a decision on the same day, with times", "later decision of a person returns a claim to proposal", "two authority files for one person as two reconciliations", "record with two landing pages" and "same letter listed twice in one catalogue" must be accepted. The two variations that withdraw the confirmation of the same-item claim also remove the item, since no confirmed claim names it any more.

## Scenario 8. An edition describes the estate in words of its own

The introduction of the edition says that the estate of Anna Beispiel lies in the Stadtarchiv Musterstadt under the signature NL 12. The survey captures this sentence as a record of the edition. An archivist confirmed that it describes the same holding as the catalogue record of scenario 1 and decided with a time of day. A holding is a unit of description and no physical object, so the same-unit claim names no item.

The example holds the record `ex:r-estate-ed` with its place of evidence `ex:p15`, the same-unit claim `ex:unit1` and the decision `ex:dec5`.

The scenario motivates these questions.

- Question 16, through the confirmed same-unit claim.
- Question 11, through the decision of the archivist.

Planted errors on these nodes are "same-unit claim links two records of one source" and "same-unit claim names an item". The correct variation "holding described in two sources with different hierarchies" must be accepted.

## Scenario 9. A portal passes on the catalogue entry of the estate

The regional culture portal passes on the catalogue entry of the estate word for word. The two records agree because they are one entry, and counting them as two sources would count one witness twice. The survey records a copy claim with the portal record as copy and the catalogue record as original.

The example holds the record `ex:r-estate-portal` with its place of evidence `ex:p16` and the copy claim `ex:copy1`.

The scenario motivates these questions.

- Question 17, through the copy claim.
- Question 13, where the copy appears beside its original, and question 17 tells the two apart.

Planted errors on these nodes are "copy claim with copy and original in one source" and "copy claim with two originals". The correct variation "aggregator record as copy of a catalogue record" must be accepted.

## Nodes the scenarios share

The sources, the snapshot `ex:snap`, the LLM agent `ex:agent`, the archivist `ex:expert` and the case value lists under `cv:` serve all scenarios. The planted error "llm agent without model" tests the agent. The correct variations "source kind from a case scheme" and "source with two kinds" test the kinds of source.
