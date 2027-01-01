# 3D City performance

I tested the [previous viewer](https://github.com/mbaizhakyp/kings-landing/commit/01c38c62ce4a27afa7fcfb487303d15f938042ef) and the [optimized Pages build](https://github.com/mbaizhakyp/kings-landing/tree/92393958e5fadf568499b9fd65d9eae97774205f) locally in headless Chrome on an Apple M3 using ANGLE Metal. The viewport was 1360 × 780 CSS pixels. Results vary with GPU, browser, viewport and network.

## Interaction

Each route used a 1.8 second pan driven by animation frames. The rate counts renderer submissions during the pan, rounded to the nearest whole frame per second. It can slightly exceed 60 because of the short sampling window. It does not measure physical display refresh. The settling time covers the interval from releasing the camera through the final GPU readback, including scheduling and shadow updates. These are individual runs.

| View | Before (frames/s) | After (frames/s) | Before settling (ms) | After settling (ms) |
| --- | ---: | ---: | ---: | ---: |
| Blackwater Bay | 30 | 61 | 803 | 204 |
| Flea Bottom | 60 | 61 | 450 | 200 |
| Red Keep gate | 15 | 60 | 507 | 178 |
| Market | 54 | 60 | 440 | 217 |
| Sept steps | 50 | 61 | 399 | 206 |
| Fountain | 57 | 61 | 346 | 153 |

At 8.5 MB/s and 25 ms simulated latency, the original took 10.53 s to reach full detail and the optimized version took 9.53 s. In a separate throttled test the interactive WebGPU overview appeared at 2.38 s and full detail at 9.54 s. The overview uses simplified lighting and geometry during loading. Without WebGPU the normal loading screen stays up until WebGL is ready.

## Rendering cost

These times isolate drawing from input handling. Each draw ends with a one-pixel readback to wait for GPU completion. The moving times are medians of 17 small camera rotations. The stationary times are medians of three warm full-detail draws following a cold draw at the new location. They exclude the scheduler's wait for idle. The gate, market and steps use eye-level Walk cameras.

| View | Moving before (ms) | Moving after (ms) | Stationary before (ms) | Stationary after (ms) |
| --- | ---: | ---: | ---: | ---: |
| Blackwater Bay | 18.6 | 4.1 | 605.8 | 73.7 |
| Flea Bottom | 8.7 | 3.3 | 385.2 | 43.7 |
| Red Keep gate | 60.7 | 6.2 | 450.5 | 45.7 |
| Market | 8.4 | 4.2 | 409.6 | 45.9 |
| Sept steps | 8.7 | 4.5 | 367.1 | 57.0 |
| Fountain | 12.0 | 2.2 | 282.3 | 55.7 |

All 12 decoded RGBA image pairs matched pixel for pixel, one moving and one stationary frame per view. The check applies to these specific poses and settings. It does not cover the loading preview or every angle and device.

## Implementation

- Split large vertex streams into batches with 16-bit indices while preserving vertex attributes and face order. The largest improvement on the M3 came from this change.
- Cull spatial sections against the camera. Near the waterfront, reject covered groups and individual dock triangles using the farthest depth in each 8 × 8 region. The depth test also identifies inland views where the sea cannot contribute a reflection. The fountain keeps its own reflection pass.
- Schedule shadow updates, scene rendering and reflection work across animation frames. New input cancels unfinished refinement. Zoom can select finer detail while the existing distance thresholds remain the minimum.
- Serve an overview, shared geometry and prioritized district chunks. The browser still fetches the complete mesh for accurate shadows, reflections, walking and measurements. It retains decoded survey data and can evict inactive large GPU meshes. The browser cache can reuse versioned files.
- Keep the original WebP textures, displacement and roughness. Opaque texture layers use RGB8 instead of RGBA8. Driver storage varies. Lossy GPU texture compression was excluded to preserve colour and relief.
- Use WebGPU for the streamed overview and WebGL 2 for full fidelity, including on browsers without WebGPU. The camera passes between the two renderers.

## Reproduce

Run from the repository root with Python, Playwright and Chrome installed. Build the [web viewer](../README.md#web-viewer) and serve it on port 8000. Serve a clean checkout of the previous Pages revision in a separate directory on port 8001. The following commands assume macOS with Metal.

```sh
git worktree add --detach ../kl-original c4654fb1e074a254467c5846536de8d88e517826
python3 -m http.server --directory ../kl-original 8001 --bind 127.0.0.1
```

In another terminal run each test separately on an idle machine.

```sh
python3 tests/verify_site.py build/site
python3 tests/render.py build/before http://127.0.0.1:8001/
python3 tests/render.py build/after http://127.0.0.1:8000/
python3 tests/interaction.py http://127.0.0.1:8001/ --throttle
python3 tests/interaction.py http://127.0.0.1:8000/ --throttle
```

The render script writes PNG pairs and raw timings. To compare decoded pixels, install Pillow and run the following from the same directory.

```python
from pathlib import Path
from PIL import Image

images = list(Path("build/before").glob("*.png"))
assert len(images) == 12
for p in images:
    with Image.open(p) as a, Image.open(Path("build/after") / p.name) as b:
        assert a.size == b.size and a.convert("RGBA").tobytes() == b.convert("RGBA").tobytes(), p
```
