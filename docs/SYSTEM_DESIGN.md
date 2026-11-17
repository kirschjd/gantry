# System design: Phase 2 (omega drive, remote jog)

Status: **design for review, updated 2026-11-16.** Nothing is ordered, sliced or printed.
Decisions behind it are in `DECISIONS.md`: omega drive, B1/B2 in cm, design to hardware on
hand, no order before a full system design, mockups before any print, a TMC2209 driver,
outlet at the pole end, and (2026-11-16) wall power, a base station on the pole, a cable
chain anchored at the pole end in a raised trough on the web, John's Ethernet cable with
GX16 connectors, and John's Arduino Uno on USB to the Mini instead of an ESP32. The
2026-11-13 M18 battery design is replaced.
Renders are on the Phase 2 mockups page; the chain layout is on the cable chain page (links
in `CLAUDE.md`).

Numbers come from the checks, which regenerate them:

| Check | Tool | Output |
|---|---|---|
| Drive force, belt tension, belt length, sag | `tools/check_drive.py` | `build/drive_check.json` |
| Power budget, motor-cable loss | `tools/check_power.py` | `build/power_budget.json` |
| Clashes | `tools/check_clashes.py` | pass/fail |
| Wiring diagram | `tools/build_wiring.py` | `build/wiring/wiring.svg` |
| Renders | `tools/render_phase2.sh` | `build/phase2/` |

GUESS marks a value read from a photo, a listing, or a typical catalog value, not measured.

---

## 1. Block diagram

```mermaid
flowchart LR
  mini["Mac Mini, about 3 ft away"] -- "USB: serial commands and 5 V" --> uno
  subgraph base["Base station, in the beam pocket past the pole"]
    psu["Printer PSU, 24 V 17 A"] -- "XT60" --> fuse["Fuse 3 A"] --> bus["Terminal block"]
    bus --> estop["E-stop NC"] --> drv["TMC2209"]
    uno["Arduino Uno"] -- "STEP, DIR, EN, UART" --> drv
    estop -. "aux NO" .-> uno
    drv --> gxb["GX16-9 socket"]
  end
  gxb -- "Ethernet cable in the cable chain, ~5.5 m" --> gxc["GX16-9 socket on the carriage"]
  gxc --> mot["42HD4027-02"] --> pul["20T pulley"] --> belt["6 mm GT2, static, anchored at both ends"]
```

The carriage carries only the motor, pulley, idlers and the chain's moving end. Everything
that needs wiring, setting or resetting is in the base station at standing height.

## 2. Mechanical (summary)

