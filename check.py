"""Verify a distributed ZIP or an extracted replay, using only standard Python."""
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import zipfile

def check(folder):
    def load(name):
        return json.loads((folder/name).read_bytes())
    def rows(name):
        with (folder/name).open(encoding='utf-8-sig', newline='') as f:
            return list(csv.DictReader(f))
    def require(ok, message):
        if not ok:
            raise ValueError(message)
    manifest = (folder/'SHA256SUMS').read_text().splitlines()
    for line in manifest:
        expected, name = line.split('  ', 1)
        f = (folder/name).resolve()
        require(folder.resolve() in f.parents, 'Path outside review')
        require(hashlib.sha256(f.read_bytes()).hexdigest()==expected, name)
    print(f'{len(manifest)} file hashes match')
    a = load('Aircraft/measurements.json')
    require(len(a['checks'])==63 and all(c['status']=='pass' for c in a['checks']), 'assembly checks')
    for name in ['motor-installation','bodywork','rotor','interfaces']:
        require(load(f'Aircraft/reviews/{name}.json')['status']=='pass', name)
    require(load('comparison.json')['status']=='pass', 'reproduction')
    study = load('study/results.json')
    require(study['02-expanded']['collisions']==6, 'expected populated board clashes')
    require(study['03-windows']['board_mm'] < .5, 'post clearance regression')
    release = study['04-scallop']
    require(release['board_mm']>=.5 and release['board_parts']==41 and not release['collisions'], 'board fit')
    require(release['rotor_mm']>=.8 and not release['failed_checks'], 'sweep fit')
    require(len(study['05-light-study']['failed_checks'])==4,'thin wall control')
    print('63 assembly checks passed. Clearance in mm:', release['rotor_mm'], 'rotor,', release['board_mm'], 'PCB')
    pcb = 'Flight-controller/'
    reports = pcb+'reports/'
    native = load(reports+'independent-readback.json')
    require(native['status']=='pass' and all(native[k]==0 for k in
            ('rule_violations','unconnected','schematic_parity','erc')), 'native KiCad readback')
    require(len(load(reports+'trial-before.json')['violations'])==2, 'alternate route before')
    require(not load(reports+'trial-repaired.json')['violations'], 'alternate route after')
    signals = load(reports+'authored-inputs.json')
    require(signals['five_gyro_nets']==5 and signals['four_motor_nets']==4, 'interface nets')
    fab = pcb+'fabrication/'
    with zipfile.ZipFile(folder/fab/'Whoop-F405-A-Gerber-drill.zip') as z:
        require(z.testzip() is None and len([n for n in z.namelist() if n.endswith('.drl')])==2, 'drill ZIP')
    parts = rows(fab+'jlc/BOM.csv')
    placements = rows(fab+'jlc/CPL.csv')
    ordered = {r['LCSC Part #']:sorted(r['Designator'].split(',')) for r in parts}
    require(len(ordered)==len(parts)==11 and len(placements)==26, 'BOM totals')
    require(sorted(sum(ordered.values(), [])) == sorted(r['Designator'] for r in placements), 'BOM and CPL')
    snapshot = load('Procurement/controller-price-snapshot.json')
    total = Decimal(0)
    require({r['lcsc'] for r in snapshot['components']}==set(ordered), 'order codes')
    for r in snapshot['components']:
        refs = ordered[r['lcsc']]
        require(sorted(s.strip() for s in r['designators'].split(','))==refs, 'designators')
        total += Decimal(r['unit_usd'])*len(refs)*5
    require(total == Decimal(snapshot['fitted_parts_subtotal_usd']), 'price reconciliation')
    print(f"26 placements × 5, {len(ordered)} order codes, historical parts subtotal USD {total:.4f}")
    for book in ['Procurement/Lantern-65-BOM.xlsx', 'Aircraft/bom.xlsx']:
        with zipfile.ZipFile(folder/book) as z:
            require(z.testzip() is None and 'xl/workbook.xml' in z.namelist(),book)

if __name__=='__main__':
    path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('Lantern-65.zip')
    if path.is_dir():
        check(path)
    else:
        with tempfile.TemporaryDirectory() as d, zipfile.ZipFile(path) as z:
            z.extractall(d)
            check(Path(d)/'Lantern-65')
