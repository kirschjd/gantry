# Background: how this approach was chosen

Condensed from the planning conversation (Nov 5–6, 2026). Read when the reasoning
behind a decision matters.

## Digital twins, briefly

Industrially, a digital twin is a behavioral model of a machine, kept in layers:
geometry and kinematics (CAD simplified to URDF/MJCF), physics (Modelica,
Simulink, FMI/FMU as the portable format), controls (virtual commissioning: real
PLC code against a simulated machine), and data (OPC UA, MQTT, Asset
Administration Shell / IEC 63278, ISO 23247).

Two different goals hide under the term:

1. **Virtual commissioning and layout simulation.** Does the design and its control
   logic work before you build it? **This is John's interest.**
2. **Condition monitoring and mirroring.** Track a running machine and detect drift
   or wear. Not useful yet, because nothing is running.

## Why not jump straight to a physics sim

The original idea was a MuJoCo model of the beam, carriage, arm, and basement.
That made sense for reach and clearance with an arm. Once the plan became
"automate the carriage first, buy the arm later," a one-axis physics sim answers
little. What John actually needs right now is a way to **track a lot of
interacting parts** (motor, power, controller, limit switch and its trigger
point, belt, tensioner, belt end clamps, communications) and to **compare his
reality with Claude's design when things change**. That's configuration
management, not physics. So the stack became JSON plus generated renders, wiring
diagrams, and checks, with MuJoCo deferred.

## The control-logic testing ladder (for later phases)

- **SIL (software-in-the-loop):** control logic runs on a PC against a simulated
  axis.
- **HIL (hardware-in-the-loop):** the real controller talks to a PC that pretends
  to be the motor and sensors.
- Then real hardware, where only the physics surprises remain.

For one axis, the "simulated axis" is a small Python model: position, speed
limits, endstop triggers.

## Industry context John raised

- PLCs persist for determinism, maintainability by non-programmers, online edits,
  long lifecycles, ruggedness, and safety certification. Their languages are
  mostly legacy packaging around those guarantees.
- The direction of travel is software-defined automation: virtual PLCs
  (Siemens, CODESYS, Beckhoff, Phoenix Contact), IEC 61499, PC-based control on
  EtherCAT, and ROS 2 for robotics.
- Arduinos used for simple automation at John's work are unofficial Level 1
  controllers in the ISA-95 / Purdue model. They're fine for fixtures. Make them
  look official with industrial I/O and a standard protocol, and keep them out of
  safety functions. The ecosystem is much broader than Siemens and Rockwell.

## Workflow decisions about Claude

- Claude can't use the MuJoCo or OpenSCAD GUIs, but can render images offscreen
  and inspect them, and report numbers like clearances and contacts precisely.
- Review packs with fixed camera views make changes easy to spot across
  revisions.
