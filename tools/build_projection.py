# /// script
# requires-python = ">=3.11"
# dependencies = ["rdflib==7.6.0", "jsonschema==4.25.0"]
# ///
"""Build the projection a Findbuch viewer reads from a built case graph, and validate it against its schema.

Regime: a single-file script of the reference building block in tools/. A case runs it on its built graph or imports
build() from it. It reads nothing of a case beyond the graph it is given and the arguments that name the case.

Data flow: the built graph (Turtle, JSON-LD or N-Triples, with the statuses tools/compute_status.py wrote) and
model/core.ttl for the labels of the model's values -> holders, sources with their reaches and gaps, records with
their datings and quantities, links and producers, each with its proof state -> one JSON object -> validation
against model/viewer.schema.json -> the file named by --out. knowledge/viewer-contract.md states the contract.

Every relation, state and count the viewer shows is computed here, so that the page computes none
(knowledge/procedure/explore.md). The decisions it takes, with their source:
- Holders follow FR-27 of knowledge/specification.md: a record takes the holders of the nearest record on its path of
  findbuch:within, itself included, whose holder connection is not rejected, and through a link of the kind part of
  that is not rejected, those of the whole. A holder text without a connection derives no holder.
- A source stands under its one holder, under the group "several holders" when its records name more than one, and
  under "no holder" when they name none. Its place is the schema:latitude and schema:longitude of the holder node,
  which the model leaves to the case, since a local node is typed outside the model (FR-25).
- A reach or gap that names no record, no part in words, no concept and no local node concerns the whole source. Every
  other one is a part, named by what it concerns.
- The state of a reach follows from its two counts: complete, partly taken, nothing taken from a counted source, or
  not counted where the entries in the source are unknown. The model requires entries taken and forbids more taken
  than the source has, so no other state exists.
- A proof state names the asserter, the producer, its kind, the status and the latest decision of a person, whose
  function stands in place of a name (FR-12). The status is read from the built graph and never computed here; a
  record or claim without one stops the build, since only tools/compute_status.py sets a status.
- A source or row named in the file given by --withhold keeps its key, counts and state and loses its title, address,
  query and part label, and its records are left out. This is where a case applies the protection rules of its
  release; the template defines none.

The build fails fast at its trust boundaries: an unreadable graph, a missing status, an unknown case language or a
projection the schema rejects stops it with a message, and nothing is written.

Usage:
    python -X utf8 tools/build_projection.py build/graph.ttl --case musterland --title "Musterland" \
        --language de --out viewer/public/cases/musterland.json
Options: --invented marks invented data, --release local|public (default local), --count-unit names the unit the
case counts in (local name of a findbuch: unit, default records), --built fixes the build time (UTC, written with Z)
for a reproducible file, --withhold names a file with one key per line. The exit code is 0 only if the projection
was written and conforms to the schema.
"""

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

import rdflib
from jsonschema import Draft202012Validator
from rdflib import RDF, RDFS, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, OWL, SKOS
from rdflib.term import Node

ROOT = Path(__file__).resolve().parent.parent
MODEL_FILE = ROOT / "model" / "core.ttl"
SCHEMA_FILE = ROOT / "model" / "viewer.schema.json"
FB = Namespace("https://chpollin.github.io/findbuch#")
SCHEMA = Namespace("https://schema.org/")
CONTRACT = "findbuch-viewer/0.1"
FORMATS = {".ttl": "turtle", ".jsonld": "json-ld", ".json": "json-ld", ".nt": "nt"}
UTC_TIME = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")
SEVERAL = "_several"
NONE = "_none"
GROUP_LABELS = {
    "de": {SEVERAL: "mehrere Verwahrer", NONE: "ohne Verwahrer"},
    "en": {SEVERAL: "several holders", NONE: "no holder"},
}
PRODUCER_KINDS = {
    FB.LLMAgent: "llmAgent",
    FB.RuleProgram: "ruleProgram",
    FB.PersonProducer: "person",
}
CLAIM_CLASSES = (
    FB.Reach,
    FB.Gap,
    FB.Quantity,
    FB.Dating,
    FB.Connection,
    FB.Reconciliation,
    FB.Representation,
    FB.Link,
)


