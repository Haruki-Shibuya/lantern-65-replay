"""Collect the generated CAD, board, studies and purchasing data for local review."""
from pathlib import Path
from shutil import copy2, copytree, ignore_patterns
import hashlib
import sys
import zipfile

def package(run, sources, dest):
    dest.mkdir()
    def collect(src, target, names):
        target.mkdir(exist_ok=True, parents=True)
        for name in names.split():
            a, b = src/name, target/name
            if a.is_dir():
                copytree(a, b, ignore=ignore_patterns('__pycache__', '*.pyc', '.DS_Store'))
            else:
                copy2(a, b)
    aircraft = dest/'Aircraft'
    board = dest/'Flight-controller'
    build = run/'electronics'
    collect(run/'aircraft', aircraft,
            'assembly.step viewer.html preview.png components print features reviews measurements.json bom.csv bom.xlsx')
    collect(run/'aircraft/boards', aircraft/'boards', 'purchase-ledger.csv purchased-sources.md')
    collect(run/'aircraft/source', aircraft/'source', 'design THIRD_PARTY_NOTICES.md LICENSE')
    collect(build/'native', board, 'Board Gyro-interface reports licenses')
    collect(build/'native/Independent-route', board/'Alternate',
            'before.kicad_pcb Whoop-F405-A.kicad_pcb Whoop-F405-A.kicad_sch Whoop-F405-A.kicad_pro')
    collect(sources/'F405-design-inputs/licenses',board/'licenses','kicad-symbols.txt')
    collect(build,board/'reports','open.txt wired.txt')
    collect(build/'export/evidence',board/'reports','independent-readback.json schematic.pdf drc.json erc.json')
    collect(build/'export',board,'fabrication')
    collect(build/'export/assembly',board/'assembly','placements.csv procurement.csv kicad-bom.csv Whoop-F405-A-mechanical.step')
    collect(sources/'Gyro-wiring',board/'Exercise','Start Completed LICENSE')
    collect(sources/'Lantern-65/Procurement',dest/'Procurement','controller-component-prices.csv controller-price-snapshot.json')
    copy2(run/'parts.xlsx',dest/'Procurement/Lantern-65-BOM.xlsx')
    collect(run,dest,'study comparison.json')
    collect(Path(__file__).resolve().parent,dest,'LICENSE NOTICE THIRD_PARTY_NOTICES.md airframe-requirements.md')
    paths = sorted(p for p in dest.rglob('*') if p.is_file())
    (dest/'SHA256SUMS').write_text(''.join(
        f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(dest)}\n' for p in paths))
    with zipfile.ZipFile(dest.with_suffix('.zip'), 'x', zipfile.ZIP_DEFLATED, compresslevel=7) as z:
        for p in paths + [dest/'SHA256SUMS']:
            z.write(p, 'Lantern-65/'+str(p.relative_to(dest)))

if __name__ == '__main__':
    package(*map(Path, sys.argv[1:]))
