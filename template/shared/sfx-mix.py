# Lay sound effects on each slide render. The silent render is kept in renders/.silent/NN.mp4,
# the finished file (video + SFX) overwrites renders/NN.mp4. Run from the project root after every re-render:
#   python shared/sfx-mix.py [slide ...]
#
# A cue is (sound, hit_time, volume): the sound's ARRIVAL (first moment within 6 dB of its loudest point, measured
# automatically and cached in sfx/.onsets.json) lands on hit_time. Override in PEAK for a sound that builds to a climax.
#
# House style (learned the hard way on the first recap, keep it unless the client asks otherwise):
#   - Less is more. Keep: number ticks while a counter runs, soft clicks, PHYSICAL sounds (wrapper crinkle, rip,
#     card flip, box lid, a ball bounce, a ping pong hit, a camera shutter) and ONE bass hit where a count lands.
#   - No "bling" (sparkle, shimmer, chime, ping), no swooshes/whooshes, no bubble pops, no whistles, no crowd cheers,
#     no sci-fi drones or charge-ups. All of these were tried and rejected.
#   - One fixed master gain for every slide (no per-slide loudness matching: it pumps a lone click up to a bang).
#   - Every slide still carries an audio track (silence if it has no cues) so IG treats them alike.
import json, os, shutil, subprocess, sys

SFX = "sfx"
PEAK = {"tick": .01}            # manual overrides; everything else is measured (see onset())
MASTER_DB = 0.0

def ticks(times, vol=.4):
    return [("tick", t, vol) for t in times]

def eased_ticks(t0, t1, v0, v1, power, step):
    """A tick every time an eased counter (GSAP power-out from v0 to v1 over t0..t1) passes another multiple of `step`.
    Match `power` to the counter's ease (power2.out = 3, expo-ish = 2.4-2.6)."""
    out, last, n = [], v0, 600
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        v = v0 + (v1 - v0) * (1 - (1 - i / n) ** power)
        if v - last >= step: out.append(t); last = v
    return out

# ---- the cue sheet: one entry per slide folder name. EXAMPLE values from the first recap; replace with yours. ----
# Read the times off the slide's GSAP timeline (tl.fromTo(..., AT)) or off frames: look at the render with
#   python <real-sfx skill>/scripts/look.py renders/.silent/NN.mp4 --at T --span 2.4 --step 0.15 --out frames.png
CUES = {
    "01-cover": [("click-soft", .12, .6)],                                          # badge outline starts drawing
    "02-hero-count": ticks([1.4 + i * .0875 for i in range(13)], .45) + [("impact-bass-1", 2.45, .55)],  # stepped counter + land
    "03-word-count": [("bounce", 2.44, .5), ("bounce", 2.80, .5), ("bounce", 3.45, .55)]               # one bounce per word pop
                     + ticks(eased_ticks(2.25, 5.0, 0, 1288, 2.4, 52), .4) + [("impact-bass-1", 5.0, .55)],   # step ~ total / 25
    "04-growth": [("click-soft", 1.62, .6)] + ticks(eased_ticks(3.6, 5.55, 3, 14, 2.6, 1), .4)       # step 1 for small ranges
                 + [("impact-bass-1", 5.55, .55)],
    "05-stat-list": [("tennis-hit", 2.50 + i * .28, .7) for i in range(5)],       # a rally under the 5 rows (swap for your theme)
    "06-top-five": [("click-soft", 2.2 + i * .09, .5) for i in range(14)] + [("camera-shutter", 3.6, .5)],
    "07-pack": [("crinkle", 2.9, .5), ("crinkle", 3.65, .4), ("crinkle", 4.35, .5), ("rip", 4.7, .8)],
    **{f"{8 + i:02d}-card-{5 - i}": [("cardflip", 3.4, .55)] for i in range(5)},
    "13-closing-stats": ticks([3.6 + i * .08 for i in range(22)], .4),
    "14-cta": [("lid", 4.67, .65)],
}
COUNT_SLIDES = {"02-hero-count", "03-word-count", "04-growth"}   # the only slides allowed a bass hit

def keep(slide, name):
    return not (name.startswith("impact") and slide not in COUNT_SLIDES)

def dur(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout)

