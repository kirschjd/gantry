# Print history

One row per job sent to the printer, newest at the bottom. Each folder holds the
sliced `.3mf`, which includes the mesh and slicer settings.

Design history is in git. This file records physical parts, which can differ from
the current source.

| Folder | Part | Status | Source | Filament | Notes |
|---|---|---|---|---|---|
| `2026-10-28-walls` | 2x side walls (`petg_side_plate`) | **In use** | Printed version not in git; the mesh is in this folder | PETG, color not recorded | Printed with 5.6 mm M5 holes, confirmed from the mesh 2026-12-22. Not drilled or reamed (John, field check 2026-11-12). **Does not match the current source**, which has 6.7 mm holes as modeled. |
| `2026-10-28-deck-m5-cancelled` | Deck (`carriage_deck`) | Cancelled | Not recoverable from git; the mesh is in this folder | PETG, color not recorded | Had M5 holes. Cancelled and reprinted for M6. |
| `2026-10-29-deck-m6` | Deck (`carriage_deck`) | **In use** | `3d-printing` commit `a54ba7e`, `petg_carriage.scad` | PETG, color not recorded | Same triangles as the current source (compared 2026-11-06). |

Dates and the rows above were reconstructed on 2026-11-06 from file timestamps,
source comments, and `3d-printing/CLAUDE.md`. John confirmed that only the deck and
walls were printed. The folder dates are file dates, so a print may have run later.

Never printed: `motor_mount`, `belt_anchor`, `side_plate` (the aluminum version).
`wheel` and `s8_beam` model parts that aren't printed.
