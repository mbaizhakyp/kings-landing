"""Quick source and camera checks. Run at the repository root."""
import json
import sys
from pathlib import Path

for folder in ("craft", "tour", "film", "portfolio", "tests"):
    for source in Path(folder).rglob("*.py"):
        compile(source.read_bytes(), str(source), "exec")
    for data in Path(folder).rglob("*.json"):
        json.loads(data.read_text(encoding="utf-8"))

sys.path.insert(0, str(Path("film").resolve()))
from edit import EDIT, FPS
from path import compose

assert len(json.loads(Path("tour/media.json").read_text())) == 106
assert len(EDIT) == 6 and sum(take[0] for take in EDIT.values()) == 30 * FPS == 720
for key, (count, _, _) in EDIT.items():
    for i in range(count):
        pose = compose(key, i / (count - 1), count)
        json.dumps(pose, allow_nan=False)
        assert len(pose["eye"]) == 3 and pose["lens"] > 0
print("Source syntax, JSON, media catalogue and 720 camera poses passed.")

import re
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit

class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.urls = []
    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name == 'id':
                assert value not in self.ids, f'Duplicate id {value}'
                self.ids.add(value)
            if name in ('href', 'src'):
                self.urls.append(value)

atlas = Document()
for part in ['main.html', 'icons.svg', 'studio.html']:
    atlas.feed((Path('tour')/part).read_text())
portfolio = Document()
home = Path('portfolio/index.html').read_text()
portfolio.feed(home)
json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', home)[1])
views = {k: {item['key'] for item in group} for k,group in json.loads(Path('tour/index.json').read_text()).items()}
views['model'] = set(json.loads(Path('tour/geo/city.json').read_text())['cams'])
for url in portfolio.urls:
    if url.startswith('#') and url != '#film':
        assert url[1:] in portfolio.ids, url
    if url.startswith('atlas.html'):
        params = parse_qs(urlsplit(url).query)
        mode = params.get('mode',['gallery'])[0]
        assert mode in views
        if 'view' in params:
            assert params['view'][0] in views[mode], url
assert len(views['model']) == 59
print('Atlas IDs, metadata, anchors and camera links passed.')
