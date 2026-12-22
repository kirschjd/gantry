# Plan

Each phase ends in something that works and is useful on its own, so the project
can stop at any phase. Each phase ends with a review pack and John's sign-off
before the next begins.

**Current phase: 1, digitize what exists.**

| Phase | Result | If the project stops here |
|---|---|---|
| 0 | Repo, tools, and docs working on the Mini | A clean project home |
| 1 | Existing carriage and parts on hand digitized into JSON | An accurate record of the build |
| 2 | MVP: motor, belt, power, remote manual jog | A remote-controlled carriage |
| 3 | Homing: limit switch plus step counting | Repeatable positions |
| 4 | Absolute position check: distance sensor or camera | Verified positioning, missed steps caught |
| 5 | Claude control through a small command set | AI-driven positioning; decision point for buying the arm |
| Later | SO-101 arm, MuJoCo sim, omega drive if needed | |

---

## Phase 0: Setup (no design work)

- [x] Repo in place on the Mini, `git init`, first commit.
- [x] Private Git remote added as a backup.
- [x] Python venv; install `jsonschema`, `numpy`, `trimesh`, `wireviz`. WireViz also
  needs Graphviz, which isn't installed. See `OPEN_QUESTIONS.md`.
- [x] Confirm the `openscad` CLI runs.
- [x] Import John's existing OpenSCAD files into `scad/`, unchanged, from
  `~/Projects/3d-printing/models/gantry/`.
- [x] Export the current parts as reference STLs (in `review/golden/`) as the
  baseline.
- [x] Render test: one OpenSCAD part rendered to PNG from the command line.
  Look at the image to confirm it isn't blank. (`tools/render_test.sh`)
- [ ] `[home]` Run the restart check. Restart the Mini, enter the FileVault password, then
  run `tools/reboot_check.sh` (render, `gh` login, backup remote). Doesn't block Phase 1.
- [x] First entry in `docs/WORKFLOW_NOTES.md`.

Exit: the tools run, the SCAD files are in the repo, and the render test works. John
opened Phase 1 on 2026-11-06 with the restart check still open.

---

## Phase 1: Digitize what exists

Goal: the JSON files describe the carriage **as built** and every part on hand.
This is the first phase where John does physical work: one measuring session,
batched.

Tags: `[claude]` Claude alone, `[remote]` needs John by phone, `[home]` needs John
at home. Defined in `~/.claude/CLAUDE.md`.

- [x] `[claude]` Write the JSON schemas and a **measurement sheet**: a checklist of
  every dimension and label John needs to capture, grouped so it takes a single
  basement trip. (`params/schema/`, `docs/procedures/phase1_measure.md`, and the
  Measure tab on the Phase 1 page)
- [ ] `[remote]` `blocks: Phase 2 design` Send the fastener parts list. A photo at home,
  or an order confirmation from anywhere. Claude starts `~/Projects/inventory` with it.
- [x] `[home]` Do the measuring session. Done 2026-11-12: checklist answers and 20 photos
  in `docs/field/2026-11-12/` (results below). C9 was not answered.
- [x] `[remote]` Confirm the field-check flags listed below. Settled at the 2026-11-13
  design session: B1/B2 are cm, and design to the imperial hardware on hand. Pulley
  and idler sizes stay open as Phase 2 questions.
- [ ] `[home]` `blocks: Phase 2 power decision` Photo of the power supply labels (sheet
  item C9). Batch it with the next basement trip.
- [x] `[claude]` Inventory every top-level variable in the existing SCAD files and
  classify each as an independent input, a derived value, or a local helper.
  (`tools/scad_inventory.py`, `review/phase1/`)
- [x] `[remote]` John reviews the table before migrating.
- [x] `[claude]` Migrate SCAD dimensions to JSON, for the printed parts only. Python generates `build/params.scad`, and
  the SCAD files `include` it. Migrate one file at a time.
- [x] `[claude]` Equivalence check against the golden STLs: same bounding box and volume
  within 0.01 mm and 0.1%, and every vertex within 0.01 mm. (`tools/check_equivalence.py`)
- [ ] `[claude]` Record the existing carriage as-built in `assembly.json`, including any
  differences between the SCAD design and what was printed. Nothing was drilled or
  reamed (A3), and nothing else was changed to make it fit (A4), so the walls carry no
  field change. The old "walls reamed to 6.4 mm" entry was wrong and is removed.
- [ ] `[claude]` Look up the motor specs from the labels (42HD2037-04, 42HD4027-02).
- [ ] `[claude]` First assembly render: the existing carriage on the beam.
- [ ] `[remote]` `blocked by: assembly render` Sign off Phase 1. Look at the render and
  agree it matches the real carriage.

Exit: John looks at the render and agrees it matches the real carriage. No dimension
by dimension check.

### Field check results, 2026-11-12

John's answers as entered on the Measure checklist. Source:
`docs/field/2026-11-12/handoff.md` and `photos/`.

