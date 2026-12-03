# Sound credits

| File | Source | Licence |
|---|---|---|
| `crinkle.mp3` | "candy wrapper crinkle F.wav" by volivieri, https://freesound.org/people/volivieri/sounds/37171 | **CC BY 4.0: credit it in the post caption** |
| `rip.mp3` | "tearing paper4.wav" by keweldog, https://freesound.org/people/keweldog/sounds/181773 | CC0 |
| `cardflip.mp3` | "cardsound32562" by memes_hodachy, https://freesound.org/people/memes_hodachy/sounds/554208 | CC0 |
| `lid.mp3` | "Box open" by LeonsFlashlight, https://freesound.org/people/LeonsFlashlight/sounds/135014 | CC0 |
| `clock.mp3` (source of `tick.wav`, one 70 ms tick, high-passed at 900 Hz) | "Clock ticking" by olver, https://freesound.org/people/olver/sounds/130388 | CC0 |
| `bounce.wav` (one bounce cut from) | "Basketball Bounce" by vhschool2019, https://freesound.org/people/vhschool2019/sounds/716925 | CC0 |
| `tennis-hit.mp3` (really a ping pong hit) | "Ping pong ball hit" by michorvath, https://freesound.org/people/michorvath/sounds/269718 | CC0 |
| `camera-shutter.mp3` | "Camera Shutter" by roachpowder, https://freesound.org/people/roachpowder/sounds/170229 | CC0 |
| `click-soft`, `impact-bass-1` (not in this repo) | HyperFrames bundled SFX, from Pixabay | Pixabay Content License: free to use in your video, not to redistribute as files, so `sfx-mix.py` copies them from your HyperFrames install on first use |

All found through Openverse (https://openverse.org) with `npx hyperframes media-use resolve --type sfx --intent "<plain words>" --json`
(slow, 30-60 s a query; check `source` in the result, it falls back to the bundled library when nothing matches).
Cut a single hit out of a multi-hit recording with ffmpeg (`-ss`, `-t`, `afade`) before using it.
