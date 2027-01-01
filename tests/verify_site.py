"""Verify a web export against the pinned original media, including all geometry."""
from hashlib import sha256
from pathlib import Path
import json
import re
import sys
import zlib

site = Path(sys.argv[1])
html = (site/('atlas.html' if (site/'atlas.html').exists() else 'index.html')).read_text(encoding='utf8')
manifest = json.loads(Path('tour/media.json').read_text())
links = dict(re.findall(r'<script id="bin-([^"]+)" type="application/octet-stream" data-url="([^"]+)">', html))
assert set(links) == set(manifest) - {'mesh'}
for key, name in links.items():
    assert sha256((site/name).read_bytes()).hexdigest() == manifest[key][1], name
chunks = json.loads(re.search(r'<script id="bin-mesh" type="application/json">(.*?)</script>', html)[1])
original = Path('tour/media/data-mesh.bin').read_bytes()
assert sha256(original).hexdigest() == manifest['mesh'][1]
raw = zlib.decompress(original)
result = bytearray(len(raw))
for _, name, spans, size in chunks:
    packed = (site/'media'/name).read_bytes()
    assert len(packed) == size and name == 'city-' + sha256(packed).hexdigest()[:16] + '.bin'
    part = zlib.decompress(packed)
    offset = 0
    for start, count in spans:
        result[start:start+count] = part[offset:offset+count]
        offset += count
    assert offset == len(part)
assert result == raw
print(f"All {len(links)} assets matched. {len(chunks)} chunks restored {len(raw)} geometry bytes exactly.")

if (site/'atlas.html').exists():
    landing = (site/'index.html').read_text()
    script = (site/'site.js').read_text()
    assert '@@' not in landing + script
    for path in re.findall(r'(?:src|href)="([^"#?]+)', landing):
        if not path.startswith(('https://','http://')):
            assert (site/path).is_file(), path
    for path in ['dragon/wyvern.bin','art/cover.jpg','art/clay.webp','art/material.webp','harbor.mp4','sound/quay.m4a','sound/wind.m4a','sound/street.m4a','sound/garden.m4a']:
        assert (site/path).stat().st_size > 1000, path
    print('Portfolio assets and links passed.')
