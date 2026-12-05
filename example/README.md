# example

`example.ttl` is a worked example of model version 0.5 with invented data. No person, institution, identifier or number in it is real.

Its nine cases follow patterns met in the reference cases. Together they instantiate every class except the abstract claim and producer, use every value list, and use every property except `fbh:selection` and `fb:rawAnswer`. Only a selecting source needs the first, and the tests exercise it through the planted error "selection without words". The second is optional on a reading, and the tests exercise it through the correct variation "reading with a raw answer".

1. A catalogue describes an estate. The record keeps the entry text with title, date, extent and holder as worded, and beside it stand a stated quantity, two counted quantities that differ from it, a dating and a statement naming the holder. The survey read the whole catalogue, so its reach names no rule and says how the catalogue was read.
2. A museum report describes a sent letter, the catalogue holds its draft. A person rejected the agent's proposal that both describe one object, stating the question and giving an answer and no purpose, and a same-text claim records that they carry one text. A digitised volume that contains the draft stands beside it as a representation.
3. The catalogue states that the letters were not handed over. A curriculum vitae is listed as a photocopy and a letter as a later handwritten copy, and a newspaper clipping that the selection rule did not select stands as a candidate record with a dating that has only a latest date.
4. An image database indexes a miniature under a controlled term, with a measured reach in a counting unit of the case. A rule run produced the record, the statement and the reaches, and each names its rules, one of which a person confirmed.
5. A register lists a work under a person without saying in what sense, so the statement names three meanings and is open. A reconciliation with two authority candidates is open too, and it rests on a reading in which the agent was asked which authority entries may denote the person.
6. The description of a dataset names a work about the person, and the survey concludes the connection from a word match. The statement rests on a reading that keeps the agent's question and answer. The survey also reconciles a person with an authority file without a record.
7. A letter is described in the catalogue, the edition and a portal. A person confirmed that the three records describe one object, so the same-item claim names an item without properties. The register of the edition gives an authority identifier, captured as a record, so the source asserts the reconciliation. Two digital representations stand beside the records.
8. The introduction of the edition describes the estate in words of its own, and a person confirmed, with a time of day, that it is the same unit of description as the catalogue record.
9. The portal passes on the catalogue entry of the estate word for word, and a copy claim records that the two are one entry.

Each place of evidence serves one entry. Each case scheme under `cv:` names the core scheme it extends.

The path from register to view is not yet built.
