"""Every limit and stop condition, written once and run against both rigs."""
CAP = 100.0          # mm/s, SYSTEM_DESIGN.md
SLOW = 25.0
LOW, HIGH = 25.0, 2825.0
TOL = 0.05           # mm, about 4 microsteps
QUANTUM = 1000 / 80  # mm/s: one step in a 1 ms sample


class Scenarios:
    def rig(self, start_mm=0.0):
        raise NotImplementedError

    def setUp(self):
        self.r = self.rig()
        self.addCleanup(lambda: self.r.close())

    def referenced(self):
        self.assertEqual(self.r.cmd("zero"), ["ok zero"])
        return self.r

    def moving(self, speed=100, ms=2500):
        """Referenced, clear of the pole-end slow zone, and up to speed."""
        r = self.referenced()
        r.hold_jog(100, 6000)
        self.assertGreater(r.carriage.mm, 130)
        if speed != 100:
            r.hold_jog(speed, ms)
        return r

    def settle(self, ms=400):
        self.r.run(ms)
        self.assertEqual(self.r.carriage.velocity, 0)

    def assert_agrees(self):
        """Once stopped, the firmware's idea of position matches the carriage."""
        self.r.run(900)
        self.assertEqual(self.r.carriage.velocity, 0)
        self.assertAlmostEqual(float(self.r.status()["pos"]), self.r.carriage.mm, delta=0.11)

    # --- start-up and reference ---

    def test_boot_is_idle_with_the_motor_off(self):
        self.r.run(300)
        self.assertEqual(self.r.lines, ["evt boot proto=1"])
        self.assertFalse(self.r.carriage.enabled)
        s = self.r.status()
        self.assertEqual((s["state"], s["pos"], s["speed"]), ("unreferenced", "none", "0"))

    def test_jog_before_zero_is_refused(self):
        self.assertEqual(self.r.cmd("jog 20"), ["err no_reference"])
        self.r.run(300)
        self.assertEqual(self.r.carriage.mm, 0)

    def test_zero_sets_the_reference_and_holds(self):
        r = self.referenced()
        self.assertTrue(r.carriage.enabled)
        s = r.status()
        self.assertEqual((s["state"], s["pos"]), ("ready", "0.0"))

    def test_zero_is_refused_once_referenced(self):
        r = self.moving()
        r.cmd("stop"), self.settle()
        self.assertEqual(r.cmd("zero"), ["err already_referenced"])
        self.assert_agrees()

    def test_release_turns_the_motor_off_and_drops_the_reference(self):
        r = self.referenced()
        self.assertEqual(r.cmd("release"), ["ok release"])
        self.assertFalse(r.carriage.enabled)
        self.assertEqual(r.cmd("jog 20"), ["err no_reference"])

    def test_release_is_refused_while_moving(self):
        r = self.moving()
        self.assertEqual(r.cmd("release"), ["err moving"])
        self.assertTrue(r.carriage.enabled)

    # --- jogging and speed ---

    def test_jog_moves_at_the_requested_speed(self):
        r = self.moving(60, 1000)
        before = r.carriage.mm
        r.hold_jog(60, 1000)
        self.assertAlmostEqual(r.carriage.mm - before, 60, delta=0.5)
        self.assertEqual(r.status()["speed"], "60")
        self.assert_agrees()

    def test_speed_is_capped(self):
        r = self.referenced()
        self.assertEqual(r.cmd("jog 9999"), ["ok jog 100"])
        r.hold_jog(9999, 6000)
        before = r.carriage.mm
        r.hold_jog(9999, 1000)
        self.assertAlmostEqual(r.carriage.mm - before, CAP, delta=0.5)
        self.assertLessEqual(r.carriage.max_speed, CAP + QUANTUM)

    def test_reversing_ramps_through_zero(self):
        r = self.moving()
        r.hold_jog(-100, 1000)
        self.assertLess(r.carriage.velocity, -80)
        self.assertEqual(r.status()["speed"], "-100")
        self.assertEqual(r.carriage.lost_steps, 0)
        self.assert_agrees()

    # --- travel limits ---

    def test_near_limit_stops_the_carriage_at_low_speed(self):
        r = self.moving()
        r.carriage.min_seen = r.carriage.mm
        while r.carriage.mm > LOW + 88:
            r.hold_jog(-100, 100)
        r.carriage.max_speed = 0
        r.hold_jog(-100, 5000)
        self.assertLessEqual(r.carriage.max_speed, SLOW + QUANTUM)
        self.assertAlmostEqual(r.carriage.min_seen, LOW, delta=TOL)
        self.assertEqual(r.carriage.crashes, 0)
        self.assertIn("evt stopped reason=limit pos=25.0", r.lines)

    def test_far_limit_stops_the_carriage_at_low_speed(self):
        r = self.referenced()
        r.hold_jog(9999, 27000)
        while r.carriage.mm < HIGH - 88:
            r.hold_jog(9999, 100)
        r.carriage.max_speed = 0
        r.hold_jog(9999, 5000)
        self.assertLessEqual(r.carriage.max_speed, SLOW + QUANTUM)
        self.assertAlmostEqual(r.carriage.max_seen, HIGH, delta=TOL)
        self.assertEqual(r.carriage.crashes, 0)
        self.assertIn("evt stopped reason=limit pos=2825.0", r.lines)
        # Further jogs outward are refused, inward ones work.
        self.assertEqual(r.cmd("jog 10"), ["err limit"])
        r.hold_jog(-20, 1000)
        self.assertLess(r.carriage.mm, HIGH - 10)
        self.assert_agrees()

    def test_leaving_the_pole_end_is_slow_too(self):
        r = self.referenced()
        r.hold_jog(100, 3000)
        self.assertLess(r.carriage.mm, 90)
        self.assertLessEqual(r.carriage.max_speed, SLOW + QUANTUM)

    def test_jog_outward_from_the_stop_is_refused(self):
        r = self.referenced()
        self.assertEqual(r.cmd("jog -10"), ["err limit"])
        r.run(300)
        self.assertEqual((r.carriage.mm, r.carriage.crashes), (0, 0))

    def test_outward_jog_below_the_limit_stops_an_inward_move(self):
        r = self.referenced()
        r.hold_jog(20, 700)
        self.assertGreater(r.carriage.velocity, 0)
        self.assertLess(r.carriage.mm, LOW)
        self.assertEqual(r.cmd("jog -20"), ["err limit"])
        self.settle(100)
        self.assertGreater(r.carriage.mm, 0)

    # --- stop and heartbeat ---

    def test_stop_command_ramps_down(self):
        r = self.moving()
        at = r.carriage.mm
        self.assertEqual(r.cmd("stop"), ["ok stop"])
        self.settle()
        self.assertAlmostEqual(r.carriage.mm - at, 10, delta=2)      # v^2 / 2a
        self.assertTrue(r.carriage.enabled)
        self.assertRegex(r.lines[-1], r"^evt stopped reason=command pos=")
        self.assert_agrees()

    def test_jog_zero_stops(self):
        r = self.moving()
        self.assertEqual(r.cmd("jog 0"), ["ok stop"])
        self.settle()

    def test_motion_stops_when_commands_stop_arriving(self):
        r = self.moving()
        r.cmd("jog 100", settle_ms=2)
        r.run(480)
        self.assertGreater(r.carriage.velocity, 80)
        at = r.carriage.mm
        r.run(30)                                   # the 500 ms mark
        r.run(230)
        self.assertEqual(r.carriage.velocity, 0)
        self.assertLess(r.carriage.mm - at, 16)
        self.assertRegex(r.lines[-1], r"^evt stopped reason=heartbeat pos=")
        self.assert_agrees()

    def test_status_does_not_keep_the_motor_running(self):
        r = self.moving()
        for _ in range(10):
            r.cmd("status", settle_ms=100)
        self.assertEqual(r.carriage.velocity, 0)

    def test_garbage_does_not_keep_the_motor_running(self):
        r = self.moving()
        for _ in range(10):
            r.cmd("jog fast", settle_ms=100)
        self.assertEqual(r.carriage.velocity, 0)

    def test_jog_resumes_after_a_heartbeat_stop(self):
        r = self.moving()
        r.run(1000)
        r.hold_jog(50, 500)
        self.assertGreater(r.carriage.velocity, 30)
        self.assert_agrees()

    def test_jog_during_a_ramp_down_resumes(self):
        r = self.moving()
        r.cmd("stop", settle_ms=60)
        self.assertGreater(r.carriage.velocity, 0)
        r.hold_jog(100, 500)
        self.assertGreater(r.carriage.velocity, 80)
        self.assert_agrees()

    # --- e-stop ---

    def test_estop_stops_at_once_and_turns_the_driver_off(self):
        r = self.moving()
        at = r.carriage.mm
        r.press_estop()
        r.run(3)
        self.assertFalse(r.carriage.enabled)
        r.run(500)
        self.assertEqual(r.carriage.velocity, 0)
        self.assertLess(r.carriage.mm - at, 8)      # coasting: the power is already off
        self.assertIn("evt estop", r.lines)
        s = r.status()
        self.assertEqual((s["state"], s["estop"], s["pos"]), ("estop", "1", "none"))

    def test_commands_are_refused_during_estop(self):
        r = self.referenced()
        r.press_estop()
        r.run(10)
        for c in ("jog 50", "zero", "release"):
            self.assertEqual(r.cmd(c), ["err estop"], c)
        self.assertEqual(r.cmd("reset"), ["err estop_pressed"])

    def test_releasing_the_estop_does_not_resume_motion(self):
        r = self.moving()
        r.press_estop()
        r.hold_jog(100, 500)
        at = r.carriage.mm
        r.release_estop()
        r.hold_jog(100, 1000)                       # button still held
        self.assertEqual(r.carriage.mm, at)
        self.assertFalse(r.carriage.enabled)
        self.assertEqual(r.status()["state"], "estop")

    def test_reset_after_estop_needs_a_new_reference(self):
        r = self.moving()
        r.press_estop(), r.run(500), r.release_estop()
        self.assertEqual(r.cmd("reset"), ["ok reset"])
        self.assertEqual(r.status()["state"], "unreferenced")
        self.assertEqual(r.cmd("jog 50"), ["err no_reference"])
        self.assertFalse(r.carriage.enabled)
        r.carriage.mm = 0.0                          # John pushes it back to the pole end
        self.assertEqual(r.cmd("zero"), ["ok zero"])
        r.hold_jog(50, 1000)
        self.assertGreater(r.carriage.mm, 10)
        self.assert_agrees()

    def test_reset_is_refused_when_nothing_tripped(self):
        r = self.referenced()
        self.assertEqual(r.cmd("reset"), ["err not_tripped"])
        self.assertEqual(r.status()["state"], "ready")

    # --- protocol ---

    def test_bad_input_is_rejected_and_the_next_line_works(self):
        r = self.referenced()
        for bad, err in (("fly", "err unknown_command"), ("JOG 10", "err unknown_command"),
                         ("jog", "err bad_argument"), ("jog ", "err bad_argument"),
                         ("jog -", "err bad_argument"), ("jog 1.5", "err bad_argument"),
                         ("jog 10x", "err bad_argument"), ("jog 10 10", "err bad_argument"),
                         ("jog 4294967306", "err bad_argument"), ("stop now", "err bad_argument"),
                         ("jog 10" + " " * 40, "err bad_line"), ("jog\x0110", "err bad_line")):
            self.assertEqual(r.cmd(bad), [err], bad)
        r.run(100)
        self.assertEqual(r.carriage.mm, 0)
        self.assertEqual(r.cmd("jog 10"), ["ok jog 10"])

    def test_line_endings_and_blank_lines(self):
        r = self.referenced()
        self.assertEqual(r.raw("\r\n\n"), [])
        self.assertEqual(r.raw("stop\r\n"), ["ok stop"])

    def test_info_reports_the_limits(self):
        self.assertEqual(self.r.cmd("info"),
                         ["info proto=1 min=25 max=2825 vmax=100 slow=25 heartbeat=500"])
