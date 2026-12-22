#!/usr/bin/env python3
"""Clash check for the Phase 2 carriage and base station: each probe in scad/phase2_views.scad is the
intersection of two groups of parts, and must be empty (or under 1 mm^3 of contact
skin). Exit 1 on a clash. Probes run in parallel.

  tools/check_clashes.py                 all probes
  tools/check_clashes.py clash_base      only the probes whose name starts with this
"""
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import trimesh

OPENSCAD = "/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD"
ROOT = Path(__file__).resolve().parent.parent
PROBES = {
    "clash_mount_wheels": "motor bracket vs. wheels, walls, deck",
    "clash_mount_beam": "motor bracket vs. beam",
    "clash_drive_carriage": "motor, pulley, idlers vs. carriage and beam",
    "clash_chainbr_carriage": "chain bracket vs. carriage and beam",
    "clash_trough_carriage": "cradles and chain (swept along the beam) vs. every moving part",
    "clash_trough_beam": "cradle vs. beam (face and foot touch the steel: under 1 mm^3)",
    "clash_base_beam": "base station vs. beam (backs and feet touch the steel: under 1 mm^3)",
    "clash_base_contents": "electronics vs. box, lid, XT60 keeper",
    "clash_base_parts": "electronics vs. each other",
    "clash_base_printed": "box vs. lid vs. XT60 keeper",
    "clash_base_psu": "PSU vs. its saddles",
}
TOL_MM3 = 1.0


def probe(view):
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "x.stl"
        r = subprocess.run([OPENSCAD, "--render", f"-Dview=\"{view}\"", "-o", str(out),
                            str(ROOT / "scad/phase2_views.scad")], capture_output=True, text=True)
        bad = ("ERROR", "Ignoring unknown", "Can't open", "undefined")
        if any(k in r.stderr for k in bad):
            raise RuntimeError(f"{view}: OpenSCAD failed:\n{r.stderr[-800:]}")
        if "Current top level object is empty" in r.stderr:
            return 0.0
        if not out.exists():
            raise RuntimeError(f"{view}: no output and no 'empty' message")
        return abs(trimesh.load(out).volume)


def design_asserts():
    """OpenSCAD skips a file's asserts when another file pulls it in with `use`, so run
    each design file on its own."""
    for name in ("chain_parts", "base_station"):
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([OPENSCAD, "-o", str(Path(tmp) / "x.csg"), str(ROOT / f"scad/{name}.scad")],
                               capture_output=True, text=True)
        if r.returncode or "ERROR" in r.stderr or "WARNING" in r.stderr:
            raise RuntimeError(f"{name}: design assert or load failed:\n{r.stderr[-800:]}")
        print(f"PASS  {name}: design asserts")


def main():
    subprocess.run([sys.executable, str(ROOT / "tools/generate_params.py")], check=True, capture_output=True)
    design_asserts()
    prefix = sys.argv[1] if len(sys.argv) > 1 else ""
    views = [v for v in PROBES if v.startswith(prefix)]
    if not views:
        sys.exit(f"No probe starts with {prefix!r}")
    with ThreadPoolExecutor(max_workers=4) as pool:
        volumes = list(pool.map(probe, views))
    failed = False
    for view, v in zip(views, volumes):
        what = PROBES[view]
        ok = v < TOL_MM3
        failed |= not ok
        print(f"{'PASS' if ok else 'FAIL'}  {what}: {v:.2f} mm^3 overlap")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
