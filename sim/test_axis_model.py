"""The model has to be right before it can judge the firmware."""
import unittest

from axis_model import COAST_DECEL, Carriage, RampMotor


class CarriageTest(unittest.TestCase):
    def test_pulses_move_it_only_when_powered_and_enabled(self):
        for vm, en, expected in ((True, True, 101), (False, True, 100), (True, False, 100)):
            c = Carriage(100)
            c.vm_on, c.enabled = vm, en
            c.advance(80, 0.01)
            self.assertAlmostEqual(c.mm, expected)

    def test_hard_stop_is_recorded_as_a_crash(self):
        c = Carriage(0.5)
        c.enabled = True
        c.advance(-80, 0.01)
        self.assertEqual((c.mm, c.crashes, c.lost_steps), (0, 1, 40))

    def test_it_coasts_when_power_is_cut(self):
        c = Carriage(100)
        c.enabled = True
        c.advance(8, 0.001)                         # 100 mm/s
        start, c.vm_on = c.mm, False
        for _ in range(500):
            c.advance(0, 0.001)
        self.assertEqual(c.velocity, 0)
        self.assertAlmostEqual(c.mm - start, 100**2 / (2 * COAST_DECEL), delta=0.2)


class RampMotorTest(unittest.TestCase):
    def test_reaches_the_target_without_passing_it(self):
        for target in (1, 37, 5000, -5000, 80000):
            m = RampMotor(40000)
            m.run_to(target, 8000)
            peak = 0
            for _ in range(20000):
                m.advance(0.001)
                peak = max(peak, abs(m.pos))
                if not m.running():
                    break
            self.assertEqual((m.pos, peak, m.running()), (target, abs(target), False))

    def test_ramp_stop_distance(self):
        m = RampMotor(40000)
        m.run_to(10**6, 8000)
        for _ in range(1000):
            m.advance(0.001)
        at = m.pos
        m.ramp_stop()
        while m.running():
            m.advance(0.001)
        self.assertAlmostEqual(m.pos - at, 800, delta=10)


if __name__ == "__main__":
    unittest.main()
