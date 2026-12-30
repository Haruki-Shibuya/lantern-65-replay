#!/bin/sh
# Separate December Studio exercise. The workshop board is not used here.
set -eu
cd "$(dirname "$0")"
mkdir -p build
out=$(mktemp -d "$PWD/build/studio-XXXXXX")
export PE_PLUGIN="$out/community/plugins/physical-engineering"
export PE_RUNTIME="${PE_RUNTIME:-$PWD/.local/runtime}"
export PE_PYTHON="$PE_RUNTIME/bin/python"
git init -q "$out/community"
git -C "$out/community" remote add origin https://github.com/openai/community-plugins.git
git -C "$out/community" sparse-checkout set plugins/physical-engineering docs/media/physical-engineering/lantern-65-studio/fit
git -C "$out/community" fetch -q --filter=blob:none --depth=1 origin a90599f63c069bc34bc3898c8c6ac907962a6961
git -C "$out/community" checkout -q --detach FETCH_HEAD
if [ ! -x "$PE_PYTHON" ]; then
    python3 "$PE_PLUGIN/scripts/engineering.py" setup --runtime "$PE_RUNTIME"
fi
fit="$out/community/docs/media/physical-engineering/lantern-65-studio/fit"
for gap in 0.50 0.60; do
    "$PE_PYTHON" -B "$fit/run.py" --plugin "$PE_PLUGIN" --out "$out/$gap" --min-mm "$gap"
done
python3 - "$out" <<'PY'
import json, sys
from pathlib import Path
root=Path(sys.argv[1])
for gap in ('0.50','0.60'):
    data=json.loads((root/gap/'summary.json').read_text())
    assert data['square']['overlap_count']==8
    assert data['round']['status']==('pass' if gap=='0.50' else 'fail')
    assert data['release']['status']=='pass'
print('Eight overlaps:', root/'0.50/square/interference.step')
PY
