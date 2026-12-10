# /// script
# requires-python = ">=3.11"
# ///
"""Check that every relative link and anchor in the Markdown files of the repository resolves.

Data flow: every *.md file outside .git and outside installed packages in node_modules is read, fenced code
blocks and inline code are skipped, and each inline link or image [text](target "title") whose target is no URL
is resolved against the linking file. The target file must exist with the exact case of every path component, as on a case-sensitive file
system such as the one GitHub serves from, and an anchor must match a heading of the target as GitHub derives
it: lower case, the text of inline code kept and its backticks dropped, punctuation except hyphens and
underscores removed, spaces turned into hyphens, and a repeated heading numbered -1, -2 and so on.

Usage: python tests/check_links.py. The exit code is 0 only if every link resolves.
"""

import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+(?:\"[^\"]*\"|'[^']*'))?\)")
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*#*$")
FENCE = re.compile(r"^(```|~~~)")


def _unfenced(text: str) -> list[str]:
    """Return the lines outside fenced code blocks."""
    lines, fenced = [], False
    for line in text.splitlines():
        if FENCE.match(line.strip()):
            fenced = not fenced
            continue
        if not fenced:
            lines.append(line)
    return lines


def _anchors(path: Path) -> set[str]:
    seen: dict[str, int] = {}
    anchors = set()
    for line in _unfenced(path.read_text(encoding="utf-8")):
        if match := HEADING.match(line):
            slug = re.sub(r"[^\w\- ]", "", match.group(1).lower()).replace(" ", "-")
            count = seen.get(slug, 0)
            seen[slug] = count + 1
            anchors.add(slug if count == 0 else f"{slug}-{count}")
    return anchors


def _exists_exactly(target: Path) -> bool:
    """Tell whether the target exists with the written case of every component below the repository root."""
    try:
        parts = target.relative_to(ROOT).parts
    except ValueError:
        return target.exists()
    current = ROOT
    for part in parts:
        if not current.is_dir() or part not in {p.name for p in current.iterdir()}:
            return False
        current = current / part
    return True


def main() -> int:
    files = sorted(
        p for p in ROOT.rglob("*.md") if not {".git", "node_modules"} & set(p.parts)
    )
    errors, checked = [], 0
    for path in files:
        for line in _unfenced(path.read_text(encoding="utf-8")):
            for target in LINK.findall(re.sub(r"`[^`]*`", "", line)):
                if re.match(r"^[a-z][a-z0-9+.-]*:", target):
                    continue
                checked += 1
                file_part, _, anchor = unquote(target).partition("#")
                # normpath keeps the written case, which resolve() would replace by the case on disk.
                resolved = (
                    Path(os.path.normpath(path.parent / file_part))
                    if file_part
                    else path
                )
                place = f"{path.relative_to(ROOT).as_posix()}, link {target}"
                if not _exists_exactly(resolved):
                    errors.append(f"{place}: no such file")
                elif anchor and (
                    resolved.suffix != ".md" or anchor not in _anchors(resolved)
                ):
                    errors.append(f"{place}: no such anchor")
    for error in errors:
        print(f"FAIL {error}")
    print(f"files {len(files)}, relative links {checked}, broken {len(errors)}")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
