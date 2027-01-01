#!/bin/sh
# Run with the finished 2560x1152 film and the graded bay shot.
set -eu
master=${1:-build/Kings-Landing-Walkthrough.mp4}
bay=${2:-film/stage/bay.mp4}
ffmpeg -v error -nostdin -y -i "$master" -map 0:v:0 -map 0:a:0 \
  -vf scale=1920:864:flags=lanczos -pix_fmt yuv420p -c:v libx264 -threads 3 \
  -preset slow -crf 16 -g 48 -c:a copy -movflags +faststart -map_metadata -1 portfolio/film.mp4
# Hold the landing page on the last fully exposed frame before the film fade.
ffmpeg -v error -nostdin -y -i "$bay" -an -frames:v 120 -vf scale=1920:864:flags=lanczos \
  -c:v libx264 -pix_fmt yuv420p -threads 3 -preset slow -crf 18 -movflags +faststart -map_metadata -1 portfolio/harbor.mp4
mkdir -p build
ffmpeg -v error -nostdin -y -ss 2.8 -i "$bay" -frames:v 1 build/dusk.png
cwebp -quiet -q 91 build/dusk.png -o portfolio/art/dusk.webp
