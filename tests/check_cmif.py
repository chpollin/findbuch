# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib==7.6.0", "pyshacl==0.31.0"]
# ///
"""Check the synthetic CMIF projection in the Findbuch script pipeline."""

import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from rdflib import RDF, Graph, Literal, Namespace

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/correspondence"
sys.path.insert(0, str(ROOT / "tools"))

from compute_status import compute_status  # noqa: E402
from export_cmif import TEI, F, S, export  # noqa: E402
from validate_graph import load_graph  # noqa: E402

E = Namespace("https://example.org/case/")


def main() -> None:
    graph = FIXTURE / "graph.ttl"
    admission = FIXTURE / "grant.json"
    subprocess.run(
        [sys.executable, ROOT / "tools/validate_graph.py", graph], check=True
    )
    data = load_graph([graph])
    stated = dict(data.subject_objects(F.status))
    data.remove((None, F.status, None))
    compute_status(data, Graph().parse(ROOT / "model/core.ttl"))
    assert stated == dict(data.subject_objects(F.status))
    grant = json.loads(admission.read_text(encoding="utf-8"))
    result = export(data, grant)
    xml, summary = result
    assert xml == (FIXTURE / "example.cmif.xml").read_bytes()
    assert summary == (FIXTURE / "summary.json").read_bytes()
    root = ET.fromstring(xml)
    ns = {"t": TEI}
    letters = root.findall("t:teiHeader/t:profileDesc/t:correspDesc", ns)
    assert len(letters) == 2
    for letter in letters:
        key = letter.attrib["{http://www.w3.org/XML/1998/namespace}id"]
        assert letter.attrib["ref"] == grant["records"][key]["page"]
        assert letter.attrib["source"] == "#" + grant["uuid"]
        assert [x.get("type") for x in letter] == ["sent", "received"]
    assert letters[0].find(".//t:date", ns).get("when") == "1921-05-03"
    assert letters[1].find(".//t:date", ns) is None

    # A proposal, a disputed claim or an unapproved party must never make an edge.
    for node, field, value in (
        (E.a1, F.status, F["status-proposal"]),
        (E.b1, F.status, F["status-doubted"]),
        (E.r1, F.status, F["status-rejected"]),
        (E.a1, F.role, F["role-subject"]),
        (E.a1, F.entity, E.carl),
        (E.r1, F.level, F["level-file"]),
        (E.r1, F.landingPage, E.private),
        (E.r1, F.evidence, E.private),
    ):
        changed = data + Graph()
        changed.set((node, field, value))
        assert b'xml:id="r1"' not in export(changed, grant)[0]
    for field, value in (
        (F.refersTo, Literal("postmark")),
        (F.precision, F["precision-approximate"]),
        (F.inferredBySource, Literal(True)),
        (F.latest, Literal("1922")),
    ):
        changed = data + Graph()
        changed.set((E.d1, field, value))
        assert b"1921-05-03" not in export(changed, grant)[0]

    hidden = deepcopy(grant)
    del hidden["records"]["r2"]
    filtered, counts = export(data, hidden)
    assert b'xml:id="r2"' not in filtered
    assert json.loads(counts) == {"aggregate": 1, "dated": 1, "missing_roles": 1}

    # Neither a withheld record nor protected free text may affect even the counts.
    marker = "HIDDEN-729"
    changed = data + Graph()
    changed.add((E.private, RDF.type, F.Record))
    changed.add((E.private, F.within, E.r1))
    changed.add((E.private, F.quote, Literal(marker)))
    changed.set((E.r1, F.quote, Literal(marker)))
    changed.add((E.anna, S.name, Literal(marker)))
    assert export(changed, grant) == result
    control = deepcopy(grant)
    control["names"]["anna"] = marker
    assert marker.encode() in export(changed, control)[0]
    del control["names"]["anna"]
    assert not ET.fromstring(export(changed, control)[0]).findall(
        ".//t:correspDesc", ns
    )
    with TemporaryDirectory() as work:
        dest = Path(work) / "export"
        subprocess.run(
            [sys.executable, ROOT / "tools/export_cmif.py", graph, admission, dest],
            check=True,
        )
        assert sorted(f.name for f in dest.iterdir()) == [
            "example.cmif.xml",
            "summary.json",
        ]
        assert (dest / "example.cmif.xml").read_bytes() == xml
        assert (dest / "summary.json").read_bytes() == summary
    print("CMIF example, source paths, negative cases and protection controls passed.")


if __name__ == "__main__":
    main()
