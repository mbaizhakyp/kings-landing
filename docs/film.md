# Camera and film workflow

The linked camera project is ready to scrub in Blender 4.5.3. Unpack the Blender release ZIP in the repository root to create `project/`. Keep the camera file beside the city file. The timeline covers 720 frames at 24 fps.

| Shot | Frames | Key |
| --- | ---: | --- |
| Quarterdeck | 1–120 | deck |
| Fountain court | 121–225 | garden |
| Hanging linen | 226–345 | linen |
| Sept steps | 346–465 | stairs |
| Over the Great Sept | 466–585 | bells |
| Blackwater Bay | 586–720 | bay |

## Check the paths

Run `python3 tests/check.py` from the repository root. For route and actor diagnostics run `python3 film/checkroutes.py` with NumPy installed. Neither command renders any frames.

## Rebuild the editable timeline

Run the extraction once to recover the original stereo mix from the released camera project. The extractor refuses to overwrite an existing mix. The second command writes `project/Camera-edit.blend`.

```sh
blender --background --disable-autoexec project/Kings-Landing-Cameras.blend --python-exit-code 1 --python film/extract_mix.py
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python film/reel.py
```

## Render a take

The production scripts load the finished city directly and apply shot-specific animation. This example renders one frame with a depth pass. Cycles defaults to CPU. Set `KL_DEVICE` to a supported backend such as `METAL` or `OPTIX` to request a GPU.

```sh
blender --background --disable-autoexec "project/King's Landing.blend" --python-exit-code 1 --python film/shoot.py -- deck deck 2560 10 1:1
```

The arguments are shot key, output folder under `film/cuts/`, width, samples and inclusive frame range. Use `all` in place of `1:1` for the whole shot. Rendering all six takes requires significant time and storage.

## Finish a complete sequence

This is the production recipe for a full render. The [finished film](https://mbaizhakyp.github.io/kings-landing/#film) runs for exactly 30 seconds. Before assembling, render each shot with its key as both shot and folder, at width 2560, and extract the mix as above.

The included build helper targets macOS with Apple Clang and Homebrew libomp and libpng. The Python commands require NumPy, FFmpeg with libx264, and ffprobe.

```sh
film/buildfinish
python3 film/master.py deck garden linen stairs bells bay
python3 film/master.py assemble
python3 film/qc.py film/stage/master.mp4 whole
```

## Web deliverables

After assembly, run `portfolio/video.sh film/stage/master.mp4 film/stage/bay.mp4` from the repository root. This uses FFmpeg and cwebp. The site streams a 1920 × 864 H.264 copy with stereo AAC and an optional silent five-second opening. The opening stops just before the final fade. The film itself uses straight cuts. Run `python3 tests/check_film.py` to decode both web videos.
