# Gantry

Automating a carriage on a basement I-beam: motor, belt, homing, position
sensing, then AI control. A robot arm may come later.

Start with `CLAUDE.md`. Plans and decisions are in `docs/`.

| Folder | Contents |
|---|---|
| `params/` | JSON source of truth: parts library, assembly, connections, and schemas |
| `scad/` | OpenSCAD files for printed parts |
| `firmware/` | Uno firmware; serial commands are in `docs/SERIAL_PROTOCOL.md` |
| `tools/` | Python scripts: generate, render, check |
| `sim/` | One-axis model and the firmware tests; MuJoCo later |
| `review/` | Review packs and golden reference files |
| `prints/` | Record of every job sent to the printer |
| `build/` | Generated output (not committed) |
