# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib==7.6.0"]
# ///
"""Build the vocabulary specification page of the Findbuch model as a static site.

Data flow: model/core.ttl and model/core-shapes.ttl are parsed with rdflib. Every class, property, value list
and value of the findbuch: namespace becomes one section of index.html whose id is the local name of the term,
so that the term IRI https://chpollin.github.io/findbuch#Record leads to the section on Record once the site
is served at https://chpollin.github.io/findbuch/. The model files, the JSON-LD context and the query files
are copied unchanged beside the page, so that their addresses resolve below the same path.

Design decisions.
- Classes, properties and value lists are ordered alphabetically, as in the specifications of Dublin Core
  terms and PROV-O. The values of a list keep the order of core.ttl, which ranks the levels.
- A list is open if the shapes admit it as the object of findbuch:extends, and closed otherwise. The scope
  note of every list says the same, and tests/check_spec.py compares the two.
- Rules are taken from the shapes only where a property shape on a single path states a cardinality,
  sh:in, sh:datatype, sh:class, sh:nodeKind or a value shape that names a list. A SPARQL constraint is shown
  by its sh:message. A rule is shown at the class the shape targets, and the page says that it holds for
  subclasses as well.
- Only reader-facing content is built. Nothing from knowledge/ enters the site.
- The output folder is written into and never emptied, so a file that the model no longer has stays in a
  local build. The deployment builds from a fresh checkout.

Usage: python -X utf8 tools/build_spec.py [--out DIR]. The default output folder is _site in the
repository root, which git ignores.
"""

import argparse
import html
import re
import shutil
import sys
from collections import defaultdict
from pathlib import Path

from rdflib import OWL, RDF, RDFS, Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import DCTERMS, SKOS

ROOT = Path(__file__).resolve().parent.parent
MODEL = ROOT / "model"
CORE = MODEL / "core.ttl"
SHAPES = MODEL / "core-shapes.ttl"
COPIED = ("core.ttl", "core-shapes.ttl", "findbuch.context.jsonld")
ONTOLOGY = URIRef("https://chpollin.github.io/findbuch")
NS = "https://chpollin.github.io/findbuch#"
FB = Namespace(NS)
SH = Namespace("http://www.w3.org/ns/shacl#")
VANN = Namespace("http://purl.org/vocab/vann/")
DECLARATION = re.compile(r"^findbuch:(\S+)\s+a\s", re.MULTILINE)
MENTION = re.compile(r"findbuch:([A-Za-z][A-Za-z-]*[A-Za-z])")
STATUS = (
    "Draft. LLM agents wrote this model, and a researcher decided its terms and shape. No person with "
    "archival or library subject knowledge has reviewed it. It has been tested on invented test data."
)
READING = (
    "Every term of the model is the namespace address followed by the name of the term, and that address "
    "leads to the section of the term on this page, so https://chpollin.github.io/findbuch#Record opens "
    "the section on Record. Classes and properties are declared in RDFS, value lists and their values in "
    "SKOS. A closed list is fixed. A case may extend an open list with values in a scheme of its own that "
    "names the list with findbuch:extends. The rules come from the SHACL shapes in core-shapes.ttl and are "
    "checked without inference. A rule shown at a class holds for its subclasses as well. Where the shapes "
    "state a condition across several nodes, the page gives the message a violation reports."
)
STYLE = """
:root { color-scheme: light dark; --fg: #1b1b1b; --bg: #ffffff; --muted: #4a4a4a; --link: #0645ad;
  --rule: #d4d4d4; --mark: #0645ad; }
@media (prefers-color-scheme: dark) {
  :root { --fg: #e6e6e6; --bg: #141414; --muted: #b8b8b8; --link: #8cb4ff; --rule: #3a3a3a; --mark: #8cb4ff; }
}
body { margin: 0 auto; max-width: 62rem; padding: 1rem 1.25rem 4rem; background: var(--bg); color: var(--fg);
  font: 1rem/1.55 system-ui, -apple-system, "Segoe UI", sans-serif; }
a { color: var(--link); }
code { font-family: ui-monospace, Consolas, "Liberation Mono", monospace; font-size: 0.92em; overflow-wrap: anywhere; }
h1 { margin-bottom: 0.25rem; }
h2 { margin-top: 2.5rem; border-bottom: 1px solid var(--rule); padding-bottom: 0.25rem; }
.skip { position: absolute; left: -100rem; }
.skip:focus { left: 1rem; top: 1rem; padding: 0.5rem 0.75rem; background: var(--bg); }
.status { max-width: 48rem; }
dl.fields { display: grid; grid-template-columns: max-content 1fr; gap: 0.3rem 1.25rem; margin: 0.5rem 0 0; }
dl.fields > dt { color: var(--muted); font-weight: 600; }
dl.fields > dd { margin: 0; }
.term { margin-top: 2rem; padding-top: 0.5rem; border-top: 1px solid var(--rule); scroll-margin-top: 1rem; }
.term .term { margin-left: 1rem; }
.term:target { outline: 2px solid var(--mark); outline-offset: 0.5rem; }
.term h3, .term h4 { margin: 0; }
ul.index { display: flex; flex-wrap: wrap; gap: 0.2rem 1.1rem; margin: 0.25rem 0 0.75rem; padding: 0; list-style: none; }
ul.rules { margin: 0; padding-left: 1.1rem; }
footer { margin-top: 3rem; color: var(--muted); font-size: 0.9rem; }
@media (max-width: 40rem) {
  dl.fields { grid-template-columns: 1fr; }
  dl.fields > dd { margin-bottom: 0.4rem; }
  .term .term { margin-left: 0; }
}
"""


