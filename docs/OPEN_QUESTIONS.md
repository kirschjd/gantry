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
- **Graphviz.** WireViz needs it to draw diagrams, and it isn't installed. Homebrew
  is at `/opt/homebrew`, so install it before Phase 2 wiring work.

## Needs a decision (design session, Phase 2)

- **Controller.** Proposed: ESP32 plus TMC2209 driver (about $20–25). The Uno stays
  for bench work because it has no wireless. TMC2209 supports sensorless homing
  as an extra, but the physical switch stays primary.
- **Communications.** Proposed: Wi-Fi from the ESP32 to the Mini, with a simple
  HTTP + JSON command set. MQTT optional later.
- **Power.** Omega puts the motor on the carriage (decided 2026-11-13), so the choice
  is an onboard battery or a trailing cable. Options are in `docs/SYSTEM_DESIGN.md`.
- **Belt adequacy.** Printer GT2 is probably fine for proving functionality on a
  light carriage (a few mm of error from stretch over 3 m). Revisit if the load
  grows.

## Needs a decision (later)

- Position sensor: time-of-flight distance sensor or camera (Phase 4).
- The "first real task" for the gantry, which would decide what the arm is for.
  No answer needed yet.
