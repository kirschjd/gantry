# System design: Phase 2 (omega drive, remote jog)

Status: **design for review, updated 2026-11-13.** Nothing is ordered, sliced or printed.
Decisions behind it are in `DECISIONS.md` (all 2026-11-13): omega drive, B1/B2 in cm,
design to hardware on hand, no order before a full system design, mockups before any
print, M18 battery power with a firmware low-voltage cutoff, ESP32 + TMC2209 approved,
tray headroom accepted, outlet at the pole end. The measuring trip is still open.
Renders and diagrams are on the Phase 2 mockups page (link in `CLAUDE.md`).

Numbers come from the checks, which regenerate them:

| Check | Tool | Output |
|---|---|---|
| Drive force, belt tension, belt length, sag | `tools/check_drive.py` | `build/drive_check.json` |
| Power budget | `tools/check_power.py` | `build/power_budget.json` |
| Clashes | `tools/check_clashes.py` | pass/fail |
| Wiring diagram | `tools/build_wiring.py` | `build/wiring/wiring.svg` |
| Renders | `tools/render_phase2.sh` | `build/phase2/` |

GUESS marks a value read from a photo, a listing, or a typical catalog value, not measured.

---

## 1. Block diagram

```mermaid
flowchart LR
  mini["Mac Mini"] -- "Wi-Fi, HTTP + JSON" --> esp["ESP32 DevKitC"]
  pack["M18 pack, 15-20.5 V"] --> dock["Dock adapter: switch, 30 A fuse"] --> fuse["Fuse 3 A"] --> bus["Terminal block V+ / GND"]
  bus --> buck["LM2596 buck, 5 V"] --> esp
  bus --> estop["E-stop NC"] --> drv["TMC2209"]
  bus --> vdiv["Divider 100k/10k"] -- "GPIO34: pack voltage" --> esp
  esp -- "STEP, DIR, EN, UART" --> drv
  drv --> mot["42HD4027-02"] --> pul["20T pulley"] --> belt["6 mm GT2, static, anchored at both ends"]
  estop -. "aux NO: e-stop pressed" .-> esp
```

Everything rides on the carriage. The pack, dock and boards are in the tray under the
deck; the motor is on the motor mount in the beam pocket.

## 2. Mechanical (summary)

