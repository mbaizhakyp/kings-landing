"""Build the site locally. Download only the hash-pinned media donor if needed."""
import hashlib
from pathlib import Path
import subprocess
import sys
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
DONOR = 'Explore-Kings-Landing.html'
URL = 'https://github.com/mbaizhakyp/kings-landing/releases/download/v0.1.0/' + DONOR

if __name__ == '__main__':
    if not (ROOT/'tour/media/data-mesh.bin').exists():
        donor = ROOT/DONOR
        if not donor.exists():
            donor = ROOT/'build'/DONOR
            donor.parent.mkdir(exist_ok=True)
            if not donor.exists():
                with urllib.request.urlopen(URL, timeout=90) as source:
                    data = source.read(180_000_000)
                if hashlib.sha256(data).hexdigest() != (ROOT/'SHA256SUMS.txt').read_text().split()[0]:
                    raise ValueError('Media download failed verification')
                donor.write_bytes(data)
        sys.path.insert(0, str(ROOT/'tour'))
        import build
        import json
        build.unpack(donor, json.loads(build.read('media.json')))
    for command in (['portfolio/build_site.py'], ['tests/verify_site.py', 'build/pages']):
        subprocess.run([sys.executable, *command], cwd=ROOT, check=True)
