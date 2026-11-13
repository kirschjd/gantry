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

Opens with a **design session**, after the fastener list and printer parts are in, so
the design doesn't assume hardware that will change. Decisions needed first: see
`OPEN_QUESTIONS.md` (motor placement, controller, communications, power).

- [ ] `[remote]` Design session: settle the open questions and record them in
  `DECISIONS.md`.
- [ ] `[remote]` Shopping list with costs, approved by John, then one order.
- [ ] `[claude]` Design the motor mount, idler and tensioner, belt end clamps, and electronics
  mount against the as-built data.
- [ ] `[claude]` Belt width: the belt on hand is 6 mm (C6, 2026-11-12), and the model assumed
  9 mm (`belt_anchor`, `motor_mount`). Change it to 6 mm now that Phase 2 design is open.
- [ ] `[claude]` Install Graphviz, which WireViz needs.
- [ ] `[claude]` Wiring diagram generated from `connections.json`.
- [ ] `[claude]` Checks: belt length, tensioner range, power budget, clashes.
- [ ] `[claude]` Firmware: jog commands, speed and travel limits, heartbeat timeout, e-stop.
  Tested against the one-axis Python model before any hardware.
- [ ] `[home]` Bench test on the desk first (motor, driver, and controller, no belt), with a
  written procedure.
- [ ] `[home]` Install, with a written procedure. Log any deviations.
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