class ProjectionError(ValueError):
    """The graph cannot be projected. Every problem is one line of the message."""

    def __init__(self, problems: list[str]) -> None:
        self.problems = problems
        super().__init__("\n".join(problems))


def fold(text: str) -> str:
    """The search form of a text: lower case, German umlauts folded, other diacritics stripped."""
    text = text.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        text = text.replace(a, b)
    text = unicodedata.normalize("NFD", text)
    return "".join(c for c in text if not unicodedata.combining(c))


def load_graph(paths: list[Path]) -> Graph:
    """Parse the graph files into one graph, keeping every literal as written."""
    graph = Graph()
    for path in paths:
        fmt = FORMATS.get(path.suffix.lower())
        if fmt is None:
            raise ValueError(
                f"{path} has no known suffix, expected one of {sorted(FORMATS)}"
            )
        rdflib.NORMALIZE_LITERALS = False
        graph.parse(path, format=fmt)
    return graph


def _local(node: Node) -> str:
    return re.split(r"[#/]", str(node).rstrip("/#"))[-1]


class _Projector:
    """Holds the graphs and the key of every node while one projection is built."""

    def __init__(self, graph: Graph, model: Graph, language: str) -> None:
        self.g = graph
        self.model = model
        self.language = language
        self.problems: list[str] = []
        names = Counter(
            _local(n)
            for n in set(graph.subjects()) | set(graph.objects(None, FB.entity))
        )
        self._unique = {name for name, count in names.items() if count == 1}

    def key(self, node: Node) -> str:
        """The local name of a node where it is unique in the graph, and its full IRI otherwise."""
        name = _local(node)
        return name if name in self._unique else str(node)

    def one(self, node: Node, prop: URIRef) -> Node | None:
        return next(iter(sorted(self.g.objects(node, prop))), None)

    def text(self, node: Node, prop: URIRef) -> str | None:
        value = self.one(node, prop)
        return str(value) if value is not None else None

    def label(self, node: Node) -> str:
        """The label of a concept, scheme or local node in the case language, from the graph or the model."""
        for source in (self.g, self.model):
            for prop in (SKOS.prefLabel, RDFS.label, SCHEMA.name, DCTERMS.title):
                values = [
                    v for v in source.objects(node, prop) if isinstance(v, Literal)
                ]
                for lang in (self.language, "en", None):
                    for v in values:
                        if v.language == lang:
                            return str(v)
                if values:
                    return str(values[0])
        return _local(node)

    def term(self, node: Node) -> dict:
        return {"key": self.key(node), "label": self.label(node)}

    def value_key(self, node: Node | None) -> str | None:
        """The part of a model value's local name after its list prefix, as status-confirmed gives confirmed."""
        return None if node is None else _local(node).split("-", 1)[-1]

    def proof(self, node: Node) -> dict:
        status = self.one(node, FB.status)
        if status is None:
            self.problems.append(
                f"{node}: no findbuch:status, so the graph is not built (run tools/compute_status.py)"
            )
        producer = self.one(node, FB.producedBy)
        decision = self._latest_decision(node)
        return {
            "asserter": self.value_key(self.one(node, FB.assertedBy)),
            "producer": self.key(producer) if producer is not None else None,
            "producerKind": self._producer_kind(producer),
            "status": self.value_key(status) or "proposal",
            "decision": decision,
        }

    def _producer_kind(self, producer: Node | None) -> str | None:
        if producer is None:
            return None
        for cls, kind in PRODUCER_KINDS.items():
            if (producer, RDF.type, cls) in self.g:
                return kind
        return None

    def _latest_decision(self, node: Node) -> dict | None:
        """The latest decision of a person on the node, which the status already follows."""
        found = []
        for decision in self.g.subjects(FB.decides, node):
            producer = self.one(decision, FB.producedBy)
            if (
                producer is None
                or (producer, RDF.type, FB.PersonProducer) not in self.g
            ):
                continue
            on = self.text(decision, FB.decidedOn)
            if on is None or not UTC_TIME.match(on):
                continue
            found.append(
                (
                    on,
                    self.value_key(self.one(decision, FB.verdict)),
                    self.text(producer, FB.function),
                )
            )
        if not found:
            return None
        on, verdict, by = max(found)
        return {"verdict": verdict, "on": on, "by": by}


