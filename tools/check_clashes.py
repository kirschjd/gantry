#!/usr/bin/env python3
"""Clash check for the Phase 2 carriage: each probe in scad/phase2_views.scad is the
intersection of two groups of parts, and must be empty (or under 1 mm^3 of contact
skin). Exit 1 on a clash.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import trimesh

OPENSCAD = "/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD"
ROOT = Path(__file__).resolve().parent.parent
PROBES = {
    "clash_mount_wheels": "motor bracket vs. wheels, walls, deck",
    "clash_mount_beam": "motor bracket vs. beam",
    "clash_drive_carriage": "motor, pulley, idlers vs. carriage and beam",
    "clash_chainbr_carriage": "chain bracket vs. carriage and beam",
    "clash_trough_carriage": "trough brackets, channel, chain (swept along the beam) vs. every moving part",
    "clash_trough_beam": "trough bracket vs. beam (magnet face may touch the web: under 1 mm^3)",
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


def main():
    subprocess.run([sys.executable, str(ROOT / "tools/generate_params.py")], check=True, capture_output=True)
    failed = False
    for view, what in PROBES.items():
        v = probe(view)
        ok = v < TOL_MM3
        failed |= not ok
        print(f"{'PASS' if ok else 'FAIL'}  {what}: {v:.2f} mm^3 overlap")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
