#include "controller.h"

#include <stdio.h>
#include <string.h>

#include "config.h"

namespace {

const char* name(State s) {
  switch (s) {
    case State::Unreferenced: return "unreferenced";
    case State::Ready: return "ready";
    case State::Moving: return "moving";
    case State::Stopping: return "stopping";
    case State::Estop: return "estop";
    case State::Fault: return "fault";
  }
  return "?";
}

const char* name(StopReason r) {
  switch (r) {
    case StopReason::None: return "none";
    case StopReason::Command: return "command";
    case StopReason::Heartbeat: return "heartbeat";
    case StopReason::Limit: return "limit";
    case StopReason::Estop: return "estop";
    case StopReason::Overtravel: return "overtravel";
  }
  return "?";
}

// "123.4" from steps.
void formatMm(int32_t steps, char* out, size_t size) {
  const bool negative = steps < 0;
  const int32_t tenths = (negative ? -steps : steps) * 10 / cfg::STEPS_PER_MM;
  snprintf(out, size, "%s%ld.%ld", negative ? "-" : "", (long)(tenths / 10), (long)(tenths % 10));
}

// Whole number, optional sign, at most 4 digits, nothing else.
bool parseSpeed(const char* s, int32_t& value) {
  int8_t sign = 1;
  if (*s == '+' || *s == '-') sign = (*s++ == '-') ? -1 : 1;
  uint8_t digits = 0;
  value = 0;
  for (; *s >= '0' && *s <= '9'; s++) {
    if (++digits > 4) return false;
    value = value * 10 + (*s - '0');
  }
  value *= sign;
  return digits > 0 && *s == '\0';
}

}  // namespace

void Controller::begin() {
  motor_.setEnabled(false);
  char buf[24];
  snprintf(buf, sizeof buf, "evt boot proto=%d", cfg::PROTOCOL_VERSION);
  out_.send(buf);
}

void Controller::tick(uint32_t now_ms, bool estop) {
  now_ = now_ms;
  estop_ = estop;
  if (estop && state_ != State::Estop) {
    halt(State::Estop, StopReason::Estop);
    out_.send("evt estop");
  }
  if (state_ == State::Estop || state_ == State::Fault || state_ == State::Unreferenced) return;

  // Independent of the ramp targets: no pulses may take the carriage further out than the
  // soft limits. It can be outside one legitimately, coming in from the hard stop.
  const int32_t pos = motor_.position();
  const bool outward = (pos > cfg::MAX_STEPS && pos > last_pos_) || (pos < cfg::MIN_STEPS && pos < last_pos_);
  last_pos_ = pos;
  if (outward) {
    halt(State::Fault, StopReason::Overtravel);
    out_.send("evt fault overtravel");
    return;
  }

  if (state_ == State::Moving) {
    if (now_ - last_jog_ >= cfg::HEARTBEAT_MS) {
      beginStop(StopReason::Heartbeat);
    } else if (!motor_.running() && pos == target_) {
      state_ = State::Stopping;
      reason_ = StopReason::Limit;
    } else {
      drive();
    }
  }

  if (state_ == State::Stopping && !motor_.running()) {
    state_ = State::Ready;
    char mm[14], buf[48];
    formatMm(motor_.position(), mm, sizeof mm);
    snprintf(buf, sizeof buf, "evt stopped reason=%s pos=%s", name(reason_), mm);
    out_.send(buf);
  }
}

// --- motion ---

int32_t Controller::allowedSpeed(int32_t pos) const {
  constexpr int32_t zone = cfg::SLOW_ZONE_MM * cfg::STEPS_PER_MM;
  const bool near_end = pos <= cfg::MIN_STEPS + zone || pos >= cfg::MAX_STEPS - zone;
  return (near_end && requested_ > cfg::SLOW_SPEED_MM_S) ? cfg::SLOW_SPEED_MM_S : requested_;
}

// Give the motor the requested move at the speed allowed here. The target is always the soft
// limit in that direction, so the ramp ends there even if this code never runs again.
void Controller::drive() {
  const int32_t speed = allowedSpeed(motor_.position());
  if (speed == applied_) return;
  applied_ = speed;
  motor_.runTo(target_, (uint32_t)(speed * cfg::STEPS_PER_MM));
}

void Controller::beginStop(StopReason reason) {
  motor_.rampStop();
  state_ = State::Stopping;
  reason_ = reason;
}

// Stop without a ramp, power the motor down, and forget the position.
void Controller::halt(State state, StopReason reason) {
  motor_.hardStop();
  motor_.setEnabled(false);
  state_ = state;
  reason_ = reason;
}

// --- commands ---

