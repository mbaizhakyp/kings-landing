"""Verify a web export against the pinned original media, including all geometry."""
from hashlib import sha256
from pathlib import Path
import json
import re
import sys
import zlib

site = Path(sys.argv[1])
html = (site/'index.html').read_text(encoding='utf8')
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