def _holders_of_records(p: _Projector) -> dict[Node, set[Node]]:
    """The holders of every record under FR-27, through findbuch:within and links of the kind part of."""
    g = p.g
    own: dict[Node, set[Node]] = {}
    for conn in g.subjects(FB.role, FB["role-holder"]):
        if (conn, FB.status, FB["status-rejected"]) in g:
            continue
        for record in g.objects(conn, FB.ofRecord):
            own.setdefault(record, set()).update(g.objects(conn, FB.entity))
    wholes: dict[Node, set[Node]] = {}
    for link in g.subjects(FB.linkKind, FB["linkKind-partOf"]):
        if (link, FB.status, FB["status-rejected"]) in g:
            continue
        for whole in g.objects(link, FB.whole):
            for record in g.objects(link, FB.links):
                if record != whole:
                    wholes.setdefault(record, set()).add(whole)
    memo: dict[Node, set[Node]] = {}

    def holders(record: Node, seen: frozenset) -> set[Node]:
        if record in memo:
            return memo[record]
        if record in seen:
            return set()
        seen = seen | {record}
        found: set[Node] = set()
        step: Node | None = record
        path: set[Node] = set()
        while step is not None and step not in path:
            path.add(step)
            if own.get(step):
                found |= own[step]
                break
            step = p.one(step, FB.within)
        for whole in wholes.get(record, ()):
            found |= holders(whole, seen)
        memo[record] = found
        return found

    return {
        record: holders(record, frozenset())
        for record in g.subjects(RDF.type, FB.Record)
    }


def _record_label(p: _Projector, record: Node) -> str:
    for prop in (DCTERMS.title, DCTERMS.description, FB.quote):
        value = p.text(record, prop)
        if value:
            return value if len(value) <= 120 else value[:119] + "…"
    return p.text(record, DCTERMS.identifier) or p.key(record)


def _part(p: _Projector, node: Node) -> dict | None:
    """What a reach or gap is about when it is not the whole source, or None for the whole source."""
    record = p.one(node, FB.ofRecord)
    if record is not None:
        ident = p.text(record, DCTERMS.identifier)
        title = _record_label(p, record)
        return {
            "by": "record",
            "label": f"{ident}, {title}" if ident and ident != title else title,
        }
    words = p.text(node, FB.refersTo)
    if words:
        return {"by": "text", "label": words}
    entity = p.one(node, FB.entity)
    if entity is not None:
        return {"by": "entity", "label": p.label(entity)}
    concerns = sorted(p.g.objects(node, FB.concerns))
    if concerns:
        return {"by": "concept", "label": ", ".join(p.label(c) for c in concerns)}
    return None


def _reach_state(taken: int, in_source: int | None) -> str:
    if in_source is None:
        return "notCounted"
    if taken == in_source:
        return "complete"
    return "nothingTaken" if taken == 0 else "partlyTaken"


def _row(p: _Projector, node: Node, withheld: set[str], source_withheld: bool) -> dict:
    is_reach = (node, RDF.type, FB.Reach) in p.g
    part = _part(p, node)
    key = p.key(node)
    # A row of a withheld source is withheld too, since its part label names records of that source.
    restricted = source_withheld or key in withheld
    if restricted and part is not None:
        part = {"by": part["by"], "label": key}
    row = {
        "key": key,
        "kind": "reach" if is_reach else "gap",
        "whole": part is None,
        "part": part,
        "unit": None,
        "taken": None,
        "inSource": None,
        "deepestLevel": None,
        "state": "",
        "query": None if restricted else p.text(node, FB.query),
        "notKnowing": None,
        "restricted": restricted,
        "proof": p.proof(node),
    }
    if is_reach:
        unit = p.one(node, FB.unit)
        taken = p.one(node, FB.entriesTaken)
        in_source = p.one(node, FB.entriesInSource)
        if unit is None or taken is None:
            p.problems.append(
                f"{node}: a reach without unit or entries taken, which the shapes reject"
            )
            unit_term = {"key": "unknown", "label": "?"}
            taken_value = 0
        else:
            unit_term = p.term(unit)
            taken_value = int(taken)
        level = p.one(node, FB.deepestLevel)
        in_value = int(in_source) if in_source is not None else None
        row.update(
            unit=unit_term,
            taken=taken_value,
            inSource=in_value,
            deepestLevel=p.key(level) if level is not None else None,
            state=_reach_state(taken_value, in_value),
        )
        row["notKnowing"] = None if row["state"] == "complete" else row["state"]
    else:
        state = p.value_key(p.one(node, FB.gapKind)) or "notChecked"
        row.update(state=state, notKnowing=state)
    return row


