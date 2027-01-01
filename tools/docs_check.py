#!/usr/bin/env python3
"""Check that every handbook page follows the template of its kind. Needs only Python.

  python3 tools/docs_check.py

The template decides: a page needs the same facts at the top and the same "##" headings in the same order.
"""
import re
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).parents[1]
KINDS = {"learn": "learn", "runbooks": "runbook", "kb": "kb", "experiments": "experiment"}
DATES = ("tested", "updated", "run")


def parse(text):
    """The facts at the top of a page, and its headings outside code blocks."""
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    facts = dict(re.findall(r"^(\w+): *(.*?) *$", match[1], re.M)) if match else {}
    body = re.sub(r"^ *(`{3,}).*?^ *\1 *$", "", text[match.end() if match else 0:], flags=re.M | re.S)
    return facts, re.findall(r"^(#{1,3}) +(.+?) *$", body, re.M), body


def check_date(name, value, today):
    if name == "tested" and value == "never":
        return []
    try:
        day = datetime.strptime(value, "%d %B %Y").date()
    except ValueError:
        return [f"{name}: write the date like 1 January 2027" + (", or never" if name == "tested" else "")]
    return [f"{name}: {value} is in the future"] if day > today else []


def check_page(kind, text, template, today):
    facts, headings, body = parse(text)
    wanted_facts, wanted, _ = parse(template)
    found = [f"{name}: missing at the top of the page" for name in wanted_facts if not facts.get(name)]
    if facts.get("type") not in (None, kind):
        found.append(f"type: should be {kind} in this folder")
    for name in DATES:
        if facts.get(name):
            found += check_date(name, facts[name], today)
    if facts.get("tested", "never") != "never" and not facts.get("tested_on"):
        found.append("tested_on: say what it was tested on, in general terms")
    sections = [title for level, title in headings if level == "##"]
    wanted = [title for level, title in wanted if level == "##"]
    if sections != wanted:
        found.append("the ## headings should be: " + ", ".join(wanted))
    if kind == "runbook":
        steps = re.split(r"^### ", body.split("\n## Steps\n")[-1].split("\n## ")[0], flags=re.M)[1:]
        for number, step in enumerate(steps, 1):
            if not step.startswith(f"Step {number}: "):
                found.append(f"step {number} should start with '### Step {number}: '")
            if '!!! success "You should see"' not in step:
                found.append(f"step {number} doesn't say what the reader should see")
        if not steps:
            found.append("no steps")
    return found


def main():
    problems = []
    nav = (ROOT / "zensical.toml").read_text(encoding="utf-8")
    for page in sorted((ROOT / "docs").rglob("*.md")):
        path = page.relative_to(ROOT / "docs").as_posix()
        text = page.read_text(encoding="utf-8")
        found = [] if f'"{path}"' in nav else ["not in nav in zensical.toml, so readers can't find it"]
        kind = KINDS.get(path.split("/")[0])
        if kind and page.name != "index.md":
            template = (ROOT / "templates" / f"{kind}.md").read_text(encoding="utf-8")
            found += check_page(kind, text, template, date.today())
        elif not parse(text)[0].get("description"):
            found.append("description: missing at the top of the page")
        problems += [f"docs/{path}: {what}" for what in found]
    print("\n".join(problems) or "Every page follows its template.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
