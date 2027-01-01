# King’s Landing

**[Explore King’s Landing in your browser](https://mbaizhakyp.github.io/kings-landing/)** · Gallery, 360° panoramas and a walkable 3D city

[![The city above Blackwater Bay at sunset](docs/sunset.png)](https://mbaizhakyp.github.io/kings-landing/)

Explore King’s Landing before its destruction, from the waterfront to the steps of the Great Sept. This unofficial reconstruction combines a procedural Blender city with a browser viewer that runs online or offline. The street plan and building dimensions are interpretations of screen references, with inferred geometry where the city is unseen.

**[Download the interactive viewer](https://github.com/mbaizhakyp/kings-landing/releases/download/v0.1.0/Explore-Kings-Landing.html)** · [Watch the preview](https://github.com/mbaizhakyp/kings-landing/releases/download/v0.1.0/Kings-Landing-Preview.mp4) · [City plan](docs/city-plan.svg) · [Illustrated guide](https://github.com/mbaizhakyp/kings-landing/releases/download/v0.1.0/Kings-Landing-Guide.pdf)

Save the HTML file and open it in a desktop browser with WebGL 2. All media is embedded. Press **I** for help, **G** to walk, **WASD** to move, and drag to look around. **L** changes the lighting and **R** resets the view.

## Edit the city

Download [Kings-Landing-Blender.zip](https://github.com/mbaizhakyp/kings-landing/releases/download/v0.1.0/Kings-Landing-Blender.zip) and extract it. Keep both files in the same folder. Tested with Blender 4.5.3.

- Open **King's Landing.blend** for the finished city. One Blender unit represents one metre.
- Open **Kings-Landing-Cameras.blend** for six linked shots with lighting changes and packed stereo audio. The timeline runs for 30 seconds at 24 fps. The rendered preview covers the first 16.375 seconds. Additional motion and grading live in the film scripts.

## Build from source

Run commands from the repository root. The [release files](https://github.com/mbaizhakyp/kings-landing/releases/tag/v0.1.0) are separate from GitHub’s source archive. Verify downloaded files with the hashes in [SHA256SUMS.txt](SHA256SUMS.txt).

### Offline viewer

Place the downloaded HTML in the repository root. The first build extracts and verifies 106 media assets. Python 3.9+ is sufficient.

```sh
python3 tour/build.py --from-html Explore-Kings-Landing.html
# After editing the JavaScript, shaders, or styles
python3 tour/build.py
```

Open `build/index.html` locally. The release HTML supplies the media only. The builder reads the application code and catalogues from `tour/`.

### Web viewer

After importing the media as above, build the site and serve it locally.

```sh
python3 tour/build.py --web --output build/site/index.html
python3 -m http.server --directory build/site 8000
```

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

## License

The original code is [MIT licensed](LICENSE). See [rights and credits](NOTICES.md) for artwork, scene data, media, the fictional setting and CC0 assets.