def _statement(rows: list[dict]) -> str:
    whole = [r for r in rows if r["whole"] and r["proof"]["status"] != "rejected"]
    if whole:
        return whole[0]["state"]
    if any(r["proof"]["status"] != "rejected" for r in rows):
        return "partsOnly"
    return "noStatement"


def _dating(p: _Projector, node: Node) -> dict:
    return {
        "key": p.key(node),
        "earliest": p.text(node, FB.earliest),
        "latest": p.text(node, FB.latest),
        "precision": p.value_key(p.one(node, FB.precision)),
        "inferredBySource": p.one(node, FB.inferredBySource) == Literal(True),
        "refersTo": p.text(node, FB.refersTo),
        "proof": p.proof(node),
    }


def _quantity(p: _Projector, node: Node) -> dict:
    value = p.one(node, FB.value)
    unit = p.one(node, FB.unit)
    return {
        "key": p.key(node),
        "value": float(value) if value is not None else 0,
        "unit": p.term(unit) if unit is not None else {"key": "unknown", "label": "?"},
        "precision": p.value_key(p.one(node, FB.precision)),
        "refersTo": p.text(node, FB.refersTo),
        "proof": p.proof(node),
    }


def _by_record(p: _Projector, cls: URIRef) -> dict[Node, list[Node]]:
    out: dict[Node, list[Node]] = {}
    for node in sorted(p.g.subjects(RDF.type, cls)):
        for record in p.g.objects(node, FB.ofRecord):
            out.setdefault(record, []).append(node)
    return out


def _check_statuses(p: _Projector) -> None:
    for cls in (FB.Record, *CLAIM_CLASSES):
        for node in p.g.subjects(RDF.type, cls):
            if p.one(node, FB.status) is None:
                p.problems.append(
                    f"{node}: no findbuch:status, so the graph is not built (run tools/compute_status.py)"
                )


