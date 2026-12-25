"""Checks the wiki: broken links, orphans, pages missing from the index or without a saved link."""

import re
import sys
from pathlib import Path

WIKI = Path(__file__).resolve().parent

files = {p.stem: p for p in WIKI.rglob("*.md") if p.name != "CLAUDE.md"}
links = {name: set(re.findall(r"\[\[([^\]|#]+)", p.read_text())) for name, p in files.items()}
saved = {name for name, p in files.items() if p.parent.name == "links"}
problems = []

for name, targets in links.items():
    problems += [f"{name}: broken link to '{t}'" for t in sorted(targets - files.keys())]
    if name in ("index", "log"):
        continue
    if not any(name in t for other, t in links.items() if other not in ("index", "log", name)):
        problems.append(f"{name}: no other page links here")
    if name not in links["index"]:
        problems.append(f"{name}: not in index.md")
    if name not in saved and not targets & saved:
        problems.append(f"{name}: does not say which saved link it comes from")

print("\n".join(problems) or f"OK: {len(files)} pages, {len(saved)} saved links")
sys.exit(bool(problems))
