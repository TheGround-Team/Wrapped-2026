#!/bin/sh
# Renders each slide folder given (default: all in slides/ except _template) to one Instagram-ready file: renders/NN-name.mp4
# the bundled headless browser can fail with an ICU data error: point HyperFrames at the installed Chrome
: "${HYPERFRAMES_BROWSER_PATH:=C:\Program Files\Google\Chrome\Application\chrome.exe}"; export HYPERFRAMES_BROWSER_PATH
ROOT="$(pwd)"; TMP="$ROOT/renders/.tmp"; mkdir -p "$TMP"
for f in ${@:-$(ls slides | grep -v '^_')}; do
  echo "== $f"
  (cd "slides/$f" && npx hyperframes render -o "$TMP/$f.mp4" >"$TMP/log-$f.txt" 2>&1) || { echo "RENDER FAILED $f"; tail -5 "$TMP/log-$f.txt"; continue; }
  ffmpeg -y -loglevel error -i "$TMP/$f.mp4" -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -movflags +faststart -an "renders/$f.mp4" && rm -f "$TMP/$f.mp4" && echo "ok $f"
done
