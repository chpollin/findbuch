# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib==7.6.0"]
# ///
"""Check that the specification page gives every term of the model one target and that its files are the model files.

Data flow: tools/build_spec.py builds the site into a temporary folder, model/core.ttl and model/core-shapes.ttl
are parsed on their own, and index.html is read with the HTML parser of the standard library.

Seven conditions must hold.
- Every class, property, value list and value of the findbuch: namespace has exactly one element whose id is
  its local name, so that its IRI leads to it.
- No id occurs twice on the page.
- Every link within the page names an id the page has, and every relative link names a file of the site.
- core.ttl, core-shapes.ttl, findbuch.context.jsonld and every query file are copied byte for byte, and the site
  holds no other file than these copies and index.html, so nothing from knowledge/ is published.
- The scope note of every value list starts with Open for a list the shapes let a case extend, and with Closed
  for every other list, and its German scope note with Offen or Geschlossen, since the page derives the kind of
  list from the shapes and shows both scope notes beside it.
- The page has no middle dot.
- The page names no stylesheet, script or font from another address.

Usage: python -X utf8 tests/check_spec.py. The exit code is 0 only if all seven conditions hold.
"""

import subprocess
import sys
import tempfile
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

from rdflib import RDF, RDFS, Graph, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import SKOS

ROOT = Path(__file__).resolve().parent.parent
MODEL = ROOT / "model"
BUILD = ROOT / "tools/build_spec.py"
NS = "https://chpollin.github.io/findbuch#"
FB = Namespace(NS)
SH = Namespace("http://www.w3.org/ns/shacl#")
COPIED = ("core.ttl", "core-shapes.ttl", "findbuch.context.jsonld")


class _Page(HTMLParser):
    """Collect the ids, the links and the addresses of loaded resources of a page."""

    def __init__(self) -> None:
        super().__init__()
        self.ids: list[str] = []
        self.links: list[str] = []
        self.loaded: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get("id") is not None:
            self.ids.append(values["id"])
        if tag == "a" and values.get("href") is not None:
            self.links.append(values["href"])
        if tag in ("script", "img") and values.get("src"):
            self.loaded.append(values["src"])
        if tag == "link" and values.get("rel") == "stylesheet":
            self.loaded.append(values.get("href") or "")


def _terms(core: Graph) -> list[str]:
    return sorted(
        str(s).removeprefix(NS)
        for kind in (RDFS.Class, RDF.Property, SKOS.ConceptScheme, SKOS.Concept)
        for s in core.subjects(RDF.type, kind)
        if isinstance(s, URIRef) and str(s).startswith(NS)
    )


def _list_kinds(core: Graph, shapes: Graph) -> list[str]:
    """Return a message for every list whose scope note contradicts the kind the shapes give it."""
    extendable = {
        value
        for prop in shapes.subjects(SH.path, FB.extends)
        for head in shapes.objects(prop, SH["in"])
        for value in Collection(shapes, head)
    }
    errors = []
    for scheme in core.subjects(RDF.type, SKOS.ConceptScheme):
        if not str(scheme).startswith(NS):
            continue
        words = (
            {"en": "Open", "de": "Offen"}
            if scheme in extendable
            else {"en": "Closed", "de": "Geschlossen"}
        )
        for language, expected in words.items():
            notes = [
                str(n)
                for n in core.objects(scheme, SKOS.scopeNote)
                if (n.language or "en") == language
            ]
            if not any(n.startswith(expected) for n in notes):
                errors.append(
                    f"the {language} scope note of {scheme} does not start with {expected}"
                )
    return errors


def _files(site: Path) -> list[str]:
    """Return a message for every copy that differs from the model and every file that is no copy."""
    expected = {name: MODEL / name for name in COPIED}
    expected |= {
        f"questions/{p.name}": p for p in sorted((MODEL / "questions").glob("*.rq"))
    }
    errors = [
        f"{name} differs from the model file"
        for name, source in expected.items()
        if not (site / name).is_file()
        or (site / name).read_bytes() != source.read_bytes()
    ]
    built = {p.relative_to(site).as_posix() for p in site.rglob("*") if p.is_file()}
    errors += [
        f"the site holds {name}, which is no copy of the model"
        for name in sorted(built - expected.keys() - {"index.html"})
    ]
    return errors


def main() -> int:
    core = Graph().parse(MODEL / "core.ttl")
    shapes = Graph().parse(MODEL / "core-shapes.ttl")
    with tempfile.TemporaryDirectory() as folder:
        site = Path(folder)
        run = subprocess.run(
            [sys.executable, "-X", "utf8", str(BUILD), "--out", str(site)],
            capture_output=True,
            text=True,
            check=False,
        )
        if run.returncode != 0:
            print(
                f"FAIL the build exited with {run.returncode}\n{run.stdout}{run.stderr}"
            )
            return 1
        text = (site / "index.html").read_text(encoding="utf-8")
        page = _Page()
        page.feed(text)
        errors = _files(site)
        counts = Counter(page.ids)
        terms = _terms(core)
        errors += [
            f"term {t} has {counts[t]} elements with its id"
            for t in terms
            if counts[t] != 1
        ]
        errors += [
            f"id {i} occurs {n} times" for i, n in sorted(counts.items()) if n > 1
        ]
        internal = [link for link in page.links if link.startswith("#")]
        errors += [
            f"link {link} has no target"
            for link in sorted(set(internal))
            if link[1:] not in counts
        ]
        relative = [
            link
            for link in page.links
            if not link.startswith("#")
            and "://" not in link
            and not link.startswith("mailto:")
        ]
        errors += [
            f"link {link} names no file of the site"
            for link in sorted(set(relative))
            if not (site / link.partition("#")[0]).is_file()
        ]
        errors += _list_kinds(core, shapes)
        if "·" in text:
            errors.append("the page has a middle dot")
        errors += [
            f"the page loads {address} from another address"
            for address in page.loaded
            if "://" in address or address.startswith("//")
        ]
    for error in errors:
        print(f"FAIL {error}")
    print(
        f"terms {len(terms)}, ids {len(counts)}, internal links {len(internal)}, "
        f"relative links {len(relative)}, errors {len(errors)}"
    )
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
