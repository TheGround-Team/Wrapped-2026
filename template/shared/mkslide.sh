#!/bin/sh
# usage: sh shared/mkslide.sh <NN-name>   (run from the project root) - creates a slide folder or refreshes its shared assets
set -e
D="slides/$1"; T="slides/_template"
mkdir -p "$D/assets/js" "$D/assets/fonts" "$D/assets/img"
for f in AGENTS.md CLAUDE.md hyperframes.json package.json; do [ -f "$D/$f" ] || cp "$T/$f" "$D/"; done
[ -f "$D/meta.json" ] || printf '{\n  "id": "%s",\n  "name": "%s"\n}\n' "$1" "$1" > "$D/meta.json"
cp shared/*.js shared/*.css "$D/assets/js/"
cp "$T"/assets/js/*.js "$D/assets/js/"
cp assets/fonts/*.ttf "$D/assets/fonts/"
cp assets/img/* "$D/assets/img/" 2>/dev/null || true
