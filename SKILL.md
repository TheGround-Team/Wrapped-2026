---
name: recap-carousel
description: Make a 10-item, 4:5 animated Instagram carousel in a "year in numbers" streaming-recap style (dark background, glowing heat-map rings, big count-ups, a flickering image wall that crowns a top 5, a booster pack that tears open, five holographic trading cards, a closing stat globe and a call to action, with real sound effects and a swipe hint). Works for any theme with numbers and a top 5 - a shop's year, a club season, a product launch, a creator's year, a team's milestones. Use when someone asks for a recap / wrap-up / "year in review" / anniversary / top-5 reveal carousel, or wants a post that looks like the showcase in this repo.
---

# recap-carousel

A fixed 10-item carousel (14 animated slides stitched into 10 posts) that walks through a year, a season or any
period like a streaming-app recap. The look, motion, sound and pacing are done; your job is the theme and the
numbers. All text and numbers live in one file, `recap.json`. You (the agent) interview the user to fill it, then the
tools build, sound, pace and stitch the videos.

Showcase of the first real use: `showcase/` (a sports community's 2026 recap). A new theme should come out looking
that polished, just about something else.

**Never copy a streaming brand.** Recreate the feel (pacing, colour, beats), not the assets: no Spotify logo, font,
green, or the word "Wrapped". Go light on the user's own branding too: the numbers are the brand.

## The skeleton (fixed)

| Item | Slides | Beat | recap.json |
|---|---|---|---|
| 1 Hook | 01-cover, 02-hero-count, 03-word-count | Badge + "Buckle up, ___"; the hero number steps through real running totals over a globe; a second count with escalating words (Nice, Not bad, Big year, Woah) | `cover`, `heroCount`, `wordCount` |
| 2 Growth + stats | 04-growth, 05-stat-list | A question card, a push-up page change, a from -> to counter; then "our year in numbers" in 5 rows | `growth`, `statList` |
| 3 Top five | 06-top-five | A flickering wall of images, the winner rises out of it, then the ranked top 5 with thumbnails | `topFive` |
| 4 Pack | 07-pack | "Our top five are sealed inside": a holo foil booster pack rises, crinkles and tears open | `pack` |
| 5-9 Cards | 08-card-5 .. 12-card-1 | One trading card per item, #5 up to a gold #1 with sparkles. Front: name, picture, 3 stats. Flip. Back: a one-line fact, a 5-axis radar, their top pick | `cards` |
| 10 Close | 13-closing-stats, 14-cta | Zoom into a globe pin, 4 counting stats; props, then the next step with a URL pill | `closing`, `cta` |

The card items stand alone on purpose: each featured person/group/product can repost its own card (clean no-hint
copies are written for Stories).

## Step 1. Interview the user (before any build)

Ask in rounds of 3-4 questions (AskUserQuestion when available), propose concrete answers from what you already
know, and write `recap.json` as you go. Do not ask for anything the user already gave. What you need:

1. **Subject and audience.** Who is the post from, who is it for, what period? ("Calendar year or a rolling year
   ending today?") What's the tone: playful (default, the showcase voice) or dry?
2. **The "top five".** What gets ranked? This is the spine: it drives the wall (slide 6), the pack (7) and the five
   cards (8-12). Examples: best-selling products, top members, most-played tracks, busiest venues, best recipes,
   top clients (with permission). The wall wants 20-48 real pictures from the same world; the top 5 want a picture
   each; the cards want a logo or portrait each.
3. **The hero number** (slide 2): the one count the whole year is about, as a series of real running totals (month-end
   values work). Optional map pin for where it happened (lon/lat), or none.
4. **Second count** (slide 3): a total that grew (new members, orders, signups). **Growth** (slide 4): a small
   thing that went from A to B (locations, teams, clubs, products).
5. **Five rows** (slide 5): mix sizes and kinds: a big count, a count, a count, a day or place ("Thursday, our big
   night"), the first date ("4 Jan, where it started").
6. **Cards.** Name the 5 card axes for this theme (5 short nouns, rated 0-10, never money or anything a featured
   party would be embarrassed by), 3 front stats (first is the overall rating), the back's one-line true fact, and the
   "top pick" label (TOP EVENT / TOP PICK / TOP TRACK ...). Ranking: a combined score beats a single metric; see
   `docs/data.md`. Get a yes from every featured party before posting.
7. **Close.** Four online or reach stats (visitors, views, orders, followers) and the CTA: kicker, headline,
   one-line body, URL, and the hero object (a product shot / cutout PNG) plus 5 prop cutouts for the intro.
8. **Sound theme**: slide 5 plays a rally of ball hits under the rows. Swap for something physical from their world
   (keyboard clacks, page turns, cups) or keep it.

Then write every line of on-screen copy in the user's voice: short, a little cheeky, real numbers only, no em
dashes. Each beat is a teaser line + a payoff ("New year, new crew? Let's find out." -> "We grew up a little").
Run a humaniser on it if you have one (e.g. `li-human`), then show the user the copy as a table, slide by slide,
and get a yes before building.

## Step 2. Build

```sh
sh "<this repo>/scripts/new_project.sh" ~/Videos/<name>-recap        # copies template/, recap.example.json -> recap.json
cd ~/Videos/<name>-recap
# write recap.json; drop images in assets/img/ (same names as recap.json)
python shared/apply-content.py       # recap.js into every slide, placeholders for missing images, pack artwork, 5 card slides
sh shared/render-all.sh              # HyperFrames -> renders/NN.mp4 (all slides, or name some)
python shared/sfx-mix.py             # sound on every slide (cue sheet at the top of the file)
python shared/swipe-hint.py          # the "Swipe" pill, bottom right
python shared/stitch.py              # -> renders/final/01-hook.mp4 ... 10-closing-cta.mp4 (+ for-stories/)
```
Placeholders let you render the whole carousel before the real pictures arrive; replace them and re-run from
`apply-content.py`. Look at frames before showing anything (`ffmpeg -ss T -i renders/X.mp4 -frames:v 1 x.png`).

Changing copy length: headlines are sized for ~2 short lines. If a line wraps badly, shorten the copy before
touching CSS. Changing a number's size: counters re-time themselves; check the tick density in `sfx-mix.py`
(`eased_ticks(..., step)` with step ~ total/25).

## Step 3. 3D (optional)

`pack.mode` and `cta.mode` are `"2d"` by default: a CSS foil pack that rises, wobbles and tears; a hero cutout that
rises out of the glow. With Blender 5.x you can swap in the real 3D pack:
```sh
blender -b -P shared/blender/pack.py -- seq build/pack/seq 0 70     # split the range over 2 processes, ~5-8 s/frame
blender -b -P shared/blender/pack.py -- seq build/pack/seq 71 135
# set "pack": {"mode": "blender"} in recap.json, python shared/apply-content.py, then:
sh shared/pack-composite.sh
```
The pack prints `build/pack/print.png` (made by apply-content.py from `pack.print`). `shared/blender/scene.py` is the
showcase's 3D CTA (an iridescent shoebox, shoes pop out): a starting point to model your own object, set
`cta.mode: "blender"` and use `cta-composite.sh`. Never call `read_factory_settings` in a Blender script (it unloads
user extensions); keep the pack's light rays off (`RAYS_ON = False`), they looked cheap.

## Step 4. Sound, pace, stitch

- `sfx-mix.py`: a cue is (sound, hit time, volume); the sound's attack is measured and lands on the hit time. House
  style, learned over four rounds of "too much": ticks while counters run, soft clicks, physical sounds (crinkle,
  rip, card flip, lid, a bounce, a ball hit, a camera shutter) and ONE bass hit where a count lands. No sparkles,
  chimes, swooshes, whistles, crowd cheers, sci-fi pads. Same master gain on every slide. You cannot hear: say
  which slides the user should listen to.
- `motion.py <slides>` shows where a slide is still; `PACE` in `stitch.py` speeds still holds (titles 1.6-2x, end
  holds cut to ~0.8 s after the last thing lands) and plays the action at 1x. Re-check after changing timings.
- `stitch.py` joins slides into the 10 items with hard cuts and burns the hint once per item, never on the last.

## Step 5. Captions and delivery

Write the post caption + one line per item (alt text / Stories text) + a line for the featured five to repost with.
Real numbers, the user's voice, no em dashes, 2-3 hashtags, CC BY credits for any sound that needs one
(`sfx/CREDITS.md`), tag the featured five. Deliver the path of `renders/final/`, the item list with lengths, the
captions file, what to listen to, and open items (permissions, handles).

## Rules that bit us (keep)

- Counters step through REAL values, never an eased fake number; land with a small punch scale + the bass hit.
- WebGL in renders: canvases are driven by `hf-seek` and call `gl.finish()`; a CSS `filter` on a `preserve-3d`
  element breaks backface hiding (filter the parent). `hyperframes check` "sweep_static" on canvas-only motion is a
  false positive.
- If the bundled headless browser fails with an ICU error, `render-all.sh` points HyperFrames at installed Chrome
  (`HYPERFRAMES_BROWSER_PATH`).
- Cards: a different body colour per rank (black-teal, hot pink, silver, emerald, gold #1), not all one colour.
- Never put money, "top earner", or a metric that shames someone on a public card.
- 13 separate swipes was "a lot": keep the 10 items. Stitched items read "faster" after the PACE trims.

More: `docs/design.md` (the look, colours, type, motion vocabulary per slide), `docs/data.md` (sourcing and ranking),
`REFERENCES.md` (every tool, library, sound and reference used).
