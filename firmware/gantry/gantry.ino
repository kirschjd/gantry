// Gantry motor firmware for the Arduino Uno.
//
// This file only connects controller.cpp (the rules) to the hardware: FastAccelStepper on
// Timer1, the e-stop contact, USB serial, and the watchdog. Settings are in config.h.
// Serial commands are in docs/SERIAL_PROTOCOL.md.
#include <Arduino.h>
#include <FastAccelStepper.h>
#include <avr/wdt.h>

#include "config.h"
#include "controller.h"

static FastAccelStepperEngine engine;
static FastAccelStepper* stepper = nullptr;
static volatile bool estop_hit = false;

// The driver goes off here, without waiting for the main loop. The flag then latches the
// stop in the controller. D7 is PORTD bit 7; the write is a single instruction.
static void onEstop() {
  static_assert(cfg::PIN_EN == 7, "onEstop() writes PORTD bit 7");
  PORTD |= _BV(7);
  estop_hit = true;
}

class StepperMotor : public Motor {
 public:
  void runTo(int32_t target, uint32_t steps_per_s) override {
    stepper->setSpeedInHz(steps_per_s);
    stepper->moveTo(target);
  }
  void rampStop() override { stepper->stopMove(); }
  // forceStop() would first play out up to 20 ms of queued steps; this one doesn't.
  void hardStop() override { stepper->forceStopAndNewPosition(stepper->getCurrentPosition()); }
  void setEnabled(bool on) override { digitalWrite(cfg::PIN_EN, on ? LOW : HIGH); }
  void setPosition(int32_t steps) override { stepper->setCurrentPosition(steps); }
  int32_t position() override { return stepper->getCurrentPosition(); }
  bool running() override { return stepper->isRunning(); }
};

class SerialSink : public LineSink {
 public:
  void send(const char* line) override {
    Serial.print(line);
    Serial.print('\n');
  }
};

static StepperMotor motor;
static SerialSink sink;
static Controller controller(motor, sink);

// A watchdog reset leaves the watchdog running with its shortest timeout (about 16 ms). Turn it
// off first thing, so a slow start-up can't turn into a reset loop. The Uno's bootloader should
// do this too; the simulation can't show whether it's needed.
void watchdogOff() __attribute__((naked, used, section(".init3")));
void watchdogOff() {
  MCUSR = 0;
  wdt_disable();
}

void setup() {
  digitalWrite(cfg::PIN_EN, HIGH);  // set the level before the direction, so it never pulses low
  pinMode(cfg::PIN_EN, OUTPUT);
  pinMode(cfg::PIN_ESTOP_SENSE, INPUT_PULLUP);
  Serial.begin(cfg::BAUD);

  engine.init();
  stepper = engine.stepperConnectToPin(cfg::PIN_STEP);
  if (!stepper) {
    Serial.print(F("evt fault no_stepper\n"));
    for (;;) {
    }
  }
  stepper->setDirectionPin(cfg::PIN_DIR, cfg::DIR_HIGH_IS_AWAY);
  stepper->setAcceleration(cfg::ACCEL_MM_S2 * cfg::STEPS_PER_MM);

  attachInterrupt(digitalPinToInterrupt(cfg::PIN_ESTOP_SENSE), onEstop, FALLING);
  controller.begin();

  // Step pulses come from interrupts, so they would carry on if the loop hung. This resets
  // the Uno instead, and the driver's pull-up turns the motor off.
  wdt_enable(WDTO_250MS);
}

static bool estopSeen() {
  noInterrupts();
  const bool hit = estop_hit;
  estop_hit = false;
  interrupts();
  return hit || digitalRead(cfg::PIN_ESTOP_SENSE) == LOW;
}

void loop() {
  wdt_reset();
  controller.tick(millis(), estopSeen());
  if (Serial.available()) {
    const char c = Serial.read();
#ifdef GANTRY_HANG_TEST  // simulation only: '!' hangs the loop, to test the watchdog
    if (c == '!') {
      for (;;) {
      }
    }
#endif
    controller.receive(c);
  }
}
