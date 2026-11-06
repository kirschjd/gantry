# Workflow notes

John's running playbook for AI-human projects, built from experience on this one.
Arguably the main output of the project.

Add an entry after each phase (see the retro questions in PLAN.md), and any time
something about the workflow is worth remembering: what saved time, what caused
friction, where Claude needed correcting.

---

## Starting principles (2026-11-06)

- Separate setup, planning, and design sessions. Don't design while packaging.
- Every number has one home. Chat is for discussion; the repo is the record.
- Physical work is the scarce resource. Batch basement trips and plan each one
  with a procedure.
- Deviations from the design are normal. Make them cheap to report (one photo,
  one sentence).
- Each phase must be a sensible place to stop.

## Phase log

### Phase 0 (retro 2026-11-06, restart check still open)

- What worked: checking the bundle against the real machine, and recording decisions
  as they were made.
- Where John stepped in: the GitHub login, and correcting that setup speed isn't the
  goal, durable workflow is.
- Basement trips: 0 planned, 0 actual. Spend: $0.
- Change next phase: gate work on what it actually needs. Phase 0 almost waited on a
  restart that John couldn't do remotely and that wouldn't have passed anyway.

- **2026-11-06: Compare source to artifact before calling it a baseline.** John
  confirmed these were the printed files, which was true when they were printed. A
  geometric comparison showed the deck still matches its source, but the walls don't,
  because the holes changed after printing. The old STLs were what caught it, so keep
  a record of what was actually printed.
- **2026-11-06: A bundle from another chat needs checking against the machine.** The
  planning bundle was good, but it couldn't see this Mini. It assumed the SCAD files
  might not be here and didn't cover slicing and printing.
- **2026-11-06: John's availability is a workflow input.** He is often away during
  work hours, so tasks are tagged by what they need and physical work collects into a
  home list. This rule is global to the Mini, not specific to Gantry.

### Phase 1 (in progress)

- **2026-11-06: Test the check itself.** Changing the wheelbase by 1 mm still passed the
  planned equivalence limits. A check that has never failed hasn't shown it works.
- **2026-11-06: Use `&&` to gate commits.** A migration step committed despite a failed
  check, because a shell script's stop-on-error setting didn't behave as I assumed. I
  caught it in the output before pushing and merged the commit into the fix.
- **2026-11-06: Measure for decisions.** The first sheet confirmed a model against a
  carriage already known to work. John questioned the purpose, and about a third of it
  went away. Ask what decision a request for physical effort serves before asking.
- **2026-11-06: Fix the hardware before designing.** Designing from assumed hardware led
  to the M5 walls. The fastener list now comes before Phase 2 design.
- **2026-11-06: One task list, with a phone view.** John asked for a to-do page. It reads
  `docs/PLAN.md` through a build step, so there's no second list to keep in sync. The
  build fails on an untagged task, so "who's this waiting on" always has an answer.
