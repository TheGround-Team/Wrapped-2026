# Swipe hint: tells people there is more to the carousel.
# A small dark glass pill, bottom-right: "Swipe" + three chevrons that light up left to right in a loop.
# Burned into every slide except the last (14-cta). Clean masters without the hint stay in renders/.nohint/.
# Run from the project root after any re-render: python shared/swipe-hint.py [slide ...]  (it re-runs sfx-mix itself)
import json, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, CYCLE, SS = 30, 1.2, 3                      # frames per second, seconds per chevron wave, supersample
LAV, DIM = (201, 192, 255), (201, 192, 255)      # lavender text, chevron colour (alpha carries the dimming)
FONT = "assets/fonts/Archivo.ttf"
TEXT = (json.load(open("recap.json", encoding="utf-8")).get("meta", {}).get("hint") if os.path.exists("recap.json") else None) or "Swipe"
OUT = "build/swipe"
W, H, MARGIN_R, MARGIN_B = 216, 76, 44, 44       # pill size and margins in output pixels (1080x1350 frame)
FADE_IN_AT, FADE_LEN = 0.6, 0.4
SKIP = set()   # the last slide of the carousel gets no hint: stitch.py skips its last item itself

def font(size, wght=800, wdth=125):
    f = ImageFont.truetype(FONT, size * SS)
    try: f.set_variation_by_axes([wght, wdth])     # axes order in Archivo: Weight, Width
    except Exception: pass
    return f

def frames():
    os.makedirs(OUT, exist_ok=True)
    n = int(round(CYCLE * FPS)); pad = 30
    for k in range(n):
        ph = k / n
        im = Image.new("RGBA", ((W + 2 * pad) * SS, (H + 2 * pad) * SS), (0, 0, 0, 0))
        # soft shadow, then the pill
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle(
            [pad * SS, (pad + 6) * SS, (pad + W) * SS, (pad + H + 6) * SS], radius=H * SS // 2, fill=(0, 0, 0, 120))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14 * SS)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([pad * SS, pad * SS, (pad + W) * SS, (pad + H) * SS], radius=H * SS // 2,
                            fill=(16, 14, 24, 190), outline=(201, 192, 255, 70), width=2 * SS)
        f = font(26)
        d.text(((pad + 30) * SS, (pad + H / 2) * SS), TEXT, font=f, fill=LAV + (255,), anchor="lm")
        # three chevrons; a bright band travels left to right
        x0, cy, s = pad + 136, pad + H / 2, 10
        for i in range(3):
            dist = (ph * 1.6 - i / 3) % 1.6        # 0 when the band is on this chevron
            a = 255 if dist < .25 else 70 if dist > .55 else int(255 - (dist - .25) / .3 * 185)
            x = x0 + i * 17
            d.line([((x) * SS, (cy - s) * SS), ((x + s) * SS, cy * SS), ((x) * SS, (cy + s) * SS)],
                   fill=DIM + (a,), width=int(4.2 * SS), joint="curve")
        im = im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
        im.save(f"{OUT}/f{k:03d}.png")
    return n, pad

def burn(slide, pad):
    src_keep = f"renders/.nohint/{slide}.mp4"; silent = f"renders/.silent/{slide}.mp4"
    os.makedirs("renders/.nohint", exist_ok=True)
    if not os.path.exists(src_keep): shutil.copy(silent, src_keep)   # first run: the silent master has no hint yet
    x = 1080 - MARGIN_R - W - pad; y = 1350 - MARGIN_B - H - pad
    fc = (f"[1:v]format=rgba,fade=t=in:st={FADE_IN_AT}:d={FADE_LEN}:alpha=1[h];"
          f"[0:v][h]overlay={x}:{y}:shortest=1:format=auto,format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src_keep, "-framerate", str(FPS), "-stream_loop", "-1",
                    "-i", f"{OUT}/f%03d.png", "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-crf", "18",
                    "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", silent], check=True)
    subprocess.run([sys.executable, "shared/sfx-mix.py", slide], check=True)

if __name__ == "__main__":
    n, pad = frames()
    slides = sys.argv[1:] or sorted(f[:-4] for f in os.listdir("renders/.silent") if f.endswith(".mp4"))
    for s in slides:
        if s in SKIP: continue
        burn(s, pad); print("hint", s)
