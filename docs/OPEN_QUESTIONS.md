# Open questions

When one is answered, move it to DECISIONS.md and delete it here.

## Answered by the 2026-11-12 field check

Motor labels, belt, basement Wi-Fi, beam travel and height, outlet, fasteners (the kit
photos), and the wheel stud (M12 fits, with some slop). The answers are in `docs/PLAN.md`
under "Field check results". What's still open from them is in the Phase 2 checks below.

## Needs a decision (Phase 2, from the 2026-11-16 design)

Details and numbers are in `docs/SYSTEM_DESIGN.md`. Decided and moved to `DECISIONS.md`:
omega drive, ESP32 + TMC2209, wall power (2026-11-16, replacing the M18 battery), a base
station on the pole, a cable chain anchored at the pole end in a raised, magnet-mounted
trough, Ethernet cable with GX16 connectors.

- **24 V supply.** Claude recommends a listed 24 V wall brick (about 2-3 A) over the
  printer's open-frame PSU, which would need an enclosure around its mains side. The C9
  label photos would show whether the printer PSU is 24 V at all.
- **Communications.** Proposed: Wi-Fi from the ESP32 to the Mini, HTTP + JSON, with a
  500 ms heartbeat timeout in firmware.

## Needs John (checks for Phase 2)

These are GUESS values in `scad/gantry_params.scad` or unchecked parts. None blocks the
design; each must be confirmed before its part is printed or bought.

- **Ethernet cable:** stranded (patch cord) or solid? Outside diameter 5 mm or less? Cut
  the end and look, or read the jacket. Solid core can't go in the chain.
- **Pulley:** tooth count (20T assumed), fits the motor shaft (5 mm bore assumed), overall
  length (16 mm), toothed band width (7 mm). Sets the pulley height on the shaft.
- **Idlers:** does a #10-24 screw pass through the bore (5 mm assumed)? Overall height
  (9 mm) and belt-contact diameter (12 mm). A 3 mm bore needs M3 posts, which aren't on hand.
- **Wheel rim diameter** (`rim_d`, nominal 50 mm). The motor-mount ear is cut clear of the
  rims, so it now depends on this number. The outer ear holes keep 2.6 mm of material at
  50 mm.
- **Motor:** how many 42HD4027-02 there are, shaft length (24 mm assumed), and which wires
  pair as coils (meter).
- **M3 x 8 screws** for the motor: on hand from the printer?
- **C9 power supply labels** (optional). Only matters if the printer PSU is a candidate.

## Needs a decision (later)

- Position sensor: time-of-flight distance sensor or camera (Phase 4).
- The "first real task" for the gantry, which would decide what the arm is for.
  No answer needed yet.