| Item | Answer |
|---|---|
| A2 Rolls the full length | "It roll without issue" |
| A3 Holes reamed | "I was wrong, I didn't have to drill anything" |
| A4 Anything else changed | No |
| A5 M12 nut fits the stud | "Yes, with some slop" |
| B1 Usable travel | 285 (no units given) |
| B2 Floor to flange bottom | 183 (no units given) |
| B3 Beam slope | No slope |
| B5 Obstructions on the track | None |
| B6 Nearest outlet | 40 cm |
| B7 Wi-Fi | Strong, right next to the booster |
| C3 Printer model | "ZNP Robin V1" |
| C6 Belt width | 6 mm |
| C7 Belt length on hand | 15 ft |
| C8 Pulleys and idlers | Photos 01, 04 |
| C9 Power supply labels | Not answered |
| C10 Controllers on hand | Arduino Uno and several Nanos; no ESP32 yet (can get) |

From the photos: steppers labeled 42HD2037-04 (photo 07) and 42HD4027-02 (photos 11,
12); fastener kits labeled #6/#8/#10 and 8-32 (photos 13, 14); an HIA4V1.4 HV boost board
with a 3300 uF 25 V cap (photos 03, 05, 06); printer board photos show a ZNP Robin TFT35
V1 (photos 09, 10).

**Open questions from the flags (not confirmed by John):**

- ~~B1 and B2 units.~~ Closed 2026-11-13: cm, so 2850 mm travel and 1830 mm floor to
  flange bottom.
- Pulleys look like GT2 20T with bearing idlers. Tooth count and bore are unconfirmed.
- ~~The fastener kits look imperial; the design uses M6.~~ Closed 2026-11-13: new parts
  use the kit sizes; the built carriage keeps its M6 deck bolts.
- ~~15 ft of belt vs. motor placement.~~ Closed 2026-11-13: omega drive for v1.
- The HV boost board is probably for the electrostatic sleeve, not the gantry.
- The printed walls reportedly have 5.6 mm holes (source comment), the source models
  6.7 mm, and no holes were drilled. With the reaming entry removed, renders show 6.7 mm.
  Whether the wall holes need their own as-built entry is unconfirmed.

---

## Phase 2: MVP (motorized, powered, remote manual jog)

Design session opened 2026-11-13: omega drive, B1/B2 in cm, design to hardware on hand,
no order before a full system design, mockups before any print (`DECISIONS.md`). The
system design is `docs/SYSTEM_DESIGN.md`; the mockups page is linked in `CLAUDE.md`.

- [x] `[remote]` Design session: omega drive and the other 2026-11-13 decisions, recorded
  in `DECISIONS.md`.
- [x] `[claude]` Belt width: 6 mm (C6) replaces the 9 mm in `gantry_params.scad`.
- [x] `[claude]` Mechanical design against the as-built carriage: motor mount, belt anchors
  (they are the tensioners), belt-channel test piece, and a battery and electronics tray.
  The built carriage is unchanged.
- [x] `[claude]` Install Graphviz, which WireViz needs.
- [x] `[claude]` System design: block diagram, controller and driver, power options, power
  budget, BOM (`docs/SYSTEM_DESIGN.md`).
- [x] `[claude]` Wiring diagram generated from `connections.json` (`tools/build_wiring.py`).
- [x] `[claude]` Checks: drive force and belt tension, belt length and sag, power budget,
  clashes (`tools/check_drive.py`, `check_power.py`, `check_clashes.py`).
- [x] `[claude]` Mockups page: renders of each printable part and the carriage on the beam,
  layout, block diagram, wiring.
- [x] `[remote]` Review the mockups page and the system design. Decided 2026-11-13: M18
  battery power with a firmware low-voltage cutoff, ESP32 + TMC2209, headroom accepted,
  outlet at the pole end.
- [x] `[claude]` Rework for M18 power: hanger-box tray for an M18 pack on a dock, voltage
  divider, BOM, wiring diagram, mockups.
- [x] `[remote]` Answer the M18 follow-ups. Decided 2026-11-13: XC3.0 packs, add a hardware
  low-voltage disconnect, headroom fine.
- [x] `[claude]` Rework for the XC3.0 and the disconnect: tray, wiring, power budget, BOM,
  mockups.
- [x] `[remote]` Design review 2026-11-16: wall power instead of the battery (safe if unused
  for months, always reachable), a base station on the pole (option B), cable chain anchored
  at the pole end in a raised, magnet-mounted trough, Ethernet cable with GX16 connectors.
- [x] `[claude]` Rework for option B: tray removed, wiring through GX16 and the chain cable,
  power budget with the motor cable, drive check with chain drag, BOM, design docs.
- [x] `[remote]` Controller: the Uno on USB to the Mini (2026-11-16), dropping the ESP32 and
  the 5 V buck.
- [x] `[home]` Look at the printer PSU. Done 2026-11-16: a closed P400W24V, 24 V 17 A, IEC
  inlet, XT60 out. It's the supply, mounted beside a small electronics box.
