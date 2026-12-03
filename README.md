# recap-carousel

An agent skill and toolkit for a 10-item, 4:5 animated Instagram carousel in a "year in numbers" style: glowing
heat-map backgrounds, big count-ups, a flickering image wall that crowns a top 5, a booster pack that tears open,
five holographic trading cards, a closing stat globe and a call to action, with real sound effects, a swipe hint,
pacing and captions.

It is theme-agnostic. You bring a subject with numbers and a top 5 (a shop's year, a club's season, a creator's
year, a product's launch); the skill interviews you to write it, and the tools build the videos. The design,
motion, sound and pacing are fixed, so the result looks like the showcase below, about your thing.

![Preview](showcase/preview.gif)

![All 10 items](showcase/contact-sheet.jpg)

Showcase: The Ground's 2026 community recap, Hong Kong ([full preview with sound](showcase/carousel-preview.mp4)).
Its names, photos and numbers belong to The Ground and its communities and are shown as an example only.

## What you get

| Item | Beat |
|---|---|
| 1 | Cover badge, "Buckle up, ___", the hero number stepping through real totals over a globe, a second count with escalating words |
| 2 | Question card, a from -> to growth counter, then "our year in numbers" in five rows |
| 3 | A wall of images flickers, the winner rises out of it, the ranked top 5 |
| 4 | "Our top five are sealed inside": a foil booster pack crinkles and tears open (2D CSS, or 3D with Blender) |
| 5-9 | One trading card each, #5 to a gold #1: front stats, flip, a one-line fact, a 5-axis radar, their top pick |
| 10 | Zoom into a globe pin, four counting stats, then the call to action with a URL |

Each card stands alone so whoever is featured can repost it; clean copies without the swipe hint go to
`renders/final/for-stories/`.

## Install

As a Claude Code skill (the repo root is the skill):

```sh
git clone https://github.com/<you>/recap-carousel ~/.claude/skills/recap-carousel
```

Then ask your agent for "a recap carousel for <your thing>". It reads `SKILL.md`, interviews you, and runs the tools.

Without an agent:

```sh
sh scripts/new_project.sh ~/Videos/my-recap
cd ~/Videos/my-recap
# edit recap.json (start from the bookshop example inside), put pictures in assets/img/
python shared/apply-content.py
sh shared/render-all.sh
python shared/sfx-mix.py && python shared/swipe-hint.py && python shared/stitch.py
# -> renders/final/01-hook.mp4 ... 10-closing-cta.mp4
```

Missing pictures get labelled placeholders, so the whole carousel renders before your real images are ready.

### Requirements

- Node 18+ (`npx hyperframes@0.8.133` is fetched on first render)
- FFmpeg and ffprobe on PATH
- Python 3.9+ with `numpy` and `Pillow`
- Google Chrome (the renderer's browser, and the pack artwork)
- `sh` (macOS / Linux, or Git Bash on Windows)
- Optional: Blender 5.x for the 3D pack and CTA

## Layout

```
SKILL.md                 the agent's instructions: interview, build, sound, pace, captions
docs/design.md           the look: type, colour per slide, motion vocabulary
docs/data.md             sourcing numbers, ranking a fair top 5
REFERENCES.md            every tool, library, sound and reference used
scripts/new_project.sh   scaffold a project
template/
  recap.example.json     all on-screen text and numbers (worked example: a made-up bookshop)
  slides/                14 HyperFrames compositions that read window.RECAP
  shared/                engine (bg.js, globe.js, card.js), apply-content, render, sfx-mix, swipe-hint, motion, stitch, Blender scripts
  sfx/                   the real recordings that survived review (credits inside)
  assets/fonts/          Archivo (OFL)
showcase/                renders of the first real use
```

## Credits and licence

Code: MIT. Font, libraries and sounds keep their own licences (see `REFERENCES.md` and `template/sfx/CREDITS.md`;
one sound is CC BY and needs a credit in your caption). Inspired by the streaming-app year recaps; no assets, logos,
fonts or names from them are used, and your posts shouldn't either.