void Controller::receive(char c) {
  if (c == '\r') return;
  if (c != '\n') {
    if (c < ' ' || c > '~' || len_ >= LINE_MAX) {
      bad_line_ = true;
    } else {
      line_[len_++] = c;
    }
    return;
  }
  line_[len_] = '\0';
  if (bad_line_) {
    out_.send("err bad_line");
  } else if (len_ > 0) {
    handleLine();
  }
  len_ = 0;
  bad_line_ = false;
}

void Controller::handleLine() {
  char* arg = strchr(line_, ' ');
  if (arg) *arg++ = '\0';

  if (strcmp(line_, "jog") == 0) return jog(arg);

  void (Controller::*command)() = nullptr;
  if (strcmp(line_, "stop") == 0) command = &Controller::stop;
  else if (strcmp(line_, "zero") == 0) command = &Controller::zero;
  else if (strcmp(line_, "release") == 0) command = &Controller::release;
  else if (strcmp(line_, "reset") == 0) command = &Controller::reset;
  else if (strcmp(line_, "status") == 0) command = &Controller::status;
  else if (strcmp(line_, "info") == 0) command = &Controller::info;

  if (!command) return out_.send("err unknown_command");
  if (arg) return out_.send("err bad_argument");
  (this->*command)();
}

void Controller::jog(const char* arg) {
  int32_t speed;
  if (!arg || !parseSpeed(arg, speed)) return out_.send("err bad_argument");
  if (speed == 0) return stop();
  if (state_ == State::Estop) return out_.send("err estop");
  if (state_ == State::Fault) return out_.send("err fault");
  if (state_ == State::Unreferenced) return out_.send("err no_reference");

  const int8_t dir = speed > 0 ? 1 : -1;
  const int32_t pos = motor_.position();
  if (dir > 0 ? pos >= cfg::MAX_STEPS : pos <= cfg::MIN_STEPS) {
    // Asked to go further out than allowed. If it is moving inward, that is not wanted either.
    if (state_ == State::Moving && dir != dir_) beginStop(StopReason::Command);
    return out_.send("err limit");
  }

  int32_t magnitude = dir > 0 ? speed : -speed;
  if (magnitude > cfg::MAX_SPEED_MM_S) magnitude = cfg::MAX_SPEED_MM_S;

  if (state_ != State::Moving || dir != dir_) applied_ = 0;  // make drive() start it
  dir_ = dir;
  requested_ = magnitude;
  target_ = dir > 0 ? cfg::MAX_STEPS : cfg::MIN_STEPS;
  last_jog_ = now_;
  state_ = State::Moving;
  drive();

  char buf[24];
  snprintf(buf, sizeof buf, "ok jog %ld", (long)(dir * magnitude));
  out_.send(buf);
}

void Controller::stop() {
  if (state_ == State::Moving) beginStop(StopReason::Command);
  out_.send("ok stop");
}

void Controller::zero() {
  if (state_ == State::Estop) return out_.send("err estop");
  if (state_ == State::Fault) return out_.send("err fault");
  if (state_ != State::Unreferenced) return out_.send("err already_referenced");
  motor_.setPosition(0);
  motor_.setEnabled(true);
  last_pos_ = 0;
  state_ = State::Ready;
  reason_ = StopReason::None;
  out_.send("ok zero");
}

void Controller::release() {
  if (state_ == State::Estop) return out_.send("err estop");
  if (state_ == State::Fault) return out_.send("err fault");
  if (state_ == State::Moving || state_ == State::Stopping) return out_.send("err moving");
  motor_.setEnabled(false);
  state_ = State::Unreferenced;
  out_.send("ok release");
}

void Controller::reset() {
  if (state_ != State::Estop && state_ != State::Fault) return out_.send("err not_tripped");
  if (estop_) return out_.send("err estop_pressed");
  state_ = State::Unreferenced;
  out_.send("ok reset");
}

void Controller::status() {
  char mm[14] = "none";
  const bool referenced = state_ == State::Ready || state_ == State::Moving || state_ == State::Stopping;
  if (referenced) formatMm(motor_.position(), mm, sizeof mm);
  const int32_t speed = state_ == State::Moving ? dir_ * applied_ : 0;
  char buf[80];
  snprintf(buf, sizeof buf, "status state=%s pos=%s speed=%ld estop=%d last_stop=%s", name(state_), mm,
           (long)speed, estop_ ? 1 : 0, name(reason_));
  out_.send(buf);
}

void Controller::info() {
  char buf[80];
  snprintf(buf, sizeof buf, "info proto=%d min=%ld max=%ld vmax=%ld slow=%ld heartbeat=%ld",
           cfg::PROTOCOL_VERSION, (long)cfg::MIN_MM, (long)cfg::MAX_MM, (long)cfg::MAX_SPEED_MM_S,
           (long)cfg::SLOW_SPEED_MM_S, (long)cfg::HEARTBEAT_MS);
  out_.send(buf);
}
