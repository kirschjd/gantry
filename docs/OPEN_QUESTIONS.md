# Open questions

When one is answered, move it to DECISIONS.md and delete it here.

## Needs John (information)

- **Motor specs.** Read the label on one of the Elegoo stepper motors (printer
  from about 2021). Almost certainly NEMA 17; Claude looks up torque and current
  from the label.
- **Belt hardware on hand.** Width (probably 6 mm GT2), length available, pulleys
  (tooth count, bore), idlers.
- **Power supplies on hand.** Any 12 V or 24 V supplies from the old printer or
  elsewhere?
- **Basement Wi-Fi.** Signal strength along the beam (a phone check is fine).
- **Beam details.** Usable travel (about 10 ft), height, supports, obstacles at
  each end, nearest outlet.
- **Fasteners on hand.** John recently bought a set and will send the parts list. Phase 2
  design waits on this.
- **Wheel stud size.** Assumed M12. Sheet item A5.
- **Field check follow-ups (2026-11-12).** John answered most of the items above on
  the Measure checklist (A3: nothing was reamed). Answers are in `docs/PLAN.md` under
  "Field check results". Still open from those flags: pulley teeth and bore, idler bore
  and height, and the C9 power supply labels (photos coming). B1/B2 units are closed
  (cm, see `DECISIONS.md` 2026-11-13).

## Needs a decision (Phase 2, from the 2026-11-13 design)

Details and numbers are in `docs/SYSTEM_DESIGN.md`. Decided 2026-11-13 and moved to
`DECISIONS.md`: power (M18 battery), controller (ESP32 + TMC2209), tray headroom, outlet
at the pole end.

- **Which M18 packs?** The tray fits an XC5.0 (117 x 79 x 76 mm) and anything smaller.
  HD packs (6 Ah and up, taller) don't fit. Which packs do you have?
- **Hardware low-voltage disconnect?** The firmware stops motion at 15 V and sleeps at
  14.5 V, but the buck still draws about 6 mA. After a "battery low" report, the dock must
  be switched off or the pack swapped within about a day. A low-voltage disconnect board
  (about $10) would remove that deadline. Add it, or rely on the alert?
- **Headroom with the M18 tray.** You accepted about 1753 mm. The M18 tray is taller, so
  the bottom is now 1692 mm above the floor. Still fine to walk around?
- **Communications.** Proposed: Wi-Fi from the ESP32 to the Mini, HTTP + JSON, with a
  500 ms heartbeat timeout in firmware.

## Needs John (measurements for Phase 2, one trip with calipers and a meter)

These are GUESS values in `scad/gantry_params.scad`. None blocks the review; each must
be confirmed before its part is printed.

- **Pulley:** tooth count (20T assumed), bore (5 mm), overall length (16 mm), toothed band
  width (7 mm). Sets the pulley height on the shaft.
- **Idlers:** bore (5 mm assumed), overall height (9 mm), belt-contact diameter (12 mm).
  A 3 mm bore needs M3 posts, which aren't on hand.
- **Wheel rim diameter** (`rim_d`, nominal 50 mm). The motor-mount ear is cut clear of the
  rims, so it now depends on this number. The outer ear holes keep 2.6 mm of material at
  50 mm.
- **Motor:** how many 42HD4027-02 there are, shaft length (24 mm assumed), and which wires
  pair as coils (meter).
- **M3 x 8 screws** for the motor: on hand from the printer?
- **C9 power supply labels.** Photos coming. With M18 power, the printer PSU is only a
  possible bench supply, so this no longer blocks anything.

## Needs a decision (later)

- Position sensor: time-of-flight distance sensor or camera (Phase 4).
- The "first real task" for the gantry, which would decide what the arm is for.
  No answer needed yet.
