"""firmware/gantry/config.h must agree with the design files it was taken from."""
import json
import re
import unittest
from pathlib import Path

import axis_model

ROOT = Path(__file__).resolve().parent.parent
CONFIG = (ROOT / "firmware/gantry/config.h").read_text()
CHECK_DRIVE = (ROOT / "tools/check_drive.py").read_text()


def value(name):
    return int(re.search(rf"\b{name} = (-?\d+);", CONFIG).group(1))


class ConfigTest(unittest.TestCase):
    def test_pins_match_the_wiring(self):
        links = {c["id"]: c for c in json.loads((ROOT / "params/connections.json").read_text())["connections"]}
        for name, link, end in (("PIN_STEP", "step", "from"), ("PIN_DIR", "dir", "from"),
                                ("PIN_EN", "enable", "from"), ("PIN_ESTOP_SENSE", "estop_sense", "to")):
            self.assertEqual(links[link][end], {"item": "uno", "pin": f"D{value(name)}"}, name)

    def test_travel_and_motion_match_the_drive_check(self):
        def drive(pattern):
            return float(re.search(pattern, CHECK_DRIVE).group(1))
        self.assertEqual(value("TRAVEL_MM"), drive(r"TRAVEL = ([\d.]+)"))
        self.assertEqual(value("MAX_SPEED_MM_S"), 1000 * drive(r'"speed_mps": ([\d.]+)'))
        self.assertEqual(value("ACCEL_MM_S2"), 1000 * drive(r'"accel_mps2": ([\d.]+)'))
        self.assertEqual(axis_model.TRAVEL_MM, drive(r"TRAVEL = ([\d.]+)"))


if __name__ == "__main__":
    unittest.main()
