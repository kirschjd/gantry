# Gantry project: context for Claude

Read this file first, every session. Then read, in order:

1. `docs/PLAN.md`: phases, the current phase, and checklists
2. `docs/DECISIONS.md`: what has been decided and why (authoritative)
3. `docs/OPEN_QUESTIONS.md`: what is still undecided, and who answers it
4. `docs/BACKGROUND.md`: the reasoning behind this project's approach, if you need it

## The project in one paragraph

John is automating a carriage that rides on an S8x18.4 I-beam in his basement,
about 10 ft (~3 m) of travel. A basic carriage is already printed and sits
correctly on the beam: tapered trolley wheels, two wheel walls, and a bridge between
them. It has no belt and no electronics yet. The long-term idea is to carry an
inverted SO-101 robot arm, but **John does not own the arm and will not buy it until
the gantry is fully automated.** The current work is positioning automation only.

## What this project is really for

It is a learning project as much as a build. John wants to learn:

- robotics and automation, by doing it, and
- how to run an AI-human project well, meaning a workflow that delivers results
  at a sustainable cadence.

There is no fixed metric to hit. Work is judged against four factors, balanced:

1. **Workflow quality.** Flexible, efficient, sustainable. Notice what works and
   write it down in `docs/WORKFLOW_NOTES.md`.
2. **Minimal physical labor.** John does all physical work alone, so a small
   increase in basement time is a big delay. Iterating in software is cheap;
   every physical change or requirement should be minimized and batched.
3. **Low cost.** Use parts on hand first. No purchase without a reason written
   down. Flag anything over about $30 before recommending it.
4. **Real milestones.** Each phase ends in something that works and is useful
   on its own, so the project can stop at any phase.

## Roles

- Claude does most of the work: design files, firmware, scripts, docs, checks,
  and review packs.
- John reviews, decides, and does everything physical: measuring, printing
  approval, assembly, wiring, testing.
- **Design sessions are separate from setup.** Do not start designing
  (mounts, firmware, wiring) until John opens a design session for that phase.

## Hard rules

- **Never print without John's explicit approval of that part and revision.**
  This Mini has print permissions; this project does not grant standing
  approval to use them.
- **Safety lives in the firmware, not in Claude.** Travel limits, speed caps, a
  heartbeat timeout that stops the motor when commands stop arriving, and a
  physical e-stop are enforced by the controller whatever command arrives.
  Something moves overhead in a basement.
- Ask before changing scope, adding a dependency with real setup cost,
  spending money, or changing a dimension that came from John.
- `docs/DECISIONS.md` is authoritative. A decision made in a chat is not real
  until it is written there.

## How John wants to work

- **State the mode** at the start of any technical discussion: brainstorming /
  theory, putting a theory into practice, or running a practical experiment.
- **Experiments get a written procedure with a checklist** before John touches
  hardware. Template in `docs/PLAN.md`.
- **Visuals, not just words.** Every design change ships with renders or
  diagrams. A verbal description of a part is not enough.
- He has a strong technical background (test engineer, previously PLC
  programming, Arduino and embedded work) and wants pushback on weak approaches.
  Don't over-explain basics.

John's availability and the `[claude]`, `[remote]`, and `[home]` task tags are defined
in `~/.claude/CLAUDE.md`. Use those tags in `docs/PLAN.md`.

## Measuring

A measurement has to earn John's time. Ask for one only if a decision changes with the
answer **and** the design can't absorb the error. Everything else stays `nominal` in the
JSON, which is honest and is not a gap to fill. The goal is decisions, not a model that
matches reality exactly.

Design so that measuring isn't needed:

- Bolted joints get clearance. Parts that must be positioned get slots.
- Tight fits get a small printed test piece, not a calculation.
- Clamp to the beam where possible, and leave it undrilled.
- For holes in the building, hold the printed part in place and mark through it.
- Let the machine measure itself. Homing finds travel, and a move test calibrates steps/mm.

If a design later depends on a number, ask for that number, say why and how precisely,
and batch it with the next trip. Physical effort is the thing being designed out.

## Equipment and hardware

Design from what John owns. Before specifying hardware, check the inventory. Anything
not on it is a purchase, so say so and give the reason.

