#!/bin/sh
# Slide 14: render the HTML layer, then lay the Blender box-to-shoes sequence over it from 2.75s.
set -e
cd "$(dirname "$0")/.."
sh shared/render-all.sh 14-cta
mv renders/14-cta.mp4 renders/.tmp/14-cta-html.mp4
ffmpeg -y -loglevel error -i renders/.tmp/14-cta-html.mp4 -framerate 30 -start_number 0 -i build/cta/seq/f%04d.png \
  -filter_complex "[1]format=rgba,scale=1150:-1,fade=in:st=0:d=0.25:alpha=1,setpts=PTS+2.75/TB[o];[0][o]overlay=-35:225:eof_action=repeat,format=yuv420p" \
  -t 9 -c:v libx264 -crf 18 -preset slow -movflags +faststart -an renders/14-cta.mp4
echo ok 14-cta
