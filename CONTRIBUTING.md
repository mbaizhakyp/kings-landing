# Contributing

Start with an issue describing the location, camera, browser, operating system and expected behavior. For visual changes, include matching screenshots and the camera link from **Studio → Camera**. Remove private data from logs.

## Local setup

Use Python 3.10 or newer. Run these commands in a clean checkout.

```sh
python3 tests/check.py
python3 portfolio/setup.py
python3 portfolio/serve.py
```

The setup script imports media from the original release once (about 154 MiB), verifies it, builds the site and checks that all streamed geometry reconstructs the original mesh. For an air-gapped build, place the original v0.1.0 viewer at the repository root first. Keep generated output out of source control.

## Browser tests

In another shell, install Playwright and the browser engines. The Chrome checks expect Google Chrome to be installed. For the 3D tests use a machine with hardware acceleration and WebGL 2.

```sh
python3 -m pip install playwright
python3 -m playwright install firefox webkit
python3 tests/browser.py http://127.0.0.1:8000/ --studio --film
python3 tests/browser.py http://127.0.0.1:8000/ --mobile --studio
python3 tests/browser.py http://127.0.0.1:8000/ --fallback
python3 tests/browser.py http://127.0.0.1:8000/ --engine webkit --mobile
python3 tests/browser.py http://127.0.0.1:8000/ --engine firefox
```

Use `--shots build/screens` to save checkpoints. The mobile flag uses a touch-enabled phone viewport. WebKit and Firefox here validate navigation and the gallery. Media codec and GPU behavior vary on real devices. See [performance](docs/performance.md) before changing shaders, streaming or culling.

## Pull requests

Keep changes focused. Include test commands and describe any differences in frame time, download size, visual results or accessibility. Credit assets and document their redistribution rights. Keep the site usable without accounts, tracking scripts or third-party runtime services. Code contributions use the MIT license. [Art and media have separate terms](NOTICES.md).

## Release checks

Run `ci/check.sh` with Python, Node.js, FFmpeg and ffprobe installed. This validates source syntax and camera paths, builds the site, restores the mesh byte for byte and decodes both browser videos. Run the browser suite separately.

[ci/checks.yml](ci/checks.yml) contains a GitHub Actions template for the same checks. It is inactive in this location. A maintainer with workflow write permission can move it to `.github/workflows/checks.yml`. Pages publishes the static output on the separate `gh-pages` branch.
