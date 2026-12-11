# /// script
# requires-python = ">=3.12"
# dependencies = ["rdflib>=7"]
# ///
"""Generate tokens.json, measurements.json and labels.json, and search the data hues.

Purpose: tokens.css is the only place where a token value is defined. This script reads it, writes
the same tokens in the Design Tokens Format Module 2025.10 (``$value``, ``$type``, aliases in curly
braces) to ``tokens.json``, measures every colour role against the surfaces it stands on, and writes
those figures together with the perception check to ``measurements.json``, which the design book
shows. It exits with status 1 when a value falls below its threshold, so no unmeasured value reaches
an interface. All files lie in design/ at the repository root, which the design book and the viewer
both read.

Data flow: tokens.css -> parsed tier blocks -> resolved OKLCH values per mode -> contrast (WCAG 2.2)
and OKLab distances under simulated colour vision -> tokens.json, measurements.json, stdout.

labels.json maps every role of the interfaces to its concept in ../model/core.ttl, with the label
and the definition per language, so that every interface takes its role words and definitions from
the model. Roles the model does not define carry the words of the page in PAGE_ROLES, and every
role carries the name of its sign in SIGN_NAMES, for tooltips and text alternatives.

Usage, from any directory:
    python design/tokens.py            write the three files and check every threshold
    python design/tokens.py --search   rerun the search for the entity hues and the KI violet per
                                       mode and print the values to copy into tokens.css

Decisions:
- Regime: single-file script, no project manifest, because nothing imports it. rdflib reads the
  Turtle model, because a hand-written reader for multi-line Turtle statements would be fragile.
- Roles map to concepts in one table, ROLE_CONCEPTS. Roles without a concept stay in NOT_IN_MODEL
  with the reason, and the page keeps its own words for them.
- tokens.css marks each block with a comment ``@tier primitive|semantic|component`` and, for
  semantic blocks, a mode ``light``, ``dark`` or ``shared``. The parser reads only these flat blocks.
- The format has no modes, so the semantic tier appears twice, as the groups ``light`` and ``dark``
  with the same role names; mode-dependent component colours live inside those groups as well.
- Glyph and texture roles have no type in the format and stay out of tokens.json. Each interface
  draws them (SIGNS in design-book/book.js, the symbols and the scene of the viewer), and
  labels.json names them.
- Colour vision deficiency is simulated with the matrices of Machado, Oliveira and Fernandes (2009)
  at severity 1.0, applied in linear sRGB; greyscale uses the WCAG luminance weights. Distance is the
  Euclidean OKLab distance times 100. It ranks palettes; no published threshold for small marks is
  claimed.
- The search maximises the smallest pairwise distance among the five entity hues, the KI violet and
  the error red of the mode, taken over normal vision, protanopia and deuteranopia. Tritanopia and
  greyscale are reported only. The three design-book variants had each searched their own values;
  this search replaces them with one set per mode.
"""

from __future__ import annotations

import itertools
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CSS = ROOT / "tokens.css"

Vec = tuple[float, float, float]

MATRICES: dict[str, tuple[Vec, Vec, Vec]] = {
    "protanopia": (
        (0.152286, 1.052583, -0.204868),
        (0.114503, 0.786281, 0.099216),
        (-0.003882, -0.048116, 1.051998),
    ),
    "deuteranopia": (
        (0.367322, 0.860646, -0.227968),
        (0.280085, 0.672501, 0.047413),
        (-0.011820, 0.042940, 0.968881),
    ),
    "tritanopia": (
        (1.255528, -0.076749, -0.178779),
        (-0.078411, 0.930809, 0.147602),
        (0.004733, 0.691367, 0.303900),
    ),
    "greyscale": (
        (0.2126, 0.7152, 0.0722),
        (0.2126, 0.7152, 0.0722),
        (0.2126, 0.7152, 0.0722),
    ),
}
VISIONS = ("normal", "protanopia", "deuteranopia", "tritanopia", "greyscale")
SCORED = ("normal", "protanopia", "deuteranopia")
# Floor for the smallest distance under the scored visions. It is a decision of this design book, set
# just below what the search reaches in both modes, so that a later change of a hue cannot lower it
# unnoticed. It is not a perceptual threshold taken from the literature.
DISTANCE_FLOOR = 8.0

