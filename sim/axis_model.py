"""One-axis model of the gantry, for testing the firmware before any hardware.

Carriage is the physics: it moves only when step pulses reach a powered, enabled driver, it
coasts when power goes, and it has a hard stop at each end of the beam. It knows nothing
about the firmware's settings, so a wrong setting shows up as a wrong position or speed.

RampMotor stands in for FastAccelStepper in the fast tests. The tests against the
compiled firmware use the real library instead.

The numbers are from docs/SYSTEM_DESIGN.md and tools/check_drive.py. None is measured.
"""
import math

TRAVEL_MM = 2850.0        # B1, John 2026-11-13: hard stop to hard stop
STEPS_PER_MM = 80.0       # 200 steps x 16 microsteps / (20 teeth x 2 mm)
MASS_KG = 1.79            # check_drive.py
FRICTION_N = 0.02 * MASS_KG * 9.81 + 1.0   # rolling + chain drag, both GUESS
COAST_DECEL = FRICTION_N / MASS_KG * 1000  # mm/s^2


class Carriage:
    def __init__(self, start_mm=0.0, travel_mm=TRAVEL_MM):
        self.mm = float(start_mm)
        self.travel_mm = travel_mm
        self.vm_on = True         # 24 V at the driver; the e-stop's NC contact cuts it
        self.enabled = False      # EN pin low
        self.crashes = 0          # times it was driven into a hard stop
        self.lost_steps = 0       # pulses that did not move the carriage
        self.velocity = 0.0       # mm/s
        self.max_speed = 0.0
        self.min_seen = self.max_seen = self.mm

    @property
    def powered(self):
        return self.vm_on and self.enabled

    def advance(self, steps, dt_s):
        """Apply the net step pulses received over dt_s."""
        if self.powered:
            move = steps / STEPS_PER_MM
            self.velocity = move / dt_s
        else:
            self.lost_steps += abs(steps)
            speed = max(0.0, abs(self.velocity) - COAST_DECEL * dt_s)
            self.velocity = math.copysign(speed, self.velocity)
            move = self.velocity * dt_s
        wanted = self.mm + move
        self.mm = min(max(wanted, 0.0), self.travel_mm)
        if abs(wanted - self.mm) > 1e-9:
            self.crashes += 1
            if self.powered:
                self.lost_steps += round(abs(wanted - self.mm) * STEPS_PER_MM)
            self.velocity = 0.0
        self.max_speed = max(self.max_speed, abs(self.velocity))
        self.min_seen = min(self.min_seen, self.mm)
        self.max_seen = max(self.max_seen, self.mm)


class RampMotor:
    """Trapezoid step generator with FastAccelStepper's behavior: ramps to a target,
    can be retargeted mid-move, and never passes the target."""

    def __init__(self, accel_steps):
        self.accel = float(accel_steps)
        self.pos = 0
        self.enabled = False
        self.v = 0.0              # steps/s, signed
        self.cruise = 0.0
        self.target = 0
        self.stopping = False
        self._frac = 0.0

    def run_to(self, target, hz):
        self.target, self.cruise, self.stopping = target, float(hz), False

    def ramp_stop(self):
        self.stopping = True

    def hard_stop(self):
        self.v = self._frac = 0.0
        self.target = self.pos

    def set_position(self, steps):
        self.pos = self.target = steps

    def running(self):
        return self.v != 0.0 or (not self.stopping and self.pos != self.target)

    def advance(self, dt_s):
        """Return the net steps made in dt_s."""
        if not self.running():
            return 0
        dv = self.accel * dt_s
        dist = self.target - self.pos - self._frac
        if self.stopping:
            goal = 0.0
        else:
            # Fastest speed that can still stop at the target, allowing for the time step.
            v_stop = math.sqrt(dv * dv / 4 + 2 * self.accel * abs(dist)) - dv / 2
            goal = math.copysign(min(self.cruise, v_stop), dist)
        self.v += min(max(goal - self.v, -dv), dv)
        travel = self.v * dt_s
        if not self.stopping and self.v * dist > 0 and (abs(travel) >= abs(dist) or abs(dist) < 1):
            steps, self.pos, self.v, self._frac = self.target - self.pos, self.target, 0.0, 0.0
            return steps
        self._frac += travel
        steps = math.trunc(self._frac)
        self._frac -= steps
        self.pos += steps
        if self.stopping and self.v == 0.0:
            self._frac = 0.0
        return steps
