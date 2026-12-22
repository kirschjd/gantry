// C interface to firmware/gantry/controller.cpp for the Python tests.
#include "../firmware/gantry/config.h"
#include "../firmware/gantry/controller.h"

extern "C" {
struct Callbacks {
  void (*run_to)(int32_t, uint32_t);
  void (*ramp_stop)();
  void (*hard_stop)();
  void (*set_enabled)(int);
  void (*set_position)(int32_t);
  int32_t (*position)();
  int (*running)();
  void (*line)(const char*);
};
}

namespace {
struct HostMotor : Motor {
  Callbacks cb;
  void runTo(int32_t t, uint32_t hz) override { cb.run_to(t, hz); }
  void rampStop() override { cb.ramp_stop(); }
  void hardStop() override { cb.hard_stop(); }
  void setEnabled(bool on) override { cb.set_enabled(on); }
  void setPosition(int32_t s) override { cb.set_position(s); }
  int32_t position() override { return cb.position(); }
  bool running() override { return cb.running() != 0; }
};
struct HostSink : LineSink {
  void (*line)(const char*);
  void send(const char* s) override { line(s); }
};
struct Rig {
  HostMotor motor;
  HostSink sink;
  Controller controller{motor, sink};
};
}  // namespace

extern "C" {
Rig* rig_new(const Callbacks* cb) {
  Rig* r = new Rig;
  r->motor.cb = *cb;
  r->sink.line = cb->line;
  return r;
}
void rig_free(Rig* r) { delete r; }
void rig_begin(Rig* r) { r->controller.begin(); }
void rig_tick(Rig* r, uint32_t now, int estop) { r->controller.tick(now, estop != 0); }
void rig_receive(Rig* r, char c) { r->controller.receive(c); }
int32_t cfg_accel_steps() { return cfg::ACCEL_MM_S2 * cfg::STEPS_PER_MM; }
}
