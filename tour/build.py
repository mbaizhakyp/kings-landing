"""Assemble the single-file WebGL viewer. No third-party Python dependencies."""
from pathlib import Path
import argparse
import base64
import hashlib
import json
import re
import shutil
from stream import split_mesh

ROOT = Path(__file__).resolve().parent
MEDIA = ROOT / "media"
SOURCES = ("math", "shading", "streaming", "rays", "visibility", "edition", "renderer")
CONTROLS = ("layout", "world", "compare", "survey", "ground",
            "onfoot", "lanes", "camera", "dragon", "studio", "interaction")
DATA = {"MODEL": "geo/city", "INDEX": "index", "TABLE": "table", "FARMS": "farms"}
ITEM = re.compile(rb'<script id="bin-([A-Za-z0-9_-]+)" type="application/octet-stream">([A-Za-z0-9+/=]+)</script>')

def read(path):
    return (ROOT / path).read_text(encoding="utf-8")

def asset(key, ext):
    # Differentiate Linen (the still) and linen (the fabric) on macOS and Windows.
    prefix = "view-" if key[0].isupper() else "data-"
    return MEDIA / f"{prefix}{key}.{ext}"

def unpack(page, manifest):
    """Extract only pinned binary payloads. No HTML or script from the input is run."""
    MEDIA.mkdir(exist_ok=True)
    seen = set()
    for match in ITEM.finditer(page.read_bytes()):
        key = match[1].decode("ascii")
        if key in seen or key not in manifest:
            raise ValueError(f"Unexpected asset: {key}")
        ext, expected = manifest[key]
        data = base64.b64decode(match[2], validate=True)
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"Data differs from the release: {key}")
        path = asset(key, ext)
        if path.exists() and path.read_bytes() != data:
            raise FileExistsError(f"Move your edited file first: {path}")
        path.write_bytes(data)
        seen.add(key)
    if seen != set(manifest):
        raise ValueError(f"Missing media: {sorted(set(manifest)-seen)}")

def build(target, manifest, web=False):
    template = read("main.html").replace("@@CSS@@", read("style.css") + read("studio.css")).replace("@@ICONS@@", read("icons.svg"))
    before, after = template.replace("@@STUDIO@@", read("studio.html")).split("@@FILES@@")
    target.parent.mkdir(parents=True, exist_ok=True)
    if web:
        (target.parent / "media").mkdir(exist_ok=True)
        (target.parent / ".nojekyll").touch()
    tmp = target.with_suffix(".building")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        f.write(before)
        for key, (ext, _) in manifest.items():
            path = asset(key, ext)
            if web:
                if key == "mesh":
                    chunks = split_mesh(path, json.loads(read("geo/city.json")), target.parent / "media")
                    f.write('<script id="bin-mesh" type="application/json">' + json.dumps(chunks, separators=(',', ':')) + '</script>\n')
                    continue
                name = f"{path.stem}-{manifest[key][1][:12]}.{ext}"
                shutil.copyfile(path, target.parent / "media" / name)
                f.write(f'<script id="bin-{key}" type="application/octet-stream" data-url="media/{name}"></script>\n')
                continue
            data = path.read_bytes()
            tag = base64.b64encode(data).decode("ascii")
            f.write(f'<script id="bin-{key}" type="application/octet-stream">{tag}</script>\n')
        f.write("<script>\n")
        for name in SOURCES:
            f.write(read(name + ".js") + "\n")
        for key, name in DATA.items():
            raw = read(name + ".json")
            json.loads(raw)
            if "</script" in raw.lower():
                raise ValueError(f"Unexpected HTML in {name}.json")
            f.write(f"const {key}={raw};\n")
        for name in CONTROLS:
            f.write(read(name + ".js") + "\n")
        f.write("\n</script>\n" + after)
    tmp.replace(target)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--from-html", type=Path, help="Import media from the v0.1.0 viewer once")
    ap.add_argument("--output", type=Path, default=ROOT.parent / "build" / "index.html")
    ap.add_argument("--web", action="store_true", help="Serve assets separately over HTTP")
    args = ap.parse_args()
    manifest = json.loads(read("media.json"))
    if args.from_html:
        if args.from_html.resolve() == args.output.resolve():
            ap.error("Use a separate output file")
        unpack(args.from_html, manifest)
    if not (asset("mesh", "bin")).is_file():
        ap.error("First run: add --from-html Explore-Kings-Landing.html from the GitHub release")
    build(args.output, manifest, args.web)
    print(f"Wrote {args.output} with {len(manifest)} assets")
