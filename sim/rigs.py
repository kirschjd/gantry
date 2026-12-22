"""Two rigs with one interface: a carriage model, driven by the controller either way.

HostRig  the controller logic compiled for this computer. Fast, 1 ms time step.
AvrRig   the actual Uno binary running in simavr, with the real stepper library.
"""
import ctypes as C
import os
import shutil
import subprocess
from pathlib import Path

from axis_model import Carriage, RampMotor

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build/sim"
FW = ROOT / "firmware/gantry"


class Rig:
    """Send lines, let time pass, look at the replies and the carriage."""

    def __init__(self, start_mm=0.0):
        self.carriage = Carriage(start_mm)
        self.lines = []
        self.ms = 0

    # Provided by each rig
    def _send(self, text): raise NotImplementedError
    def _advance_1ms(self): raise NotImplementedError
    def _estop_contact(self, pressed): raise NotImplementedError

    def raw(self, text, settle_ms=10):
        """Send exactly this text and return the lines that came back."""
        n = len(self.lines)
        self._send(text)
        self.run(settle_ms)
        return self.lines[n:]

    def cmd(self, line, settle_ms=10):
        return self.raw(line + "\n", settle_ms)

    def run(self, ms):
        for _ in range(int(ms)):
            self._advance_1ms()
            self.ms += 1

    def hold_jog(self, speed, ms, every=100):
        """Hold the jog button: repeat the command, as the Mini-side service will."""
        end = self.ms + ms
        while self.ms < end:
            self.cmd(f"jog {speed}", settle_ms=min(every, end - self.ms))

    def press_estop(self):
        self.carriage.vm_on = False      # NC contact: power, independent of the firmware
        self._estop_contact(True)        # NO contact: tells the firmware

    def release_estop(self):
        self.carriage.vm_on = True
        self._estop_contact(False)

    def status(self):
        line = [x for x in self.cmd("status") if x.startswith("status ")][-1]
        return dict(kv.split("=") for kv in line.split()[1:])

    def close(self):
        pass


def _stale(out, sources):
    return not out.exists() or any(s.stat().st_mtime > out.stat().st_mtime for s in sources)


def _cc(cmd, out, sources):
    if _stale(out, sources):
        BUILD.mkdir(parents=True, exist_ok=True)
        subprocess.run(cmd, check=True)
    return out


# --- controller logic on this computer ---

_CB = [("run_to", C.CFUNCTYPE(None, C.c_int32, C.c_uint32)), ("ramp_stop", C.CFUNCTYPE(None)),
       ("hard_stop", C.CFUNCTYPE(None)), ("set_enabled", C.CFUNCTYPE(None, C.c_int)),
       ("set_position", C.CFUNCTYPE(None, C.c_int32)), ("position", C.CFUNCTYPE(C.c_int32)),
       ("running", C.CFUNCTYPE(C.c_int)), ("line", C.CFUNCTYPE(None, C.c_char_p))]


class _Callbacks(C.Structure):
    _fields_ = _CB


_host = None


def host_lib():
    global _host
    if _host is None:
        src = [ROOT / "sim/host_shim.cpp", FW / "controller.cpp"]
        so = _cc([os.environ.get("CXX", "c++"), "-std=c++11", "-Wall", "-Wextra", "-Werror", "-shared", "-fPIC",
                  "-o", str(BUILD / "host.so"), *map(str, src)],
                 BUILD / "host.so", src + [FW / "controller.h", FW / "config.h"])
        _host = C.CDLL(str(so))
        _host.rig_new.restype = C.c_void_p
        _host.rig_new.argtypes = [C.POINTER(_Callbacks)]
        for name, args in (("rig_free", []), ("rig_begin", []), ("rig_tick", [C.c_uint32, C.c_int]),
                           ("rig_receive", [C.c_char])):
            getattr(_host, name).argtypes = [C.c_void_p, *args]
            getattr(_host, name).restype = None
    return _host