def _local(node: URIRef) -> str:
    return str(node).removeprefix(NS)


def _own(node: object) -> bool:
    return isinstance(node, URIRef) and str(node).startswith(NS)


def _texts(graph: Graph, node: URIRef, prop: URIRef, language: str) -> list[str]:
    return sorted(
        str(o)
        for o in graph.objects(node, prop)
        if isinstance(o, Literal) and (o.language or "en") == language
    )


def _label(graph: Graph, node: URIRef) -> str:
    for prop in (RDFS.label, SKOS.prefLabel):
        if found := _texts(graph, node, prop, "en"):
            return found[0]
    return _local(node)


class Page:
    """Hold the parsed graphs and render the fragments of the page that link terms."""

    def __init__(self, core: Graph, shapes: Graph) -> None:
        self.core = core
        self.shapes = shapes
        self.names = Graph()
        for graph in (core, shapes):
            for prefix, namespace in graph.namespaces():
                self.names.bind(prefix, namespace, override=False)
        self.terms = {
            _local(s)
            for kind in (RDFS.Class, RDF.Property, SKOS.ConceptScheme, SKOS.Concept)
            for s in core.subjects(RDF.type, kind)
            if _own(s)
        }

    def link(self, node: object) -> str:
        """Return a link to a term of the model, an external term or a literal as escaped text."""
        if _own(node) and _local(node) in self.terms:
            name = html.escape(_local(node))
            return f'<a href="#{name}"><code>findbuch:{name}</code></a>'
        if isinstance(node, URIRef):
            curie = self.names.namespace_manager.normalizeUri(node)
            shown = str(node) if curie.startswith("<") else curie
            return f'<a href="{html.escape(str(node))}"><code>{html.escape(shown)}</code></a>'
        return html.escape(str(node))

    def prose(self, text: str) -> str:
        """Escape a text and link every findbuch: term it names."""

        def replace(match: re.Match[str]) -> str:
            if match.group(1) in self.terms:
                return self.link(FB[match.group(1)])
            return match.group(0)

        return MENTION.sub(replace, html.escape(text))


def _count(minimum: int | None, maximum: int | None) -> str | None:
    if maximum == 0:
        return "none"
    if minimum and maximum is not None:
        return (
            "exactly one"
            if minimum == maximum == 1
            else f"between {minimum} and {maximum}"
        )
    if minimum:
        return "at least one" if minimum == 1 else f"at least {minimum}"
    if maximum is not None:
        return "at most one" if maximum == 1 else f"at most {maximum}"
    return None


def _value_list(shapes: Graph, node_shape: object) -> object:
    for prop in shapes.objects(node_shape, SH.property):
        if (value := shapes.value(prop, SH.hasValue)) is not None:
            return value
    return None


