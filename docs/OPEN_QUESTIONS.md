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

Nothing is waiting on a decision right now. The 24 V supply is the printer PSU (2026-11-16).

## Needs John (checks for Phase 2)

These are GUESS values in `scad/gantry_params.scad` or unchecked parts. None blocks the
design; each must be confirmed before its part is printed or bought.

- **Pulley:** 20T, 5 mm bore, 16 mm long, 16 mm across (Zeelo listing, 2026-11-16). Only
  the toothed band width (7 mm) is still a guess; a 1 mm error there is absorbed by the
  band being wider than the 6 mm belt, so this doesn't block printing.
- **Wheel rim diameter** (`rim_d`). The wheel listing gives 50 mm for the big flange at the
  outer end, which matches the model. The listing was 1 mm off on two other wheel sizes, and
  the motor-mount ear is cut to clear the rims with 1.5 mm to spare, so one caliper reading
  across that flange is worth it before printing the mount.
- **Motor:** John has 4 motors with different shaft lengths. Which are labeled 42HD4027-02,
  and how long is each one's shaft past the face? The drive motor needs at least 16 mm, so
  the whole pulley sits on the shaft. Then find its coil pairs (see `SYSTEM_DESIGN.md` 5).
- **Printer PSU size:** length, width and height, for the pole mount. The case is closed
  and the mains side is an IEC inlet, so nothing else is needed from it.
- **XT60 mate:** is there a female XT60 on the printer's harness to reuse for the box?
- **The pole:** steel, wood, or something else? Sets how the base station mounts (magnets,
  straps or clamps; no drilling either way).

## Needs a decision (later)

- Position sensor: time-of-flight distance sensor or camera (Phase 4).
- The "first real task" for the gantry, which would decide what the arm is for.
  No answer needed yet.