def build(
    graph: Graph,
    *,
    case_key: str,
    title: str,
    language: str,
    invented: bool = False,
    release: str = "local",
    count_unit: str = "records",
    built: str | None = None,
    withheld: set[str] | None = None,
    model: Graph | None = None,
) -> dict:
    """Return the projection of a built graph. Raises ProjectionError with every problem found."""
    if language not in GROUP_LABELS:
        raise ProjectionError(
            [f"language {language!r} is not one of {sorted(GROUP_LABELS)}"]
        )
    if model is None:
        rdflib.NORMALIZE_LITERALS = False
        model = Graph().parse(MODEL_FILE)
    withheld = withheld or set()
    p = _Projector(graph, model, language)
    _check_statuses(p)
    if p.problems:
        raise ProjectionError(sorted(set(p.problems)))
    g = graph

    record_holders = _holders_of_records(p)
    records_of: dict[Node, list[Node]] = {}
    for record in sorted(g.subjects(RDF.type, FB.Record)):
        source = p.one(record, FB.inSource)
        if source is not None:
            records_of.setdefault(source, []).append(record)
    rows_of: dict[Node, list[Node]] = {}
    for cls in (FB.Reach, FB.Gap):
        for node in sorted(g.subjects(RDF.type, cls)):
            source = p.one(node, FB.inSource)
            if source is not None:
                rows_of.setdefault(source, []).append(node)

    sources = []
    source_holders: dict[str, list[str]] = {}
    for source in sorted(
        g.subjects(RDF.type, FB.Source),
        key=lambda s: (p.text(s, DCTERMS.title) or "", str(s)),
    ):
        key = p.key(source)
        held = sorted(
            {
                p.key(h)
                for r in records_of.get(source, [])
                for h in record_holders.get(r, ())
            }
        )
        group = held[0] if len(held) == 1 else (SEVERAL if held else NONE)
        restricted = key in withheld
        rows = [_row(p, node, withheld, restricted) for node in rows_of.get(source, [])]
        # The whole source first, then its parts, each in the order of their keys.
        rows.sort(key=lambda r: (not r["whole"], r["key"]))
        title_text = None if restricted else p.text(source, DCTERMS.title)
        address = None if restricted else p.text(source, FB.landingPage)
        kinds = [p.label(k) for k in sorted(g.objects(source, FB.sourceKind))]
        sources.append(
            {
                "key": key,
                "title": title_text,
                "kinds": kinds,
                "address": address
                if address and re.match(r"^https?://", address)
                else None,
                "holder": group,
                "holders": held,
                "statement": _statement(rows),
                "restricted": restricted,
                "search": fold(" ".join([title_text or key, *kinds])),
                "rows": rows,
            }
        )
        source_holders[key] = held

    holders = _holders(p, sources)
    nodes = {p.key(n): n for n in g.objects(None, FB.entity)}
    labels = {key: p.label(node) for key, node in nodes.items()}
    for src in sources:
        src["search"] = fold(
            " ".join([src["search"], *(labels[h] for h in src["holders"])])
        )

    datings = _by_record(p, FB.Dating)
    quantities = _by_record(p, FB.Quantity)
    hidden_sources = {s["key"] for s in sources if s["restricted"]}
    records = []
    for record in sorted(g.subjects(RDF.type, FB.Record), key=p.key):
        source = p.one(record, FB.inSource)
        if source is None or p.key(source) in hidden_sources:
            continue
        level = p.one(record, FB.level)
        within = p.one(record, FB.within)
        dated = [_dating(p, d) for d in datings.get(record, [])]
        label = _record_label(p, record)
        ident = p.text(record, DCTERMS.identifier)
        records.append(
            {
                "key": p.key(record),
                "source": p.key(source),
                "label": label,
                "identifier": ident,
                "level": p.key(level) if level is not None else None,
                "within": p.key(within) if within is not None else None,
                "holders": sorted(p.key(h) for h in record_holders.get(record, ())),
                "selection": p.value_key(p.one(record, FB.selectionState)),
                "datings": dated,
                "quantities": [_quantity(p, q) for q in quantities.get(record, [])],
                "notKnowing": []
                if any(d["proof"]["status"] != "rejected" for d in dated)
                else ["undated"],
                "proof": p.proof(record),
                "search": fold(" ".join(filter(None, [ident, label]))),
            }
        )

    links = []
    for link in sorted(g.subjects(RDF.type, FB.Link), key=p.key):
        whole = p.one(link, FB.whole)
        original = p.one(link, FB.original)
        links.append(
            {
                "key": p.key(link),
                "kind": p.value_key(p.one(link, FB.linkKind)) or "sameThing",
                "records": sorted(p.key(r) for r in g.objects(link, FB.links)),
                "whole": p.key(whole) if whole is not None else None,
                "original": p.key(original) if original is not None else None,
                "proof": p.proof(link),
            }
        )

    producers = []
    for cls, kind in PRODUCER_KINDS.items():
        for node in sorted(g.subjects(RDF.type, cls), key=p.key):
            label = {"llmAgent": FB.llmName, "person": FB.function}.get(kind)
            producers.append(
                {
                    "key": p.key(node),
                    "kind": kind,
                    "label": p.text(node, label) if label is not None else None,
                    "version": p.text(node, FB.checksum),
                }
            )

    snapshot = next(iter(sorted(g.subjects(RDF.type, FB.Snapshot))), None)
    levels = [
        FB["level-holdingGroup"],
        FB["level-holding"],
        FB["level-part"],
        FB["level-file"],
        FB["level-piece"],
    ]
    unit_node = FB[f"unit-{count_unit}"]
    if (unit_node, None, None) not in model and (unit_node, None, None) not in g:
        raise ProjectionError(
            [
                f"count unit {count_unit!r} is not a unit of the model (findbuch:unit-{count_unit})"
            ]
        )
    if p.problems:
        raise ProjectionError(sorted(set(p.problems)))
    return {
        "contract": CONTRACT,
        "case": {
            "key": case_key,
            "title": title,
            "language": language,
            "invented": invented,
            "countUnit": p.term(unit_node),
        },
        "release": release,
        "built": built or datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "snapshot": {
            "frozen": p.text(snapshot, DCTERMS.created)
            if snapshot is not None
            else None,
            "checksum": p.text(snapshot, FB.checksum) if snapshot is not None else None,
        },
        "modelVersion": str(next(model.objects(None, OWL.versionInfo), "")),
        "levels": [p.term(level) for level in levels],
        "producers": producers,
        "holders": holders,
        "sources": sources,
        "records": records,
        "links": links,
    }


