#!/usr/bin/env python3
"""Check the variables still in SCAD: each is classified, and none shadows a generated one.

Reads scad/*.scad, review/phase1/scad_remaining.csv, and build/params.scad. Writes
build/scad_inventory.json. Exits 1 on an unclassified or stale variable, or if a SCAD
file redefines a value that belongs in params/. The numbers John reviewed before the
migration are frozen in review/phase1/scad_inventory_2026-11-06.json.
"""
import csv
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

OPENSCAD = "/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD"
ROOT = Path(__file__).resolve().parent.parent
SCAD = ROOT / "scad"
CLASSES = ROOT / "review/phase1/scad_remaining.csv"
GENERATED = ROOT / "build/params.scad"
# Unmigrated parts with their own copy of a generated value. Same value today.
ALLOWED_SHADOWS = {("side_plate", "mid_y")}
OUT = ROOT / "build/scad_inventory.json"
ASSIGN = re.compile(r"^(\$?[A-Za-z_]\w*)\s*=\s*(.*?)\s*;")
ECHO = re.compile(r'^ECHO: "@@(.+?)=(.*)"$')


def top_level_vars(path):
    """Assignments that start at column 0 and sit outside any brace block."""
    found, depth = {}, 0
    for line in path.read_text().splitlines():
        code = line.split("//")[0]
        # Indented lines at depth 0 are continuations, like let() bindings in a function.
        if depth == 0 and code[:1] not in (" ", "\t"):
            # One line can hold several assignments, like "$fa = 4; $fs = 0.4;"
            for stmt in code.split(";"):
                m = ASSIGN.match(stmt.strip() + ";")
                if m:
                    found[m.group(1)] = m.group(2)
        depth += code.count("{") - code.count("}")
    return found


def evaluate(path, names):
    """Ask OpenSCAD for the value of each name, in the context of the file."""
    lines = [f"include <{path}>"]
    lines += [f'echo(str("@@{n}=", {n}));' for n in names]
    with tempfile.TemporaryDirectory() as tmp:
        probe, out = Path(tmp) / "probe.scad", Path(tmp) / "probe.echo"
        probe.write_text("\n".join(lines) + "\n")
        subprocess.run([OPENSCAD, "-o", str(out), str(probe)], capture_output=True, check=False)
        text = out.read_text() if out.exists() else ""
    return {m.group(1): m.group(2) for m in map(ECHO.match, text.splitlines()) if m}


def main():
    subprocess.run([sys.executable, str(ROOT / "tools/generate_params.py")], check=True, capture_output=True)
    classes = {(r["file"], r["name"]): r for r in csv.DictReader(CLASSES.open())}
    rows, seen = [], set()
    for path in sorted(SCAD.glob("*.scad")):
        found = top_level_vars(path)
        values = evaluate(path, list(found))
        for name, expr in found.items():
            key = (path.stem, name)
            seen.add(key)
            c = classes.get(key)
            if c is None:
                print(f"UNCLASSIFIED {path.stem}.{name}", file=sys.stderr)
                continue
            rows.append({**c, "expr": expr, "value": values.get(name, "")})
    stale = sorted(set(classes) - seen)
    for f, n in stale:
        print(f"STALE {f}.{n}", file=sys.stderr)
    missing = len(seen) - len(rows)
    generated = set(top_level_vars(GENERATED))
    shadows = sorted(k for k in seen if k[1] in generated and k not in ALLOWED_SHADOWS)
    for f, n in shadows:
        print(f"SHADOWS PARAMS {f}.{n}", file=sys.stderr)
    unevaluated = [f'{r["file"]}.{r["name"]}' for r in rows if r["value"] == ""]
    OUT.write_text(json.dumps(rows, indent=1) + "\n")
    tally = {}
    for r in rows:
        k = (r["class"], r["scope"])
        tally[k] = tally.get(k, 0) + 1
    print(f"{len(rows)} variables in {len({r['file'] for r in rows})} files")
    for k in sorted(tally):
        print(f"  {k[0]:8} {k[1]:6} {tally[k]}")
    if unevaluated:
        print("no value:", ", ".join(unevaluated))
    sys.exit(1 if missing or stale or unevaluated or shadows else 0)


if __name__ == "__main__":
    main()