def _datatypes(shapes: Graph, node_shape: object) -> list[object]:
    """Return the datatypes a named value shape allows, directly or as alternatives."""
    found = list(shapes.objects(node_shape, SH.datatype))
    for head in shapes.objects(node_shape, SH["or"]):
        for member in Collection(shapes, head):
            found += list(shapes.objects(member, SH.datatype))
    return found


def _phrases(page: Page, shape: object) -> list[str]:
    """Return the simple constraints of one property shape or node shape as HTML fragments."""
    shapes = page.shapes
    phrases = []
    minimum = shapes.value(shape, SH.minCount)
    maximum = shapes.value(shape, SH.maxCount)
    if count := _count(
        None if minimum is None else int(minimum),
        None if maximum is None else int(maximum),
    ):
        phrases.append(count)
    for head in shapes.objects(shape, SH["in"]):
        values = ", ".join(page.link(v) for v in Collection(shapes, head))
        phrases.append(f"one of {values}")
    phrases += [f"datatype {page.link(d)}" for d in shapes.objects(shape, SH.datatype)]
    phrases += [f"of class {page.link(c)}" for c in shapes.objects(shape, SH["class"])]
    kinds = {
        SH.IRI: "an address",
        SH.Literal: "a literal",
        SH.BlankNode: "a blank node",
    }
    phrases += [kinds.get(k, page.link(k)) for k in shapes.objects(shape, SH.nodeKind)]
    for target in shapes.objects(shape, SH.node):
        if (listed := _value_list(shapes, target)) is not None:
            phrases.append(
                f"a value of {page.link(listed)} or of a case list that extends it"
            )
        elif datatypes := _datatypes(shapes, target):
            phrases.append("datatype " + " or ".join(page.link(d) for d in datatypes))
    return phrases


class Rules:
    """Collect the simple rules and the messages of the shapes per class and per property."""

    def __init__(self, page: Page) -> None:
        shapes = page.shapes
        self.of_class: dict[URIRef, dict[URIRef, list[str]]] = defaultdict(dict)
        self.messages: dict[URIRef, set[str]] = defaultdict(set)
        self.on_property: dict[URIRef, list[str]] = defaultdict(list)
        self.used_by: dict[URIRef, set[URIRef]] = defaultdict(set)
        self.open_lists: set[URIRef] = set()
        for target, kind in (
            (SH.targetClass, "class"),
            (SH.targetSubjectsOf, "property"),
        ):
            pairs = sorted(
                shapes.subject_objects(target), key=lambda p: (str(p[1]), str(p[0]))
            )
            for node_shape, focus in pairs:
                if not _own(focus):
                    continue
                self._collect(page, node_shape, focus, kind)

    def _collect(
        self, page: Page, node_shape: object, focus: URIRef, kind: str
    ) -> None:
        shapes = page.shapes
        messages = {
            str(shapes.value(c, SH.message))
            for c in shapes.objects(node_shape, SH.sparql)
            if shapes.value(c, SH.message) is not None
        }
        self.messages[focus] |= messages
        if kind == "property" and (node_phrases := _phrases(page, node_shape)):
            self.on_property[focus].append(
                f"A node that has it is {', '.join(node_phrases)}"
            )
        for prop_shape in shapes.objects(node_shape, SH.property):
            path = shapes.value(prop_shape, SH.path)
            if not isinstance(path, URIRef):
                continue
            self._lists(page, prop_shape, path)
            phrases = _phrases(page, prop_shape)
            if not phrases:
                continue
            if kind == "class":
                known = self.of_class[focus].setdefault(path, [])
                known += [p for p in phrases if p not in known]
            else:
                self.on_property[focus].append(
                    f"A node that has it, for {page.link(path)}, {', '.join(phrases)}"
                )

    def _lists(self, page: Page, prop_shape: object, path: URIRef) -> None:
        """Record which list a property takes its values from and which lists a case may extend."""
        shapes = page.shapes
        for head in shapes.objects(prop_shape, SH["in"]):
            for value in Collection(shapes, head):
                scheme = page.core.value(value, SKOS.inScheme)
                if scheme is not None:
                    self.used_by[scheme].add(path)
                if path == FB.extends:
                    self.open_lists.add(value)
        for target in shapes.objects(prop_shape, SH.node):
            if (listed := _value_list(shapes, target)) is not None:
                self.used_by[listed].add(path)


