#!/bin/sh
# Run with the extracted public archives as argument 1, a new result path as argument 2.
set -eu
cd "$1"
out=$2
export KICAD_IMAGE=physical-engineering-kicad:9.0.2
docker image inspect "$KICAD_IMAGE" >/dev/null 2>&1 || docker build -t "$KICAD_IMAGE" Lantern-65/Runtime
test "$(docker run --rm --network none --entrypoint kicad-cli "$KICAD_IMAGE" version)" = 9.0.2
mkdir "$out"
if sh Gyro-wiring/verify.sh Gyro-wiring/Start Lantern-65 > "$out/open.txt"; then
    echo "Expected the original gyro sheet to have open pins" >&2
    exit 1
fi
grep '0/5 production pin pairs match; 20 native ERC findings' "$out/open.txt"
sh Gyro-wiring/verify.sh Gyro-wiring/Completed Lantern-65 > "$out/wired.txt"
grep '5/5 production pin pairs match; 0 native ERC findings' "$out/wired.txt"
sh F405-design-inputs/replay.sh Lantern-65 "$out/native"
# Export using the newly generated pair, retaining the kit's libraries and project settings.
mkdir "$out/input"
cp -R Lantern-65/Flight-controller/design Lantern-65/Flight-controller/tools "$out/input/"
cp "$out/native/Board/Whoop-F405-A.kicad_pcb" "$out/native/Board/Whoop-F405-A.kicad_sch" "$out/input/design/"
sh Lantern-65/Runtime/rebuild-flight-controller.sh "$out/input" "$out/export"
