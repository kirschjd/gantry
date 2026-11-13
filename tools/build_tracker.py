#!/usr/bin/env python3
"""Turn docs/PLAN.md and docs/OPEN_QUESTIONS.md into build/tracker.json for the tracker page.

PLAN.md stays the source of truth. The page reads the JSON from its database, so updating
it means writing this file to the document plan/current, not republishing the page.
Exit 1 if an open task has no [claude], [remote], or [home] tag, because the page sorts by those.
"""
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLAN = (ROOT / "docs/PLAN.md").read_text()
QUESTIONS = (ROOT / "docs/OPEN_QUESTIONS.md").read_text()
OUT = ROOT / "build/tracker.json"
WHO = ("claude", "remote", "home")


def clean(text):
    return re.sub(r"\s+", " ", text.replace("`", "").replace("**", "")).strip()


def parse_item(done, raw, problems):
    tags = re.findall(r"`([^`]*)`", raw)
    who = next((t[1:-1] for t in tags if t[1:-1] in WHO), None)
    blocks = next((t[len("blocks: "):] for t in tags if t.startswith("blocks: ")), "")
    blocked = next((t[len("blocked by: "):] for t in tags if t.startswith("blocked by: ")), "")
    body = re.sub(r"^(\s*`(\[[a-z]+\]|blocks: [^`]*|blocked by: [^`]*)`)+", "", raw)
    body = clean(body)
    parts = re.split(r"(?<=[.?!])\s+", body, maxsplit=1)
    title = parts[0].rstrip(".")
    if who is None and not done:
        problems.append(title)
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:48].strip("-")
    return {"id": slug, "done": done, "who": who, "blocks": blocks, "blocked_by": blocked,
            "title": title, "detail": parts[1] if len(parts) > 1 else ""}


def parse_items(section, problems):
    items = []
    for m in re.finditer(r"^- \[( |x)\] (.*(?:\n  .*)*)", section, re.M):
        items.append(parse_item(m.group(1) == "x", m.group(2), problems))
    return items


def main():
    problems = []
    rows = {m.group(1): (clean(m.group(2)), clean(m.group(3)))
            for m in re.finditer(r"^\| (\d) \| (.*?) \| (.*?) \|$", PLAN, re.M)}
    current = re.search(r"\*\*Current phase: (\d)", PLAN).group(1)
    body = PLAN[:PLAN.index("## Procedure template")]
    heads = list(re.finditer(r"^## Phase (\d): (.+)$", body, re.M))
    phases = []
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
        n = h.group(1)
        title = re.sub(r"\s*\(.*\)$", "", h.group(2))
        phases.append({"n": int(n), "title": clean(title), "result": rows[n][0], "stop": rows[n][1],
                       "items": parse_items(body[h.end():end], problems)})
    if problems:
        sys.exit("Untagged tasks in docs/PLAN.md:\n  " + "\n  ".join(problems))
    ids = [i["id"] for p in phases for i in p["items"]]
    dupes = {x for x in ids if ids.count(x) > 1}
    if dupes:
        sys.exit(f"Tasks with the same opening words, so the same id: {sorted(dupes)}")
    # The Phase 2 decision section, up to the next heading.
    a = re.search(r"^## Needs a decision \((?:design session, )?Phase 2.*$", QUESTIONS, re.M).start()
    b = QUESTIONS.index("\n## ", a + 1)
    decisions = [clean(m).removesuffix(".") for m in re.findall(r"^- \*\*(.+?[.?])\*\*", QUESTIONS[a:b], re.M)]
    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True, check=True).stdout.strip()
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({
        "updated": datetime.now().strftime("%a %b %-d, %-I:%M %p"),
        "commit": commit,
        "current_phase": int(current),
        "phases": phases,
        "decisions": decisions,
    }, indent=1))
    open_items = [i for p in phases for i in p["items"] if not i["done"]]
    print(f"{OUT.relative_to(ROOT)}: {len(phases)} phases, {len(ids)} tasks, {len(open_items)} open, commit {commit}")


if __name__ == "__main__":
    main()
