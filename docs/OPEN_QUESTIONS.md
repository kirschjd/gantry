# Open questions

When one is answered, move it to DECISIONS.md and delete it here.

## Answered by the 2026-11-12 field check

Motor labels, belt, basement Wi-Fi, beam travel and height, outlet, fasteners (the kit
photos), and the wheel stud (M12 fits, with some slop). The answers are in `docs/PLAN.md`
under "Field check results". What's still open from them is in the Phase 2 checks below.

## Needs a decision (Phase 2, from the 2026-11-16 design)

Details and numbers are in `docs/SYSTEM_DESIGN.md`. Decided and moved to `DECISIONS.md`:
omega drive, TMC2209, wall power (2026-11-16, replacing the M18 battery), a base station on
the pole, a cable chain anchored at the pole end in a raised, magnet-mounted trough,
Ethernet cable with GX16 connectors, and the Arduino Uno on USB to the Mini (replacing the
ESP32 and Wi-Fi).

- **Base station layout.** Box and PSU both on the chain side, in line, instead of one on each
  side of the web. Claude's pick (2026-12-22), for John's review.

## Needs John (checks for Phase 2)

These are GUESS values in `scad/gantry_params.scad` or unchecked parts. None blocks the
design; each must be confirmed before its part is printed or bought.

- **Pulley:** 20T, 5 mm bore, 16 mm long, 16 mm across (Zeelo listing, 2026-11-16). Only
  the toothed band width (7 mm) is still a guess; a 1 mm error there is absorbed by the
  band being wider than the 6 mm belt, so this doesn't block printing.
- **Base station parts:** e-stop depth, driver board size, XT60 and fuse holder sizes, and where
  the PSU's fan and vents are. Listed in `docs/PLAN.md`; they block printing the box only.
- Answered 2026-11-16: drive motor shaft 20 mm, PSU 255 x 115 x 50 mm, about
  4 ft of beam past the pole, e-stop on the box is fine. The drive motor's coil pairs are
  checked at the bench test.

## Needs a decision (later)

- Position sensor: time-of-flight distance sensor or camera (Phase 4).
- The "first real task" for the gantry, which would decide what the arm is for.
  No answer needed yet.
