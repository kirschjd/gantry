#!/bin/bash
# Compile the Uno firmware with avr-gcc directly and write build/firmware/gantry.elf and .hex,
# plus gantry_hangtest.elf, which only the watchdog test in sim/ uses. Never flash that one.
#
# Needs avr-gcc with avr-libc, and two source folders:
#   ARDUINO_AVR  the Arduino AVR core 1.8.6 (has cores/ and variants/)
#   FAS          FastAccelStepper at tag 2.0.2; cloned into build/ if not set
# Uploading to the board uses arduino-cli or the Arduino IDE instead; see sim/README.md.
set -euo pipefail
cd "$(dirname "$0")/.."

FAS_TAG=2.0.2
if [ -z "${ARDUINO_AVR:-}" ]; then
  for d in /usr/share/arduino/hardware/arduino/avr \
           "$HOME"/Library/Arduino15/packages/arduino/hardware/avr/1.8.6 \
           "$HOME"/.arduino15/packages/arduino/hardware/avr/1.8.6; do
    [ -d "$d/cores/arduino" ] && ARDUINO_AVR=$d && break
  done
fi
: "${ARDUINO_AVR:?Arduino AVR core not found; set ARDUINO_AVR}"
FAS=${FAS:-build/FastAccelStepper-$FAS_TAG}
if [ ! -d "$FAS/src" ]; then
  git -c advice.detachedHead=false clone -q --depth 1 --branch "$FAS_TAG" \
    https://github.com/gin66/FastAccelStepper "$FAS"
fi

OUT=build/firmware
rm -rf "$OUT"
mkdir -p "$OUT/lib"
MCU=(-mmcu=atmega328p -DF_CPU=16000000L -DARDUINO=10819 -DARDUINO_AVR_UNO -DARDUINO_ARCH_AVR)
INC=(-I"$ARDUINO_AVR/cores/arduino" -I"$ARDUINO_AVR/variants/standard" -I"$FAS/src")
OPT=(-Os -g -ffunction-sections -fdata-sections -flto)
CXX=(-std=gnu++11 -fno-exceptions -fno-threadsafe-statics -fpermissive)

# Core and library, warnings off: not our code.
n=0
while IFS= read -r f; do
  o="$OUT/lib/$((n++)).o"
  case "$f" in
    *.cpp) avr-g++ "${MCU[@]}" "${INC[@]}" "${OPT[@]}" "${CXX[@]}" -w -c "$f" -o "$o" ;;
    *.S) avr-gcc "${MCU[@]}" "${INC[@]}" -x assembler-with-cpp -c "$f" -o "$o" ;;
    *) avr-gcc "${MCU[@]}" "${INC[@]}" "${OPT[@]}" -std=gnu11 -w -c "$f" -o "$o" ;;
  esac
done < <(find "$ARDUINO_AVR/cores/arduino" "$FAS/src" -name '*.c' -o -name '*.cpp' -o -name '*.S' | sort)

build() {  # name, extra flags
  local name=$1; shift
  avr-g++ "${MCU[@]}" "${INC[@]}" "${OPT[@]}" "${CXX[@]}" -Wall -Wextra "$@" \
    -c firmware/gantry/controller.cpp -o "$OUT/$name-controller.o"
  avr-g++ "${MCU[@]}" "${INC[@]}" "${OPT[@]}" "${CXX[@]}" -Wall "$@" \
    -x c++ -c firmware/gantry/gantry.ino -o "$OUT/$name-main.o"
  avr-gcc "${MCU[@]}" -Os -g -flto -fuse-linker-plugin -Wl,--gc-sections \
    "$OUT/$name-main.o" "$OUT/$name-controller.o" "$OUT"/lib/*.o -lm -o "$OUT/$name.elf"
}
build gantry
build gantry_hangtest -DGANTRY_HANG_TEST
avr-objcopy -O ihex -R .eeprom "$OUT/gantry.elf" "$OUT/gantry.hex"

avr-size -A "$OUT/gantry.elf" | awk '
  $1==".text"{t=$2} $1==".data"{d=$2} $1==".bss"{b=$2}
  END {
    printf "Flash %d of 32256 bytes (%d%%), static RAM %d of 2048 bytes (%d%%)\n", t+d, 100*(t+d)/32256, d+b, 100*(d+b)/2048
    exit (t+d > 32256 || d+b > 1536)   # leave at least 512 bytes for the stack
  }'
