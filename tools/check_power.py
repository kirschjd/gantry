#!/usr/bin/env python3
"""Power budget for the carriage electronics, for both supply options.

Writes build/power_budget.json. Every input carries its source; GUESS = estimate.
Exit 1 if an M18 XC3.0 would last under 2 days at idle with the motor off.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MOTORS = {
    "42HD4027-02": {"R_ohm": 2.2, "I_rated_A": 1.5, "torque_Nm": 0.40,
                    "source": "seller listings: 1.5 A, 3.3 V, 0.4 N*m; R = V/I"},
    "42HD2037-04": {"R_ohm": None, "I_rated_A": None, "torque_Nm": None,
                    "source": "no datasheet or listing found; measure phase resistance to use it"},
}
RUN_A, HOLD_A = 0.8, 0.4          # design: TMC2209 IRUN, IHOLD (rms per phase)
DRIVER_LOSS_W = 0.3               # GUESS: TMC2209 at 0.8 A
MECH_W = 1.7 * 0.10               # tools/check_drive.py: 1.7 N at 0.1 m/s
ESP32_5V_A = 0.12                 # GUESS: Wi-Fi connected, average; peaks ~0.25 A
BUCK_EFF = 0.85                   # LM2596 at light load, typical
SUPPLIES = {  # Milwaukee M18 (5S Li-ion), John's packs (2026-11-13). Firmware stops motion at 15.0 V.
    "M18 XC3.0": {"V": 18.0, "Wh": 3.0 * 18.0, "usable": 0.85,
                  "source": "3 Ah x 18 V nominal; 85 % from full (20.5 V) down to the 15 V cutoff"},
}
LVC = {"stop_motion_V": 15.0, "deep_sleep_V": 14.5, "divider": "100 k / 10 k",
       "lvd_off_V": 14.0, "lvd_on_V": 16.5, "lvd_standby_A_max": 0.0001,
       "lvd_source": "spec for the board to buy: MOSFET, adjustable, <= 0.1 mA when tripped"}
LVD_ON_W = 18.0 * 0.002   # GUESS: disconnect board's own draw while on, <= 2 mA
MOVE_HOURS_PER_DAY = 1.0          # GUESS: duty for the runtime estimate


def main():
    m = MOTORS["42HD4027-02"]
    coil_run = 2 * RUN_A ** 2 * m["R_ohm"]
    coil_hold = 2 * HOLD_A ** 2 * m["R_ohm"]
    logic = 5.0 * ESP32_5V_A / BUCK_EFF + LVD_ON_W
    states = {
        "moving": coil_run + DRIVER_LOSS_W + MECH_W + logic,
        "holding (IHOLD)": coil_hold + DRIVER_LOSS_W / 2 + logic,
        "idle, motor off": logic,
    }
    res = {"states_W": {k: round(v, 2) for k, v in states.items()}, "supplies": {}, "motors": MOTORS,
           "run_A": RUN_A, "hold_A": HOLD_A}
    for name, s in SUPPLIES.items():
        entry = {"current_A": {k: round(v / s["V"], 3) for k, v in states.items()}, "source": s["source"]}
        if s["Wh"]:
            usable = s["Wh"] * s["usable"]
            per_day = states["moving"] * MOVE_HOURS_PER_DAY + states["idle, motor off"] * (24 - MOVE_HOURS_PER_DAY)
            entry.update({"usable_Wh": round(usable, 1),
                          "hours": {k: round(usable / v, 1) for k, v in states.items()},
                          "days_at_1h_moving_per_day": round(usable / per_day, 1)})
        res["supplies"][name] = entry
    (ROOT / "build").mkdir(exist_ok=True)
    (ROOT / "build/power_budget.json").write_text(json.dumps(res, indent=1) + "\n")
    for k, v in states.items():
        print(f"{k:16} {v:5.2f} W")
    res["lvc"] = LVC
    (ROOT / "build/power_budget.json").write_text(json.dumps(res, indent=1) + "\n")
    bat = res["supplies"]["M18 XC3.0"]
    print(f"M18 XC3.0: {bat['usable_Wh']} Wh usable; idle {bat['hours']['idle, motor off']} h, "
          f"holding {bat['hours']['holding (IHOLD)']} h, moving {bat['hours']['moving']} h; "
          f"{bat['days_at_1h_moving_per_day']} days at 1 h moving per day")
    ok = bat["hours"]["idle, motor off"] >= 48
    print(f"{'PASS' if ok else 'FAIL'}  battery lasts 2 days idle")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
