// Every number the firmware relies on, with where it came from.
//
// ASSUMPTION marks a value that must be confirmed at the bench test before the
// carriage is allowed on the beam under power. docs/SERIAL_PROTOCOL.md lists the checks.
#pragma once
#include <stdint.h>

namespace cfg {

// Pins: params/connections.json. sim/test_config.py fails if they disagree.
constexpr uint8_t PIN_STEP = 9;          // Timer1 output A, required by FastAccelStepper
constexpr uint8_t PIN_DIR = 8;
constexpr uint8_t PIN_EN = 7;            // active low
constexpr uint8_t PIN_ESTOP_SENSE = 2;   // aux NO contact to GND, pull-up: LOW = pressed

// ASSUMPTION: DIR high moves the carriage away from the pole end.
constexpr bool DIR_HIGH_IS_AWAY = true;

// Drive train.
constexpr int32_t MOTOR_STEPS_PER_REV = 200;  // ASSUMPTION: 1.8 deg motor
constexpr int32_t MICROSTEPS = 16;            // DECISIONS.md 2026-11-17, set by board switches
constexpr int32_t PULLEY_TEETH = 20;          // Zeelo kit
constexpr int32_t BELT_PITCH_MM = 2;          // GT2
// ASSUMPTION: 80 steps/mm until a move is measured with a tape.
constexpr int32_t STEPS_PER_MM =
    MOTOR_STEPS_PER_REV * MICROSTEPS / (PULLEY_TEETH * BELT_PITCH_MM);

// Travel, measured from the pole-end hard stop, where `zero` is given.
constexpr int32_t TRAVEL_MM = 2850;      // John, 2026-11-13 (B1)
constexpr int32_t END_MARGIN_MM = 25;    // ASSUMPTION: soft limits sit this far inside each end
constexpr int32_t MIN_MM = END_MARGIN_MM;
constexpr int32_t MAX_MM = TRAVEL_MM - END_MARGIN_MM;

// Motion.
constexpr int32_t MAX_SPEED_MM_S = 100;  // SYSTEM_DESIGN.md drive check
constexpr int32_t ACCEL_MM_S2 = 500;     // SYSTEM_DESIGN.md drive check
constexpr int32_t SLOW_ZONE_MM = 100;    // ASSUMPTION: distance from a soft limit where...
constexpr int32_t SLOW_SPEED_MM_S = 25;  // ASSUMPTION: ...speed is held to this, both directions

// Links.
constexpr uint32_t HEARTBEAT_MS = 500;   // SYSTEM_DESIGN.md
constexpr uint32_t BAUD = 115200;
constexpr uint8_t PROTOCOL_VERSION = 1;

constexpr int32_t MIN_STEPS = MIN_MM * STEPS_PER_MM;
constexpr int32_t MAX_STEPS = MAX_MM * STEPS_PER_MM;

// Braking from full speed must fit inside the slow zone, or the zone does nothing.
static_assert(MAX_SPEED_MM_S * MAX_SPEED_MM_S / (2 * ACCEL_MM_S2) < SLOW_ZONE_MM,
              "slow zone is shorter than the braking distance");
static_assert(MIN_MM + 2 * SLOW_ZONE_MM < MAX_MM, "travel is too short for two slow zones");

}  // namespace cfg