| Part | Status | Key points |
|---|---|---|
| Walls, deck, wheels | Built, unchanged | M12 studs, M6 deck bolts. Goldens identical after this change. |
| `motor_mount` | Redesigned, not printed | Pulley and idler heights follow `belt_h` (35). Ears bolt to the walls' upper holes with #10-24 x 3/4". Idler posts #10-24 x 1" (5 mm idler bore, GUESS). Ear raised to clear the deck end walls and cut clear of the wheel rims. Motor screws stay M3. |
| `belt_anchor` x2 | Redesigned, not printed | 8-32 x 3/4" clamp screws with captive and jam nuts; 8-32 x 1-1/4" retention pin. Channel `belt_pair` 2.35 (was 2.9, which didn't lock). |
| Belt channel test piece | New | Three slots, 2.15 / 2.35 / 2.55 mm. Print before the anchors. |
| `carriage_tray` | New, not printed | Hanger box, 240 x 120 mm, 106 mm inside. Top plate bolts under the deck's hang grid (x ±40, z ±60) with 4x 8-32 x 1/2", heads flush, driven through floor access holes. -Z bay: M18 pack on its dock, latch facing the open end. +Z bay: boards, with windows in both side walls. E-stop in the +Z end wall. Bottom 1692 mm above the floor. Prints on its side. |

Fastener use vs. the kits on hand (photos 13, 14): #10-24 x 3/4" 3 of 7, x 1" 2 of 5,
#10 nuts 5 of 12; 8-32 x 1/2" 4 of 25, x 3/4" 4 of 25, x 1-1/4" 2 of 12, #8 nuts 14 of 56.

The M18 pack slides onto the dock toward +Z and releases toward the open -Z end, so a
swap is: press the latch, slide the pack out, slide a charged one in. No tools, no wiring.

**Drive check** (`tools/check_drive.py`, July chose 9 mm for headroom):

| Quantity | Value |
|---|---|
| Carriage mass (printed parts from STL volume, others estimated) | 3.01 kg |
| Force needed: rolling (Crr 0.02, GUESS) + 0.5 m/s² | 2.1 N |
| Motor force while moving, 0.8 A run current, 70 % of holding (GUESS) | 23.5 N (11x margin) |
| Belt tight side, normal driving (15 N pretension + drive) | 17.1 N |
| Belt tight side, stall into a stop at 0.8 A | 48.5 N |
| Same at the motor's rated 1.5 A | 77.8 N |
| 6 mm GT2 working tension / break (distributor listing) | 27.5 N / 550 N |
| 9 mm GT2, scaled by width (estimate) | 41 N / 820 N |

Reading: normal driving uses 62 % of the 6 mm belt's working rating. Only a stall loads it
past working tension, and that stays under a tenth of the break strength. 9 mm would add
headroom for stalls only. The fix is cheaper in firmware: run current 0.8 A or lower, soft
limits, and a slow approach near the ends. The 6 mm belt is adequate. Stretch over 3 m at
2 N is well under 1 mm (belt stiffness not from a datasheet).

Belt length: 3202 mm needed (3050 mm anchor span + omega + two anchor loops) of 4572 mm on
hand, 1370 mm spare. Sag at mid-span with 15 N pretension: 6.1 mm; the belt runs 23.7 mm
above the flange face, so it never touches.

## 3. Controller and driver (decided: ESP32 + TMC2209)

| Option | On hand | Wireless | Driver | Safety layer | Verdict |
|---|---|---|---|---|---|
| **ESP32 DevKitC + TMC2209** | No (buy, about $20-30) | Wi-Fi built in | TMC2209: UART current setting, quiet, 4.75-29 V | Own firmware: heartbeat timeout, soft limits, speed cap, e-stop and low-voltage inputs | **Approved 2026-11-13** |
| ZNP Robin (Neptune printer mainboard) | Yes. Exact board unconfirmed | None on the board | Onboard (TMC2225 + A4988 on Neptune 2 boards, per community sources) | Marlin; no host-heartbeat stop without a custom build | Fallback |
| Arduino Uno or Nano | Yes | None | Needs an external driver | Own firmware | Bench tests only |

Firmware (Phase 2 task): Arduino-ESP32, FastAccelStepper for step pulses, TMCStepper for
UART setup (IRUN 0.8 A, IHOLD 0.4 A), HTTP + JSON `jog`, `stop`, `status`, a 500 ms
heartbeat timeout, travel and speed limits, the e-stop input, and the low-voltage cutoff
below.

Pin map (`params/connections.json`): STEP GPIO26, DIR GPIO25, EN GPIO27 (active low,
pull-up), UART TX GPIO17 / RX GPIO16 to PDN_UART through 1 k, e-stop sense GPIO33
(pull-up), pack voltage GPIO34 (ADC1, so it reads while Wi-Fi is on). GPIO32 is kept for
the Phase 3 limit switch.

## 4. Power (decided: Milwaukee M18)

- **Pack:** an M18 pack John already owns. 5S Li-ion: about 20.5 V off the charger,
  18 V nominal, cutoff at 15 V. The tray fits an XC5.0 (117 x 79 x 76 mm, 0.73 kg);
  CP packs are shorter and fit; HD packs are larger and don't. Charged on John's M18
  chargers.
- **Dock:** a bought M18 dock adapter with 12 AWG leads, an on/off switch and a 30 A
  fuse (listings about $15-29, about 80 x 70 x 25 mm, 50 g). A printed dock still needs
  metal contacts, so buying is simpler. It sits in a fence on the tray floor; its own screw
  holes fix it once the hole pattern is known. Its switch is the main power switch.
- **Fuse:** 3 A blade fuse after the dock. The dock's 30 A fuse is too big to protect the
  carriage's 18-22 AWG wiring.
- **Motor voltage:** the pack straight to the TMC2209 VM (rated 4.75-29 V; the pack peaks
  at about 20.5 V). 100 µF 35 V at VM.
- **Logic voltage:** LM2596 buck to 5.0 V (input up to 40 V) for the ESP32's 5V pin; its
  regulator makes 3.3 V, which also feeds the driver's VIO.
- **E-stop:** 22 mm mushroom, 1NC + 1NO, in the tray's +Z end wall. NC breaks motor power
  (VM) only, so the ESP32 stays up to report. NO tells the firmware. Latching; twist to
  release.
- **Low-voltage cutoff (firmware):** the ESP32 reads the pack through a 100 k / 10 k
  divider with 100 nF on GPIO34. Full (20.5 V) reads 1.86 V; 15 V reads 1.36 V, inside the
  ESP32 ADC's linear range. Calibrate once against a meter. Rules: average over 1 s and
  judge with the motor idle, since moving sags the voltage. Below 15.0 V refuse and stop
  motion and report "battery low". Below 14.5 V turn Wi-Fi off and deep-sleep.
- **After a cutoff:** the buck's own draw and the divider (about 6 mA, GUESS) keep draining
  the pack in deep sleep. From 3.0 V per cell to over-discharge is only a few percent of
  capacity, which is roughly a day or two at 6 mA. So after a "battery low" report, switch
  the dock off or swap the pack within a day. See the open question on a hardware
  disconnect.
- **Swapping:** latch out, latch in. The outlet is at the pole end (decided), so the
  charger lives there and the carriage can be jogged to that end for swaps.

### Power budget (`tools/check_power.py`)

Motor 42HD4027-02 (seller listings: 1.5 A, 3.3 V, 0.4 N·m, so about 2.2 Ω per phase). No
datasheet was found from a maker. The **42HD2037-04 has no datasheet or listing** and isn't
used; to consider it, measure its phase resistance.

| State | Power | Pack current (18 V) |
|---|---|---|
| Moving: coils at 0.8 A rms (2.8 W) + driver + 0.17 W mechanical + logic | 4.0 W | 0.22 A |
| Holding at 0.4 A (IHOLD) | 1.6 W | 0.09 A |
| Idle, motor off (no slope, B3, so it can be off) | 0.7 W | 0.04 A |

| Pack | Usable to 15 V | Idle (motor off) | Holding | Moving | At 1 h of moving a day |
|---|---|---|---|---|---|
| M18 XC5.0 | 76.5 Wh | 108 h | 49 h | 19 h | about 3.8 days |
| M18 CP3.0 | 45.9 Wh | 65 h | 29 h | 11 h | about 2.3 days |

Logic: ESP32 with Wi-Fi connected, about 0.12 A at 5 V average (GUESS), buck 85 %.
Peak current stays under 0.5 A, so a 3 A fuse protects the wiring with margin. A swap every
3-4 days with an XC5.0 is the cost of battery power. Bigger packs last longer if they fit.

The trailing cable (Claude's earlier recommendation) is not used. It stays the fallback if
pack swaps become a chore.

## 5. Wiring

Source of truth: `params/connections.json` (validated by `tools/check_params.py`).
Diagram: `tools/build_wiring.py` → `build/wiring/wiring.svg` (WireViz; Graphviz installed
2026-11-13). Power runs pack → dock (switch, 30 A fuse) → 3 A fuse → terminal block. The
block feeds the buck and the voltage divider, and, through the e-stop's NC contact, the
driver's VM. Confirm the motor's coil pairs with a meter before connecting; Elegoo motor
cables are not always wired in pairs.

## 6. Bill of materials

Prices are single-unit listings found 2026-11-13, rounded; confirm at order time. Nothing
is ordered (decision 2026-11-13).

### On hand

| Item | Use | Source |
|---|---|---|
| Milwaukee M18 packs and chargers | Carriage power | John, 2026-11-13 (which packs: open) |
| 6 mm GT2 belt, 15 ft | Omega belt (3.2 m needed) | C6, C7 |
| 2x 20T GT2 pulleys, bearing idlers, springs, belt clamps | Pulley, 2 idlers | Photos 01, 04 (sizes GUESS) |
| 42HD4027-02 stepper (and a 42HD2037-04) | Drive motor | Photos 07, 11, 12 |
| Fgruh #6/#8/#10 and 8-32 kits | All new fasteners | Photos 13, 14 |
| M3 x 8 screws | Motor to mount | Assumed from the printer; confirm |
| Arduino Uno, Nanos | Bench tests | C10 |
| Neptune printer mainboard and PSU | Fallback controller; bench supply | C3, photo 08; C9 pending |
| PETG | Printed parts | Workshop |

### To buy

| Item | Qty | Approx. price | Why |
|---|---|---|---|
| ESP32 DevKitC (or clone) | 1 | $8-12 | Wi-Fi controller; none on hand |
| TMC2209 StepStick | 1 | $10-18 (DigiKey $10.31) | Motor driver |
| StepStick carrier with screw terminals | 1 | about $5 | Mounting and wiring the driver |
| M18 dock adapter with leads, switch, fuse | 1 | $15-29 | Pack to carriage wiring |
| LM2596 buck module | 1 | $6 | 5 V logic |
| 22 mm e-stop, 1NC + 1NO | 1 | $10-18 | Hard stop on the carriage |
| Inline blade fuse holder + 3 A fuses | 1 | $2-5 | Wiring protection |
| 100 µF 35 V capacitor, 1 k, 100 k, 10 k resistors, 100 nF | 1 each | about $2 | Driver VM, UART, voltage divider |
| Terminal block, 18/22 AWG wire, Dupont leads | 1 set | about $8 | Wiring (skip if on hand) |
| Hook-and-loop straps | 1 pack | about $5 | Boards |
| **Total** | | **about $71-108** | |

No single item is over the $30 flag. The 4S pack, 4S charger, XT60s and the trailing-cable
parts are dropped.

## 7. Open questions

See `OPEN_QUESTIONS.md`; the Phase 2 ones are listed there and on the mockups page.

## Sources

- 42HD4027 ratings (1.5 A, 3.3 V, 0.4 N·m): [Motorobit 42HD4027-02](https://www.motorobit.com/nema-17-stepper-motor-42hd4027-02), [CRCibernética 42HD4027-01-A](https://www.crcibernetica.com/nema-17-stepper-motor-42hd4027-01-a/), [LK-Tronics 42HD4027-01](https://lk-tronics.com/product/42hd4027-01-39-5mm-1-5a-nema17-stepper-motor/)
- M18 XC5.0 size and weight: [Milwaukee 48-11-1850R](https://cdn.milwaukeetool.com/products/48-11-1850r), [Fisher Tools XC5.0](https://fishertools.com/product/milwaukee/cordless-tools/batteries-and-chargers/m18-redlithium-xc50-extended-capacity-battery-10-pk.html)
- M18 dock adapters: [vxb adapter with fuse and switch](https://vxb.com/products/secure-battery-adapter-with-fuse-and-switch-for-18), [JAE dock with fuse and switch](https://jaeautoelectrical.com.au/products/battery-adapter-with-fuse-built-in-switch-for-milwaukee-m18-to-dock-holder-aus)
- 6 mm GT2 working tension and break strength: [Naylamp GT2 belt sheet](https://naylampmechatronics.com/img/cms/000117/000117%20gt2-belt-B.pdf)
- Neptune 2 board: [All3DP Neptune comparison](https://all3dp.com/1/elegoo-neptune-3d-printer-comparison/?critical=1)
- Prices: [DigiKey TMC2209 SilentStepStick](https://www.digikey.com/en/products/detail/analog-devices-inc-maxim-integrated/TMC2209SILENTSTEPSTICK/10232488), [Rokland LM2596](https://store.rokland.com/collections/price-0-50/products/lm2596-buck-converter-4-40v-to-1-25-37v-dc-dc-power-supply-module), [Parts Express fuse holder](https://www.parts-express.com/In-line-Mini-Blade-ATM-16-AWG-Fuse-Holder-150mm-x-2-070-676), [Zoro e-stops](https://www.zoro.com/dayton-emergency-stop-push-button-22-mm-1no1nc-red-30g258/i/G4985592)
