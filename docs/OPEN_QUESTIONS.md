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
- **Drive motor shaft:** how far the 42HD4027-02's shaft sticks out past its face (24 mm
  assumed). It needs at least 16 mm so the whole pulley sits on it. Its coil pairs get
  checked at the bench test.
- **Printer PSU size:** length, width and height. It goes in the beam's pocket, which is
  about 47 mm deep and 175 mm tall per side.
- **The beam past the pole:** how long is it from the pole to that end, and is the pocket
  clear there on both sides of the web? That's where the base station goes.
- **E-stop height:** on the box in the beam pocket it ends up about 1.9 m above the floor.
  Is that easy enough to hit, or should the e-stop sit lower, wired up to the box?

## Needs a decision (later)

- Position sensor: time-of-flight distance sensor or camera (Phase 4).
- The "first real task" for the gantry, which would decide what the arm is for.
  No answer needed yet.
