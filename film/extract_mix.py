"""Run in Blender with the released camera file open."""
from pathlib import Path
import bpy

sound = next(s for s in bpy.data.sounds if s.packed_file)
target = Path("film/audio/mix.wav")
target.parent.mkdir(exist_ok=True)
data = sound.packed_file.data
if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
    raise ValueError("Expected a packed WAV file")
with target.open("xb") as stream:
    stream.write(data)
print("Extracted", target)
