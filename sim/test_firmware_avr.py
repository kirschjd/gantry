"""The compiled Uno binary in simavr: the same scenarios, plus what only the binary can show.

Skipped unless tools/build_firmware.sh has run and simavr is installed.
"""
import unittest

from rigs import AvrRig, avr_missing
from scenarios import Scenarios

WHY = avr_missing()


@unittest.skipIf(WHY, WHY)
class AvrScenarios(Scenarios, unittest.TestCase):
    def rig(self, start_mm=0.0):
        return AvrRig(start_mm)


@unittest.skipIf(WHY, WHY)
class AvrOnly(unittest.TestCase):
    def start(self, elf="gantry.elf"):
        r = AvrRig(elf=elf)
        self.addCleanup(r.close)
        self.assertEqual(r.cmd("zero"), ["ok zero"])
        r.hold_jog(100, 6000)
        self.assertGreater(r.carriage.velocity, 80)
        return r

    def test_no_pulses_leave_the_pin_after_the_estop(self):
        r = self.start()
        r.press_estop()
        r.run(2)
        n = r.pulses()
        r.run(500)
        self.assertEqual(r.pulses(), n)

    def test_steps_come_evenly_at_full_speed(self):
        r = self.start()
        # 8000 steps/s is one every 125 us.
        self.assertGreaterEqual(r.min_pulse_period_us(), 115)

    def test_a_hung_loop_resets_the_uno_and_turns_the_motor_off(self):
        r = self.start("gantry_hangtest.elf")
        r.raw("!", settle_ms=400)
        self.assertFalse(r.carriage.enabled)
        self.assertEqual(r.carriage.velocity, 0)
        r.run(2000)                                  # and it comes back, once
        self.assertEqual(r.lines.count("evt boot proto=1"), 2)
        self.assertEqual(r.status()["state"], "unreferenced")

    def test_an_estop_held_through_a_reset_still_counts(self):
        r = self.start("gantry_hangtest.elf")
        r.press_estop()
        r.raw("!", settle_ms=600)
        self.assertEqual(r.lines.count("evt boot proto=1"), 2)
        self.assertEqual(r.status()["state"], "estop")
        self.assertEqual(r.cmd("zero"), ["err estop"])

    def test_estop_turns_the_driver_off_even_if_the_loop_hangs(self):
        r = self.start("gantry_hangtest.elf")
        r.raw("!", settle_ms=5)
        self.assertTrue(r.carriage.enabled)
        r.press_estop()
        r.run(2)                                     # long before the watchdog acts
        self.assertEqual(r.lib.sim_enabled(r.h), 0)
        self.assertEqual(r.lines.count("evt boot proto=1"), 1)

    def test_a_flood_of_commands_does_not_break_the_heartbeat(self):
        r = self.start()
        r.raw("status\n" * 60, settle_ms=1)
        r.run(1000)
        self.assertEqual(r.carriage.velocity, 0)


if __name__ == "__main__":
    unittest.main()
