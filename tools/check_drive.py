#!/usr/bin/env python3
"""Drive check for the omega drive on the 6 mm GT2 belt.

Carriage mass (printed parts from their STL volumes, the rest estimated), the force the
move needs, the force the motor can apply, and belt tension against the 6 mm belt's
working limit, with the 9 mm belt for comparison. Also belt length and sag.
Writes build/drive_check.json. Exit 1 if normal driving exceeds the belt's working limit.

Every input carries its source. GUESS = estimate, replace when measured.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import trimesh

ROOT = Path(__file__).resolve().parent.parent
OPENSCAD = "/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD"
G = 9.81

PETG_DENSITY = 1.27e-3      # g/mm^3, datasheet
FILL = 0.6                  # GUESS: printed mass / solid mass at 4-5 walls, 30-40% infill

# Bought or existing parts on the carriage, kg.
OTHER_MASS = {
    "4 trolley wheels with studs": (0.80, "GUESS, 0.2 kg each"),
    "4 M12 nuts + fender washers": (0.12, "nominal"),
    "10 M6 bolts + nuts, 5 #10 + 3 8-32 kit screws": (0.12, "nominal"),
    "42HD4027-02 motor": (0.28, "GUESS, typical 40 mm NEMA17"),
    "pulley, 2 idlers": (0.03, "GUESS"),
    "cable chain, ~3 m of 10 x 10 mm, half carried": (0.10, "GUESS: ~65 g/m chain + cable; the carriage drags about half"),
    "chain bracket + GX16 socket": (0.05, "GUESS"),
}
# Printed parts: (STL source, count). Golden files for parts that are already printed.
PRINTED = {
    "walls (printed)": ("review/golden/petg_plate.stl", 2),
    "deck (printed)": ("review/golden/petg_deck.stl", 1),
    "motor mount": ("mount", 1),        # phase2_views.scad view names
}

MOTOR = {"holding_torque_Nm": 0.40, "rated_current_A": 1.5, "phase_resistance_ohm": 2.2,
         "source": "seller listings for 42HD4027 (0.4 N*m, 1.5 A, 3.3 V); no maker datasheet found"}
RUN_CURRENT_A = 0.8         # design: TMC2209 run current, rms
SPEED_DERATE = 0.7          # GUESS: torque left at 100 mm/s (150 rpm) vs holding
PULLEY_PITCH_R = 20 * 2 / math.pi / 2 / 1000   # m, 20T GT2 (teeth count is a GUESS)

BELT = {  # working tension and break strength, N
    "6 mm": {"working": 27.5, "break": 550, "source": "distributor listing: 2.8 kg working, 56 kg break"},
    "9 mm": {"working": 41.0, "break": 820, "source": "6 mm values x 1.5 (scaled by width, estimate)"},
}
PRETENSION = 15.0           # design, N
CHAIN_DRAG_N = 1.0  # GUESS: upper run (~1.5 m, ~100 g) sliding on the lower run, mu ~0.3, x3
MOVE = {"accel_mps2": 0.5, "speed_mps": 0.10, "crr": 0.02, "slope_deg": 0.0}
# crr GUESS: steel tread on a steel flange plus wheel bearings, conservative. Slope: B3.

TRAVEL = 2850.0             # mm, B1 (decided cm, 2026-11-13)
CARRIAGE_LEN = 180.0        # walls
ANCHOR_LOOP = 2 * 28 + 10   # mm per anchor: channel doubled back plus a tail
OMEGA_EXTRA = 20.0          # mm, path around the idlers and pulley minus the straight run
BELT_ON_HAND = 15 * 304.8   # mm, C7
BELT_MASS = 0.008           # kg/m, GUESS, typical 6 mm GT2


def printed_mass():
    out = {}
    for name, (src, n) in PRINTED.items():
        if src.endswith(".stl"):
            path = ROOT / src
        else:
            path = ROOT / f"build/mass_{src}.stl"
            subprocess.run([OPENSCAD, "--render", "-o", str(path), f"-Dview=\"{src}\"",
                            str(ROOT / "scad/phase2_views.scad")], capture_output=True, check=True)
        vol = abs(trimesh.load(path).volume) * n
        out[name] = vol * PETG_DENSITY * FILL / 1000
    return out


def main():
    subprocess.run([sys.executable, str(ROOT / "tools/generate_params.py")], check=True, capture_output=True)
    pm = printed_mass()
    mass = sum(pm.values()) + sum(m for m, _ in OTHER_MASS.values())

    f_roll = MOVE["crr"] * mass * G
    f_accel = mass * MOVE["accel_mps2"]
    f_slope = mass * G * math.sin(math.radians(MOVE["slope_deg"]))
    f_need = f_roll + f_accel + f_slope + CHAIN_DRAG_N

    t_run = MOTOR["holding_torque_Nm"] * RUN_CURRENT_A / MOTOR["rated_current_A"]
    f_hold = t_run / PULLEY_PITCH_R            # stall into a stop, motor at run current
    f_move = f_hold * SPEED_DERATE             # available while moving
    f_rated = MOTOR["holding_torque_Nm"] / PULLEY_PITCH_R

    # Omega with fixed ends: worst case, one span carries the whole drive force.
    belts = {}
    for k, b in BELT.items():
        belts[k] = {
            "normal_tight_N": PRETENSION + f_need,
            "stall_tight_N": PRETENSION + f_hold,
            "rated_current_stall_N": PRETENSION + f_rated,
            "working_N": b["working"], "break_N": b["break"], "source": b["source"],
        }

    span = TRAVEL + CARRIAGE_LEN + 2 * 10
    belt_len = span + OMEGA_EXTRA + 2 * ANCHOR_LOOP
    sag = BELT_MASS * G * (span / 1000) ** 2 / (8 * PRETENSION) * 1000

    rpm = MOVE["speed_mps"] / (2 * math.pi * PULLEY_PITCH_R) * 60
    res = {
        "mass_kg": round(mass, 2),
        "printed_kg": {k: round(v, 3) for k, v in pm.items()},
        "other_kg": {k: v for k, (v, _) in OTHER_MASS.items()},
        "force_N": {"rolling": round(f_roll, 2), "accel": round(f_accel, 2), "slope": round(f_slope, 2), "chain": CHAIN_DRAG_N,
                    "needed": round(f_need, 2), "available_moving": round(f_move, 1),
                    "stall_at_run_current": round(f_hold, 1), "stall_at_rated_current": round(f_rated, 1)},
        "margin_x": round(f_move / f_need, 1),
        "run_current_A": RUN_CURRENT_A, "motor_rpm_at_speed": round(rpm),
        "belts": {k: {kk: (round(vv, 1) if isinstance(vv, float) else vv) for kk, vv in v.items()}
                  for k, v in belts.items()},
        "belt_length_mm": round(belt_len), "belt_on_hand_mm": round(BELT_ON_HAND),
        "belt_spare_mm": round(BELT_ON_HAND - belt_len),
        "sag_mm_full_span": round(sag, 1), "pretension_N": PRETENSION,
    }
    (ROOT / "build").mkdir(exist_ok=True)
    (ROOT / "build/drive_check.json").write_text(json.dumps(res, indent=1) + "\n")

    b6 = belts["6 mm"]
    print(f"Carriage mass {mass:.2f} kg (printed {sum(pm.values()):.2f} kg)")
    print(f"Force needed {f_need:.1f} N (rolling {f_roll:.1f}, accel {f_accel:.1f}, chain {CHAIN_DRAG_N:.1f}); "
          f"available moving {f_move:.1f} N at {RUN_CURRENT_A} A: {f_move / f_need:.0f}x margin")
    for k, b in belts.items():
        print(f"{k} belt: normal {b['normal_tight_N']:.1f} N, stall {b['stall_tight_N']:.1f} N "
              f"(rated-current stall {b['rated_current_stall_N']:.1f} N); working {b['working_N']} N, "
              f"break {b['break_N']} N")
    print(f"Belt length {belt_len:.0f} mm of {BELT_ON_HAND:.0f} on hand ({BELT_ON_HAND - belt_len:.0f} spare); "
          f"sag {sag:.1f} mm over {span:.0f} mm at {PRETENSION} N")
    checks = [
        ("normal driving within 6 mm working tension", b6["normal_tight_N"] <= b6["working_N"]),
        ("motor can move the carriage with 3x margin", f_move >= 3 * f_need),
        ("belt on hand is long enough", belt_len < BELT_ON_HAND),
        ("stall at run current under 1/5 of break", b6["stall_tight_N"] < b6["break_N"] / 5),
    ]
    for name, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
    sys.exit(0 if all(ok for _, ok in checks) else 1)


if __name__ == "__main__":
    main()