def _field(name: str, values: list[str], language: str = "") -> str:
    if not values:
        return ""
    lang = f' lang="{language}"' if language else ""
    if len(values) == 1:
        return f"<dt>{name}</dt><dd{lang}>{values[0]}</dd>"
    items = "".join(f"<li>{v}</li>" for v in values)
    return f'<dt>{name}</dt><dd{lang}><ul class="rules">{items}</ul></dd>'


def _common(page: Page, node: URIRef) -> list[str]:
    """Return the fields every term shows, its address, labels and documentation."""
    core = page.core
    english = _texts(core, node, RDFS.label, "en") or _texts(
        core, node, SKOS.prefLabel, "en"
    )
    german = _texts(core, node, RDFS.label, "de") or _texts(
        core, node, SKOS.prefLabel, "de"
    )
    fields = [
        _field("IRI", [f"<code>{html.escape(str(node))}</code>"]),
        _field("Name", [f"<code>findbuch:{html.escape(_local(node))}</code>"]),
        _field("Label", [html.escape(t) for t in english]),
    ]
    if german:
        fields.append(_field("German label", [html.escape(german[0])], "de"))
    fields.append(
        _field(
            "Short label",
            [html.escape(t) for t in _texts(core, node, SKOS.altLabel, "en")],
        )
    )
    fields.append(
        _field(
            "German short label",
            [html.escape(t) for t in _texts(core, node, SKOS.altLabel, "de")],
            "de",
        )
    )
    # The English text leads, and its German counterpart follows it, as the model gives both.
    for prop, name in (
        (SKOS.definition, "Definition"),
        (SKOS.scopeNote, "Scope note"),
    ):
        fields.append(
            _field(name, [page.prose(t) for t in _texts(core, node, prop, "en")])
        )
        fields.append(
            _field(
                f"German {name.lower()}",
                [page.prose(t) for t in _texts(core, node, prop, "de")],
                "de",
            )
        )
    fields.append(
        _field(
            "Comment", [page.prose(t) for t in _texts(core, node, RDFS.comment, "en")]
        )
    )
    return fields


def _links(page: Page, nodes: object) -> list[str]:
    return [page.link(n) for n in sorted(nodes, key=str)]


def _section(
    node: URIRef, heading: str, fields: list[str], level: int = 3, inner: str = ""
) -> str:
    return (
        f'<section class="term" id="{html.escape(_local(node))}">'
        f"<h{level}>{html.escape(heading)}</h{level}>"
        f'<dl class="fields">{"".join(fields)}</dl>{inner}</section>'
    )


def _rule_lines(page: Page, rules: dict[URIRef, list[str]]) -> list[str]:
    return [
        f"{page.link(path)}, {', '.join(phrases)}"
        for path, phrases in sorted(rules.items(), key=lambda item: str(item[0]))
    ]


def _class(page: Page, rules: Rules, node: URIRef) -> str:
    core = page.core
    fields = _common(page, node)
    fields.append(
        _field("Subclass of", _links(page, core.objects(node, RDFS.subClassOf)))
    )
    fields.append(
        _field(
            "Subclasses",
            _links(page, (s for s in core.subjects(RDFS.subClassOf, node) if _own(s))),
        )
    )
    fields.append(
        _field(
            "Properties with this domain",
            _links(page, core.subjects(RDFS.domain, node)),
        )
    )
    fields.append(
        _field(
            "Properties with this range", _links(page, core.subjects(RDFS.range, node))
        )
    )
    fields.append(_field("See also", _links(page, core.objects(node, RDFS.seeAlso))))
    fields.append(_field("Rules", _rule_lines(page, rules.of_class.get(node, {}))))
    fields.append(
        _field(
            "Violation messages",
            [page.prose(m) for m in sorted(rules.messages.get(node, ()))],
        )
    )
    return _section(node, _label(core, node), fields)


