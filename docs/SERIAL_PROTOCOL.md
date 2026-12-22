# Serial protocol: Mini to Uno

Version 1, 2026-12-22. For whoever writes the Mini-side service. Code: `firmware/gantry/`.
**Tested in simulation only. Nothing here has run on hardware.**

## Link

- USB serial, 115200 baud, 8N1, ASCII. One command per line, ended by `\n` (`\r` is ignored).
- **Opening the port resets the Uno,** which turns the motor off and loses the position. Open
  it once and keep it open. Wait for `evt boot` (about 2 s, bootloader included) before sending.
- Commands are lower case, at most 24 characters. Each non-blank line gets exactly one reply, in
  order: `ok ...`, `err <code>`, `status ...` or `info ...`.
- Lines starting with `evt` are events. They can arrive at any time, including between a
  command and its reply.

## Commands

| Command | Reply | What it does |
|---|---|---|
| `jog <mm/s>` | `ok jog <mm/s>` | Move. Whole number; positive is away from the pole end. The reply shows the speed after the cap. **Must be repeated:** see heartbeat. |
| `stop` or `jog 0` | `ok stop` | Ramp down to a stop, about 10 mm from full speed. Always accepted. |
| `zero` | `ok zero` | "The carriage is against the pole-end stop now." Sets position 0 and turns the motor on, holding. |
| `release` | `ok release` | Turn the motor off so the carriage can be pushed by hand. Drops the position. |
| `reset` | `ok reset` | Clear a latched e-stop or fault. `zero` is needed next. |
| `status` | see below | Safe to poll at any time. Does not count as a heartbeat. |
| `info` | `info proto=1 min=25 max=2825 vmax=100 slow=25 heartbeat=500` | Limits in mm, mm/s and ms. Read them from here rather than copying them. |

**Only a person standing at the beam may send `zero`.** The firmware can't check it. A `zero`
given mid-beam moves the far limit past the end of the beam. The service should ask for
confirmation and never send it on its own. A second `zero` is refused until `release`.

### Status

`status state=moving pos=812.4 speed=-60 estop=0 last_stop=command`

| Field | Values |
|---|---|
| `state` | `unreferenced`, `ready`, `moving`, `stopping`, `estop`, `fault` |
| `pos` | mm from the pole-end stop, one decimal, or `none` when unknown |
| `speed` | the jog speed in force in mm/s, signed. It is the lower speed inside a slow zone, and 0 unless `moving` |
| `estop` | 1 while the button is pressed |
| `last_stop` | `none`, `command`, `heartbeat`, `limit`, `estop`, `overtravel` |

### Events

| Event | Meaning |
|---|---|
| `evt boot proto=1` | The Uno started or restarted. Position lost. |
| `evt stopped reason=<command, heartbeat or limit> pos=<mm>` | Came to rest after a ramp. |
| `evt estop` | E-stop pressed. Motor off, latched. |
| `evt fault overtravel` | Steps were going past a soft limit. Motor off, latched. Should never happen; report it. |
| `evt fault no_stepper` | The step generator didn't start. The firmware does nothing else. |

### Errors

`unknown_command`, `bad_argument`, `bad_line` (too long or not plain ASCII), `no_reference`
(send `zero` first), `already_referenced`, `limit` (already at the end it was asked to move
towards), `moving`, `estop`, `estop_pressed` (release the button before `reset`), `fault`,
`not_tripped`.

## States

```mermaid
stateDiagram-v2
  [*] --> unreferenced: power-up, motor off
  unreferenced --> ready: zero
  ready --> unreferenced: release
  ready --> moving: jog
  moving --> stopping: stop, 500 ms without jog, or soft limit
  stopping --> moving: jog
  stopping --> ready: at rest
  ready --> fault
  moving --> fault: steps past a soft limit
  estop --> unreferenced: reset, button released
  fault --> unreferenced: reset
  note right of estop: Entered from any state when the button is pressed
```

## What the firmware enforces, whatever it is sent

| Rule | Value | How |
|---|---|---|
| Speed | 100 mm/s at most | Higher requests are capped. |
| Slow zones | 25 mm/s within 100 mm of either soft limit | Both directions. |
| Travel | 25 to 2825 mm | Every jog is a ramped move that ends at the soft limit. A separate check cuts the motor if steps go past it. |
| No position, no motion | | Jogs are refused until `zero`. |
| Heartbeat | 500 ms | Without a new valid `jog`, it ramps to a stop: about 60 mm in all from full speed. Send `jog` every 100 ms while the button is held. |
| E-stop | at once | An interrupt turns the driver off even if the main loop has hung. The button also cuts the 24 V by itself. Releasing it never restarts motion. |
| Hung firmware | 250 ms | The watchdog resets the Uno; the driver's pull-up keeps the motor off. |

What it can't do: it counts steps it sent, not distance moved. If the motor stalls or skips,
or the carriage is pushed hard enough to slip, the position is wrong and so are the limits.
Nothing detects that until homing (Phase 3) and the position sensor (Phase 4).

The e-stop's sense contact is normally open, so a broken sense wire looks like "not pressed".
The button still cuts motor power, but the firmware wouldn't know and would keep its position.

## Assumptions to confirm at the bench test

All are in `firmware/gantry/config.h` or the wiring. Do these before the belt goes on.

| Assumption | Check | If it's wrong |
|---|---|---|
| The driver board pulls EN high (motor off) with the Uno unplugged or resetting | Meter on EN with the Uno's USB out, 24 V on | Add a 10 k pull-up. **Needed for the watchdog and USB-loss protection.** |
| `jog 20` turns the motor the way that moves the carriage away from the pole | Mark the pulley and watch | Flip `DIR_HIGH_IS_AWAY`, or swap one coil pair |
| 80 steps/mm: 1.8° motor, 16 microsteps, 20-tooth pulley | 3200 steps, 40 mm, should be one pulley turn. Tape-measure a long move once installed | Correct `config.h` or the board's switches |
| The e-stop input isn't tripped by motor noise | Jog at 100 mm/s for a few minutes; any `evt estop` is false | Add a 100 nF capacitor from D2 to ground |
| The motor stays cool while holding | Touch it after 30 minutes | Lower the current, or revisit holding at idle |
| 0.8 A, set on the trim pot, moves the carriage without skipping | Jog the full beam and back, `pos` against a tape | Adjust the trim pot; lower `ACCEL_MM_S2` |
| 25 mm margins and the 25 mm/s slow zone suit the real ends | First full run on the beam, hand on the e-stop | Change `END_MARGIN_MM`, `SLOW_SPEED_MM_S` |
