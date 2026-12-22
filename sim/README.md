# Firmware simulation

A one-axis model of the carriage (`axis_model.py`) and the tests that run the firmware
against it. Only the Python standard library is needed.

```sh
python3 -m unittest discover -s sim
```

| File | Tests |
|---|---|
| `test_axis_model.py` | The model itself |
| `test_controller.py` | `controller.cpp` compiled for this computer, with a stand-in step generator. Needs a C++ compiler. Under a second. |
| `test_firmware_avr.py` | The compiled Uno binary, with the real FastAccelStepper, in the simavr chip simulator. About 35 s. Skipped if the binary or simavr is missing. |
| `test_config.py` | `config.h` against `connections.json` and `tools/check_drive.py` |

`scenarios.py` holds the limit and stop conditions once; both rigs run all of them.

## Building the Uno binary

`tools/build_firmware.sh` needs avr-gcc and the Arduino AVR core. On Ubuntu:
`apt install gcc-avr avr-libc arduino-core-avr simavr libsimavr-dev libelf-dev`.

For the board itself, `firmware/gantry/` is an ordinary Arduino sketch with its versions
pinned in `sketch.yaml`. Not run yet, because arduino-cli wasn't available where this was
written:

```sh
arduino-cli compile --profile uno firmware/gantry
arduino-cli upload --profile uno -p <port> firmware/gantry
```

Never flash `build/firmware/gantry_hangtest.elf`. It hangs on purpose, to test the watchdog.

## What the simulation doesn't cover

Motor torque, skipped steps, belt stretch, electrical noise, the real driver board, and the
bootloader. Friction and mass are the estimates from `tools/check_drive.py`.