def hyperframes_sfx():
    """HyperFrames ships a small Pixabay-licensed SFX library (click-soft, impact-bass-1 ...). Its licence does not allow
    redistributing the raw files, so this repo does not include them: they are copied from your npx cache on first use
    (it exists once render-all.sh has run `npx hyperframes`)."""
    import glob
    roots = [os.path.expanduser("~/.npm/_npx"), os.path.join(os.environ.get("LOCALAPPDATA", ""), "npm-cache", "_npx"),
             os.path.join(os.environ.get("APPDATA", ""), "npm-cache", "_npx")]
    for r in roots:
        hits = glob.glob(os.path.join(r, "*", "node_modules", "hyperframes", "dist", "skills", "media-use", "audio", "assets", "sfx"))
        if hits: return hits[0]

def src(name):
    for ext in (".mp3", ".wav"):
        p = os.path.join(SFX, name + ext)
        if os.path.exists(p): return p
    lib = hyperframes_sfx()
    if lib and os.path.exists(os.path.join(lib, name + ".mp3")):
        shutil.copy(os.path.join(lib, name + ".mp3"), os.path.join(SFX, name + ".mp3")); return os.path.join(SFX, name + ".mp3")
    raise FileNotFoundError(f"{name} not in {SFX}/ (nor in the HyperFrames bundled library: run `npx hyperframes@0.8.133 --version` once)")

_cache = None
def onset(name):
    """Seconds into the file where the sound arrives (first 5 ms window within 6 dB of the peak)."""
    global _cache
    if name in PEAK: return PEAK[name]
    cp = os.path.join(SFX, ".onsets.json")
    if _cache is None: _cache = json.load(open(cp)) if os.path.exists(cp) else {}
    if name not in _cache:
        import numpy as np
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src(name), "-ac", "1", "-ar", "48000", "-f", "f32le", "-"],
                             capture_output=True).stdout
        a = np.abs(np.frombuffer(raw, np.float32)); w = 240
        e = np.array([a[i:i + w].max() for i in range(0, len(a) - w, w)])
        db = 20 * np.log10(e + 1e-9)
        _cache[name] = round(float(np.where(db > db.max() - 6)[0][0] * w / 48000), 3)
        json.dump(_cache, open(cp, "w"), indent=1)
    return _cache[name]

def build_tick():
    p = os.path.join(SFX, "tick.wav")
    if not os.path.exists(p):   # one tick cut from the clock recording, high-passed so it reads on phone speakers
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(SFX, "clock.mp3"), "-t", "0.07",
                        "-af", "afade=t=out:st=0.05:d=0.02,highpass=f=900", p], check=True)

def mix(slide):
    out = f"renders/{slide}.mp4"; silent = f"renders/.silent/{slide}.mp4"
    os.makedirs("renders/.silent", exist_ok=True)
    has_audio = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", out],
                               capture_output=True, text=True).stdout.strip()
    if not has_audio or not os.path.exists(silent): shutil.copy(out, silent)   # fresh render: keep it as the new silent master
    D = dur(silent); cues = [c for c in CUES.get(slide, []) if keep(slide, c[0])]
    if not cues:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-t", f"{D:.3f}", "-movflags", "+faststart", out], check=True)
        print("ok", slide, "silent"); return
    args = ["ffmpeg", "-y", "-v", "error", "-i", silent]; chains = []
    for k, (name, hit, vol) in enumerate(cues):
        args += ["-i", src(name)]
        start = hit - onset(name)
        trim = f"atrim=start={-start:.3f}," if start < 0 else ""
        delay = max(0, start) * 1000
        chains.append(f"[{k + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,{trim}asetpts=PTS-STARTPTS,"
                      f"volume={vol},adelay={delay:.0f}|{delay:.0f}[s{k}]")
    fc = ";".join(chains) + ";" + "".join(f"[s{k}]" for k in range(len(cues))) + \
         f"amix=inputs={len(cues)}:normalize=0:dropout_transition=0,volume={MASTER_DB}dB,alimiter=limit=0.89," \
         f"afade=t=out:st={D - 0.25:.2f}:d=0.25,apad[a]"
    args += ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{D:.3f}",
             "-movflags", "+faststart", out]
    subprocess.run(args, check=True)
    print("ok", slide, len(cues), "cues")

if __name__ == "__main__":
    build_tick()
    slides = sys.argv[1:] or sorted(f[:-4] for f in os.listdir("renders") if f.endswith(".mp4") and f[:2].isdigit())
    for s in slides: mix(s)
