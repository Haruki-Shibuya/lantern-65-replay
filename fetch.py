"""Fetch the exact public workshop archives. Never execute an unchecked download."""
from pathlib import Path
import hashlib
import sys
import urllib.request
from zipfile import ZipFile

REVISION = "a90599f63c069bc34bc3898c8c6ac907962a6961"
BASE = f"https://raw.githubusercontent.com/openai/community-plugins/{REVISION}/docs/media/physical-engineering/lantern-65"
ARCHIVES = {
    "Lantern-65-design-kit": "12611edd420a19b85a1fed6812c8255ee03bce611682c1f5fa398e4e8b81d6df",
    "F405-design-inputs": "49e94fad1160f9c8b58536777337314702b8b8f9cb34df031877f9e038a4e4b1",
    "Gyro-wiring-exercise": "e137cd4f0043150f3dadbe25b3e46a9cc76558836472eaebd83bd9d3c9504e2d",
}

def fetch(target):
    target.mkdir(parents=True)
    for name, expected in ARCHIVES.items():
        path = target / (name+'.zip')
        print('Fetching',name,flush=True)
        with urllib.request.urlopen(f'{BASE}/{path.name}', timeout=90) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f'Checksum mismatch for {path.name}')
        path.write_bytes(data)
        with ZipFile(path) as archive:
            archive.extractall(target)

if __name__ == '__main__':
    fetch(Path(sys.argv[1]))