class HostRig(Rig):
    def __init__(self, start_mm=0.0, clock_start=0):
        super().__init__(start_mm)
        self.lib = host_lib()
        self.motor = m = RampMotor(self.lib.cfg_accel_steps())
        self.clock_start = clock_start
        self.estop = False
        self.pending = ""

        def enable(on):
            m.enabled = bool(on)

        fns = dict(run_to=m.run_to, ramp_stop=m.ramp_stop, hard_stop=m.hard_stop, set_enabled=enable,
                   set_position=m.set_position, position=lambda: m.pos, running=lambda: int(m.running()),
                   line=lambda s: self.lines.append(s.decode()))
        self._cb = _Callbacks(**{k: t(fns[k]) for k, t in _CB})   # kept alive for the C side
        self.h = self.lib.rig_new(C.byref(self._cb))
        self.lib.rig_begin(self.h)

    def _send(self, text):
        self.pending += text

    def _estop_contact(self, pressed):
        self.estop = pressed

    def _advance_1ms(self):
        now = (self.clock_start + self.ms) & 0xFFFFFFFF
        self.lib.rig_tick(self.h, now, self.estop)
        now_in, self.pending = self.pending[:11], self.pending[11:]   # 115200 baud
        for ch in now_in:
            self.lib.rig_receive(self.h, ch.encode("latin-1"))
        steps = self.motor.advance(0.001)
        self.carriage.enabled = self.motor.enabled
        self.carriage.advance(steps, 0.001)

    def close(self):
        self.lib.rig_free(self.h)


# --- the compiled firmware ---

_avr = None


def avr_missing():
    """Why the compiled firmware can't be simulated here, or None."""
    for elf in ("gantry.elf", "gantry_hangtest.elf"):
        if not (ROOT / "build/firmware" / elf).exists():
            return "run tools/build_firmware.sh first"
    if shutil.which("cc") is None:
        return "no C compiler"
    probe = subprocess.run(["cc", "-E", "-x", "c", "-", "-o", os.devnull], input=b"#include <simavr/sim_avr.h>\n",
                           capture_output=True)
    return "simavr is not installed" if probe.returncode else None


def avr_lib():
    global _avr
    if _avr is None:
        src = ROOT / "sim/avr_shim.c"
        so = _cc(["cc", "-O2", "-Wall", "-shared", "-fPIC", "-o", str(BUILD / "avr.so"), str(src),
                  "-lsimavr", "-lelf"], BUILD / "avr.so", [src])
        _avr = C.CDLL(str(so))
        _avr.sim_new.restype = C.c_void_p
        _avr.sim_new.argtypes = [C.c_char_p]
        for name, res, args in (
                ("sim_free", None, []), ("sim_estop", None, [C.c_int]),
                ("sim_send", None, [C.c_char_p, C.c_int]), ("sim_run_us", C.c_int, [C.c_long]),
                ("sim_read", C.c_int, [C.c_char_p, C.c_int]), ("sim_take_steps", C.c_long, []),
                ("sim_total_pulses", C.c_long, []), ("sim_min_period_us", C.c_long, []),
                ("sim_enabled", C.c_int, [])):
            getattr(_avr, name).argtypes = [C.c_void_p, *args]
            getattr(_avr, name).restype = res
    return _avr


class AvrRig(Rig):
    def __init__(self, start_mm=0.0, elf="gantry.elf"):
        super().__init__(start_mm)
        self.lib = avr_lib()
        self.h = self.lib.sim_new(str(ROOT / "build/firmware" / elf).encode())
        assert self.h, "firmware did not load"
        self._partial = b""
        self._buf = C.create_string_buffer(4096)
        self.run(30)   # boot

    def _send(self, text):
        data = text.encode("latin-1")
        self.lib.sim_send(self.h, data, len(data))

    def _estop_contact(self, pressed):
        self.lib.sim_estop(self.h, int(pressed))

    def _advance_1ms(self):
        assert self.lib.sim_run_us(self.h, 1000) == 0, "the processor crashed"
        n = self.lib.sim_read(self.h, self._buf, len(self._buf))
        *done, self._partial = (self._partial + self._buf.raw[:n]).split(b"\n")
        self.lines += [d.decode("ascii").rstrip("\r") for d in done]
        # Direction and enable are applied per pulse inside the shim.
        steps = self.lib.sim_take_steps(self.h)
        self.carriage.enabled = bool(self.lib.sim_enabled(self.h)) or steps != 0
        self.carriage.advance(steps, 0.001)

    def pulses(self):
        return self.lib.sim_total_pulses(self.h)

    def min_pulse_period_us(self):
        return self.lib.sim_min_period_us(self.h)

    def close(self):
        self.lib.sim_free(self.h)