- [x] `[claude]` Pick the chain and channel as a pair: 10 x 10 mm R28 chain in a 1-1/4 in.
  U-channel (the 1 x 1 in. was too tight), 20 x 3 mm disc magnets.
- [x] `[claude]` Design the chain parts (`scad/chain_parts.scad`): trough brackets with a leg
  and magnets, the carriage chain bracket with the GX16 socket, the channel end cap.
  Swept clash check against every moving part passes. Added to the mockups.
- [x] `[remote]` Review the chain parts. 2026-11-17: drop the aluminum channel (cost, rough
  finish); printed cradles carry the chain. Fallback: plastic strips in printed holders.
- [x] `[claude]` Redesign as cradles (`scad/chain_parts.scad`): cradle, end cradle, chain
  bracket. Swept clash check passes.
- [ ] `[home]` `blocks: printing the cradles` Sag test when the chain arrives: lay it across
  two blocks 0.3 m apart and push the fold along by hand. Watch for sag or snagging.
- [x] `[remote]` Magnets: John bought more, 20 x 3 mm discs (2026-12-22). The design needs 8 for the
  base station and about 11 for the cradles, 19 in all.
- [x] `[claude]` Design the base station for the beam pocket past the pole
  (`scad/base_station.scad`): two magnet saddles for the PSU, a flat electronics box and lid,
  and a wiring layout with cut lengths (`tools/draw_base_layout.py`). Clash checks pass.
  Renders are in `review/phase2-base-station/`.
- [ ] `[remote]` `blocks: printing the base station` Review the base station design.
- [ ] `[home]` `blocks: printing the base station` Check five sizes on the parts in hand, one
  trip, a ruler is enough (all are GUESS values in `scad/base_station.scad`):
  e-stop depth behind the panel (48 mm); driver board size and hole spacing (42 mm, 35.6 mm);
  XT60 housing (16 x 8.1 x 24 mm); fuse holder (42 x 24 x 18 mm); and which PSU faces have the
  fan, vents and cable, so the saddles don't cover them.
- [x] `[home]` Last checks, all answered 2026-11-16: wheel flange 50 mm, one 42HD4027-02 with
  a 20 mm shaft (three 2037s), Ethernet cable, idlers, pulley, PSU (255 x 115 x 50 mm),
  about 4 ft of beam past the pole, e-stop on the box, steel pole, XT60 mate, screws, USB.
- [x] `[claude]` Replace the GUESS values with the answers, rerun the checks and renders.
  Only the pulley's toothed band width and hub length (7 mm each) are still guesses; neither
  blocks, since the 20 mm shaft runs through the whole pulley.
- [ ] `[remote]` `blocks: printing the anchors` Approve printing the belt-channel test piece.
- [ ] `[remote]` Shopping list with costs, approved by John, then one order.
- [ ] `[claude]` Firmware for the Uno: serial jog commands, speed and travel limits,
  heartbeat timeout, e-stop. Tested against the one-axis Python model before any hardware.
- [ ] `[claude]` Mini-side service: relays jog commands from John's phone to the Uno over
  USB, and is where Claude's control will plug in later.
- [ ] `[home]` Bench test on the desk first (base station electronics and the motor through
  the chain cable, no belt), with a written procedure. Includes finding the motor's coil
  pairs.
- [ ] `[home]` Install, with a written procedure: base station, trough and chain, belt anchors
  and belt, motor mount. Log any deviations.
- [ ] `[home]` Demo: John jogs the carriage remotely along the full beam.

---

## Phase 3: Homing

- [ ] `[claude]` Limit switch placement and trigger point designed, with margin before any
  hard stop.
- [ ] `[claude]` Firmware: homing routine, position by step counting, soft limits.
- [ ] `[home]` Test procedure: home, move to positions, return; measure repeatability
  with a tape and marks.

## Phase 4: Absolute position check

- [ ] `[remote]` Choose a time-of-flight distance sensor or a camera; record the reason in
  `DECISIONS.md`.
- [ ] `[claude]` Use it as a cross-check on step count, flagging missed steps. Homing stays
  the primary reference.

## Phase 5: Claude control

- [ ] `[claude]` Small command set: `home`, `move_to`, `status`, `stop`.
- [ ] `[claude]` The Mini drives the carriage through it. Firmware limits remain the safety
  layer.
- [ ] `[remote]` Retro on the whole project in `WORKFLOW_NOTES.md`. Decide on the arm.

---

## Procedure template (for every physical step)

```
## Procedure: <name>
Goal:            what this proves
Mode:            practical experiment
Parts/tools:     everything needed, so it's one trip
Safety:          e-stop location, power-off steps
Steps:           [ ] numbered checklist
Pass criteria:   what counts as success
Record:          what to photograph or measure; deviations go to assembly.json
Time estimate:   so John can schedule it
```

## Phase retro (after every phase, in WORKFLOW_NOTES.md)

- What worked in the AI-human workflow?
- Where did John have to step in, and why?
- Basement trips: planned vs. actual
- Spend: planned vs. actual
- One thing to change next phase