def _property(page: Page, rules: Rules, node: URIRef) -> str:
    core = page.core
    fields = _common(page, node)
    fields.append(_field("Domain", _links(page, core.objects(node, RDFS.domain))))
    fields.append(_field("Range", _links(page, core.objects(node, RDFS.range))))
    fields.append(
        _field("Sub-property of", _links(page, core.objects(node, RDFS.subPropertyOf)))
    )
    fields.append(
        _field(
            "Sub-properties",
            _links(
                page, (s for s in core.subjects(RDFS.subPropertyOf, node) if _own(s))
            ),
        )
    )
    lists = [s for s, used in rules.used_by.items() if node in used]
    fields.append(_field("Values from", [page.link(s) for s in sorted(lists, key=str)]))
    fields.append(_field("See also", _links(page, core.objects(node, RDFS.seeAlso))))
    on_classes = [
        f"On {page.link(c)}, {', '.join(by_path[node])}"
        for c, by_path in sorted(rules.of_class.items(), key=lambda item: str(item[0]))
        if node in by_path
    ]
    fields.append(_field("Rules", on_classes + rules.on_property.get(node, [])))
    fields.append(
        _field(
            "Violation messages",
            [page.prose(m) for m in sorted(rules.messages.get(node, ()))],
        )
    )
    return _section(node, _label(core, node), fields)


def _values(core: Graph, scheme: URIRef, order: dict[str, int]) -> list[URIRef]:
    return sorted(
        (v for v in core.subjects(SKOS.inScheme, scheme) if _own(v)),
        key=lambda v: order.get(_local(v), 0),
    )


def _scheme(page: Page, rules: Rules, node: URIRef, order: dict[str, int]) -> str:
    core = page.core
    fields = _common(page, node)
    if node in rules.open_lists:
        kind = (
            "Open. A case may extend it with a scheme of its own that names it with "
            + page.link(FB.extends)
            + "."
        )
    else:
        kind = "Closed. A case may not extend it."
    fields.append(_field("Kind of list", [kind]))
    fields.append(_field("Used by", _links(page, rules.used_by.get(node, ()))))
    values = _values(core, node, order)
    fields.append(
        _field(
            "Values",
            [", ".join(page.link(v) for v in values)]
            if values
            else ["none in the core"],
        )
    )
    inner = "".join(_value(page, v) for v in values)
    return _section(node, _label(core, node), fields, inner=inner)


def _value(page: Page, node: URIRef) -> str:
    core = page.core
    fields = _common(page, node)
    fields.append(_field("In list", _links(page, core.objects(node, SKOS.inScheme))))
    fields.append(
        _field("Broader value", _links(page, core.objects(node, SKOS.broader)))
    )
    fields.append(
        _field("Narrower values", _links(page, core.subjects(SKOS.broader, node)))
    )
    if (node, SKOS.topConceptOf, None) in core:
        fields.append(
            _field("Top value of", _links(page, core.objects(node, SKOS.topConceptOf)))
        )
    return _section(node, _label(core, node), fields, level=4)


def _index(page: Page, nodes: list[URIRef]) -> str:
    return (
        '<ul class="index">'
        + "".join(f"<li>{page.link(n)}</li>" for n in nodes)
        + "</ul>"
    )


def _header(page: Page, questions: list[str]) -> str:
    core = page.core

    def value(prop: URIRef) -> str:
        return str(core.value(ONTOLOGY, prop) or "")

    def address(prop: URIRef) -> str:
        found = core.value(ONTOLOGY, prop)
        return (
            f'<a href="{html.escape(str(found))}">{html.escape(str(found))}</a>'
            if found
            else ""
        )

    files = [
        '<a href="core.ttl">core.ttl</a>, the vocabulary in Turtle',
        '<a href="core-shapes.ttl">core-shapes.ttl</a>, the SHACL shapes',
        '<a href="findbuch.context.jsonld">findbuch.context.jsonld</a>, the JSON-LD 1.1 context',
        "Competency questions as SPARQL, "
        + ", ".join(
            f'<a href="questions/{html.escape(q)}">{html.escape(Path(q).stem)}</a>'
            for q in questions
        ),
    ]
    fields = [
        _field("Version", [html.escape(value(OWL.versionInfo))]),
        _field("Date", [html.escape(value(DCTERMS.modified))]),
        _field("Ontology", [f"<code>{html.escape(str(ONTOLOGY))}</code>"]),
        _field("This version", [a for a in [address(OWL.versionIRI)] if a]),
        _field("Prior version", [address(OWL.priorVersion)]),
        _field(
            "Namespace",
            [f"<code>{html.escape(value(VANN.preferredNamespaceUri))}</code>"],
        ),
        _field(
            "Preferred prefix",
            [f"<code>{html.escape(value(VANN.preferredNamespacePrefix))}</code>"],
        ),
        _field("Licence", [address(DCTERMS.license)]),
        _field("Creator", [html.escape(value(DCTERMS.creator))]),
        _field("Files", files),
    ]
    return (
        f"<header><h1>{html.escape(value(DCTERMS.title))}</h1>"
        f'<p class="status">{html.escape(STATUS)}</p>'
        f'<dl class="fields">{"".join(fields)}</dl></header>'
    )


