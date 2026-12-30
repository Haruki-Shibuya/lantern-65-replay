#!/bin/sh
# Use a fresh build directory for each run. Leave the tracked example intact.
set -eu
cd "$(dirname "$0")"
root="$PWD"
mkdir -p build
run=$(mktemp -d "$root/build/take-XXXXXX")
echo "Run folder: $run"
python3 fetch.py "$run/sources"
kit="$run/sources/Lantern-65"
export PE_RUNTIME="${PE_RUNTIME:-$root/.local/runtime}"
if [ ! -x "$PE_RUNTIME/bin/python" ]; then
    python3 "$kit/Aircraft/source/scripts/engineering.py" setup --runtime "$PE_RUNTIME"
fi
export PATH="$PE_RUNTIME/bin:$PATH"
sh pcb.sh "$run/sources" "$run/electronics"
sh "$kit/Aircraft/rebuild.sh" "$run/aircraft"
python3 "$kit/Evidence/compare.py" "$kit/Aircraft" "$run/aircraft" "$kit/Flight-controller" "$run/comparison.json"
python3 -B study.py "$kit" "$run/electronics/export/assembly/Whoop-F405-A-mechanical.step" "$run/study"
python3 "$kit/Procurement/build.py" "$run/parts.xlsx"
cmp "$kit/Procurement/Lantern-65-BOM.xlsx" "$run/parts.xlsx"
python3 package.py "$run" "$run/sources" "$run/review"
python3 check.py "$run/review"
echo "Open $run/review/Aircraft/viewer.html"
