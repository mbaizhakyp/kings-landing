# 3D city performance

## Portfolio release 1.0

Compared the [previous Pages viewer](https://github.com/mbaizhakyp/kings-landing/tree/92393958e5fadf568499b9fd65d9eae97774205f) with the new atlas on the same Apple M3, headless Chrome with ANGLE Metal, at 1360 × 780. Both used the default settings. Start from the gallery and enter 3D. The optional effects, sound, guided flight and studio were off. This comparison excludes the landing page and its video.

**All 12 decoded images matched exactly** in each pair of runs. The images cover moving and stationary frames at six locations. Reassembling the 46 chunks restored all 137,476,588 uncompressed geometry bytes. The 105 other atlas assets matched their pinned hashes.

| Measure | Previous | Portfolio |
| --- | ---: | ---: |
| Median pan submissions across six views | 31.07/s | 31.13/s |
| Median time to settle after a pan | 227 ms | 232 ms |
| Full-detail load at 8.5 MB/s and 25 ms latency | 9.58 s | 9.56 s |

These are one throttled interaction run per version, using the same local server. The isolated draw tests below pool five passes per version, alternating order. Each cell is the median time in milliseconds for 85 moving or 15 warm full-detail draws per location, including GPU readback.

| View | Moving before | Moving after | Full before | Full after |
| --- | ---: | ---: | ---: | ---: |
| Blackwater Bay | 4.0 | 4.7 | 63.1 | 63.9 |
| Flea Bottom | 3.0 | 3.1 | 40.9 | 42.4 |
| Red Keep gate | 6.9 | 7.0 | 47.8 | 46.6 |
| Market | 4.6 | 4.2 | 49.8 | 53.5 |
| Sept steps | 4.5 | 4.4 | 56.1 | 58.0 |
| Fountain | 2.3 | 2.5 | 58.2 | 59.1 |

Pan throughput held steady in this run. Some full-detail timings rose, particularly the market at +3.7 ms. GPU timings varied across runs. The results establish image parity for the tested frames and do not guarantee equal speed on every device. Enabling animation adds GPU work. The portrait bay camera deliberately turns toward the Keep.

For a same-machine comparison use the scripts below with the previous Pages branch at the linked commit on port 8001 and the new `/atlas.html` URL on port 8000. Compare within a session. The older measurements below were made separately under different frame scheduling conditions.

## Earlier streaming and visibility work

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

## Dragon flight

The [pre-dragon release](https://github.com/mbaizhakyp/kings-landing/tree/fc974fcf96be6399b811747f5c6712a20e361771) and dragon-enabled atlas ran on the same Apple M3 with ANGLE Metal and Chrome at 1360 × 780. Each version ran three times, in pairs with alternating order, across the six views above. The table uses the median of 18 camera movements and three full-detail loads per version. The local test server used 8.5 MB/s and 25 ms simulated latency. The final pair includes a refinement to the stationary animation scheduler and follow-camera framing.

| Measure | Before | With dragon |
| --- | ---: | ---: |
| Pan submissions per second | 31.09 | 31.24 |
| Time to settle after a pan | 231.2 ms | 231.6 ms |
| Full city load | 9.60 s | 9.65 s |

These small differences fall within the variation between runs. A city load ends when the city is ready. The separate 1,425,067-byte dragon pack loads asynchronously and may finish later. The dragon was enabled throughout the new runs, and its visibility varied with viewpoint. The benchmark measures ordinary navigation, not continuous follow-camera playback.

With animation disabled via `?dragon=off`, all twelve reference images matched pixel for pixel. A stationary camera facing the dragon recorded 51 animation updates in 1.7 seconds in a separate test. The visible dragon adds recurring GPU work that the original idle city can avoid. Use **Studio → Flight → Show dragon over the city** to turn it off.