def render(
    core: Graph, shapes: Graph, order: dict[str, int], questions: list[str]
) -> str:
    """Return the complete specification page."""
    page = Page(core, shapes)
    rules = Rules(page)

    def own(kind: URIRef) -> list[URIRef]:
        return sorted(
            (s for s in core.subjects(RDF.type, kind) if _own(s)),
            key=lambda s: _local(s).lower(),
        )

    classes, properties, schemes = (
        own(RDFS.Class),
        own(RDF.Property),
        own(SKOS.ConceptScheme),
    )
    lists_index = "".join(
        f"<li>{page.link(s)}{_index(page, _values(core, s, order))}</li>"
        for s in schemes
    )
    title = str(core.value(ONTOLOGY, DCTERMS.title))
    version = str(core.value(ONTOLOGY, OWL.versionInfo))
    description = str(core.value(ONTOLOGY, DCTERMS.description))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} {html.escape(version)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="alternate" type="text/turtle" href="core.ttl">
<style>{STYLE}</style>
</head>
<body>
<a class="skip" href="#sec-main">Skip to the abstract and the terms</a>
{_header(page, questions)}
<main id="sec-main">
<section id="sec-abstract"><h2>Abstract</h2><p>{page.prose(description)}</p></section>
<section id="sec-reading"><h2>How to read this page</h2><p>{page.prose(READING)}</p></section>
<section id="sec-overview"><h2>Overview of the terms</h2>
<h3>Classes</h3>{_index(page, classes)}
<h3>Properties</h3>{_index(page, properties)}
<h3>Value lists and their values</h3><ul class="rules">{lists_index}</ul>
</section>
<section id="sec-classes"><h2>Classes</h2>
{"".join(_class(page, rules, c) for c in classes)}
</section>
<section id="sec-properties"><h2>Properties</h2>
{"".join(_property(page, rules, p) for p in properties)}
</section>
<section id="sec-lists"><h2>Value lists</h2>
{"".join(_scheme(page, rules, s, order) for s in schemes)}
</section>
</main>
<footer><p>Generated from core.ttl and core-shapes.ttl by tools/build_spec.py. Text under CC BY 4.0.</p></footer>
</body>
</html>
"""


def _arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--out", type=Path, default=ROOT / "_site", help="output folder"
    )
    return parser.parse_args()


def main() -> int:
    out = _arguments().out
    for path in (CORE, SHAPES, MODEL / "findbuch.context.jsonld", MODEL / "questions"):
        if not path.exists():
            print(
                f"FAIL {path} is missing, so the model folder is incomplete",
                file=sys.stderr,
            )
            return 1
    core = Graph().parse(CORE)
    shapes = Graph().parse(SHAPES)
    order = {
        m.group(1): m.start()
        for m in DECLARATION.finditer(CORE.read_text(encoding="utf-8"))
    }
    questions = sorted(p.name for p in (MODEL / "questions").glob("*.rq"))
    (out / "questions").mkdir(parents=True, exist_ok=True)
    for name in COPIED:
        shutil.copyfile(MODEL / name, out / name)
    for name in questions:
        shutil.copyfile(MODEL / "questions" / name, out / "questions" / name)
    page = render(core, shapes, order, questions)
    (out / "index.html").write_text(page, encoding="utf-8", newline="\n")
    print(f"wrote {out / 'index.html'} and {len(COPIED) + len(questions)} copied files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
