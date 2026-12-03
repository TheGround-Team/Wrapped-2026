#!/bin/sh
# Slide 07: render the HTML layer (background, copy, glow), then lay the Blender pack sequence over it from 2.0s.
set -e
cd "$(dirname "$0")/.."
sh shared/render-all.sh 07-pack
mv renders/07-pack.mp4 renders/.tmp/07-pack-html.mp4
ffmpeg -y -loglevel error -i renders/.tmp/07-pack-html.mp4 -framerate 30 -start_number 0 -i build/pack/seq/f%04d.png \
  -filter_complex "[1]format=rgba,setpts=PTS+2.0/TB[o];[0][o]overlay=0:0:eof_action=repeat,format=yuv420p" \
  -t 6.5 -c:v libx264 -crf 18 -preset slow -movflags +faststart -an renders/07-pack.mp4
echo ok 07-pack
