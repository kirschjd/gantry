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

- **24 V supply.** John is checking the printer PSU at home: is it 24 V (label), and how much
  work is it to fit in the base station with its mains terminals covered, a cord with
  strain relief, and a ground? If it's too much, a sealed 24 V wall supply, 2 A or more.

## Needs John (checks for Phase 2)

These are GUESS values in `scad/gantry_params.scad` or unchecked parts. None blocks the
design; each must be confirmed before its part is printed or bought.

- **Ethernet cable:** stranded (patch cord) or solid? Outside diameter 5 mm or less? Cut
  the end and look, or read the jacket. Solid core can't go in the chain.
- **Pulley:** 20T, 5 mm bore confirmed by the Zeelo kit listing (2026-11-16). Still to
  measure: overall length (16 mm assumed) and toothed band width (7 mm). Sets the pulley
  height on the shaft.
- **Idlers:** the listing says 4 idlers but not their type or bore. Does a #10-24 screw pass
  through the bore (5 mm assumed)? Smooth or toothed? Overall height (9 mm) and
  belt-contact diameter (12 mm). A 3 mm bore needs M3 posts, which aren't on hand.
- **Wheel rim diameter** (`rim_d`, nominal 50 mm). The motor-mount ear is cut clear of the
  rims, so it now depends on this number. The outer ear holes keep 2.6 mm of material at
  50 mm.
- **Motor:** how many 42HD4027-02 there are, shaft length (24 mm assumed), and which wires
  pair as coils (meter).
- **M3 x 8 screws** for the motor: on hand from the printer?
- **Printer PSU** (John checking): label voltage and current, size, mains terminal layout,
  fan or not. Photos are enough for Claude to lay out the base station around it.
- **USB cable** from the Uno to the Mini, about 3 ft: on hand?

## Needs a decision (later)

- Position sensor: time-of-flight distance sensor or camera (Phase 4).
- The "first real task" for the gantry, which would decide what the arm is for.
  No answer needed yet.