def _holders(p: _Projector, sources: list[dict]) -> list[dict]:
    """Every holder a source stands under, with its place and the counts the viewer shows at its floor."""
    out = []
    keys = sorted(
        {s["holder"] for s in sources},
        key=lambda k: (k in (SEVERAL, NONE), k == NONE, k),
    )
    nodes = {p.key(n): n for n in p.g.objects(None, FB.entity)}
    for key in keys:
        members = [s for s in sources if s["holder"] == key]
        if key in (SEVERAL, NONE):
            label, kind, place = (
                GROUP_LABELS[p.language][key],
                "several" if key == SEVERAL else "none",
                None,
            )
        else:
            node = nodes[key]
            label, kind = p.label(node), "node"
            lat, lon = p.one(node, SCHEMA.latitude), p.one(node, SCHEMA.longitude)
            place = (
                {"lat": float(lat), "lon": float(lon)}
                if lat is not None and lon is not None
                else None
            )
        statuses = Counter(r["proof"]["status"] for s in members for r in s["rows"])
        out.append(
            {
                "key": key,
                "label": label,
                "kind": kind,
                "place": place,
                "notKnowing": ["unplaced"] if kind == "node" and place is None else [],
                "search": fold(label),
                "counts": {
                    "sources": len(members),
                    "byStatement": dict(
                        sorted(Counter(s["statement"] for s in members).items())
                    ),
                    "byStatus": dict(sorted(statuses.items())),
                },
            }
        )
    return out


def schema_errors(projection: dict) -> list[str]:
    """Every place where the projection breaks model/viewer.schema.json, as path and message."""
    schema = json.loads(SCHEMA_FILE.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    return [
        f"/{'/'.join(str(x) for x in error.absolute_path)}: {error.message}"
        for error in sorted(
            validator.iter_errors(projection),
            key=lambda e: list(map(str, e.absolute_path)),
        )
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("graph", nargs="+", type=Path, help="files of the built graph")
    parser.add_argument(
        "--case",
        required=True,
        help="key of the case, lower case letters, digits and hyphens",
    )
    parser.add_argument(
        "--title", required=True, help="name of the case the viewer shows"
    )
    parser.add_argument("--language", required=True, choices=sorted(GROUP_LABELS))
    parser.add_argument(
        "--invented", action="store_true", help="the graph holds invented data"
    )
    parser.add_argument("--release", choices=["local", "public"], default="local")
    parser.add_argument("--count-unit", default="records")
    parser.add_argument(
        "--built",
        help="build time in UTC, yyyy-mm-ddThh:mm:ssZ, for a reproducible file",
    )
    parser.add_argument(
        "--withhold", type=Path, help="file with one key per line to show by key only"
    )
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    if args.built and not UTC_TIME.match(args.built):
        print(
            f"--built {args.built!r} is not written as yyyy-mm-ddThh:mm:ssZ",
            file=sys.stderr,
        )
        return 2
    try:
        withheld = set()
        if args.withhold:
            withheld = {
                line.strip()
                for line in args.withhold.read_text(encoding="utf-8").splitlines()
                if line.strip()
            }
        graph = load_graph(args.graph)
        projection = build(
            graph,
            case_key=args.case,
            title=args.title,
            language=args.language,
            invented=args.invented,
            release=args.release,
            count_unit=args.count_unit,
            built=args.built,
            withheld=withheld,
        )
    except (OSError, ValueError) as error:
        print(f"The graph could not be projected:\n{error}", file=sys.stderr)
        return 1
    errors = schema_errors(projection)
    if errors:
        print(
            "The projection breaks model/viewer.schema.json, nothing was written:",
            file=sys.stderr,
        )
        print("\n".join(errors), file=sys.stderr)
        return 1
    args.out.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.out.with_name(f".{args.out.name}.tmp")
    temporary.write_text(
        json.dumps(projection, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    temporary.replace(args.out)
    print(
        f"{args.out}: {len(projection['holders'])} holders, {len(projection['sources'])} sources, "
        f"{len(projection['records'])} records, {len(projection['links'])} links"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
