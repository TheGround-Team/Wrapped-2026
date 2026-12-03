# References and sources

Everything the showcase carousel was built with, and where it came from.

## Rendering and motion

| What | Used for | Source | Licence |
|---|---|---|---|
| HyperFrames 0.8.133 | Each slide is an HTML composition rendered frame by frame to MP4 (1080x1350, 30 fps) | https://github.com/heygen-com/hyperframes, docs https://hyperframes.heygen.com/llms.txt | Apache-2.0 |
| GSAP 3.14 | The paused timeline every slide registers in `window.__timelines["main"]` | https://gsap.com (loaded from jsDelivr) | GSAP standard licence, free incl. commercial |
| WebGL (hand-written shaders) | `bg.js` heat-map rings, flames, rainbow arcs, streaks, card glow; the cover ring builder | this repo | MIT |
| d3-geo 3.1, d3-array 3.2 | Orthographic globe projection (`globe.js`) | https://d3js.org | ISC |
| topojson-client 3.1 | Decoding the land shapes | https://github.com/topojson/topojson-client | ISC |
| world-atlas `land-50m` | Land outlines for the globe heat field | https://github.com/topojson/world-atlas (Natural Earth data, public domain) | ISC |
| Blender 5.x (EEVEE) | Optional 3D booster pack and CTA box, rendered to transparent PNG sequences | https://www.blender.org | GPL (the scripts here are MIT; renders are yours) |
| Blender's bundled studio HDRI | Reflections on the foil pack | ships with Blender (`datafiles/studiolights/world`) | part of Blender |
| FFmpeg / ffprobe | Encoding, compositing the Blender layer, sound mixing, stitching, speed ramps | https://ffmpeg.org | LGPL/GPL |
| Google Chrome (headless) | HyperFrames' browser when the bundled one fails; renders the pack artwork | https://www.google.com/chrome | |
| Python 3 + NumPy + Pillow | Sound mixing, onset measuring, motion maps, swipe-hint frames, placeholders | https://numpy.org, https://python-pillow.org | BSD / HPND |
| Real-ESRGAN | Upscaling small logos for the cards | https://github.com/xinntao/Real-ESRGAN | BSD-3-Clause |

## Type

| What | Source | Licence |
|---|---|---|
| Archivo (variable: weight 100-900, width 62-125) | https://github.com/Omnibus-Type/Archivo | SIL OFL 1.1 (`template/assets/fonts/OFL.txt`) |

## Sound

Every sound is a real recording; per-file credits in `template/sfx/CREDITS.md`. Sources: Freesound
(https://freesound.org) via Openverse (https://openverse.org), and the HyperFrames bundled library (Pixabay licence,
fetched from your install, not redistributed). Only `crinkle.mp3` (CC BY 4.0, volivieri) needs a credit in the post.

## Agent skills used along the way

| Skill | Used for | Source |
|---|---|---|
| hyperframes (+ core, cli, media-use) | Composition rules, render, finding sounds | ships with HyperFrames (`npx hyperframes skills update`) |
| real-sfx | Frame strips with time stamps (`look.py`) to place sounds on the exact frame | https://github.com/Clipwing/skills |
| A humaniser skill (li-human) | Stripping em dashes and stock phrasing from captions | private; any humaniser works |

## Design references

- **The streaming-app year recap format** (the late-year "your year in music" stories): the inspiration for the
  pacing, the dark background with glowing gradients, the teaser-then-payoff beats and the share-your-card idea.
  Nothing of it is copied: no logo, font, colours, names or assets. Keep it that way.
- **Trading card packs** (holo foil wrappers, crimped ends, tear strip) and **holographic sports/collector cards**
  (rank colours, radar on the back, a gold #1): the pack and card designs.
- Motion-design skill collections read while working out the motion vocabulary:
  - https://github.com/bangtutorial/bang-motion
  - https://github.com/Vincentwei1021/video-shotcraft
  - https://github.com/iart-ai/motion-design-skills, https://github.com/iart-ai/kinetic-typography-skills,
    https://github.com/iart-ai/data-animation-skills

## Showcase

`showcase/` holds preview renders of the first real use: The Ground's 2026 community recap (Hong Kong). Its logos,
photos, names and numbers belong to The Ground and the featured communities, are shown with The Ground's permission as an
example only, and are not covered by this repo's MIT licence.
