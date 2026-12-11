"""Write stress.json, an invented survey of about 300 sources across about 40 holders.

The set exists to test how the depot plan behaves at scale: one source of 211,000 entries, many sources of unknown
size, every kind of not-knowing and every status. Every name in it is invented. Parties and the source a gap row is
about are illustration fields this page reads in addition to the viewer contract.

Usage: python make_stress.py   (writes stress.json beside this script; the seed keeps the output stable)
"""

import json
import random
from pathlib import Path

SEED = 11
HOLDER_COUNT = 40
SOURCE_COUNT = 300

PLACES = [
    "Musterau",
    "Beispielfeld",
    "Probstadt",
    "Fiktivingen",
    "Annahmsdorf",
    "Exempelberg",
    "Platzhalterhof",
    "Erfundenbach",
    "Modellstein",
    "Testhausen",
    "Vorlagenfurt",
    "Entwurfsheim",
    "Skizzenburg",
    "Annahmsruh",
]
HOLDER_KINDS = [
    "Stadtarchiv",
    "Landesarchiv",
    "Pfarrarchiv",
    "Universitätsbibliothek",
    "Museum",
    "Stiftsarchiv",
    "Gemeindearchiv",
    "Landesbibliothek",
    "Diözesanarchiv",
    "Herrschaftsarchiv",
]
SOURCE_KINDS = [
    "Urkundenreihe",
    "Briefsammlung",
    "Ratsprotokolle",
    "Inventar Band {n}",
    "Nachlass {p}",
    "Kopialbuch",
    "Rechnungsbücher",
    "Findbuch zum Bestand {n}",
    "Katalog der Handschriften",
    "Matriken",
    "Zeitungsausschnitte",
    "Verzeichnis der Korrespondenz {p}",
    "Grundbuch",
    "Fotosammlung",
    "Akten der Herrschaft {o}",
]
PARTIES = [
    ("p-anna", "Anna Beispiel", "person"),
    ("p-carl", "Carl Muster", "person"),
    ("p-berta", "Berta Probe", "person"),
    ("p-dora", "Dora Annahme", "person"),
    ("p-emil", "Emil Entwurf", "person"),
    ("p-franz", "Franz Vorlage", "person"),
    ("p-fam-b", "Familie Beispiel", "family"),
    ("p-fam-m", "Familie Muster", "family"),
    ("p-verein", "Leseverein Musterau", "body"),
    ("p-druck", "Druckerei Probstadt", "body"),
    ("p-musterau", "Musterau", "place"),
    ("p-probstadt", "Probstadt", "place"),
    ("p-brief", "Brief", "subject"),
    ("p-zeitung", "Zeitungsausschnitt", "subject"),
]
DECIDERS = [
    "Archivarin, Landesarchiv Beispielland",
    "Bibliothekar, Universitätsbibliothek Probstadt",
]
PRODUCER_KEYS = {"llmAgent": "agent", "ruleProgram": "parser", "person": "expert"}


def proof(rnd: random.Random, producer: str | None = None) -> dict:
    kind = (
        producer
        or rnd.choices(["llmAgent", "ruleProgram", "person"], weights=[78, 14, 8])[0]
    )
    status = rnd.choices(
        ["proposal", "confirmed", "doubted", "rejected"], weights=[80, 12, 5, 3]
    )[0]
    if kind == "person" and status == "proposal":
        status = "confirmed"
    decision = None
    if status != "proposal":
        day = rnd.randint(2, 27)
        decision = {
            "verdict": status,
            "on": f"2026-11-{day:02d}T10:00:00Z",
            "by": rnd.choice(DECIDERS),
        }
    return {
        "asserter": "survey",
        "producer": PRODUCER_KEYS[kind],
        "producerKind": kind,
        "status": status,
        "decision": decision,
    }


def reach_row(
    rnd: random.Random, key: str, whole: bool, part: str | None, in_source: int | None
) -> dict:
    if in_source is None:
        taken, state = rnd.randint(1, 60), "notCounted"
    else:
        share = rnd.choice([0, 0.02, 0.1, 0.3, 0.6, 0.9, 1, 1])
        taken = round(in_source * share)
        state = (
            "nothingTaken"
            if taken == 0
            else ("complete" if taken >= in_source else "partlyTaken")
        )
    return {
        "key": key,
        "kind": "reach",
        "whole": whole,
        "part": None if whole else {"by": "text", "label": part},
        "unit": {"key": "unit-records", "label": "Nachweise"},
        "taken": taken,
        "inSource": in_source,
        "state": state,
        "proof": proof(rnd),
    }


def gap_row(
    rnd: random.Random, key: str, about: tuple[str, str, str], state: str
) -> dict:
    return {
        "key": key,
        "kind": "gap",
        "whole": False,
        "part": {"by": "entity", "label": about[1]},
        "about": about[0],
        "unit": None,
        "taken": None,
        "inSource": None,
        "state": state,
        "proof": proof(rnd),
    }


