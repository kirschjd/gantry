# Gantry field check, 2026-11-12

John filled in the Measure checklist on the Gantry Phase 1 page and took 20 photos.
Values below are his answers as entered. Flags are Claude Duet's reading and need his confirmation.

## Checklist answers
| Code | Item | Answer |
|---|---|---|
| A2 | Carriage rolls on beam | "It roll without issue" |
| A3 | Drilling/reaming needed | "I was wrong, I didn't have to drill anything" |
| A4 | | No |
| A5 | M12 nut fits the stud | "Yes, with some slop" |
| B1 | Usable beam length | 285 (units not given, likely cm, about 2850 mm) |
| B2 | | 183 (units not given, likely cm) |
| B3 | Beam slope | No slope |
| B5 | Obstructions along travel | None |
| B6 | Nearest outlet | 40 cm |
| B7 | Wi-Fi at the beam | Strong, right next to the booster |
| C3 | Printer mainboard | "ZNP Robin V1" (photo shows the ZNP Robin TFT35 V1 display board) |
| C6 | Belt width | 6 mm |
| C7 | Belt length on hand | 15 ft (about 4.6 m) |
| C8 | Pulleys / idlers | See photos 01, 04 |
| C9 | Power supply labels | Not answered |
| C10 | Microcontrollers on hand | Arduino Uno and several Nanos; no ESP32 yet (can get) |

## From the photos
- Steppers: 42HD2037-04 (photo 07) and 42HD4027-02 (photos 11, 12).
- Pulleys: GT2, looks like two 20T pulleys plus bearing idlers, springs, belt clamps. Tooth count and bore not confirmed.
- Fastener kits are imperial (#6/#8/#10 and 8-32), photos 13-14. Design uses M6.
- HIA4V1.4 HV boost board with 3300 uF 25 V cap (photos 03, 05, 06): probably for the electrostatic sleeve, not the gantry.
- Photos 15-20: carriage on the beam, beam ends, wall-side ducts, full run.

## Flags for the model and plan
1. Belt is 6 mm; the model assumes 9 mm. Update belt-width params (belt_anchor, motor_mount, carriage clamp).
2. No reaming was done. The as-built note "walls reamed to 6.4 mm" is wrong; remove it.
3. B1/B2 units need confirming (cm assumed).
4. 15 ft belt is enough for an omega drive on about 3 m of travel, short for a fixed-motor loop (about 6 m).
5. Hardware on hand is imperial, design is M6: buy M6 or adapt holes.
6. C9 power supply labels still missing.
7. Pulley tooth count and bore still to confirm.

## Photo index
01-pulleys-idlers-bag-closeup, 02-blurry-boost-board, 03-hv-boost-board-HIA4V1.4-closeup, 04-pulleys-idlers-bag,
05-hv-boost-board-with-3300uF-25V-cap, 06-hv-boost-board-HIA4V1.4, 07-stepper-42HD2037-04, 08-elegoo-printer-electronics-bay,
09-elegoo-ZNP-Robin-TFT35-V1-blurry, 10-elegoo-ZNP-Robin-TFT35-V1, 11-stepper-42HD4027-02-a, 12-stepper-42HD4027-02-b,
13-fastener-kit-fgruh-375-6-8-10, 14-fastener-kit-fgruh-115-8-32, 15-carriage-on-beam-at-post-a, 16-carriage-on-beam-at-post-b,
17-beam-end-at-wall, 18-carriage-from-below, 19-carriage-wall-side-ducts, 20-beam-run-to-far-wall
