"""Validate the worked example against the shapes and prove that the shapes catch violations."""

import sys
from pathlib import Path

from pyshacl import validate
from rdflib import RDFS, Graph, Literal, Namespace

ROOT = Path(__file__).resolve().parent.parent
FB = Namespace("https://example.org/findbuch/core#")
FBH = Namespace("https://example.org/findbuch/holdings#")
FBR = Namespace("https://example.org/findbuch/relations#")
FBV = Namespace("https://example.org/findbuch/vocab#")
CV = Namespace("https://example.org/findbuch/example/vocab#")
EX = Namespace("https://example.org/findbuch/example/")
SCHEMA_FILES = ("schema/core.ttl", "schema/holdings.ttl", "schema/relations.ttl")
CONFIRMED = FBV["status-confirmed"]


def load(data_file: str = "example/example.ttl") -> tuple[Graph, Graph]:
    data, shapes = Graph(), Graph()
    for name in SCHEMA_FILES:
        data.parse(ROOT / name)
        shapes.parse(ROOT / name)
    data.parse(ROOT / data_file)
    shapes.parse(ROOT / "schema/core-shapes.ttl")
    return data, shapes


def conforms(data: Graph, shapes: Graph) -> tuple[bool, str]:
    ok, _, text = validate(data, shacl_graph=shapes, inference="rdfs", advanced=True)
    return ok, text


# Each corruption breaks one rule the shapes must catch.
CORRUPTIONS = {
    "record without place of evidence": lambda g: g.remove((EX["r-estate"], FB.evidence, None)),
    "record without wording": lambda g: g.remove((EX["r-work"], FB.wording, None)),
    "claim without asserter": lambda g: g.remove((EX["q-counted"], FB.assertedBy, None)),
    "source-asserted quantity without evidence": lambda g: g.remove((EX["q-stated"], FB.evidence, None)),
    "agent confirms its own claim": lambda g: g.set((EX["st-sender"], FB.status, CONFIRMED)),
    "unconfirmed rule confirms a claim": lambda g: g.set((EX["st-depicted"], FB.status, CONFIRMED)),
    "records share an item without confirmed same-item claim": lambda g: g.add(
        (EX["r-report"], FB.about, EX["item-letter17"])
    ),
    "same-item claim confirmed without a person": lambda g: g.set((EX.same1, FB.status, CONFIRMED)),
    "same-item claim with one record": lambda g: g.remove((EX.same1, FB.links, EX["r-draft"])),
    "statement about an item": lambda g: g.add((EX["item-letter17"], FB.transmission, FBV["transmission-original"])),
    "source without kind": lambda g: g.remove((EX.report, FB.sourceKind, None)),
    "representation without rights": lambda g: g.remove((EX["rep-iiif"], FB.rights, None)),
    "representation without extent": lambda g: g.remove((EX["rep-volume"], FB.extent, None)),
    "quantity without unit": lambda g: g.remove((EX["q-sheets"], FB.countingUnit, None)),
    "search without result lacks its query": lambda g: g.remove((EX["empty-search"], FB.query, None)),
    "stated absence asserted by the survey": lambda g: g.set(
        (EX["empty-stated"], FB.assertedBy, FBV["asserter-survey"])
    ),
    "measured reach without population": lambda g: g.remove((EX.reach1, FB.population, None)),
    "unmeasured reach with population": lambda g: g.add((EX.reach2, FB.population, Literal(500))),
    "reach without rule": lambda g: g.remove((EX.reach1, FB.byRule, None)),
    "decided meaning with two values": lambda g: g.add((EX["st-sender"], FBR.meaning, CV["meaning-addressee"])),
    "undecided meaning with one value": lambda g: [
        g.remove((EX["st-register"], FBR.meaning, CV["meaning-subject"])),
        g.remove((EX["st-register"], FBR.meaning, CV["meaning-mentioned"])),
    ],
    "statement without evidence type": lambda g: g.remove((EX["st-match"], FBR.evidenceType, None)),
    "state of description on a record without level": lambda g: g.remove((EX["r-estate"], FBH.level, None)),
    "selection without words": lambda g: g.set((EX.state1, FBH.coverage, FBV["coverage-selection"])),
    "llm agent without model": lambda g: g.remove((EX.agent, FB.model, None)),
    "unknown status": lambda g: g.set((EX["q-sheets"], FB.status, FBV["status-checked"])),
}


def main() -> int:
    data, shapes = load()
    ok, text = conforms(data, shapes)
    if not ok:
        print(text)
        return 1
    print("example conforms")
    missed = 0
    for name, corrupt in CORRUPTIONS.items():
        data, shapes = load()
        corrupt(data)
        ok, _ = conforms(data, shapes)
        print(("caught    " if not ok else "NOT CAUGHT") + " " + name)
        missed += ok
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
