#!/usr/bin/env python3
"""Render every golden part from the current source and compare it to review/golden/.

Pass: bounding box within 0.01 mm and volume within 0.1%. Also reports whether the mesh
is identical, which is stricter than the plan requires. Exit 1 on any failure.
"""
import hashlib
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import trimesh

OPENSCAD = "/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD"
ROOT = Path(__file__).resolve().parent.parent
GOLDEN = ROOT / "review/golden"
OUT = ROOT / "build/equivalence"
BBOX_MM, VOLUME_FRACTION = 0.01, 0.001

# golden name -> (scad file, extra OpenSCAD flags). Must match tools/export_golden.sh.
PARTS = {
    "petg_deck": ("petg_carriage", ['-Dpart="deck"']),
    "petg_plate": ("petg_carriage", ['-Dpart="plate"']),
    "petg_assembly": ("petg_carriage", ['-Dpart="assembly"']),
    "belt_anchor": ("belt_anchor", []),
    "motor_mount": ("motor_mount", []),
    "s8_beam": ("s8_beam", []),
    "side_plate": ("side_plate", []),
    "wheel": ("wheel", []),
}


def render(name):
    scad, flags = PARTS[name]
    out = OUT / f"{name}.stl"
    out.unlink(missing_ok=True)
    r = subprocess.run([OPENSCAD, *flags, "-o", str(out), f"{scad}.scad"],
                       cwd=ROOT / "scad", capture_output=True, text=True)
    return name, out, r.stderr


def facets(path):
    """Order-independent mesh fingerprint from the triangle text."""
    lines = path.read_text().splitlines()
    verts = [l.strip() for l in lines if l.strip().startswith("vertex")]
    tris = sorted("|".join(sorted(verts[i:i + 3])) for i in range(0, len(verts), 3))
    return hashlib.sha256("\n".join(tris).encode()).hexdigest()


def compare(name, out, log):
    gold = GOLDEN / f"{name}.stl"
    if not out.exists():
        tail = [l for l in log.splitlines() if "ERROR" in l or "WARNING" in l][:3]
        return name, False, f"no output: {'; '.join(tail)}"
    a, b = trimesh.load_mesh(gold), trimesh.load_mesh(out)
    box = float(np.abs(a.bounds - b.bounds).max())
    vol_a, vol_b = abs(a.volume), abs(b.volume)
    frac = abs(vol_a - vol_b) / vol_a
    same = facets(gold) == facets(out)
    ok = box <= BBOX_MM and frac <= VOLUME_FRACTION
    return name, ok, f"bbox {box:.4f} mm, volume {frac * 100:.4f}%, mesh {'identical' if same else 'differs'}"


def main():
    subprocess.run([sys.executable, str(ROOT / "tools/generate_params.py")], check=True, stderr=subprocess.DEVNULL)
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(lambda n: compare(*render(n)), PARTS))
    failed = False
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name:14} {detail}")
        failed = failed or not ok
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
