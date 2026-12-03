#!/bin/sh
# Scaffold a recap-carousel project with all 14 slides.
# usage: sh scripts/new_project.sh <project-dir>
set -e
REPO="$(cd "$(dirname "$0")/.." && pwd)"; DIR="$1"
[ -n "$DIR" ] || { echo "usage: new_project.sh <project-dir>"; exit 1; }
[ -e "$DIR/recap.json" ] && { echo "$DIR already has a recap.json: not overwriting"; exit 1; }
mkdir -p "$DIR"; cp -r "$REPO/template/." "$DIR/"
mkdir -p "$DIR/assets/img" "$DIR/renders" "$DIR/build"
cd "$DIR"
cp recap.example.json recap.json
echo "project ready: $DIR"
echo "next: fill recap.json (the skill interviews you for it), then: python shared/apply-content.py"
