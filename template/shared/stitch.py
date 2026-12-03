# Stitch the per-slide renders into the posted carousel items.
# Video comes from renders/.nohint/ (clean masters; falls back to .silent), sound from each slide's mixed renders/NN.mp4.
# Parts are joined with hard cuts; the swipe hint is burned once per item (never on the last item).
# Output: renders/final/NN-name.mp4, plus clean no-hint copies of STORIES items in renders/final/for-stories/.
# Run from the project root after sfx-mix (and swipe-hint, which also fills renders/.nohint): python shared/stitch.py
#
# Carousel shape that worked (first recap, 10 items): hook + first numbers in ONE item, then 2-3 slides per item for
# the stats, the reveal (pack) on its own, ONE item per featured card (so each featured community can share its own
# card), and the website stats + CTA together at the end. 13 separate swipes was judged "a lot".
import importlib.util, os, subprocess

spec = importlib.util.spec_from_file_location("hint", "shared/swipe-hint.py"); hint = importlib.util.module_from_spec(spec); spec.loader.exec_module(hint)

# Pace: each slide is a list of (start, end, speed) segments, applied whenever the slide appears in an item.
# Cut still END holds to ~0.8s after the last thing lands; speed still TITLE-CARD holds up 1.6-2x (the background just
# moves faster, the title still gets ~1s to read) instead of jump-cutting them; play the action itself at 1x.
# Find the holds with: python shared/motion.py <slide> ...   Slides not listed play whole.
PACE = {   # measured on the first recap; re-check yours with motion.py if you change timings
    "02-hero-count":    [(0, 3.9, 1)],
    "03-word-count":    [(0, .6, 1), (.6, 1.9, 1.6), (1.9, 5.8, 1)],
    "04-growth":        [(0, .7, 1), (.7, 3.2, 2.0), (3.2, 6.3, 1)],
    "05-stat-list":     [(0, .6, 1), (.6, 1.9, 1.6), (1.9, 5.0, 1)],
    "06-top-five":      [(0, .6, 1), (.6, 1.85, 1.6), (1.85, 6.6, 1)],
    "07-pack":          [(0, .6, 1), (.6, 1.9, 1.6), (1.9, 6.5, 1)],
    "13-closing-stats": [(0, 5.9, 1)],
    "14-cta":           [(0, .6, 1), (.6, 2.35, 1.8), (2.35, 8.7, 1)],
}
ITEMS = [   # the fixed 10-item carousel: (output name, [(slide folder, None), ...])
    ("01-hook",          [("01-cover", None), ("02-hero-count", None), ("03-word-count", None)]),
    ("02-growth-stats",  [("04-growth", None), ("05-stat-list", None)]),
    ("03-top-five",      [("06-top-five", None)]),
    ("04-pack-opening",  [("07-pack", None)]),
    ("05-card-5",        [("08-card-5", None)]),
    ("06-card-4",        [("09-card-4", None)]),
    ("07-card-3",        [("10-card-3", None)]),
    ("08-card-2",        [("11-card-2", None)]),
    ("09-card-1",        [("12-card-1", None)]),
    ("10-closing-cta",   [("13-closing-stats", None), ("14-cta", None)]),
]
STORIES = ["05-card-5", "06-card-4", "07-card-3", "08-card-2", "09-card-1"]   # clean no-hint copies for the featured to post on Stories
LAST = ITEMS[-1][0]

def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)

def build(name, parts, outdir="renders/final", hint_on=True):
    os.makedirs(outdir, exist_ok=True)
    args, chains, k, inputs = ["ffmpeg", "-y", "-v", "error"], [], 0, 0
    for s, _ in parts:
        v = f"renders/.nohint/{s}.mp4" if os.path.exists(f"renders/.nohint/{s}.mp4") else f"renders/.silent/{s}.mp4"
        segs = PACE.get(s)
        segs = segs or [(0, dur(v), 1)]
        args += ["-i", v, "-i", f"renders/{s}.mp4"]; vi, ai = inputs, inputs + 1; inputs += 2
        chains.append(f"[{vi}:v]split={len(segs)}" + "".join(f"[vs{k + j}]" for j in range(len(segs))))
        chains.append(f"[{ai}:a]asplit={len(segs)}" + "".join(f"[as{k + j}]" for j in range(len(segs))))
        for j, (t0, t1, sp) in enumerate(segs):
            d = (t1 - t0) / sp
            chains.append(f"[vs{k}]trim={t0}:{t1},setpts=(PTS-STARTPTS)/{sp},fps=30,format=yuv420p[v{k}]")
            tempo = f",atempo={sp}" if sp != 1 else ""
            chains.append(f"[as{k}]atrim={t0}:{t1},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo{tempo},"
                          f"afade=t=in:d=0.01,afade=t=out:st={max(0, d - 0.02):.3f}:d=0.02[a{k}]")
            k += 1
    n = k
    chains.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]")
    vout = "[vc]"
    if hint_on and name != LAST:
        x = 1080 - hint.MARGIN_R - hint.W - PAD; y = 1350 - hint.MARGIN_B - hint.H - PAD
        args += ["-framerate", str(hint.FPS), "-stream_loop", "-1", "-i", f"{hint.OUT}/f%03d.png"]
        chains.append(f"[{inputs}:v]format=rgba,fade=t=in:st={hint.FADE_IN_AT}:d={hint.FADE_LEN}:alpha=1[h];"
                      f"[vc][h]overlay={x}:{y}:shortest=1:format=auto,format=yuv420p[vh]")
        vout = "[vh]"
    out = f"{outdir}/{name}.mp4"
    args += ["-filter_complex", ";".join(chains), "-map", vout, "-map", "[ac]", "-c:v", "libx264", "-crf", "18", "-preset", "slow",
             "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    subprocess.run(args, check=True)
    print("ok", out, f"{dur(out):.2f}s")

if __name__ == "__main__":
    _, PAD = hint.frames()
    os.makedirs("renders/final", exist_ok=True)
    for f in os.listdir("renders/final"):   # old numbering goes (files only; the stories folder is rebuilt below)
        if os.path.isfile(os.path.join("renders/final", f)): os.remove(os.path.join("renders/final", f))
    for name, parts in ITEMS: build(name, parts)
    # clean copies (no swipe pill) for featured communities to post on their own Stories
    for name, parts in ITEMS:
        if name in STORIES: build(name[3:], parts, "renders/final/for-stories", hint_on=False)
