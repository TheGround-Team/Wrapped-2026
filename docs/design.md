# The look

What makes the carousel read as one piece. Change content freely; change these only on purpose.

## Canvas and type

- 1080 x 1350 (4:5), 30 fps, 4-9 s a slide. Background `#1b1b1b`, never pure black.
- One typeface: **Archivo** variable. Headlines at width 125% and weight 800-900 with tight tracking (-0.02em);
  counters at 125% / 900 with tabular numbers; sub-lines at 100% / 500 in a dimmer tint of the headline colour.
  The pack title uses the narrow end (62%) for a printed-wrapper feel.
- Text is centred, two lines at most, with a teaser line, a small sub-line, then the payoff.

## Colour

Each slide owns one hue family and its background mode; neighbours never repeat it.

| Slide | Headline / accent | Background (`bg.js` modeA) |
|---|---|---|
| 01 cover | pale mint disc -> yellow `#f7b844`, two-colour sweep | own ring shader, rings build outward arc by arc |
| 02 hero count | white number, lavender captions | heat-map globe (`globe.js`, violet ramp) |
| 03 word count | words step `#e6f6ee` -> `#5fe0dc` -> `#a497f7` -> `#c9ec7a` | 1 corner flames |
| 04 growth | lavender `#a497f7`, count lights from grey | 0 rings from a corner, then centred |
| 05 stat list | coral `#ff8f7c` / `#ffb3a6` | 2 rainbow arcs |
| 06 top five | warm white `#fff3ef`, peach `#f4c9bf` | 1 flames, dimmed under the wall |
| 07 pack | lilac `#b9adff` | 4 purple glow |
| 08-12 cards | per-rank accent (teal, pink, silver, emerald, gold) | 4 purple glow + rank-coloured fog |
| 13 closing | pink `#ffb6cf`, cyan numbers `#9fe6f2` | globe (twin ramp) + 0 rings |
| 14 CTA | lavender on violet washes, white URL pill | CSS radial washes |

The heat-map ramp everywhere: purple -> blue -> lime -> mint. Change the whole palette in one go if a brand needs it
(`bg.js` ramps + the hex values above), never one slide alone.

## Motion vocabulary

- **Text in**: opacity 0 + y 14-18 px + blur 8 px -> sharp, 0.45 s `expo.out`. Sub-line fades 0.5 s later.
- **Text out**: blur 10 px + fade, 0.25 s `power2.in`. No slides, no wipes.
- **Page change** (04): story-style push, old page up, new page from below, 0.3 s `power2.inOut`.
- **Counters**: step through real values; dim grey and blurred until they start, light up as they climb, land with
  a 1.06 punch scale and a background kick.
- **Lists**: rows stagger 0.22-0.28 s, each from y 26 (or x -30) + blur 6 px.
- **Wall** (06): every tile flickers on its own deterministic schedule, then the wall dims and the winner grows out of
  the middle (scale 0.24 -> 1).
- **Pack**: rises with a tilt, wobbles 3 times (crinkles), the tear strip rips off up-right, a soft glow, no rays.
- **Cards**: #5-#2 fly up from below with a -8 deg twist; the gold #1 fades up out of black with sparkles. Pointer-
  driven foil + glare, flip at 3.0-3.8 s, radar draws in after the flip.
- **Swipe hint**: a small pill bottom-right ("Swipe" + three chevrons lighting in turn), in at 0.6 s, once per item.

## Determinism

Renders must be repeatable: no `Math.random()` or `Date.now()`. Pseudo-random spots use a sine hash
(`h(n) = fract(sin(n * 127.1 + 311.7) * 43758.5453)`). Every canvas draws from the timeline time (`hf-seek`).
