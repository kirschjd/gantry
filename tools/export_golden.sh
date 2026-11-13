#!/usr/bin/env bash
# Export the reference STLs that later refactors must match.
# Run only to set a new baseline on purpose; review/golden/ is committed.
set -euo pipefail

OPENSCAD=/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$ROOT/review/golden"
mkdir -p "$OUT"
"$ROOT/.venv/bin/python" "$ROOT/tools/generate_params.py" 2>/dev/null
cd "$ROOT/scad"

"$OPENSCAD" -D 'part="deck"' -o "$OUT/petg_deck.stl" petg_carriage.scad
"$OPENSCAD" -D 'part="plate"' -o "$OUT/petg_plate.stl" petg_carriage.scad
"$OPENSCAD" -D 'part="assembly"' -o "$OUT/petg_assembly.stl" petg_carriage.scad
for f in belt_anchor motor_mount carriage_tray s8_beam side_plate wheel; do
  "$OPENSCAD" -o "$OUT/$f.stl" "$f.scad"
done
