#!/usr/bin/env bash
# Base station renders, from fixed cameras, plus the wiring layout drawing.
# Usage: tools/render_base_station.sh [output_dir]
# Default: review/phase2-base-station, which is committed so the PR shows the renders.
set -euo pipefail

OPENSCAD=/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$(mkdir -p "${1:-$ROOT/review/phase2-base-station}" && cd "${1:-$ROOT/review/phase2-base-station}" && pwd)"
"$ROOT/.venv/bin/python" "$ROOT/tools/generate_params.py" >/dev/null 2>&1
"$ROOT/.venv/bin/python" "$ROOT/tools/draw_base_layout.py"
cp "$ROOT/build/base_layout.svg" "$OUT/wiring_layout.svg"
cd "$ROOT/scad"

# Beam along world X, pole center at 0, base station toward -X, its front toward -Y.
cam() {
  "$OPENSCAD" -D "view=\"$2\"" --imgsize="$4" --projection=ortho --colorscheme=Tomorrow \
    --camera="$3" -o "$OUT/$1.png" phase2_views.scad 2>/dev/null &
}
cam asm_iso    base_assembly -370,0,95,65,0,-25,1500  1400,700
cam asm_front  base_assembly -370,0,95,90,0,0,1500    1400,500
cam asm_open   base_open     -370,0,95,90,0,0,1500    1400,500
cam asm_end    base_assembly -370,0,95,90,0,-90,560   900,800
wait
# A fourth argument of --render draws the exact solid; without it, colors are kept.
part() {
  "$OPENSCAD" ${4:-} -D "view=\"$2\"" --imgsize=1000,800 --projection=ortho --colorscheme=Tomorrow \
    --viewall --autocenter --camera=0,0,0,"$3",0 -o "$OUT/$1.png" phase2_views.scad 2>/dev/null &
}
part part_box_inside  base_box_in    40,0,20
part part_box_back    base_box_back  40,0,20 --render
part part_lid         base_lid       150,0,20 --render
wait
part part_keeper      base_keeper    50,0,30 --render
part part_xt60_test   base_xt60_test 45,0,140 --render
part part_psu_saddle  base_saddle    65,0,-35 --render
wait
ls "$OUT"
