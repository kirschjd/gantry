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
- [ ] `[home]` Restart the Mini, enter the FileVault password, then run
  `tools/reboot_check.sh` (render, `gh` login, backup remote). Doesn't block Phase 1.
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
- [ ] `[home]` `blocks: as-built record, first assembly render, Phase 2 design` John's
  session, about 20 minutes: carriage (does it work, what changed), beam and basement
  (travel, obstacles, slope, power, Wi-Fi), and parts on hand (fastener list, old
  printer, motor, belts, supplies). Photos are fine; Claude transcribes them.
- [x] `[claude]` Inventory every top-level variable in the existing SCAD files and
  classify each as an independent input, a derived value, or a local helper.
  (`tools/scad_inventory.py`, `review/phase1/`)
- [x] `[remote]` John reviews the table before migrating.
- [x] `[claude]` Migrate SCAD dimensions to JSON, for the printed parts only. Python generates `build/params.scad`, and
  the SCAD files `include` it. Migrate one file at a time.
- [x] `[claude]` Equivalence check against the golden STLs: same bounding box and volume
  within 0.01 mm and 0.1%, and every vertex within 0.01 mm. (`tools/check_equivalence.py`)
- [ ] `[claude]` `blocked by: John's session` Record the existing carriage as-built in
  `assembly.json`, including any differences between the SCAD design and what was
  printed. The walls' reamed holes are in. The rest waits for the measurements.
- [ ] `[claude]` Look up the motor specs from the labels.
- [ ] `[claude]` First assembly render: the existing carriage on the beam.

Exit: John looks at the render and agrees it matches the real carriage. No dimension
by dimension check.

---

## Phase 2: MVP (motorized, powered, remote manual jog)

Opens with a **design session**, after the fastener list and printer parts are in, so
the design doesn't assume hardware that will change. Decisions needed first: see
`OPEN_QUESTIONS.md` (motor placement, controller, communications, power).

- [ ] Design session: settle the open questions and record them in
  `DECISIONS.md`.
- [ ] Shopping list with costs, approved by John, then one order.
- [ ] Design the motor mount, idler and tensioner, belt end clamps, and electronics
  mount against the as-built data.
- [ ] Wiring diagram generated from `connections.json`.
- [ ] Checks: belt length, tensioner range, power budget, clashes.
- [ ] Firmware: jog commands, speed and travel limits, heartbeat timeout, e-stop.
  Tested against the one-axis Python model before any hardware.
- [ ] Bench test on the desk first (motor, driver, and controller, no belt), with a
  written procedure.
- [ ] Install, with a written procedure. Log any deviations.
- [ ] Demo: John jogs the carriage remotely along the full beam.

---

## Phase 3: Homing

- [ ] Limit switch placement and trigger point designed, with margin before any
  hard stop.
- [ ] Firmware: homing routine, position by step counting, soft limits.
- [ ] Test procedure: home, move to positions, return; measure repeatability
  with a tape and marks.

## Phase 4: Absolute position check

- [ ] Choose a time-of-flight distance sensor or a camera; record the reason in
  `DECISIONS.md`.
- [ ] Use it as a cross-check on step count, flagging missed steps. Homing stays
  the primary reference.

## Phase 5: Claude control

- [ ] Small command set: `home`, `move_to`, `status`, `stop`.
- [ ] The Mini drives the carriage through it. Firmware limits remain the safety
  layer.
- [ ] Retro on the whole project in `WORKFLOW_NOTES.md`. Decide on the arm.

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
