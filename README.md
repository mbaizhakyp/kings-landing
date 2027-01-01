# King’s Landing · An interactive city atlas

[**Explore in 3D**](https://mbaizhakyp.github.io/kings-landing/atlas.html?mode=model) · [**Watch the 30-second film**](https://mbaizhakyp.github.io/kings-landing/#film) · [**See how it works**](https://mbaizhakyp.github.io/kings-landing/#build)

[![King’s Landing at dusk, overlooking Blackwater Bay](portfolio/art/cover.jpg)](https://mbaizhakyp.github.io/kings-landing/)

A personal project by [Margulan Baizhakyp](https://github.com/mbaizhakyp). Walk from the waterfront to the Great Sept, fly over the three hills or compare the wireframe and the final light from the same camera.

| City | Atlas | Film |
| --- | --- | --- |
| 8,442 homes across six wards | 59 viewpoints, 8 panoramas, 11 stills | 6 shots, 720 frames at 24 fps |
| Procedural Python and Blender | WebGL 2 with an optional WebGPU overview | Cycles, depth grading and original stereo audio |

This unofficial fan reconstruction imagines the capital with the Great Sept still standing. Street alignments, unseen areas and building dimensions are interpretations. I directed this project with Codex assistance on procedural modeling, code, camera paths, rendering, documentation and tests.

## Take a tour

- [Follow the dragon](https://mbaizhakyp.github.io/kings-landing/atlas.html?mode=model&dragon=follow) over Blackwater Bay and the three hills. Open **Studio → Flight** to toggle it. Based on [Wyvern by vinish.dev](https://vinish.dev/free-3d-models/dragons), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with new geometry, materials and motion. [Build notes](docs/architecture.md#dragon-flight)

- [Fly over the city](https://mbaizhakyp.github.io/kings-landing/atlas.html?mode=model&flight=1) or use **J → Flight** to pilot the camera. With reduced motion, start the tour manually.
- [Visit the garden in 360°](https://mbaizhakyp.github.io/kings-landing/atlas.html?mode=tour&view=Court) or [try blue hour](https://mbaizhakyp.github.io/kings-landing/atlas.html?mode=model&studio=sky&time=21).
- In 3D, use **G** to walk, **WASD** to move and drag to look around. **R** resets the camera. **I** opens the guide.
- In **Studio → Camera**, set focal length, copy a link, save a PNG or export the camera to Blender. **Layers** includes an optional local performance readout. The site adds no tracking.
- [Download the offline atlas](https://github.com/mbaizhakyp/kings-landing/releases/download/v1.0.0/Explore-Kings-Landing.html) and open the saved HTML in a desktop browser. It includes the complete atlas media. The portfolio film and ambience are web features.

[Architecture](docs/architecture.md) · [Performance](docs/performance.md) · [City plan](docs/city-plan.svg) · [Guide PDF](https://github.com/mbaizhakyp/kings-landing/releases/download/v0.1.0/Kings-Landing-Guide.pdf) · [Releases](https://github.com/mbaizhakyp/kings-landing/releases)

## Edit the city

Download [Kings-Landing-Blender.zip](https://github.com/mbaizhakyp/kings-landing/releases/download/v0.1.0/Kings-Landing-Blender.zip) and extract it. Keep both files in the same folder. Tested with Blender 4.5.3.

- Open **King's Landing.blend** for the finished city. One Blender unit represents one metre.
- Open **Kings-Landing-Cameras.blend** for six linked shots with lighting changes and packed stereo audio. The timeline runs for 30 seconds at 24 fps. [Download the full film](https://github.com/mbaizhakyp/kings-landing/releases/download/v1.0.0/Kings-Landing-Walkthrough.mp4) at 2560 × 1152. Additional motion and grading live in the film scripts.

## Build from source

From a clean checkout, use Python 3.10+ to build the site.

```sh
python3 portfolio/setup.py
python3 portfolio/serve.py
```

The first command imports 106 assets from the pinned v0.1.0 release, checks the [original hashes](SHA256SUMS.txt) and reconstructs every streamed geometry byte. It uses the Python standard library. Subsequent builds reuse the media cache. Run `python3 tour/build.py` to package the offline viewer in `build/index.html`.

Visit [localhost on port 8000](http://localhost:8000/). GitHub Pages serves the contents of this build from the root of the `gh-pages` branch. Images load on demand. The 3D viewer streams an 11 MiB overview first. Browsers with WebGPU can rotate this preview while the remaining geometry loads. The complete city and its survey tools use about 62 MiB of compressed geometry in total. Full detail requires WebGL 2. Hardware acceleration is recommended.

See the [renderer benchmarks and visual checks](docs/performance.md) for results and reproduction steps.

### Procedural city

Download [Kings-Landing-Assets.zip](https://github.com/mbaizhakyp/kings-landing/releases/download/v0.1.0/Kings-Landing-Assets.zip) and extract it into the repository root. This supplies textures, skies and prepared Blender libraries under `assets/`. With Blender on your PATH, run in a POSIX shell:

```sh
mkdir -p build
SAVE=build/base.blend blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python craft/main.py
```

The generator lays out 8,442 homes across six wards. Use the released Blender project for the later detailing and lighting passes. Some historical authoring scripts in `craft/` depend on intermediate scenes or raw asset imports. The base build starts at `craft/main.py` and uses the prepared libraries.

See [film workflow](docs/film.md) to inspect camera paths or rebuild the edit.

## Project notes

[Contributing and tests](CONTRIBUTING.md) · [Release history](CHANGELOG.md) · [Roadmap](docs/roadmap.md) · [Launch kit](docs/launch.md)

## License

The original code is [MIT licensed](LICENSE). See [rights and credits](NOTICES.md) for artwork, scene data, media, the fictional setting and CC0 assets.