Don't ask John to list everything. The list grows as it's needed: from parts lists and
photos he sends, and from answers to specific questions. Record each answer, so he's
never asked twice. Written procedures name the tools they need, which is a natural time
to confirm one.

## Data model: design intent plus as-built record

The main difference between John's information and Claude's is not measured vs.
estimated. It's that **an agreed design meets reality and John has to change
something to make it work** (e.g. a part doesn't sit flush, so he adds washers).
The files track that explicitly:

- `params/parts_library.json`: what each bought or existing part is (dimensions,
  datasheet, where its numbers came from).
- `params/assembly.json`: where each part goes. Every entry has a `design`
  block and an `as_built` list of deviations.
- `params/connections.json`: wiring and communication links between parts.

Each deviation records `date`, `change`, `reason`, and `disposition`:

- `absorb`: fold the fix into the next design revision, after which the
  deviation is closed
- `permanent`: keep it as a build note

Renders and checks run against the **as-built** state. Flag any design change
that would undo a field fix.

**Capturing deviations must cost John almost nothing:** one photo and one
sentence in chat. Claude writes the entry. If logging takes more effort than
that, it won't happen.

Every value carries a `source`: `measured`, `datasheet`, `nominal` (catalog),
or `design` (an agreed choice).

## Stack

| Layer | Tool | Notes |
|---|---|---|
| Source of truth | JSON in `params/`, with JSON Schema | Every number for a migrated part lives here and nowhere else |
| Printed geometry | OpenSCAD CLI | SCAD files consume a generated `build/params.scad` |
| Assembly view | OpenSCAD assembly file | Printed parts in real geometry, bought parts as simple boxes and cylinders |
| Wiring diagram | WireViz (YAML to diagram) | Generated from `connections.json` |
| Checks | Python (`tools/`), in a venv | Power budget, center of mass, belt length and tension range, limit-switch margin, clashes |
| Controller sim | Small Python model of one axis | For testing firmware logic before hardware |
| Physics sim | MuJoCo, **deferred** | Only when the arm arrives. The assembly data is kept in a shape that converts to MJCF later |

**Conventions:**

- Units are mm and degrees everywhere in JSON and SCAD.
- Generated files go in `build/` (git-ignored); never hand-edit them.
- Commit after each reviewable step, saying what changed and why.
- Fixed review cameras are in `tools/render_views.sh`, which shows the as-built state.
- `tools/generate_params.py` validates `params/` and writes `build/params.scad`. It's the
  only place derived values are computed. SCAD files fail loudly if that file is missing.
- After a change that shouldn't move geometry, run `tools/check_equivalence.py`.
  `tools/scad_inventory.py` fails if a SCAD file redefines a value that belongs in JSON.
- Parts not migrated yet (`motor_mount`, `belt_anchor`, `side_plate`, and the belt and
  motor block in `gantry_params`) keep their numbers in SCAD until the Phase 2 design.

## Field check, 2026-11-12

John did the Phase 1 measuring session. Answers and 20 photos are in
`docs/field/2026-11-12/`; the summary table is in `docs/PLAN.md`. Facts to remember:

- The carriage rolls the full beam without issue. Nothing was drilled or reamed, and
  nothing else was changed to make it fit. (An earlier note said the walls were reamed
  to 6.4 mm. It was wrong and is removed.)
- Belt on hand: 6 mm wide, 15 ft long. The model uses 6 mm since the Phase 2 design
  (2026-11-13).
- Steppers 42HD2037-04 and 42HD4027-02. Uno and Nanos on hand, no ESP32. Printer board
  "ZNP Robin V1". Wi-Fi strong at the beam; nearest outlet 40 cm. No beam slope, no
  obstructions. An M12 nut fits the stud, with some slop.

Settled 2026-11-13 (`docs/DECISIONS.md`): B1/B2 are cm, omega drive, design to the
imperial kits on hand. Still open: pulley teeth and bore, idler bore and height, and the
C9 power supply labels (photos coming).

## Phase 2 design

`docs/SYSTEM_DESIGN.md` is the system design. Mockups page:
https://claude.ai/artifact/W6pvStxDEaWzoXwf8h4PD7. Cable chain page (layout drawings,
`tools/draw_chain_concept.py` → `build/chain_concept.html`):
https://claude.ai/artifact/UfVEnCeY9KZyqAeQuHRZpj. Since 2026-11-16 the electronics are in a
base station on the pole and the carriage carries only the motor (`docs/DECISIONS.md`). To rebuild it, run
`tools/render_phase2.sh`, `tools/check_drive.py`, `tools/check_power.py`,
`tools/build_wiring.py`, then `tools/build_phase2_page.py`, and publish
`build/phase2_page.html` to that URL. `tools/check_clashes.py` checks the new parts
against the carriage and the base station (about 2 minutes; add `clash_base` to run only the
base station's). `tools/render_base_station.sh` renders the base station and draws its wiring
layout (`docs/SYSTEM_DESIGN.md`, section 2a). GUESS values in `scad/gantry_params.scad` must be
measured before their part is printed.

## Progress tracker

John follows progress on a phone page, Gantry Tracker. `docs/PLAN.md` stays the source of
truth, and the page reads from its database, so it never needs republishing for a task
change. In the same step as any change to `docs/PLAN.md` or `docs/OPEN_QUESTIONS.md`:

1. Commit, then run `.venv/bin/python tools/build_tracker.py`. It fails on an untagged task.
2. Write `build/tracker.json` to the tracker's `plan/current` document with `ArtifactData`
   (`set`, `file_path`, and the `if_version` from reading the document first).

John can tick his own tasks there. At the start of a session, read the `ticks` collection.
Check each ticked task with John if it isn't obvious, update `docs/PLAN.md`, then delete
the tick. A tick is John's note, not the record.

The tracker page's URL is https://claude.ai/artifact/PNBzXEqgMCP225cbcmf6cN.

## Printing a part

Slicing and printing belong to `~/Projects/3d-printing`. Read its `CLAUDE.md` before
printing, and don't copy its scripts, profiles, or printer details into this repo.
Printing also follows the hard rule above and the workshop's rules, including asking
which filament to use.

```sh
W=~/Projects/3d-printing
.venv/bin/python tools/generate_params.py
/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD -D 'part="deck"' -o "$PWD/build/deck.stl" scad/petg_carriage.scad
PROCESS=profiles/p2s-0.20-petg-deck.json FILAMENT=profiles/generated/filament-petg-basic.json \
  "$W/scripts/slice.sh" "$PWD/build/deck.stl" "$PWD/build/deck.3mf"
```

Print from design values, with no as-built flags. As-built values describe the part
already in the basement, and a new print should follow the design.

Pass absolute paths and an explicit output, or the files land in the workshop.
`PROCESS` and `FILAMENT` are relative to the workshop.

**Every job sent to the printer gets a record, in the same step:**

1. Commit the source first, so the record can name a commit.
2. Copy the `.3mf` to `prints/<date>-<part>/`.
3. Add a row to `prints/README.md`.
4. Record any later changes to the physical part in `params/assembly.json`.

History: use git for design changes and `prints/` for physical parts. Never add `_v2`
copies. `review/golden/` is the baseline for checking that refactors don't change
geometry, not a record of what was printed.

## Review pack (every reviewable step)

1. One or two lines on what changed, from the Git diff.
2. Renders from fixed camera views (iso, front, side, top), the same views every
   time.
3. Wiring diagram, if connections changed.
4. Check table, with anything that changed from pass to fail called out first.
5. Delivered as a page John can open on his phone and comment on.

John reviews once per step, in a bounded session (about 20–30 minutes). If
reviews start piling up, the steps are the wrong size. Note that in
`docs/WORKFLOW_NOTES.md`.

## Mac Mini notes

- Offscreen rendering needs a logged-in user session. FileVault is on and auto-login
  is off, so after a restart or power loss the Mini waits at a password prompt until
  John is home. Don't restart it remotely. See `docs/DECISIONS.md`.
- This repo backs up to a private GitHub repo, `kirschjd/gantry`. Push after each
  commit. Machine-wide GitHub rules are in `~/.claude/CLAUDE.md`.