SIGN, TEXT = 3.0, 4.5
ENTITIES = ("person", "family", "body", "place", "subject")
# The set whose smallest distance is maximised and reported: the hues that meet in legend, table and
# detail, plus the error red, which an entity hue must not resemble.
PERCEPTION_SET = (
    *(f"entity.{k}" for k in ENTITIES),
    "provenance.ai-generated",
    "feedback.error",
)


# Colour arithmetic.


def oklch_to_linear(lch: Vec) -> Vec:
    lightness, chroma, hue = lch
    a, b = chroma * math.cos(math.radians(hue)), chroma * math.sin(math.radians(hue))
    l_ = (lightness + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (lightness - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (lightness - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (
        4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
        -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
        -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_,
    )


def clamp(rgb: Vec) -> Vec:
    return (min(1.0, max(0.0, rgb[0])), min(1.0, max(0.0, rgb[1])), min(1.0, max(0.0, rgb[2])))


def in_gamut(rgb: Vec, eps: float = 1e-4) -> bool:
    return all(-eps <= c <= 1 + eps for c in rgb)


def linear_to_oklab(rgb: Vec) -> Vec:
    r, g, b = clamp(rgb)
    lms = (
        0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b,
        0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b,
        0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b,
    )
    l_, m_, s_ = (math.copysign(abs(v) ** (1 / 3), v) for v in lms)
    return (
        0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
        1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
        0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_,
    )


def luminance(rgb: Vec) -> float:
    r, g, b = clamp(rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(x: Vec, y: Vec) -> float:
    hi, lo = sorted((luminance(x), luminance(y)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def simulate(rgb: Vec, vision: str) -> Vec:
    c = clamp(rgb)
    if vision == "normal":
        return c
    m = MATRICES[vision]
    return clamp(
        tuple(m[i][0] * c[0] + m[i][1] * c[1] + m[i][2] * c[2] for i in range(3))  # type: ignore[arg-type]
    )


def distance(a: Vec, b: Vec) -> float:
    return 100 * math.dist(linear_to_oklab(a), linear_to_oklab(b))


def hex_of(rgb: Vec) -> str:
    def enc(c: float) -> int:
        return round(255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055))

    return "#{:02x}{:02x}{:02x}".format(*(enc(c) for c in clamp(rgb)))


def css_oklch(lch: Vec) -> str:
    return f"oklch({lch[0] * 100:g}% {lch[1]:g} {lch[2]:g})"


def parse_oklch(value: str) -> Vec | None:
    m = re.fullmatch(r"oklch\(\s*([\d.]+)%\s+([\d.]+)\s+([\d.]+)\s*\)", value.strip())
    return (float(m[1]) / 100, float(m[2]), float(m[3])) if m else None


# Reading tokens.css.


def _blocks(text: str) -> list[tuple[str, str, dict[str, str]]]:
    """Return (tier, mode, declarations) for every block that carries an @tier comment."""
    out = []
    pattern = r"/\*\s*@tier[ \t]+(\w+)(?:[ \t]+(\w+))?[^*]*\*/\s*[^{]+\{([^}]*)\}"
    for tier, mode, body in re.findall(pattern, text):
        body = re.sub(r"/\*.*?\*/", "", body, flags=re.S)
        decls = dict(re.findall(r"--([\w-]+)\s*:\s*([^;]+);", body))
        out.append((tier, mode or "shared", {k: " ".join(v.split()) for k, v in decls.items()}))
    if not out:
        sys.exit("tokens.css: no block marked with @tier, nothing to read")
    return out


def _path(name: str, tier: str) -> str:
    """Map a custom property to its token path, e.g. entity-person-tint -> entity.person-tint."""
    if tier == "primitive":
        family, _, step = name.removeprefix("p-").rpartition("-")
        return f"primitive.{family}.{step}"
    group, _, rest = name.partition("-")
    return f"{group}.{rest}" if tier == "semantic" else f"component.{group}.{rest}"


class Tokens:
    """The parsed token set with a resolver per mode."""

    def __init__(self, text: str) -> None:
        self.blocks = _blocks(text)
        self.prim: dict[str, str] = {}
        self.sem: dict[str, dict[str, str]] = {"light": {}, "dark": {}, "shared": {}}
        self.comp: dict[str, str] = {}
        for tier, mode, decls in self.blocks:
            if tier == "primitive":
                self.prim.update(decls)
            elif tier == "semantic":
                self.sem[mode].update(decls)
            else:
                self.comp.update(decls)
        missing = set(self.sem["light"]) ^ set(self.sem["dark"])
        if missing:
            sys.exit(f"tokens.css: roles defined in one mode only: {', '.join(sorted(missing))}")

    def tier_of(self, name: str) -> str:
        if name in self.prim:
            return "primitive"
        if name in self.comp:
            return "component"
        return "semantic"

    def raw(self, name: str, mode: str) -> str:
        for table in (self.sem[mode], self.sem["shared"], self.comp, self.prim):
            if name in table:
                return table[name]
        sys.exit(f"tokens.css: unknown custom property --{name}")

    def resolve(self, name: str, mode: str, seen: tuple[str, ...] = ()) -> str:
        if name in seen:
            sys.exit(f"tokens.css: circular alias at --{name}")
        value = self.raw(name, mode)
        ref = re.fullmatch(r"var\(--([\w-]+)\)", value)
        return self.resolve(ref[1], mode, (*seen, name)) if ref else value

    def chain(self, name: str, mode: str) -> list[str]:
        """The alias chain of a property, from itself to the primitive."""
        out = [name]
        while ref := re.fullmatch(r"var\(--([\w-]+)\)", self.raw(out[-1], mode)):
            out.append(ref[1])
        return out

    def rgb(self, name: str, mode: str) -> Vec:
        lch = parse_oklch(self.resolve(name, mode))
        if lch is None:
            sys.exit(f"tokens.css: --{name} is no OKLCH colour in {mode} mode")
        return oklch_to_linear(lch)

    def colour_roles(self) -> list[str]:
        roles = [*self.sem["light"], *self.sem["shared"]]
        return [r for r in roles if parse_oklch(self.resolve(r, "light"))]


# tokens.json


def _value(value: str) -> tuple[str, object] | None:
    lch = parse_oklch(value)
    if lch:
        rgb = oklch_to_linear(lch)
        return "color", {"colorSpace": "oklch", "components": [lch[0], lch[1], lch[2]], "hex": hex_of(rgb)}
    m = re.fullmatch(r"(-?[\d.]+)(px|rem)", value)
    if m:
        return "dimension", {"value": float(m[1]) if "." in m[1] else int(m[1]), "unit": m[2]}
    if re.fullmatch(r"-?[\d.]+", value):
        return "number", float(value)
    if "," in value:
        return "fontFamily", [p.strip().strip('"') for p in value.split(",")]
    return None


def _put(tree: dict, path: str, token: dict) -> None:
    *groups, leaf = path.split(".")
    for g in groups:
        tree = tree.setdefault(g, {})
    tree[leaf] = token


def build_json(t: Tokens) -> dict:
    out: dict = {
        "$description": (
            "Colour and dimension tokens of the Findbuch family, generated from tokens.css by "
            "tools/tokens.py. The groups light and dark hold the same semantic roles with the values "
            "of each mode. Glyph and texture roles have no type in this format; each interface "
            "draws them, and labels.json names them."
        ),
    }
    for name, value in t.prim.items():
        typed = _value(value)
        if typed:
            _put(out, _path(name, "primitive"), {"$type": typed[0], "$value": typed[1]})

    def ref(target: str, mode: str) -> str:
        tier = t.tier_of(target)
        p = _path(target, tier)
        return "{" + (p if tier == "primitive" else f"{mode}.{p}") + "}"

    for mode in ("light", "dark"):
        group = out.setdefault(mode, {})
        for name in [*t.sem[mode], *t.sem["shared"]]:
            raw = t.raw(name, mode)
            target = re.fullmatch(r"var\(--([\w-]+)\)", raw)
            typed = _value(t.resolve(name, mode))
            if not typed:
                continue
            token = {"$type": typed[0], "$value": ref(target[1], mode) if target else typed[1]}
            _put(group, _path(name, "semantic"), token)
        for name, raw in t.comp.items():
            target = re.fullmatch(r"var\(--([\w-]+)\)", raw)
            if target and t.tier_of(target[1]) == "semantic":
                typed = _value(t.resolve(name, mode))
                if typed:
                    _put(group, _path(name, "component"), {"$type": typed[0], "$value": ref(target[1], mode)})
    for name, raw in t.comp.items():
        target = re.fullmatch(r"var\(--([\w-]+)\)", raw)
        if target and t.tier_of(target[1]) == "semantic":
            continue
        typed = _value(t.resolve(name, "light"))
        if typed:
            value = ref(target[1], "light") if target else typed[1]
            _put(out, _path(name, "component"), {"$type": typed[0], "$value": value})
    return out


# Thresholds. A sign role must reach 3:1 against ground and plate, a text role 4.5:1 against ground;
# entity signs also against their tint, and ink against every tint it stands on.


def checks(t: Tokens) -> list[tuple[str, str, float]]:
    """(role, surface, needed) for every pair the page puts together."""
    out: list[tuple[str, str, float]] = []
    for k in ENTITIES:
        role = f"entity-{k}"
        out += [(role, "surface-ground", SIGN), (role, "surface-plate", SIGN), (role, f"{role}-tint", SIGN)]
        out.append(("text-ink", f"{role}-tint", TEXT))
    for role in ("provenance-ai-generated",):
        out += [(role, "surface-ground", SIGN), (role, "surface-plate", SIGN)]
    text_roles = (
        "text-ink",
        "text-muted",
        "provenance-ai-generated-text",
        "interaction-accent",
        "feedback-error",
    )
    out += [(role, "surface-ground", TEXT) for role in text_roles]
    out += [
        ("text-ink", "surface-plate", TEXT),
        ("text-muted", "surface-plate", TEXT),
        ("interaction-accent", "interaction-accent-soft", TEXT),
        ("text-ink", "interaction-accent-soft", TEXT),
        ("surface-plate-edge", "surface-ground", SIGN),
    ]
    return out


def perception(t: Tokens, mode: str) -> dict:
    names = {p: p.replace(".", "-") for p in PERCEPTION_SET}
    rgb = {p: t.rgb(n, mode) for p, n in names.items()}
    accent = t.rgb("interaction-accent", mode)
    out = {}
    for vision in VISIONS:
        sims = {p: simulate(c, vision) for p, c in rgb.items()}
        d, a, b = min((distance(sims[a], sims[b]), a, b) for a, b in itertools.combinations(sims, 2))
        ai = sims["provenance.ai-generated"]
        out[vision] = {
            "minDistance": round(d, 1),
            "closestPair": [a, b],
            "accentToAi": round(distance(simulate(accent, vision), ai), 1),
            "simulated": {p: hex_of(c) for p, c in sims.items()},
        }
    return out


def measure(t: Tokens) -> tuple[dict, list[str]]:
    problems: list[str] = []
    report: dict = {
        "source": "tokens.css",
        "method": {
            "contrast": "WCAG 2.2 relative luminance",
            "simulation": "Machado, Oliveira and Fernandes (2009), severity 1.0, linear sRGB",
            "distance": "Euclidean OKLab distance times 100",
            "scored": list(SCORED),
            "distanceFloor": DISTANCE_FLOOR,
            "set": list(PERCEPTION_SET),
        },
        "matrices": {k: [list(r) for r in v] for k, v in MATRICES.items()},
        "modes": {},
    }
    for name, value in t.prim.items():
        lch = parse_oklch(value)
        if lch and not in_gamut(oklch_to_linear(lch)):
            problems.append(f"--{name} {value} lies outside sRGB")
    for mode in ("light", "dark"):
        roles: dict = {}
        for name in t.colour_roles():
            value = t.resolve(name, mode)
            roles[_path(name, "semantic")] = {
                "value": value,
                "hex": hex_of(t.rgb(name, mode)),
                "chain": [_path(n, t.tier_of(n)) for n in reversed(t.chain(name, mode))],
                "usedBy": [_path(c, "component") for c, raw in t.comp.items() if raw == f"var(--{name})"],
                "against": {},
            }
        for role, surface, need in checks(t):
            ratio = contrast(t.rgb(role, mode), t.rgb(surface, mode))
            entry = roles[_path(role, "semantic")]
            entry["against"][_path(surface, "semantic")] = {"ratio": round(ratio, 2), "needed": need}
            if ratio < need:
                problems.append(f"{mode}: --{role} on --{surface} {ratio:.2f}:1, needs {need}:1")
        seen = perception(t, mode)
        for vision in SCORED:
            if seen[vision]["minDistance"] < DISTANCE_FLOOR:
                problems.append(
                    f"{mode}: smallest distance under {vision} "
                    f"{seen[vision]['minDistance']}, floor {DISTANCE_FLOOR}"
                )
        report["modes"][mode] = {"roles": roles, "perception": seen}
    return report, problems


# Search.

# Hue range, lightness range per mode, minimum chroma. The ranges keep each family recognisable by its
# name, amber light and saturated so that it does not turn brown. The violet sign is held lighter and
# more saturated than the earlier proposals (36 to 56 percent lightness), so that it reads as the KI
# colour; its word gets a darker text value of its own.
FAMILIES = {
    "person": ((184, 206), {"light": (0.44, 0.66), "dark": (0.66, 0.90)}, 0.08),
    "family": ((62, 86), {"light": (0.60, 0.74), "dark": (0.70, 0.92)}, 0.12),
    "body": ((26, 46), {"light": (0.46, 0.68), "dark": (0.62, 0.86)}, 0.11),
    "place": ((136, 166), {"light": (0.38, 0.66), "dark": (0.62, 0.90)}, 0.09),
    "subject": ((338, 358), {"light": (0.42, 0.70), "dark": (0.62, 0.88)}, 0.14),
    "ai": ((290, 310), {"light": (0.62, 0.72), "dark": (0.64, 0.80)}, 0.2),
}
TINT = {"light": (0.955, 0.02), "dark": (0.29, 0.045)}


def _candidates(t: Tokens, mode: str, family: str) -> list[tuple[Vec, dict[str, Vec]]]:
    (h0, h1), lrange, cmin = FAMILIES[family][0], FAMILIES[family][1][mode], FAMILIES[family][2]
    ground, plate = t.rgb("surface-ground", mode), t.rgb("surface-plate", mode)
    out = []
    for li in range(round(lrange[0] * 100), round(lrange[1] * 100) + 1):
        for ci in range(round(cmin * 100), 23):
            for hue in range(h0, h1 + 1, 4):
                lch = (li / 100, ci / 100, float(hue % 360))
                lin = oklch_to_linear(lch)
                if not in_gamut(lin):
                    continue
                surfaces = [ground, plate]
                if family != "ai":
                    tint = oklch_to_linear((TINT[mode][0], TINT[mode][1], lch[2]))
                    if not in_gamut(tint):
                        continue
                    surfaces.append(tint)
                if min(contrast(lin, s) for s in surfaces) < SIGN:
                    continue
                # In light mode the KI sign stays below text contrast, so that it is lighter than the
                # word KI, which gets its own darker text value.
                if family == "ai" and mode == "light" and contrast(lin, ground) >= TEXT:
                    continue
                out.append((lch, {v: linear_to_oklab(simulate(lin, v)) for v in SCORED}))
    return out


def _text_for(t: Tokens, mode: str, lch: Vec) -> Vec:
    """The violet text value of the word KI, at the same hue.

    Light mode: the lightest value at or below the sign that reaches 4.6:1 against ground. Dark mode: at
    least eight points lighter than the sign and at 4.6:1 or more, so the word stays its own value.
    """
    ground = t.rgb("surface-ground", mode)
    start = round(lch[0] * 100)
    steps = range(start, 0, -1) if mode == "light" else range(start + 8, 100)
    for li in steps:
        for c in (lch[1], lch[1] - 0.02, lch[1] - 0.04, lch[1] - 0.06, lch[1] - 0.08):
            cand = (li / 100, round(c, 2), lch[2])
            lin = oklch_to_linear(cand)
            if in_gamut(lin) and contrast(lin, ground) >= 4.6:
                return cand
    sys.exit("no violet text value reaches 4.6:1")


def search(t: Tokens) -> None:
    for mode in ("light", "dark"):
        error_v = {v: linear_to_oklab(simulate(t.rgb("feedback-error", mode), v)) for v in SCORED}
        grid = {f: _candidates(t, mode, f) for f in FAMILIES}
        for f, c in grid.items():
            if not c:
                sys.exit(f"{mode}: no candidate for {f} meets the thresholds")

        def pair_min(a: dict[str, Vec], b: dict[str, Vec]) -> float:
            return min(100 * math.dist(a[v], b[v]) for v in SCORED)

        def score(pick: dict[str, tuple[Vec, dict[str, Vec]]], error_v: dict[str, Vec] = error_v) -> float:
            labs = [p[1] for p in pick.values()] + [error_v]
            return min(pair_min(a, b) for a, b in itertools.combinations(labs, 2))

        rng = random.Random(11)
        best_score, best_pick = -1.0, {}
        for _ in range(24):
            pick = {f: rng.choice(c) for f, c in grid.items()}
            for _ in range(6):
                for fam, cands in grid.items():
                    others = [p[1] for f, p in pick.items() if f != fam] + [error_v]
                    base = min(pair_min(a, b) for a, b in itertools.combinations(others, 2))
                    pick[fam] = max(
                        cands, key=lambda c, o=others, b=base: min(b, *(pair_min(c[1], x) for x in o))
                    )
            if (s := score(pick)) > best_score:
                best_score, best_pick = s, dict(pick)
        print(f"== {mode}: smallest distance over {', '.join(SCORED)} = {best_score:.1f}")
        ground = t.rgb("surface-ground", mode)
        for fam, (lch, _) in best_pick.items():
            lin = oklch_to_linear(lch)
            line = f"  {fam:8s} {css_oklch(lch):26s} {contrast(lin, ground):5.2f}:1"
            if fam == "ai":
                text = _text_for(t, mode, lch)
                line += f"   text {css_oklch(text)} {contrast(oklch_to_linear(text), ground):.2f}:1"
            else:
                line += f"   tint {css_oklch((TINT[mode][0], TINT[mode][1], lch[2]))}"
            print(line)


# Labels from the model.

MODEL = ROOT.parent / "model" / "core.ttl"
FINDBUCH = "https://chpollin.github.io/findbuch#"
LANGS = ("de", "en")
# Role of the page -> concept or class of the model. Producer kinds are classes and carry rdfs:label.
ROLE_CONCEPTS = {
    "survey.taken": "entriesTaken",
    "survey.not-checked": "gapKind-notChecked",
    "survey.no-result": "gapKind-noResult",
    "survey.absence-stated": "gapKind-absenceStated",
    "status.confirmed": "status-confirmed",
    "status.confirmed-by-rule": "status-confirmedByRule",
    "status.proposal": "status-proposal",
    "status.doubted": "status-doubted",
    "status.rejected": "status-rejected",
    "producer.person": "PersonProducer",
    "producer.rule": "RuleProgram",
    "provenance.ai-generated": "LLMAgent",
    # Words of the parties of the work page: the roles of the model, how the identity of a node is controlled and
    # the kind of a match. They have no sign of their own and stand as words.
    "role.holder": "role-holder",
    "role.creator": "role-creator",
    "role.sender": "role-sender",
    "role.addressee": "role-addressee",
    "role.subject": "role-subject",
    "identity.authority": "identityControl-authority",
    "identity.source-term": "identityControl-sourceTerm",
    "identity.name-match": "identityControl-nameMatch",
    "match.same": "matchKind-same",
    "match.part-of": "matchKind-partOf",
}
NOT_IN_MODEL = {
    "survey.in-source": {
        "en": "derived on the page as entries in the source minus entries taken",
        "de": "auf der Seite abgeleitet, Einträge der Quelle abzüglich der übernommenen",
    },
    "survey.not-counted": {
        "en": "the model allows leaving the count of the source out, without a concept for it",
        "de": "das Modell erlaubt, die Zahl der Quelle wegzulassen, ohne eigenen Begriff dafür",
    },
    "provenance.ai-generated.word": {
        "en": "the fixed word AI beside the sparkle",
        "de": "das feste Wort KI neben dem Funken",
    },
    **{
        f"entity.{kind}": {
            "en": "local nodes are typed by schema.org classes outside the model",
            "de": "lokale Knoten sind mit Klassen von schema.org außerhalb des Modells typisiert",
        }
        for kind in ("person", "family", "body", "place", "subject")
    },
    "interaction.accent": {"en": "a role of the interface", "de": "eine Rolle der Bedienung"},
    "feedback.error": {
        "en": "a role of feedback to the reader",
        "de": "eine Rolle der Rückmeldung an die Lesenden",
    },
}
# Roles of the design system that the Findbuch interface does not use.
UNUSED = {
    "review.human-verified": {
        "en": "the status list of the Findbuch already records the decision of a person",
        "de": "die Statusliste des Findbuchs hält die Entscheidung einer Person schon fest",
    },
}
# Interface words decided outside the model. The provenance role reads KI-erzeugt and AI-generated on the page
# (decision of the Human User, 11 December 2026); the model label stays visible in the specimen.
PAGE_WORDS = {
    "provenance.ai-generated": {"de": "KI-erzeugt", "en": "AI-generated"},
}
# Words and definitions of the roles the model does not define, as the design book set them on 11 December 2026.
PAGE_ROLES = {
    "survey.in-source": {
        "word": {"de": "nur in der Quelle", "en": "only in the source"},
        "definition": {
            "de": "Einträge, die die Quelle zählt und die Erhebung nicht übernommen hat.",
            "en": "Entries the source counts and the survey did not take.",
        },
    },
    "survey.not-counted": {
        "word": {"de": "nicht gezählt", "en": "not counted"},
        "definition": {
            "de": "Den Umfang der Quelle hat niemand gezählt.",
            "en": "Nobody counted the extent of the source.",
        },
    },
}
# The name of the sign of every role, for the one-line tooltip of a legend entry and for text alternatives.
SIGN_NAMES = {
    "survey.taken": {"de": "volle Marken", "en": "solid marks"},
    "survey.in-source": {"de": "hohle Marken", "en": "hollow marks"},
    "survey.not-counted": {"de": "gepunktete Kappe", "en": "dotted cap"},
    "survey.not-checked": {"de": "Drahtgitter", "en": "wireframe"},
    "survey.no-result": {"de": "Bodenschlitz mit Kreuz", "en": "floor slot with cross"},
    "survey.absence-stated": {"de": "Bodenschlitz mit Strich", "en": "floor slot with dash"},
    "status.confirmed": {"de": "volle Platte", "en": "solid plate"},
    "status.confirmed-by-rule": {"de": "volle Platte mit Aussparung", "en": "solid plate with notch"},
    "status.proposal": {"de": "schraffierte Platte", "en": "hatched plate"},
    "status.doubted": {
        "de": "licht schraffierte Platte mit Fragezeichen",
        "en": "lightly hatched plate with question mark",
    },
    "status.rejected": {"de": "gestrichelte Platte", "en": "dashed plate"},
    "producer.person": {"de": "Kreis", "en": "circle"},
    "producer.rule": {"de": "Quadrat", "en": "square"},
    "provenance.ai-generated": {"de": "vierzackiger Funken", "en": "four-pointed sparkle"},
}
# A tooltip is one line. A definition serves as tooltip only up to this length and only when it names no identifier
# of the model, since code identifiers stay out of the reading layer (yardstick rules 27 and 30). Longer definitions
# stay in labels.json for the specimen of the design book.
TIP_LIMIT = 150
IDENTIFIER = re.compile(r"\b[a-z][\w-]*:[A-Za-z]")


def labels() -> tuple[dict, list[str]]:
    """Read label, short label (skos:altLabel) and definition per language for every mapped role."""
    from rdflib import Graph, Literal, URIRef
    from rdflib.namespace import RDFS, SKOS

    problems: list[str] = []
    graph = Graph().parse(MODEL, format="turtle")

    def by_lang(subject: URIRef, *predicates: URIRef) -> dict[str, str]:
        out: dict[str, str] = {}
        for predicate in predicates:
            for obj in graph.objects(subject, predicate):
                if isinstance(obj, Literal) and obj.language in LANGS and obj.language not in out:
                    out[obj.language] = str(obj)
        return out

    roles: dict = {}
    missing_de: list[str] = []
    for role, local in ROLE_CONCEPTS.items():
        iri = URIRef(FINDBUCH + local)
        label = by_lang(iri, SKOS.prefLabel, RDFS.label)
        short = by_lang(iri, SKOS.altLabel)
        definition = by_lang(iri, SKOS.definition, RDFS.comment)
        if set(label) != set(LANGS):
            problems.append(f"labels: findbuch:{local} lacks a label in {sorted(set(LANGS) - set(label))}")
        # A word without a sign of its own may stand without a definition, as the roles sender and addressee do.
        if "en" not in definition and role in SIGN_NAMES:
            problems.append(f"labels: findbuch:{local} has no English definition")
        if "de" not in definition:
            missing_de.append(role)
        roles[role] = {
            "concept": str(iri),
            "curie": f"findbuch:{local}",
            "label": label,
            "short": short,
            # The interface word: a page decision first, then the short form of the model, then its label.
            "word": {
                lang: PAGE_WORDS.get(role, {}).get(lang) or short.get(lang) or label.get(lang)
                for lang in LANGS
            },
            "definition": definition,
        }
    page_roles = {role: dict(page) for role, page in PAGE_ROLES.items()}
    for role, entry in [*roles.items(), *page_roles.items()]:
        entry["sign"] = SIGN_NAMES.get(role)
        entry["tip"] = {
            lang: text if len(text) <= TIP_LIMIT and not IDENTIFIER.search(text) else None
            for lang, text in entry["definition"].items()
        }
    return {
        "$description": (
            "Role words, definitions, tooltips and sign names of the Findbuch interfaces, read from "
            "../model/core.ttl by design/tokens.py. pageRoles holds the roles the model does not define, "
            "with the words of the page."
        ),
        "source": "model/core.ttl",
        "roles": roles,
        "pageRoles": page_roles,
        "notInModel": NOT_IN_MODEL,
        "unused": UNUSED,
        "missingGermanDefinitions": missing_de,
    }, problems


def main() -> int:
    t = Tokens(CSS.read_text(encoding="utf-8"))
    if "--search" in sys.argv:
        search(t)
        return 0
    report, problems = measure(t)
    words, label_problems = labels()
    problems += label_problems
    (ROOT / "labels.json").write_text(
        json.dumps(words, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    if words["missingGermanDefinitions"]:
        print("no German definition in the model:", ", ".join(words["missingGermanDefinitions"]))
    untipped = [
        f"{role} ({lang})"
        for role, entry in words["roles"].items()
        for lang, tip in entry["tip"].items()
        if tip is None
    ]
    if untipped:
        print("definitions too long for a one-line tooltip or naming an identifier:", ", ".join(untipped))
    (ROOT / "tokens.json").write_text(
        json.dumps(build_json(t), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (ROOT / "measurements.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    for mode, data in report["modes"].items():
        print(f"== {mode}")
        for path, r in data["roles"].items():
            pairs = ", ".join(f"{s} {a['ratio']:.2f}" for s, a in r["against"].items())
            print(f"  {path:32s} {r['value']:26s} {pairs}")
        for vision, p in data["perception"].items():
            print(
                f"  {vision:13s} min {p['minDistance']:5.1f} {' / '.join(p['closestPair'])}"
                f"   accent to KI {p['accentToAi']:.1f}"
            )
    if problems:
        print("BELOW THRESHOLD:", *problems, sep="\n  ")
        return 1
    print("all thresholds met")
    return 0


if __name__ == "__main__":
    sys.exit(main())
