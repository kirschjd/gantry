# System design: Phase 2 (omega drive, remote jog)

Status: **proposal for review, 2026-11-13.** Nothing is ordered, sliced or printed.
Decisions behind it are in `DECISIONS.md` (2026-11-13): omega drive, B1/B2 in cm, design
to hardware on hand, no order before a full system design, mockups before any print.
Renders and diagrams are on the Phase 2 mockups page (link in `CLAUDE.md`).

Numbers come from the checks, which regenerate them:

| Check | Tool | Output |
|---|---|---|
| Drive force, belt tension, belt length, sag | `tools/check_drive.py` | `build/drive_check.json` |
| Power budget | `tools/check_power.py` | `build/power_budget.json` |
| Clashes | `tools/check_clashes.py` | pass/fail |
| Wiring diagram | `tools/build_wiring.py` | `build/wiring/wiring.svg` |
| Renders | `tools/render_phase2.sh` | `build/phase2/` |

GUESS marks a value read from a photo or a typical catalog value, not measured.

---

## 1. Block diagram

```mermaid
flowchart LR
  mini["Mac Mini"] -- "Wi-Fi, HTTP + JSON" --> esp["ESP32 DevKitC"]
  sup["Supply: 4S battery or 24 V trailing cable"] --> fuse["Fuse 3 A"] --> bus["Terminal block V+ / GND"]
  bus --> buck["LM2596 buck, 5 V"] --> esp
  bus --> estop["E-stop NC"] --> drv["TMC2209"]
  esp -- "STEP, DIR, EN, UART" --> drv
  drv --> mot["42HD4027-02"] --> pul["20T pulley"] --> belt["6 mm GT2, static, anchored at both ends"]
  estop -. "aux NO: e-stop pressed" .-> esp
```

Everything below the supply rides on the carriage, in the tray under the deck. The
motor is on the motor mount in the beam pocket.

## 2. Mechanical (summary)