def contract_row(row: dict) -> dict:
    """Give a row every field of the viewer contract; notKnowing names the kind of not-knowing as the fixture does."""
    row.setdefault("query", None)
    row.setdefault("deepestLevel", None)
    row.setdefault("restricted", False)
    row["notKnowing"] = None if row["state"] == "complete" else row["state"]
    return row


def main() -> None:
    rnd = random.Random(SEED)
    holders = []
    for i in range(HOLDER_COUNT - 2):
        label = f"{HOLDER_KINDS[i % len(HOLDER_KINDS)]} {PLACES[(i * 5) % len(PLACES)]}"
        if any(h["label"] == label for h in holders):
            label += f" {i // len(PLACES) + 2}"
        holders.append({"key": f"h{i:02d}", "label": label, "kind": "node"})
    holders.append({"key": "_several", "label": "mehrere Verwahrer", "kind": "several"})
    holders.append({"key": "_none", "label": "ohne Verwahrer", "kind": "none"})

    # A few large holders and a long tail, as a regional survey would have.
    weights = [rnd.paretovariate(2.2) for _ in holders]
    sources = []
    for n in range(SOURCE_COUNT):
        holder = rnd.choices(holders, weights=weights)[0]
        pattern = SOURCE_KINDS[n % len(SOURCE_KINDS)]
        person = rnd.choice(PARTIES[:6])[1]
        title = pattern.format(n=rnd.randint(1, 40), p=person, o=rnd.choice(PLACES))
        if rnd.random() < 0.15:
            title += f", {rnd.choice(['Teil', 'Nachträge', 'Abschriften'])} {rnd.randint(1, 9)}"
        roll = rnd.random()
        if n == 17:
            in_source = 211_000
        elif roll < 0.38:
            in_source = None
        else:
            in_source = int(10 ** rnd.uniform(0.5, 4.3))
        rows = []
        if rnd.random() < 0.07:
            rows.append(
                {
                    "key": f"s{n}-whole",
                    "kind": "gap",
                    "whole": True,
                    "part": None,
                    "unit": None,
                    "taken": None,
                    "inSource": None,
                    "state": "notChecked",
                    "proof": proof(rnd, "llmAgent"),
                }
            )
        else:
            rows.append(reach_row(rnd, f"s{n}-reach", True, None, in_source))
            if rnd.random() < 0.12:
                part = rnd.choice(
                    [
                        "Register der Personen",
                        "Beilagen",
                        "Band 2",
                        "Nachträge nach 1900",
                    ]
                )
                part_size = None if rnd.random() < 0.5 else rnd.randint(5, 400)
                rows.append(reach_row(rnd, f"s{n}-part", False, part, part_size))
            for g in range(rnd.choices([0, 1, 2], weights=[72, 22, 6])[0]):
                state = rnd.choices(
                    ["notChecked", "noResult", "absenceStated"], weights=[4, 4, 2]
                )[0]
                rows.append(gap_row(rnd, f"s{n}-gap{g}", rnd.choice(PARTIES), state))
        parties = sorted(
            {rnd.choice(PARTIES)[0] for _ in range(rnd.choice([0, 1, 1, 2, 3]))}
        )
        statement = rows[0]["state"]
        sources.append(
            {
                "key": f"s{n:03d}",
                "title": title,
                "kinds": [],
                "address": None,
                "holder": holder["key"],
                "holders": [] if holder["kind"] == "none" else [holder["key"]],
                "statement": statement,
                "restricted": False,
                "rows": [contract_row(r) for r in rows],
                "parties": parties,
            }
        )

    used = {s["holder"] for s in sources}
    holders = [h for h in holders if h["key"] in used]
    out = {
        "contract": "findbuch-viewer/0.1",
        "$comment": "Invented stress set for the depot plan figure. Every name and number is invented. "
        "Written by make_stress.py; parties and about are illustration fields outside the viewer contract.",
        "case": {
            "key": "stress",
            "title": "Stresstest, erfunden",
            "language": "de",
            "invented": True,
            "countUnit": {"key": "unit-records", "label": "Nachweise"},
        },
        "producers": [
            {
                "key": "agent",
                "kind": "llmAgent",
                "label": "example-model-1",
                "version": "sha256:5555 (invented)",
            },
            {
                "key": "parser",
                "kind": "ruleProgram",
                "label": None,
                "version": "sha256:6666 (invented)",
            },
            {
                "key": "expert",
                "kind": "person",
                "label": "Archivarin, Landesarchiv Beispielland",
                "version": None,
            },
        ],
        "holders": holders,
        "parties": [
            {"key": k, "label": label, "kind": kind} for k, label, kind in PARTIES
        ],
        "sources": sources,
        "records": [],
        "links": [],
    }
    target = Path(__file__).with_name("stress.json")
    target.write_text(
        json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    rows = sum(len(s["rows"]) for s in sources)
    print(
        f"{len(holders)} holders, {len(sources)} sources, {rows} rows -> {target.name}"
    )


if __name__ == "__main__":
    main()
