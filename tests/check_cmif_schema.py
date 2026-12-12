# /// script
# requires-python = ">=3.11"
# dependencies = ["lxml==6.2.1", "elementpath==5.1.4"]
# ///
"""Check the synthetic fixture against pinned CMIF v1.1.0 files, offline."""

from argparse import ArgumentParser
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from elementpath import XPath2Parser, XPathContext
from lxml import etree

FIXTURE = Path(__file__).parent / "fixtures/correspondence/example.cmif.xml"
DIGESTS = {
    "cmi-customization.rng": "f2847266dcad9884c80b9f52fb430033566ea7306a0a453c246d6932094abf5f",
    "cmif.sch": "7c6eb9674e77564b7a02e0a2788c608d22b83c283ec6ed02fba6fd2b54854b29",
}


def pinned(directory: Path, name: str) -> etree._Element:
    """Only the pinned version has the rule structure evaluated below."""
    data = (directory / name).read_bytes()
    if sha256(data).hexdigest() != DIGESTS[name]:
        raise ValueError(f"Unexpected digest for {name}")
    return etree.fromstring(
        data, etree.XMLParser(resolve_entities=False, no_network=True)
    )


def violations(document: etree._ElementTree, schema: etree._Element) -> list[str]:
    """Evaluate the simple contexts and XPath 2 assertions of this specific file."""
    namespaces = {n.get("prefix"): n.get("uri") for n in schema.findall("{*}ns")}
    parser = XPath2Parser(namespaces=namespaces)
    context = XPathContext(document)
    failures = []
    for rule in schema.findall(".//{*}rule"):
        for node in parser.parse("//" + rule.get("context")).select(context):
            for assertion in rule.findall("{*}assert"):
                test = parser.parse("boolean(" + assertion.get("test") + ")")
                if not test.evaluate(XPathContext(context.root, item=node)):
                    failures.append(assertion.text.strip().split()[0])
    return failures


def main() -> None:
    """Check the valid file and verify that each rule catches a damaged copy."""
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("schemas", type=Path)
    directory = cli.parse_args().schemas
    rng = etree.RelaxNG(pinned(directory, "cmi-customization.rng"))
    rules = pinned(directory, "cmif.sch")
    doc = etree.parse(FIXTURE, etree.XMLParser(resolve_entities=False, no_network=True))
    rng.assertValid(doc)
    assert not violations(doc, rules)
    broken = deepcopy(doc)
    broken.getroot().remove(broken.find("{*}teiHeader"))
    assert not rng.validate(broken)
    for action, code in (("sent", "[E0001]"), ("received", "[E0002]")):
        broken = deepcopy(doc)
        node = broken.find(f".//{{*}}correspAction[@type='{action}']")
        node.getparent().remove(node)
        assert violations(broken, rules) == [code]
    broken = deepcopy(doc)
    broken.find(".//{*}correspDesc").set("source", "#unknown")
    assert violations(broken, rules) == ["[E0003]"]
    broken = deepcopy(doc)
    broken.find(".//{*}date").attrib.clear()
    assert violations(broken, rules) == ["[E0004]"]
    broken = deepcopy(doc)
    broken.find(".//{*}bibl").set("{http://www.w3.org/XML/1998/namespace}id", "example")
    for record in broken.findall(".//{*}correspDesc"):
        record.set("source", "#example")
    assert violations(broken, rules) == ["[W0001]"]
    print("CMIF v1.1.0 fixture passed. All negative controls detected.")


if __name__ == "__main__":
    main()