| Part | Status | Key points |
|---|---|---|
| Walls, deck, wheels | Built, unchanged | M12 studs, M6 deck bolts. Goldens identical after this change. |
| `motor_mount` | Redesigned, not printed | Pulley and idler heights follow `belt_h` (35). Ears bolt to the walls' upper holes with #10-24 x 3/4". Idler posts #10-24 x 1" (5 mm idler bore, GUESS). Ear raised to clear the deck end walls and cut clear of the wheel rims. Motor screws stay M3. |
| `belt_anchor` x2 | Redesigned, not printed | 8-32 x 3/4" clamp screws with captive and jam nuts; 8-32 x 1-1/4" retention pin. Channel `belt_pair` 2.35 (was 2.9, which didn't lock). |
| Belt channel test piece | New | Three slots, 2.15 / 2.35 / 2.55 mm. Print before the anchors. |
| `carriage_tray` | New, not printed | 180 x 120 mm, 50 mm inside. Hangs from the deck's hang grid with 4x 8-32 x 1". Battery bay, board area, 22 mm e-stop in the end wall. |

Fastener use vs. the kits on hand (photos 13, 14): #10-24 x 3/4" 3 of 7, x 1" 2 of 5,
#10 nuts 5 of 12; 8-32 x 3/4" 4 of 25, x 1" 4 of 15 + 12, x 1-1/4" 2 of 12, #8 nuts 14 of 56.

**Drive check** (`tools/check_drive.py`, July chose 9 mm for headroom):

| Quantity | Value |
|---|---|
| Carriage mass (printed parts from STL volume, others estimated) | 2.44 kg |
| Force needed: rolling (Crr 0.02, GUESS) + 0.5 m/s² | 1.7 N |
| Motor force while moving, 0.8 A run current, 70 % of holding (GUESS) | 23.5 N (14x margin) |
| Belt tight side, normal driving (15 N pretension + drive) | 16.7 N |
| Belt tight side, stall into a stop at 0.8 A | 48.5 N |
| Same at the motor's rated 1.5 A | 77.8 N |
| 6 mm GT2 working tension / break (distributor listing) | 27.5 N / 550 N |
| 9 mm GT2, scaled by width (estimate) | 41 N / 820 N |

Reading: normal driving uses 60 % of the 6 mm belt's working rating. Only a stall loads it
past working tension, and that stays under a tenth of the break strength. 9 mm would add
headroom for stalls only. The fix is cheaper in firmware: run current 0.8 A or lower, soft
limits, and a slow approach near the ends. The 6 mm belt is adequate. Stretch over 3 m at
1.7 N is well under 1 mm (belt stiffness not from a datasheet).

Belt length: 3202 mm needed (3050 mm anchor span + omega + two anchor loops) of 4572 mm on
hand, 1370 mm spare. Sag at mid-span with 15 N pretension: 6.1 mm; the belt runs 23.7 mm
above the flange face, so it never touches.

## 3. Controller and driver

| Option | On hand | Wireless | Driver | Safety layer | Verdict |
|---|---|---|---|---|---|
| **ESP32 DevKitC + TMC2209** | No (buy, about $20-30) | Wi-Fi built in | TMC2209: UART current setting, quiet, 4.75-29 V | Own firmware: heartbeat timeout, soft limits, speed cap, e-stop input | **Recommended** |
| ZNP Robin (Neptune printer mainboard) | Yes. Exact board unconfirmed; photos show the TFT35 display | None on the board (Wi-Fi module slot only) | Onboard (TMC2225 + A4988 on Neptune 2 boards, per community sources) | Marlin. No host-heartbeat stop without a custom build. | Fallback. Needs a Wi-Fi bridge (an ESP32 anyway) and 24 V. |
| Arduino Uno or Nano | Yes | None | Needs an external driver | Own firmware | Bench only: step/dir tests before the ESP32 arrives |

Why the ESP32 + TMC2209: one small board pair does Wi-Fi, step generation and driver
configuration, and the safety rules (`CLAUDE.md`: safety lives in the firmware) are code we
write and test against the one-axis Python model. The Robin board would need the same ESP32
for Wi-Fi plus a Marlin rebuild for the heartbeat stop, so it saves no purchase.

Firmware sketch (Phase 2 task): Arduino-ESP32, FastAccelStepper for step pulses,
TMCStepper for UART setup (IRUN 0.8 A, IHOLD 0.4 A), HTTP + JSON `jog`, `stop`, `status`,
a 500 ms heartbeat timeout, travel and speed limits, and the e-stop input.

Pin map (`params/connections.json`): STEP GPIO26, DIR GPIO25, EN GPIO27 (active low,
pull-up), UART TX GPIO17 / RX GPIO16 to PDN_UART through 1 k, e-stop sense GPIO33 (pull-up).
GPIO32 is kept for the Phase 3 limit switch.

## 4. Power

The motor rides on the carriage, so power has to reach a moving body. Two ways:

### Option A: onboard battery

- **Battery:** 4S Li-ion, 18650 cells in 2P with a BMS, 14.4 V nominal (12.0-16.8 V),
  about 6 Ah / 86 Wh, about 0.43 kg. Fits the tray's battery bay lying flat
  (about 72 x 70 x 36 mm). XT60 lead.
- **Motor voltage:** battery straight to the TMC2209 (VM 4.75-29 V). At 150 rpm (100 mm/s)
  14 V is enough.
- **Logic voltage:** LM2596 buck to 5.0 V for the ESP32's 5V pin; its regulator makes
  3.3 V, which also feeds the driver's VIO.
- **Fuse:** 3 A blade fuse at the battery positive, before everything else.
- **E-stop:** 22 mm mushroom, 1NC + 1NO. The NC contact breaks motor power (VM) only, so
  the ESP32 stays up and reports the stop. The NO contact tells the firmware. Latching:
  twist to release.
- **Charging:** unplug the XT60, take the pack down, charge with a 4S (16.8 V) CC/CV
  charger, about 1.5-2 A. A charge port with a dock at one beam end could come later.

### Option B: trailing cable

- **Supply:** 24 V from the outlet, 40 cm from the beam (B6). The Neptune printer PSU
  is 24 V if the labels confirm it (C9, photos coming); otherwise a 24 V, 3 A brick.
- **Cable:** 2-core 18 AWG, about 5 m, hung as festoon loops from sliders on a 1/16"
  steel wire along the beam's -X side. The wire is tensioned between two printed clamps on
  the flange ends, the same no-drill clamp as the belt anchors. Sliders are printed.
- **On the carriage:** same fuse, e-stop, buck and driver. The XT60 takes the cable instead
  of the battery, and the battery bay stays empty.

### Comparison

| | A: battery | B: trailing cable |
|---|---|---|
| Runtime | 98 h idle (motor off), 44 h holding, 17 h moving; about 3.4 days at 1 h of moving a day | Unlimited |
| Recurring labor | A charge trip every 3-4 days: take the pack down from overhead | None |
| One-time labor | None beyond assembly | Hang the wire and loops: one basement session, about 1 h |
| Carriage mass | +0.43 kg | Cable drag only |
| Headroom | Tray bottom 1753 mm above the floor | Same, plus loops hanging about 100-150 mm below the beam |
| Arm later (SO-101) | Needs a much bigger pack | Scales with a bigger supply |
| Cost (to buy) | $65-90 (pack, charger, XT60) | $25-45 (cable, wire kit, XT60; PSU free if the printer's fits) |
| Risk | Li-ion overhead; BMS protects | Snagging a loop; strain relief needed |

**Recommendation: B, the trailing cable.** Charging every few days is recurring physical
labor, which this project weighs most. The cable is a single install session, costs
less, and still works when the arm needs more power. Keep A as the fallback if hanging the
festoon proves awkward. The tray is designed for both.

### Power budget (`tools/check_power.py`)

Motor 42HD4027-02 (seller listings: 1.5 A, 3.3 V, 0.4 N·m, so about 2.2 Ω per phase). No
datasheet was found from a maker. The **42HD2037-04 has no datasheet or listing**. It isn't
used in this design; to consider it, measure its phase resistance.

| State | Power | Battery current (14.4 V) | Cable current (24 V) |
|---|---|---|---|
| Moving: coils at 0.8 A rms (2.8 W) + driver + 0.17 W mechanical + logic | 4.0 W | 0.28 A | 0.17 A |
| Holding at 0.4 A (IHOLD) | 1.6 W | 0.11 A | 0.07 A |
| Idle, motor off (no slope, B3, so it can be off) | 0.7 W | 0.05 A | 0.03 A |

Logic: ESP32 with Wi-Fi connected, about 0.12 A at 5 V average (GUESS), buck 85 %.
Peak current stays under 0.5 A, so a 3 A fuse protects the 18 AWG wiring with margin.

## 5. Wiring

Source of truth: `params/connections.json` (validated by `tools/check_params.py`).
Diagram: `tools/build_wiring.py` → `build/wiring/wiring.svg` (WireViz; Graphviz installed
2026-11-13). Power runs supply → fuse → terminal block; the block feeds the buck, and
through the e-stop's NC contact, the driver's VM. A 100 µF capacitor sits at VM. Confirm the
motor's coil pairs with a meter before connecting; Elegoo motor cables are not always
wired in pairs.

## 6. Bill of materials

Prices are single-unit listings found 2026-11-13, rounded; confirm at order time. Nothing
is ordered (decision 2026-11-13).

### On hand

| Item | Use | Source |
|---|---|---|
| 6 mm GT2 belt, 15 ft | Omega belt (3.2 m needed) | C6, C7 |
| 2x 20T GT2 pulleys, bearing idlers, springs, belt clamps | Pulley, 2 idlers | Photos 01, 04 (sizes GUESS) |
| 42HD4027-02 stepper (and a 42HD2037-04) | Drive motor | Photos 07, 11, 12 |
| Fgruh #6/#8/#10 and 8-32 kits | All new fasteners | Photos 13, 14 |
| M3 x 8 screws | Motor to mount | Assumed from the printer; confirm |
| Arduino Uno, Nanos | Bench tests | C10 |
| Neptune printer mainboard and PSU | Fallback controller; PSU for option B if 24 V | C3, photo 08; C9 pending |
| PETG | Printed parts | Workshop |

### To buy, both options

| Item | Qty | Approx. price | Why |
|---|---|---|---|
| ESP32 DevKitC (or clone) | 1 | $8-12 | Wi-Fi controller; none on hand |
| TMC2209 StepStick | 1 | $10-18 (DigiKey $10.31) | Motor driver; the printer's drivers may be soldered |
| StepStick carrier with screw terminals | 1 | about $5 | Mounting and wiring the driver |
| LM2596 buck module | 1 | $6 | 5 V logic |
| 22 mm e-stop, 1NC + 1NO | 1 | $10-18 | Hard stop on the carriage |
| Inline blade fuse holder + 3 A fuses | 1 | $2-5 | Supply protection |
| 100 µF 35 V capacitor, 1 k resistor | 1 each | about $1 | Driver VM, UART |
| Terminal block, 18/22 AWG wire, Dupont leads | 1 set | about $8 | Wiring (skip if on hand) |
| Hook-and-loop straps | 1 pack | about $5 | Tray contents |
| **Subtotal** | | **about $55-80** | |

### Option A adds

| Item | Approx. price |
|---|---|
| 4S2P 18650 pack with BMS, XT60 | $45-65 |
| 4S Li-ion charger, 16.8 V | $15-20 |
| XT60 pair | $2-5 |
| **Option A total** | **about $120-170** |

### Option B adds

| Item | Approx. price |
|---|---|
| 2-core 18 AWG cable, 25 ft | about $10 |
| 1/16" steel wire rope with clamps and a turnbuckle | about $12 |
| 24 V 3 A supply, only if the printer PSU doesn't suit | about $15 |
| XT60 pair | $2-5 |
| **Option B total** | **about $80-125** |

Over the $30 flag: the battery pack in option A ($45-65). Every other item is under $30
on its own. The whole order is about $80-170, depending on the option.

## 7. Open questions

See `OPEN_QUESTIONS.md`; the Phase 2 ones are listed there and on the mockups page.

## Sources

- 42HD4027 ratings (1.5 A, 3.3 V, 0.4 N·m): [Motorobit 42HD4027-02](https://www.motorobit.com/nema-17-stepper-motor-42hd4027-02), [CRCibernética 42HD4027-01-A](https://www.crcibernetica.com/nema-17-stepper-motor-42hd4027-01-a/), [LK-Tronics 42HD4027-01](https://lk-tronics.com/product/42hd4027-01-39-5mm-1-5a-nema17-stepper-motor/)
- 6 mm GT2 working tension and break strength: distributor listing summarized in search results ([Naylamp GT2 belt sheet](https://naylampmechatronics.com/img/cms/000117/000117%20gt2-belt-B.pdf), [Gates belt specs](https://gates.com/content/dam/gates/home/knowledge-center/mectrol/application-specs/flex-belt-pitch-specifications.pdf))
- Neptune 2 board and 24 V: [All3DP Neptune comparison](https://all3dp.com/1/elegoo-neptune-3d-printer-comparison/?critical=1), [Neptune 2/2S community guide](https://github.com/oinosme/elegoo-neptune2-2s-guide)
- Prices: [DigiKey TMC2209 SilentStepStick](https://www.digikey.com/en/products/detail/analog-devices-inc-maxim-integrated/TMC2209SILENTSTEPSTICK/10232488), [Rokland LM2596](https://store.rokland.com/collections/price-0-50/products/lm2596-buck-converter-4-40v-to-1-25-37v-dc-dc-power-supply-module), [Parts Express fuse holder](https://www.parts-express.com/In-line-Mini-Blade-ATM-16-AWG-Fuse-Holder-150mm-x-2-070-676), [Zoro e-stops](https://www.zoro.com/dayton-emergency-stop-push-button-22-mm-1no1nc-red-30g258/i/G4985592), [WREKD 4S 18650 3000 mAh](https://tuah.wrekd.com/products/flywoo-14-8v-4s-18650-3000mah-10c-li-ion-battery-xt30)
