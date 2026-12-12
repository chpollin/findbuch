"""Compute the expected answers to the four task questions of the main figure from a viewer projection.

The figure variants are accepted against these answers. A fresh reader gets only a screenshot and the question,
and the reader's words are compared with the computed answer, so that the five-second test is comparable across
variants and versions. The unit of the first three answers is the row of a source as the projection lists it (a
reach or a gap), which the design book calls a source part. The fourth question has its own unit, the record per
party and source, and reads the parties of contract findbuch-viewer/0.2.

Usage: python -X utf8 design-book/figures/questions.py [projection.json] [out.json]. Defaults are the Musterland
fixture and questions.json beside the fixture. The exit code is 1 when the projection lacks a field a question
needs, so that a contract change cannot silently empty an answer.
"""

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DEFAULT_IN = ROOT / "tests" / "fixtures" / "musterland.json"
DEFAULT_OUT = DEFAULT_IN.with_name("questions.json")

# A proposal awaits a decision, and a doubted item was questioned without settling the question, so both are open.
OPEN = ("doubted", "proposal")
NOT_KNOWING = ("notCounted", "notChecked", "noResult", "absenceStated")


def part_label(row: dict) -> str:
    """Name the part of a source that a row covers, the whole source when it covers all of it."""
    if row["whole"] or not row["part"]:
        return "whole source"
    return row["part"]["label"]


def party_answer(projection: dict) -> dict:
    """Which parties occur in which sources, how many records name them there, how firmly they are identified, and
    which gaps of the survey name them. The build derives and counts all of it; this only reads and words it."""
    titles = {s["key"]: s["title"] or s["key"] for s in projection["sources"]}
    gaps = {r["key"]: r for s in projection["sources"] for r in s["rows"]}
    out = []
    for party in projection["parties"]:
        identity = party["identity"]
        by = identity["byStatus"]
        entry = {
            "party": party["label"] or party["key"],
            "kind": party["kind"],
            "identity": identity["state"],
            "openReconciliations": by.get("proposal", 0),
            "doubtedReconciliations": by.get("doubted", 0),
            "candidatesAssertedBySource": sum(
                1
                for c in identity["candidates"]
                if c["proof"]["asserter"] == "source"
                and c["proof"]["status"] != "rejected"
            ),
            "sources": [],
            "gaps": [],
        }
        for o in party["occurrences"]:
            for field in ("records", "byState", "roleOpen", "nameMatchOnly", "gaps"):
                if field not in o:
                    raise KeyError(f"occurrence of {party['key']} lacks {field}")
            if o["records"]:
                entry["sources"].append(
                    {
                        "source": titles[o["source"]],
                        "records": o["records"],
                        "doubted": o["byState"]["doubted"],
                        "unreviewed": o["byState"]["proposal"],
                        "roleOpen": o["roleOpen"],
                        "nameMatchOnly": o["nameMatchOnly"],
                    }
                )
            for key in o["gaps"]:
                row = gaps[key]
                entry["gaps"].append(
                    {
                        "source": titles[o["source"]],
                        "kind": row["state"],
                        "status": row["proof"]["status"],
                    }
                )
        out.append(entry)
    open_total = sum(e["openReconciliations"] for e in out)
    doubted_total = sum(e["doubtedReconciliations"] for e in out)
    return {
        "question": "Which parties occur in which sources, and how firmly are they identified?",
        "answer": f"{len(out)} parties; {open_total} open and {doubted_total} doubted reconciliations",
        "openReconciliations": open_total,
        "doubtedReconciliations": doubted_total,
        "parties": out,
    }


def answers(projection: dict) -> dict:
    sources = projection["sources"]
    rows = [(s, r) for s in sources for r in s["rows"]]
    for _, r in rows:
        for field in ("proof", "notKnowing", "kind", "whole"):
            if field not in r:
                raise KeyError(f"row {r.get('key')} lacks {field}")
    if "parties" not in projection:
        raise KeyError("parties, which contract findbuch-viewer/0.2 adds")

    open_rows = [(s, r) for s, r in rows if r["proof"]["status"] in OPEN]
    open_rows.sort(
        key=lambda sr: (OPEN.index(sr[1]["proof"]["status"]), sr[0]["title"])
    )
    decide = {
        "question": "Where must a person still decide?",
        "answer": f"{len(open_rows)} of {len(rows)} source parts are open",
        "byStatus": dict(Counter(r["proof"]["status"] for _, r in rows)),
        "first": [
            {
                "source": s["title"],
                "part": part_label(r),
                "status": r["proof"]["status"],
            }
            for s, r in open_rows
            if r["proof"]["status"] == "doubted"
        ],
        "sourcesWithOpenParts": sorted({s["title"] for s, _ in open_rows}),
    }

    shares = []
    for s in sources:
        for r in s["rows"]:
            if r["kind"] == "reach" and r["inSource"]:
                shares.append(
                    {
                        "source": s["title"],
                        "taken": r["taken"],
                        "inSource": r["inSource"],
                        "share": round(r["taken"] / r["inSource"], 4),
                    }
                )
    unknown = sorted({s["title"] for s, r in rows if r["notKnowing"] == "notCounted"})
    completeness = {
        "question": "How completely is a source gathered, and where is that unknown?",
        "answer": f"size unknown for {len(unknown)} sources, {sum(1 for _, r in rows if r['notKnowing'] in NOT_KNOWING)} "
        "parts carry a kind of not-knowing",
        "knownShares": sorted(shares, key=lambda x: x["share"]),
        "unknownSize": unknown,
        "notKnowing": {
            k: sorted(
                {
                    f"{s['title']}: {part_label(r)}"
                    for s, r in rows
                    if r["notKnowing"] == k
                }
            )
            for k in NOT_KNOWING
        },
    }

    decided = [(s, r) for s, r in rows if r["proof"]["decision"]]
    producers = {
        "question": "Who produced a claim, and who confirmed it?",
        "answer": f"{len(rows) - len(decided)} of {len(rows)} parts are undecided; "
        f"producer kinds {dict(Counter(r['proof']['producerKind'] for _, r in rows))}",
        "byProducerKind": dict(Counter(r["proof"]["producerKind"] for _, r in rows)),
        "decisions": [
            {
                "source": s["title"],
                "part": part_label(r),
                "verdict": r["proof"]["decision"]["verdict"],
                "by": r["proof"]["decision"]["by"],
                "on": r["proof"]["decision"]["on"][:10],
            }
            for s, r in decided
        ],
    }

    parties = party_answer(projection)

    return {
        "case": projection["case"]["key"],
        "units": {
            "decide": "source part",
            "completeness": "source part",
            "producers": "source part",
            "parties": "record per party and source",
        },
        "unit": "source part (a reach or gap row of a source)",
        "parts": len(rows),
        "sources": len(sources),
        "questions": {
            "decide": decide,
            "completeness": completeness,
            "producers": producers,
            "parties": parties,
        },
    }


def main() -> int:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_IN
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_OUT
    try:
        result = answers(json.loads(src.read_text(encoding="utf-8")))
    except KeyError as err:
        print(f"projection lacks a field: {err}", file=sys.stderr)
        return 1
    out.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    for key, q in result["questions"].items():
        print(f"{key}: {q['answer']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
