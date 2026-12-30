"""Rebuild the four design decisions and run the original unmodified solid checks."""
import importlib.util
import json
from pathlib import Path
import sys

import build123d as bd
from frame import frame, single_motor_mount

def load_module(folder, name):
    spec = importlib.util.spec_from_file_location(name, folder / (name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def study(kit, pcb, out):
    out.mkdir()
    geo = kit / 'Aircraft/source/design/geometry'
    rotor = load_module(geo, 'rotor-review')
    fit = load_module(geo, 'pcb-frame-fit')
    plate = out / '00-motor-seat.step'
    if not bd.export_step(single_motor_mount(), plate):
        raise RuntimeError('Seat export failed')
    assert len(bd.import_step(plate).solids()) == 1
    rows = {}
    for name, kwargs in [
        ('01-nominal', dict(revised=False)),
        ('02-expanded', dict(windows=False, scallop=False)),
        ('03-windows', dict(scallop=False)),
        ('04-scallop', dict(stages=out/'features')),
        ('05-light-study', dict(wall=1.10)),
    ]:
        target = out / name
        target.mkdir()
        step = target / 'frame.step'
        if not bd.export_step(frame(**kwargs), step):
            raise RuntimeError(name)
        g = rotor.review(step, [], None, [])
        b = fit.inspect(step, pcb)
        for key, report in [('rotor',g), ('board',b)]:
            (target / (key+'.json')).write_text(json.dumps(report, indent=2)+'\n')
        row = dict(rotor_mm=g['minimum_residual_gap_mm'], collisions=b['overlap_count'],
                   overlap_mm3=b['overlap_volume_mm3'], board_mm=b['minimum_clearance_mm'],
                   board_parts=b['measured_native_leaves'], volume_mm3=g['frame_volume_mm3'],
                   mass_g=round(g['frame_volume_mm3']*.00093, 3),
                   failed_checks=[c['id'] for c in g['checks'] if c['status']!='pass'])
        rows[name] = row
        print(name, row, flush=True)
    (out/'results.json').write_text(json.dumps(rows, indent=2)+'\n')
    final = rows['04-scallop']
    assert rows['01-nominal']['rotor_mm'] < .80 and rows['02-expanded']['collisions'] == 6
    assert rows['03-windows']['collisions'] == 0 and rows['03-windows']['board_mm'] < .50
    assert not final['failed_checks'] and final['rotor_mm'] >= .80
    assert final['board_parts'] == 41 and final['collisions'] == 0 and final['board_mm'] >= .50

if __name__ == '__main__':
    study(*map(Path,sys.argv[1:]))
