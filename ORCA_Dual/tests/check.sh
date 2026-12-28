#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
bin=$(mktemp)
trap 'rm -f "$bin"' EXIT
cc -std=c11 -Wall -Wextra -Werror tests/test_control.c -lm -o "$bin"
"$bin"
cmd=$(python3 firmware/calibrate.py 4094 14 --A 210 392476 200 510 1 --B -520 -353559 200 512 -1)
test "$cmd" = 'CAL 4094 1 210 200000 -520 -180000 510 1 512 -1'
echo "PASS calibration"
python3 tests/check_files.py
mock=$(mktemp -d)
trap 'rm -f "$bin"; rm -rf "$mock"' EXIT
mkdir "$mock/pico" "$mock/hardware"
for f in pico/stdlib pico/stdio_usb hardware/i2c hardware/uart hardware/watchdog hardware/sync; do
    touch "$mock/$f.h"
done
cc -std=c11 -Wall -Wextra -Wno-unused-variable -I"$mock" tests/test_bench.c -lm -o "$bin"
"$bin" > "$mock/log" || { tail "$mock/log"; exit 1; }
grep -E '^PASS|POWER OFF|^AVG' "$mock/log"
# Read an unmodified trace from the first simulated trial.
sed '/^D,0,/,$!d; /^POWER OFF:/q' "$mock/log" > "$mock/trial.log"
python3 firmware/report.py "$mock/trial.log" > "$mock/report"
grep -E 'A_N_median|return_shift_deg' "$mock/report"
