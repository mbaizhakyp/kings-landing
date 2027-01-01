"""Assemble a self-contained GitHub Pages directory from the atlas and portfolio."""
import json
from pathlib import Path
import re
import shutil
import sys

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parent
sys.path.insert(0, str(ROOT / 'tour'))
import build

def publish(target):
    for path in SOURCE.iterdir():
        if path.name in ('art', 'dragon', 'fonts', 'sound', 'reference'):
            shutil.copytree(path, target / path.name, dirs_exist_ok=True)
        elif path.suffix in ('.svg', '.mp4', '.css', '.xml', '.vtt'):
            shutil.copy(path, target)
        elif path.suffix in ('.html', '.js'):
            def asset(match):
                key = match[1]
                files = list((target / 'media').glob(f'view-{key}-*.webp'))
                if len(files) != 1:
                    raise ValueError(f'Expected one image for {key}')
                return 'media/' + files[0].name
            (target / path.name).write_text(re.sub(r'@@(\w+)@@', asset, path.read_text(encoding='utf8')),encoding='utf8')

if __name__ == '__main__':
    target = ROOT / 'build/pages'
    atlas = target / 'atlas.html'
    build.build(atlas, json.loads(build.read('media.json')), web=True)
    page = atlas.read_text(encoding='utf8').replace('<html lang="en">','<html lang="en" data-portfolio>')
    page = page.replace('href="data:,"','href="crown.svg"').replace('<style>', '<link rel="stylesheet" href="atlas.css"><style>')
    atlas.write_text(page,encoding='utf8')
    publish(target)
    print(target)
