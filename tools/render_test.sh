#!/usr/bin/env bash
# Render one part to PNG from the command line. Exit 0 only if the image has content.
# Used for the Phase 0 render and reboot tests. Offscreen rendering needs a logged-in session.
set -euo pipefail

OPENSCAD=/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PNG="$ROOT/build/render_test.png"
MIN_BYTES=20000   # a blank frame compresses far below this

mkdir -p "$ROOT/build"
rm -f "$PNG"
"$ROOT/.venv/bin/python" "$ROOT/tools/generate_params.py" 2>/dev/null
cd "$ROOT/scad"
"$OPENSCAD" -D 'part="assembly"' --imgsize=1200,800 --viewall --autocenter \
  --colorscheme=Tomorrow -o "$PNG" petg_carriage.scad

BYTES=$(wc -c < "$PNG" | tr -d ' ')
if [ "$BYTES" -lt "$MIN_BYTES" ]; then
  echo "FAIL: $PNG is $BYTES bytes, probably blank" >&2
  exit 1
fi
echo "PASS: $PNG ($BYTES bytes) at $(date '+%Y-%m-%d %H:%M:%S')"
