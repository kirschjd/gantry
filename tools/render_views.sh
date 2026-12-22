#!/usr/bin/env bash
# Render the carriage from the fixed review-pack cameras, so revisions compare directly.
# Usage: tools/render_views.sh [output_dir]    default: build/views
# Shows the as-built state (scad/as_built_views.scad): field changes in params/assembly.json
# are applied, and the nuts and screws are where the 2026-11-12 photos show them.
# The cameras are fixed on purpose. Don't use --viewall, which reframes per model.
set -euo pipefail

OPENSCAD=/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="${1:-$ROOT/build/views}"
mkdir -p "$OUT"
"$ROOT/.venv/bin/python" "$ROOT/tools/generate_params.py" 2>/dev/null
FLAGS="$("$ROOT/.venv/bin/python" "$ROOT/tools/generate_params.py" --as-built-flags 2>/dev/null)"
cd "$ROOT/scad"

# translate x,y,z  rotate x,y,z  distance. Beam lies along world X, centered at x=200.
CENTER=200,0,55
DIST=1050
render() {
  # shellcheck disable=SC2086
  "$OPENSCAD" $FLAGS --imgsize=1200,800 --projection=ortho \
    --colorscheme=Tomorrow --camera="$CENTER,$2,$DIST" -o "$OUT/$1.png" as_built_views.scad 2>/dev/null
}
render iso   62,0,35
render under 118,0,35   # from below, so the deck shows
render end   90,0,90    # looking along the beam
render side  90,0,0
render top   0,0,0
ls "$OUT"
