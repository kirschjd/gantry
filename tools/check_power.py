#!/usr/bin/env python3
"""Power budget for wall power with a base station (decided 2026-11-16).

The Uno, TMC2209 and 24 V supply sit in a base station on the pole (the Uno runs on USB); the motor is wired
through about 5.5 m of Ethernet cable in the cable chain. Writes build/power_budget.json.
Every input carries its source; GUESS = estimate.
Exit 1 if the supply has less than 2x headroom over the peak draw, or the motor cable
drops more than 10 % of the supply voltage.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MOTORS = {
    "42HD4027-02": {"R_ohm": 2.2, "I_rated_A": 1.5, "torque_Nm": 0.40,
                    "source": "seller listings: 1.5 A, 3.3 V, 0.4 N*m; R = V/I"},
    "42HD2037-04": {"R_ohm": None, "I_rated_A": None, "torque_Nm": None,
                    "source": "no datasheet or listing found; not used"},
}
RUN_A, HOLD_A = 0.8, 0.4          # design: TMC2209 IRUN, IHOLD (rms per phase)
DRIVER_LOSS_W = 0.3               # GUESS: TMC2209 at 0.8 A
MECH_W = 2.2 * 0.10               # tools/check_drive.py: 2.2 N at 0.1 m/s
DRIVER_IDLE_W = 0.1               # GUESS: TMC2209 quiescent on VM
# The Uno is powered from the Mac Mini over USB (about 50 mA at 5 V), not from the 24 V supply.
SUPPLY = {"V": 24.0, "A": 2.0, "source": "the printer PSU if it fits the base station (John checking), else a listed 24 V wall supply, 2 A or more"}
CABLE = {"length_m": 5.5, "awg": 26, "ohm_per_m": 0.134,
         "source": "stranded Ethernet patch cord, often 26 AWG (24 AWG is 0.084 ohm/m)"}


def main():
    m = MOTORS["42HD4027-02"]
    loop = 2 * CABLE["length_m"] * CABLE["ohm_per_m"]      # out and back, per coil
    coil_run = 2 * RUN_A ** 2 * m["R_ohm"]
    cable_run = 2 * RUN_A ** 2 * loop
    coil_hold = 2 * HOLD_A ** 2 * m["R_ohm"]
    cable_hold = 2 * HOLD_A ** 2 * loop
    logic = DRIVER_IDLE_W
    states = {
        "moving": coil_run + cable_run + DRIVER_LOSS_W + MECH_W + logic,
        "holding (IHOLD)": coil_hold + cable_hold + DRIVER_LOSS_W / 2 + logic,
        "idle, motor off": logic,
    }
    peak_A = (states["moving"] + 2.0) / SUPPLY["V"]       # +2 W margin for step transients, GUESS
    drop_V = RUN_A * 2 ** 0.5 * loop                       # at the current peak of the sine
    res = {
        "states_W": {k: round(v, 2) for k, v in states.items()},
        "supply_A": {k: round(v / SUPPLY["V"], 3) for k, v in states.items()},
        "supply": SUPPLY, "cable": CABLE,
        "cable_loop_ohm": round(loop, 2), "cable_loss_moving_W": round(cable_run, 2),
        "motor_cable_drop_V": round(drop_V, 2), "peak_A": round(peak_A, 2),
        "motors": MOTORS, "run_A": RUN_A, "hold_A": HOLD_A,
    }
    (ROOT / "build").mkdir(exist_ok=True)
    (ROOT / "build/power_budget.json").write_text(json.dumps(res, indent=1) + "\n")
    for k, v in states.items():
        print(f"{k:16} {v:5.2f} W  {v / SUPPLY['V']:.2f} A at {SUPPLY['V']:.0f} V")
    print(f"Motor cable: {loop:.2f} ohm per coil loop, {cable_run:.1f} W lost while moving, "
          f"{drop_V:.2f} V drop at peak current")
    checks = [
        (f"supply {SUPPLY['A']} A covers 2x the {peak_A:.2f} A peak", SUPPLY["A"] >= 2 * peak_A),
        ("motor cable drops under 10 % of the supply", drop_V < 0.1 * SUPPLY["V"]),
    ]
    for name, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
    raise SystemExit(0 if all(ok for _, ok in checks) else 1)


if __name__ == "__main__":
    main()
