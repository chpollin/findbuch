# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib>=7"]
# ///
"""Export a synthetic Findbuch edition to CMIF for a local CorrespExplorer test.

Standalone step in the script pipeline. Inputs are a validated built Turtle graph
and a separate trusted test grant. Only the grant selects records and claim IDs.
The caller supplies a new output directory. No network or publication step.
"""

import argparse
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import date
from pathlib import Path
from uuid import UUID

from rdflib import DCTERMS, RDF, XSD, Graph, Literal, Namespace, URIRef

F = Namespace("https://chpollin.github.io/findbuch#")
S = Namespace("https://schema.org/")
TEI = "http://www.tei-c.org/ns/1.0"
CONFIRMED = F["status-confirmed"]


def header(grant: dict) -> tuple[ET.Element, ET.Element]:
    """The test grant supplies the synthetic edition's entire public metadata."""
    if (
        not grant["namespace"].startswith("https://example.org/")
        or grant["audience"] != "synthetic-test"
        or grant["licence"] != "https://creativecommons.org/licenses/by/4.0/"
    ):
        raise ValueError("This adapter only implements the invented test grant.")
    if str(UUID(grant["uuid"])) != grant["uuid"] or not grant["uuid"][0].isalpha():
        raise ValueError("Expected a stable UUID starting with a letter for xml:id.")
    root = ET.Element("TEI", xmlns=TEI)
    head = ET.SubElement(root, "teiHeader")
    desc = ET.SubElement(head, "fileDesc")
    title = ET.SubElement(desc, "titleStmt")
    for field in ("title", "editor"):
        ET.SubElement(title, field).text = grant[field]
    pub = ET.SubElement(desc, "publicationStmt")
    ET.SubElement(pub, "publisher").text = grant["publisher"]
    ET.SubElement(pub, "idno", type="url").text = grant["index"]
    ET.SubElement(pub, "date", when=grant["updated"])
    licence = ET.SubElement(
        ET.SubElement(pub, "availability"), "licence", target=grant["licence"]
    )
    licence.text = "CC BY 4.0"
    sources = ET.SubElement(desc, "sourceDesc")
    ET.SubElement(
        sources, "bibl", {"type": "online", "xml:id": grant["uuid"]}
    ).text = grant["bibl"]
    return root, ET.SubElement(head, "profileDesc")


def confirmed(g: Graph, claim: URIRef, record: URIRef, kind: URIRef) -> bool:
    return (
        (claim, RDF.type, kind) in g
        and set(g.objects(claim, F.ofRecord)) == {record}
        and (claim, F.assertedBy, F["asserter-source"]) in g
        and (claim, F.status, CONFIRMED) in g
    )


def person(
    g: Graph, grant: dict, record: URIRef, binding: dict, role: URIRef
) -> str | None:
    ns = Namespace(grant["namespace"])
    claim = ns[binding["claim"]]
    if not confirmed(g, claim, record, F.Connection) or (claim, F.role, role) not in g:
        return None
    node = ns[binding["person"]]
    name = grant["names"].get(binding["person"], "")
    if (claim, F.entity, node) not in g or (node, RDF.type, S.Person) not in g:
        return None
    return name if name.strip() and (node, S.name, Literal(name)) in g else None


def sent_date(g: Graph, ns: Namespace, record: URIRef, day: dict | None) -> str | None:
    # The grant explicitly identifies a dispatch date. A postmark, range or
    # uncertain dating cannot become a precise dispatch day by default.
    if not day:
        return None
    claim = ns[day["claim"]]
    when = date.fromisoformat(day["when"]).isoformat()
    value = Literal(when, datatype=XSD.date)
    if (
        confirmed(g, claim, record, F.Dating)
        and (claim, F.earliest, value) in g
        and (claim, F.latest, value) in g
        and g.value(claim, F.precision) in (None, F["precision-exact"])
        and (claim, F.refersTo, None) not in g
        and (claim, F.inferredBySource, None) not in g
    ):
        return when
    return None


def export(g: Graph, grant: dict) -> tuple[bytes, bytes]:
    """Return CMIF and a disjoint count of outcomes among admitted records only."""
    root, profile = header(grant)
    ns = Namespace(grant["namespace"])
    source = ns[grant["source"]]
    if (source, DCTERMS.title, Literal(grant["bibl"])) not in g or (
        source,
        F.sourceKind,
        F["sourceKind-edition"],
    ) not in g:
        raise ValueError("The test grant does not match the edition.")
    counts = Counter()
    seen = set()
    for key, row in sorted(grant["records"].items()):
        if not re.fullmatch(r"[a-zA-Z_][a-zA-Z_0-9.-]*", key) or key == grant["uuid"]:
            raise ValueError("Invalid record xml:id in test grant.")
        record = ns[key]
        if not all(
            (record, predicate, obj) in g
            for predicate, obj in (
                (RDF.type, F.Record),
                (F.status, CONFIRMED),
                (F.inSource, source),
                (F.selectionState, F["selectionState-selected"]),
                (F.objectKind, ns[grant["letterKind"]]),
            )
        ):
            counts["ineligible"] += 1
            continue
        level = g.value(record, F.level)
        if level != F["level-piece"]:
            counts["aggregate" if level else "missing_level"] += 1
            continue
        page = row.get("page", "")
        if (
            not page.startswith("https://example.org/")
            or (record, F.landingPage, URIRef(page)) not in g
            or not any(
                (place, F.inSource, source) in g and (place, F.locator, None) in g
                for place in g.objects(record, F.evidence)
            )
        ):
            counts["missing_source"] += 1
            continue
        if not row.get("sent") or not row.get("received"):
            counts["missing_roles"] += 1
            continue
        sender = person(g, grant, record, row["sent"], F["role-sender"])
        recipient = person(g, grant, record, row["received"], F["role-addressee"])
        if not sender or not recipient:
            counts["missing_roles"] += 1
            continue
        if page in seen:
            raise ValueError("Duplicate letter URL in grant.")
        seen.add(page)
        desc = ET.SubElement(
            profile,
            "correspDesc",
            {"xml:id": key, "ref": page, "source": "#" + grant["uuid"]},
        )
        sent = ET.SubElement(desc, "correspAction", type="sent")
        ET.SubElement(sent, "persName").text = sender
        when = sent_date(g, ns, record, row.get("sentDate"))
        if when:
            ET.SubElement(sent, "date", when=when)
        counts["dated" if when else "undated"] += 1
        received = ET.SubElement(desc, "correspAction", type="received")
        ET.SubElement(received, "persName").text = recipient
    ET.SubElement(ET.SubElement(ET.SubElement(root, "text"), "body"), "p")
    ET.indent(root)
    return (
        ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n",
        (json.dumps(counts, indent=2, sort_keys=True) + "\n").encode(),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("graph", type=Path)
    parser.add_argument("grant", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    graph = Graph().parse(data=args.graph.read_bytes(), format="turtle")
    xml, summary = export(graph, json.loads(args.grant.read_text(encoding="utf-8")))
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "summary.json").write_bytes(summary)
    (args.output / "example.cmif.xml").write_bytes(xml)


if __name__ == "__main__":
    main()
