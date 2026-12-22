"""The controller logic against the axis model. No hardware, no AVR tools needed."""
import unittest

from rigs import HostRig
from scenarios import Scenarios


class HostScenarios(Scenarios, unittest.TestCase):
    def rig(self, start_mm=0.0):
        return HostRig(start_mm)


class HostOnly(unittest.TestCase):
    """Conditions that can't be provoked through the real stepper library."""

    def start(self, **kw):
        r = HostRig(**kw)
        self.addCleanup(r.close)
        self.assertEqual(r.cmd("zero"), ["ok zero"])
        return r

    def test_overtravel_trips_if_the_step_generator_runs_away(self):
        r = self.start()
        r.hold_jog(20, 2000)
        r.motor.pos = 2826 * 80                      # past the soft limit, still counting up
        r.motor.run_to(10**7, 8000)
        r.run(5)
        self.assertFalse(r.motor.running())
        self.assertFalse(r.carriage.enabled)
        self.assertIn("evt fault overtravel", r.lines)
        self.assertEqual(r.cmd("jog -10"), ["err fault"])
        self.assertEqual(r.cmd("zero"), ["err fault"])
        self.assertEqual(r.status()["state"], "fault")
        self.assertEqual(r.cmd("reset"), ["ok reset"])
        self.assertEqual(r.status()["state"], "unreferenced")

    def test_overtravel_trips_towards_the_pole_end(self):
        r = self.start()
        r.hold_jog(20, 1000)                         # at about 20 mm, below the soft limit
        r.motor.run_to(-10**7, 2000)
        r.run(100)
        self.assertIn("evt fault overtravel", r.lines)
        self.assertFalse(r.motor.running())

    def test_heartbeat_works_across_the_clock_rollover(self):
        r = self.start(clock_start=2**32 - 1200)     # millis() wraps after 49.7 days
        r.hold_jog(50, 1500)
        self.assertGreater(r.carriage.velocity, 0)
        self.assertNotIn("evt stopped", " ".join(r.lines))     # no false stop at the wrap
        r.run(700)
        self.assertEqual(r.carriage.velocity, 0)
        self.assertRegex(r.lines[-1], "reason=heartbeat")

    def test_estop_wins_over_a_command_in_the_same_loop(self):
        r = self.start()
        r.press_estop()
        self.assertIn("err estop", r.cmd("jog 50"))
        self.assertEqual(r.carriage.mm, 0)


if __name__ == "__main__":
    unittest.main()
