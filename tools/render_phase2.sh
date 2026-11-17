#!/usr/bin/env bash
# Phase 2 mockup renders: the carriage with the omega drive, close up from
# fixed cameras on the motor (+X) side, plus each printable part on its own.
# Usage: tools/render_phase2.sh [output_dir]    default: build/phase2
set -euo pipefail

OPENSCAD=/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="${1:-$ROOT/build/phase2}"
mkdir -p "$OUT"
"$ROOT/.venv/bin/python" "$ROOT/tools/generate_params.py" >/dev/null 2>&1
cd "$ROOT/scad"

# Beam along world X (0..700), motor side toward +Y. translate rotate distance.
cam() {
  "$OPENSCAD" -D "view=\"$2\"" --imgsize=1200,900 --projection=ortho --colorscheme=Tomorrow \
    --camera="$3" -o "$OUT/$1.png" phase2_views.scad 2>/dev/null &
}
cam asm_wide   assembly 350,0,40,62,0,215,1500
cam asm_iso    assembly 350,0,-10,62,0,215,640
cam asm_under  assembly 350,0,-40,125,0,215,640
cam asm_end    assembly 350,0,-30,90,0,90,700
cam asm_side   assembly 350,0,-20,90,0,180,640
cam asm_anchor assembly 40,20,30,60,0,230,320
# Parts: each fills its frame.
part() {
  "$OPENSCAD" -D "view=\"$2\"" --imgsize=1000,800 --projection=ortho --colorscheme=Tomorrow \
    --viewall --autocenter --camera=0,0,0,"$3",0 -o "$OUT/$1.png" phase2_views.scad 2>/dev/null &
}
part part_anchor       anchor       60,0,140
part part_mount        mount        60,0,140
"$OPENSCAD" -D 'view="mount_hw"' --imgsize=1000,800 --projection=ortho --colorscheme=Tomorrow \
  --camera=25,0,45,70,0,140,330 -o "$OUT/part_mount_hw.png" phase2_views.scad 2>/dev/null &
part part_channel_test channel_test 50,0,30
part part_trough       trough       60,0,140
part part_chainbr      chainbr      60,0,140
part part_endcap       endcap       60,0,140
"$OPENSCAD" -D 'view="chain_hw"' --imgsize=1000,800 --projection=ortho --colorscheme=Tomorrow \
  --camera=-25,0,90,70,0,215,420 -o "$OUT/part_chain_hw.png" phase2_views.scad 2>/dev/null &
cam asm_chain  assembly 350,0,60,62,0,35,520
wait
ls "$OUT"