| Part | Status | Key points |
|---|---|---|
| Walls, deck, wheels | Built, unchanged | M12 studs, M6 deck bolts. Goldens identical. |
| `motor_mount` | Redesigned, not printed | Pulley and idler heights follow `belt_h` (35). Ears bolt to the motor-side wall's upper holes with #10-24 x 3/4". Idler posts #10-24 x 1" (5 mm idler bore, GUESS). Ear cut clear of the deck end walls and the wheel rims. Motor screws stay M3. |
| `belt_anchor` x2 | Redesigned, not printed | 8-32 x 3/4" clamp screws with captive and jam nuts; 8-32 x 1-1/4" retention pin. Channel `belt_pair` 2.35 (the old 2.9 didn't lock). |
| Belt channel test piece | New | Slots 2.15 / 2.35 / 2.55 mm. Print before the anchors. |
| Cable chain | To buy | 10 x 10 mm inside, about 18 x 15 mm outside (listing, confirm in hand), bend radius 28 mm, 3 x 1 m joined. Fixed end at the pole end. |
| Chain trough | To buy | 6063 aluminum U-channel, 1-1/4 x 1-1/4 x 1/8 in. (25.4 x 28.6 mm inside), 8 ft + 6 ft cut to about 2.94 m total, one joint. |
| `trough_bracket` x8 | Designed, not printed | `scad/chain_parts.scad`. Plate on the web with two 20 x 3 mm magnets, shelf under the channel with an outer lip, leg down to the flange that carries the weight. 30 mm long, about 0.4 m apart, one straddling the channel joint. Channel underside 67 mm above the flange. |
| `chain_bracket` | Designed, not printed | Ear on the non-motor wall's upper holes (3x #10-24 x 3/4"), cut clear of the wheel rims like the motor mount ear; arm over the channel, 0.5 mm above the chain top, with two slots for the chain's moving-end bracket (#6); tab with the carriage GX16 socket. |
| `chain_end_cap` | Designed, not printed | Sleeves over the channel's pole end; cable slot through its end wall. The chain's fixed-end bracket screws to the channel floor there. |
| Base station | Not designed yet | In the I-beam's pocket on the far side of the pole (about 4 ft of beam there), outside the travel, held with magnets. The printer PSU (255 x 115 x 50 mm) on one side of the web, standing about 3 mm past the flange edges; a flat printed electronics box (fuse, terminals, Uno, driver, e-stop, XT60 in, GX16 socket, USB to the Mini) on the other. Each pocket is about 47 mm deep and 175 mm tall. E-stop on the box, about 1.9 m up (John: fine). |
| Battery tray | **Removed** 2026-11-16 | Not needed with a base station. Lowest point is the deck again, about 1.8 m above the floor. |

**Cable chain layout** (see the cable chain page):
- The chain lies on its side of the web, inside the beam, in the U-channel. The channel's
  underside is 67 mm above the bottom flange; only the brackets' legs come down to the
  flange, between the web fillet and the wheels, 8.8 mm clear of the wheels. Nothing drilled.
- Clash check (`tools/check_clashes.py`): the brackets, channel and both chain runs are swept
  along the beam and checked against every moving part of the carriage, including the
  chain bracket. All clear.
- Fixed end at the pole end. The chain folds back on itself once; the upper run always lies
  on the lower run, so no shelf is needed. With R28 the fold reaches 141 mm above the flange,
  well under the top flange (about 189 mm).
- Chain length about the full travel plus the fold, about 3 m. The 10 x 10 opening leaves
  room to add a heavier power pair later without replacing the chain.

Fastener use vs. the kits on hand (photos 13, 14): #10-24 x 3/4" 6 of 7 (3 motor mount, 3
chain bracket), x 1" 2 of 5, #10 nuts 8 of 12; 8-32 x 3/4" 4 of 25, x 1-1/4" 2 of 12, #8 nuts
10 of 56; #6-32 x 1/2" 2 of 26 for the chain's moving end, plus whatever its fixed-end
bracket needs.

**Drive check** (`tools/check_drive.py`, July chose 9 mm for headroom):

| Quantity | Value |
|---|---|
| Carriage mass (printed parts from STL volume, others estimated, half the chain) | 1.79 kg |
| Force needed: rolling (Crr 0.02, GUESS) + 0.5 m/s² + chain drag (1 N, GUESS) | 2.2 N |
| Motor force while moving, 0.8 A run current, 70 % of holding (GUESS) | 23.5 N (10x margin) |
| Belt tight side, normal driving (15 N pretension + drive) | 17.2 N |
| Belt tight side, stall into a stop at 0.8 A | 48.5 N |
| 6 mm GT2 working tension / break (distributor listing) | 27.5 N / 550 N |
| 9 mm GT2, scaled by width (estimate) | 41 N / 820 N |

Normal driving uses about 63 % of the 6 mm belt's working rating. Only a stall loads it past
working tension, and that stays under a tenth of break strength; firmware limits handle
stalls (run current, soft limits, slow approach near the ends). Belt length: 3202 mm needed
of 4572 mm on hand. Sag at mid-span with 15 N pretension: 6.1 mm.

## 3. Controller and driver (decided: Arduino Uno + TMC2209, in the base station)

| Option | On hand | Link to the Mini | Verdict |
|---|---|---|---|
| **Arduino Uno + TMC2209** | Uno yes; driver to buy | USB, about 3 ft; also powers the Uno | **Chosen 2026-11-16** |
| ESP32 DevKitC + TMC2209 | No | Wi-Fi | Approved 2026-11-13, replaced: Wi-Fi isn't needed 3 ft from the Mini |
| ZNP Robin (Neptune printer mainboard) | Yes, exact board unconfirmed | USB | Fallback; Marlin has no host-heartbeat stop without a custom build |

Why the Uno: with the Mini 3 ft away, USB serial is simpler and more dependable than Wi-Fi,
and it powers the Uno, so the 5 V buck goes too. If the Mini is off or the cable is
unplugged, the Uno is off and the driver's enable pull-up keeps the motor disabled. Remote
jogging from John's phone goes through a small service on the Mini that talks to the Uno;
that's where Phase 5 control lives anyway. The gantry is unreachable whenever the Mini is
down, as it would be with Wi-Fi.

Firmware (Phase 2 task): Arduino on the Uno. FastAccelStepper for step pulses (it uses
Timer1, so STEP must be pin 9 or 10; it handles the roughly 8,000 steps/s that 100 mm/s
needs at 16 microsteps, which the simpler AccelStepper can't on an Uno). TMCStepper over
SoftwareSerial to set IRUN 0.8 A and IHOLD 0.4 A, with the driver's trim pot as a fallback.
Line-based serial commands (`jog`, `stop`, `status`), a 500 ms heartbeat timeout, travel and
speed limits, the e-stop input. A Mini-side service relays phone and Claude commands.

Pin map (`params/connections.json`): STEP D9, DIR D8, EN D7 (active low, pull-up), UART TX
D5 through 1 k / RX D4 to PDN_UART, e-stop sense D2 (interrupt, pull-up). D3 is kept for the
Phase 3 homing switch, which mounts on the beam at the pole end and wires straight to the
base station. Driver VIO from the Uno's 5 V (the TMC2209 accepts 3.3-5 V logic).

Grounding: the Uno's ground is the Mini's ground through USB, and it's tied to the 24 V
ground at the driver. Normal at 3 ft; if USB drops out or resets when the motor runs, add a
USB isolator.

## 4. Power (decided: wall power, 2026-11-16)

- **Supply (decided 2026-11-16):** the printer's PSU, in the beam pocket past the pole, a Chenglian P400W24V: 24 V, 17 A max,
  in a closed metal case with a temperature-controlled fan. Mains comes in through its own
  IEC C14 inlet with a fuse and on/off switch (voltage switch set to 115 V), so it needs only
  a standard power cord from the pole-end outlet. Its 24 V comes out on an XT60 plug, which
  plugs into an XT60 socket on the electronics box. Its idle draw (probably a few watts) is
  the main cost of leaving it on.
- **Fuse:** 3 A blade fuse right after the XT60 in the box. The PSU can deliver 17 A, so this
  fuse is what protects the box wiring and the Ethernet cable.
- **Motor:** 24 V into the TMC2209 VM (rated 4.75-29 V), with 100 µF 35 V at VM. The driver
  regulates coil current, so the cable's resistance only costs a little voltage headroom.
- **Logic:** the Uno runs on the Mini's USB 5 V, which also feeds the driver's VIO. Nothing
  on the logic side draws from the 24 V supply.
- **E-stop:** 22 mm mushroom, 1NC + 1NO, on the base station at the pole. NC breaks motor
  power (VM) only, so the Uno stays up to report the stop; NO tells the firmware.
- **No battery,** so nothing to charge, swap, or protect from over-discharge, and the gantry
  is reachable whenever the Mini is up.

### Power budget (`tools/check_power.py`)

Motor 42HD4027-02 (seller listings: 1.5 A, 3.3 V, 0.4 N·m, so about 2.2 Ω per phase). The
42HD2037-04 has no datasheet and isn't used.

| State | Power | Supply current (24 V) |
|---|---|---|
| Moving: coils at 0.8 A rms (2.8 W) + motor cable (1.9 W) + driver + 0.22 W mechanical | 5.3 W | 0.22 A |
| Holding at 0.4 A (IHOLD) | 1.4 W | 0.06 A |
| Idle, motor off (no slope, B3, so it can be off) | 0.1 W | under 0.01 A |

The Uno draws about 50 mA from the Mini's USB, not from the 24 V supply.

Motor cable: about 5.5 m of 26 AWG (patch cords are often 26; 24 AWG is better) is about
1.5 Ω per coil loop, out and back. At 0.8 A that loses about 1.9 W in the cable, spread over
11 m of wire, and drops about 1.7 V at peak current, 7 % of 24 V. Both fine. A 2 A supply
and the printer PSU's 17 A is far beyond the roughly 0.3 A peak.

## 5. Wiring

Source of truth: `params/connections.json` (validated by `tools/check_params.py`).
Diagram: `tools/build_wiring.py` → `build/wiring/wiring.svg`.

Base station: printer PSU → XT60 → 3 A fuse → terminal block → e-stop NC contact → driver VM. The Uno
connects to the Mini by USB and to the driver's STEP, DIR, EN and UART pins. The driver's motor outputs go to the base
station's GX16-9 socket.

**Chain cable:** John's Ethernet cable: stranded and 5 mm across (John, 2026-11-16), which
fits the GX16 cable clamp. GX16 9-pin solder plugs on both ends, panel sockets
on the base station and on the carriage's chain bracket.

| GX16 pin | Ethernet conductor (T568B colors) | Use |
|---|---|---|
| 1 | White-orange | Motor coil A + |
| 2 | Orange | Motor coil A − |
| 3 | White-green | Motor coil B + |
| 4 | Green | Motor coil B − |
| 5 | Blue | Spare 24 V (not connected yet; about 0.5 A at this gauge) |
| 6 | White-blue | Spare ground (not connected yet) |
| 7 | White-brown | Spare signal |
| 8 | Brown | Spare signal |
| 9 | — | Unused (the cable is unshielded) |

Each motor coil gets its own twisted pair, which keeps its noise down. On the carriage a
short lead runs from the socket to the motor's own plug.

**Finding the coil pairs:** the motor has two separate coils, each with two of its four
wires. The driver needs each coil's two wires on its own pair of outputs (A1/A2, B1/B2).
With a meter on ohms, the two wires of one coil read about 2 Ω; wires from different coils
read open. No meter: twist two wires together and turn the shaft by hand. If it suddenly
gets harder to turn, those two wires are a coil.

## 6. Bill of materials

Prices are single-unit listings or estimates, 2026-11-13 to 2026-11-16, rounded; confirm at
order time. Nothing is ordered.

### On hand

| Item | Use | Source |
|---|---|---|
| Stranded Ethernet cable, 5 mm | Chain cable (about 5.5 m) | John, 2026-11-16 |
| 14 AWG fine-stranded wire | Base station power wiring; a future heavy pair in the chain | John, 2026-11-16 |
| 6 mm GT2 belt, 15 ft | Omega belt (3.2 m needed) | C6, C7 |
| Zeelo GT2 kit: 4x 20T 5 mm bore pulleys, 4x idlers, 8 springs, 4 clamp blocks (belt 5 m) | Pulley, 2 idlers; spares | Listing (John, 2026-11-16); idler bore and pulley length still to measure |
| 42HD4027-02 stepper (only one), 20 mm shaft | Drive motor | Photos 11, 12; John, 2026-11-16 |
| 3x 42HD2037-04 steppers | Not used (no data); possible spare after a resistance check | Photo 07; John, 2026-11-16 |
| Fgruh #6/#8/#10 and 8-32 kits | All new fasteners | Photos 13, 14 |
| Arduino Uno | Controller, in the base station | C10 |
| Arduino Nanos | Spares; bench tests | C10 |
| USB cable, Uno to Mini | Commands and Uno power | John, 2026-11-16 |
| M3 x 8 screws | Motor to mount | John, 2026-11-16 |
| Printer PSU, Chenglian P400W24V (24 V, 17 A, IEC inlet, XT60 out), 255 x 115 x 50 mm | The 24 V supply | John's photos and size, 2026-11-16 |
| IEC power cord | PSU to the outlet | Assumed on hand (the printer's); confirm |
| Female XT60 from the printer harness | PSU into the electronics box | John, 2026-11-16 |
| Neptune printer mainboard | Fallback controller | C3 |
| PETG | Printed parts | Workshop |

### To buy

| Item | Qty | Approx. price | Why |
|---|---|---|---|
| TMC2209 StepStick + carrier with screw terminals | 1 | $15-23 | Motor driver |
| 22 mm e-stop, 1NC + 1NO | 1 | $10-18 | Hard stop at the base station |
| Inline blade fuse holder + 3 A fuses | 1 | $2-5 | Wiring protection |
| 100 µF 35 V capacitor, 1 k resistor, terminal block, Dupont leads | 1 set | about $6 | Driver VM, UART, base wiring |
| GX16 9-pin solder plug + panel socket | 2 pairs | about $17 for 2 pairs | Quick disconnects at both chain ends |
| Cable chain, 10 x 10 mm, R28, 1 m lengths | 3 | $30-40 (listings about €11 each) | Moving cable |
| 6063 U-channel 1-1/4 x 1-1/4 x 1/8 in., 8 ft and 6 ft (Zoro) | 2 | about $83 ($42.19 + $40.39) | Trough |
| Disc magnets 20 x 3 mm, N52, about 4.9 kg pull | 16 (a 20-pack) | $10-20 (estimate) | Trough brackets to the web |
| **Total** | | **about $172-212** | |

Over the $30 flag: the U-channel (about $83 for two pieces) and the chain (about $30-40).
Both serve the no-dangling-cable requirement. A local metal supplier may sell the channel
for less, and a printed trough is possible but would mean about a dozen joined sections.
Every other item is under $30.
Dropped since 2026-11-13: the M18 dock, the disconnect board, the voltage divider, the
battery tray, and (with the Uno) the ESP32 and the 5 V buck. The chain, channel and magnets still need exact parts picked (size check
between chain and channel before buying).

## 7. Open questions

See `OPEN_QUESTIONS.md`; the Phase 2 ones are listed there and on the mockups page.

## Sources

- 42HD4027 ratings: [Motorobit 42HD4027-02](https://www.motorobit.com/nema-17-stepper-motor-42hd4027-02), [CRCibernética 42HD4027-01-A](https://www.crcibernetica.com/nema-17-stepper-motor-42hd4027-01-a/)
- 6 mm GT2 working tension and break strength: [Naylamp GT2 belt sheet](https://naylampmechatronics.com/img/cms/000117/000117%20gt2-belt-B.pdf)
- GX16 9-pin: [Phipps GX16-9, 2 pairs](https://www.phippselectronics.com/product/gx16-9-9-pin-metal-male-female-aviation-plug-connector-pack-of-2/), [Handsontec GX16 datasheet](https://handsontec.com/dataspecs/connector/GX16%20Cable.pdf)
- U-channel: [Zoro 6063 U-channel 1-1/4 x 1-1/4 x 1/8 in., 8 ft](https://www.zoro.com/zoro-select-u-channel-6063al-1-14-leg-1-14-inx8-ft-63ch125x125x125-96/i/G4334075/), [Zoro, 6 ft](https://www.zoro.com/zoro-select-aluminum-channel-6063-6-ft-overall-l-7006720/i/G405402673/); the 1 x 1 in. [Everbilt 800177](https://homedepot.com/p/Everbilt-1-in-x-1-in-x-1-8-in-x-48-in-Aluminum-Trim-Channel-800177/204604760) is too narrow inside
- Chain (one chain, two sources): size from [ATO's 10 x 10 mm spec sheet (18 x 15 mm outside)](https://ato.com/cable-drag-chain-10-20mm), dimensions only; price from [Funduinoshop R28 10 x 10 mm, 1 m, about €11](https://funduinoshop.com/en/3d-printing/mechanics/drag-chains/drag-chain/cable-guide/cable-duct-r28-10x10mm). Whatever chain is bought must be 21 mm wide or less outside.
- Magnets: [Yourmagnets 20 x 3 mm N52](https://yourmagnets.net/product/neodymium-magnet-round-20mm-diameter-3mm-height-disc-n52), [Supermagnete 20 x 2 mm N52](https://supermagnete.pt/disc-magnets-neodymium/disc-magnet-20mm-2mm_S-20-02-N52N)
- Neptune 2 board: [All3DP Neptune comparison](https://all3dp.com/1/elegoo-neptune-3d-printer-comparison/?critical=1)
- Prices: [DigiKey TMC2209 SilentStepStick](https://www.digikey.com/en/products/detail/analog-devices-inc-maxim-integrated/TMC2209SILENTSTEPSTICK/10232488), [Rokland LM2596](https://store.rokland.com/collections/price-0-50/products/lm2596-buck-converter-4-40v-to-1-25-37v-dc-dc-power-supply-module), [Parts Express fuse holder](https://www.parts-express.com/In-line-Mini-Blade-ATM-16-AWG-Fuse-Holder-150mm-x-2-070-676), [Zoro e-stops](https://www.zoro.com/dayton-emergency-stop-push-button-22-mm-1no1nc-red-30g258/i/G4985592)
