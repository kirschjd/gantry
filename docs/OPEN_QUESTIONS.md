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
  the Measure checklist (A3: nothing was reamed). Answers and the open flags (B1/B2
  units, pulley teeth and bore, imperial vs. M6 hardware, belt length vs. motor
  placement, C9 power supply labels) are in `docs/PLAN.md` under "Field check results".
- **Graphviz.** WireViz needs it to draw diagrams, and it isn't installed. Homebrew
  is at `/opt/homebrew`, so install it before Phase 2 wiring work.

## Needs a decision (design session, Phase 2)

- **Motor placement.** This is the biggest open choice.
  - *Fixed motor at the beam end* (Claude's lean for the MVP): passive carriage,
    wall power, no moving electronics, very little change to the printed
    carriage. Cost: a ~6 m belt loop with more stretch and sag, and moving power
    still has to be solved when the arm arrives.
  - *Omega drive* (the original design): static ~3 m belt, motor and electronics
    on the carriage, and it fits the arm later. Cost: onboard power (battery or
    a cable that travels with the carriage) and more parts on a moving body.
  - Possible path: fixed motor for the MVP, omega as a planned second version.
- **Controller.** Proposed: ESP32 plus TMC2209 driver (about $20–25). The Uno stays
  for bench work because it has no wireless. TMC2209 supports sensorless homing
  as an extra, but the physical switch stays primary.
- **Communications.** Proposed: Wi-Fi from the ESP32 to the Mini, with a simple
  HTTP + JSON command set. MQTT optional later.
- **Power.** Depends on motor placement: wall supply vs. onboard battery.
- **Belt adequacy.** Printer GT2 is probably fine for proving functionality on a
  light carriage (a few mm of error from stretch over 3 m). Revisit if the load
  grows.

## Needs a decision (later)

- Position sensor: time-of-flight distance sensor or camera (Phase 4).
- The "first real task" for the gantry, which would decide what the arm is for.
  No answer needed yet.
