"""Quick source and camera checks. Run at the repository root."""
import json
import sys
from pathlib import Path

for folder in ("craft", "tour", "film"):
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
