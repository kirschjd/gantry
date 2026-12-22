// Motion rules for the gantry: what may move, how fast, how far, and what stops it.
//
// No Arduino code in here, so the same source runs on the Uno and in the Python
// simulation (sim/). gantry.ino connects it to the pins, the stepper library and USB.
#pragma once
#include <stdint.h>

// What the controller needs from the step generator. Positions are in steps.
class Motor {
 public:
  virtual void runTo(int32_t target, uint32_t steps_per_s) = 0;  // ramped; may retarget mid-move
  virtual void rampStop() = 0;
  virtual void hardStop() = 0;  // no more pulses, now
  virtual void setEnabled(bool on) = 0;
  virtual void setPosition(int32_t steps) = 0;
  virtual int32_t position() = 0;
  virtual bool running() = 0;
};

// Where reply lines go. `line` has no line ending.
class LineSink {
 public:
  virtual void send(const char* line) = 0;
};

enum class State : uint8_t { Unreferenced, Ready, Moving, Stopping, Estop, Fault };
enum class StopReason : uint8_t { None, Command, Heartbeat, Limit, Estop, Overtravel };

class Controller {
 public:
  Controller(Motor& motor, LineSink& out) : motor_(motor), out_(out) {}

  void begin();
  // Call every loop, before receive(). estop: pressed now, or at any time since the last call.
  void tick(uint32_t now_ms, bool estop);
  void receive(char c);

 private:
  void handleLine();
  void jog(const char* arg);
  void stop();
  void zero();
  void release();
  void reset();
  void status();
  void info();

  void drive();
  void beginStop(StopReason reason);
  void halt(State state, StopReason reason);
  int32_t allowedSpeed(int32_t pos) const;

  Motor& motor_;
  LineSink& out_;

  State state_ = State::Unreferenced;
  StopReason reason_ = StopReason::None;
  uint32_t now_ = 0;
  uint32_t last_jog_ = 0;
  bool estop_ = false;

  int8_t dir_ = 0;               // +1 away from the pole end, -1 towards it
  int32_t requested_ = 0;        // mm/s, capped, unsigned
  int32_t applied_ = 0;          // mm/s given to the motor, unsigned
  int32_t target_ = 0;
  int32_t last_pos_ = 0;

  static constexpr uint8_t LINE_MAX = 24;
  char line_[LINE_MAX + 1];
  uint8_t len_ = 0;
  bool bad_line_ = false;
};
