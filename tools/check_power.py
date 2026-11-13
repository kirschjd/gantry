#!/usr/bin/env python3
"""Power budget for the carriage electronics, for both supply options.

Writes build/power_budget.json. Every input carries its source; GUESS = estimate.
Exit 1 if the 4S2P battery would last under 2 days at idle with the motor off.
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
SUPPLIES = {
    "4S2P 18650 battery": {"V": 14.4, "Wh": 2 * 3.0 * 14.4, "usable": 0.8,
                           "source": "2P of 3000 mAh cells, 14.4 V nominal; 80 % to BMS cutoff"},
    "24 V trailing cable": {"V": 24.0, "Wh": None, "usable": None,
                            "source": "printer PSU (labels pending, sheet C9) or a 24 V brick"},
}
MOVE_HOURS_PER_DAY = 1.0          # GUESS: duty for the runtime estimate


def main():
    m = MOTORS["42HD4027-02"]
    coil_run = 2 * RUN_A ** 2 * m["R_ohm"]
    coil_hold = 2 * HOLD_A ** 2 * m["R_ohm"]
    logic = 5.0 * ESP32_5V_A / BUCK_EFF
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
    bat = res["supplies"]["4S2P 18650 battery"]
    print(f"4S2P: {bat['usable_Wh']} Wh usable; idle {bat['hours']['idle, motor off']} h, "
          f"holding {bat['hours']['holding (IHOLD)']} h, moving {bat['hours']['moving']} h; "
          f"{bat['days_at_1h_moving_per_day']} days at 1 h moving per day")
    ok = bat["hours"]["idle, motor off"] >= 48
    print(f"{'PASS' if ok else 'FAIL'}  battery lasts 2 days idle")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
