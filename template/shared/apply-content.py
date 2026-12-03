# Pour recap.json into the 14 slide folders. Run from the project root after every content change:
#   python shared/apply-content.py
# It (1) writes shared/recap.js (window.RECAP) and refreshes every slide's assets, (2) makes a labelled placeholder
# for every image recap.json points at that is not in assets/img yet, (3) renders the booster-pack artwork
# (build/pack/print.png for Blender, assets/img/pack-print.png for the 2D pack) with headless Chrome, and
# (4) writes the five card slides 08-card-5 .. 12-card-1 from shared/card-slide.html.
import json, os, re, shutil, subprocess, sys

R = json.load(open("recap.json", encoding="utf-8"))

# ---- 1. content -> shared/recap.js ----
open("shared/recap.js", "w", encoding="utf-8").write("window.RECAP = " + json.dumps(R, ensure_ascii=False, indent=1) + ";\n")

# ---- 2. placeholders for missing images ----
def images(o):
    if isinstance(o, dict):
        for v in o.values(): yield from images(v)
    elif isinstance(o, list):
        for v in o: yield from images(v)
    elif isinstance(o, str) and o.startswith("assets/img/"):
        yield o

def placeholder(path):
    from PIL import Image, ImageDraw, ImageFont
    name = os.path.splitext(os.path.basename(path))[0]
    h = sum(map(ord, name)) % 360
    def hsv(hh, s, v):
        import colorsys
        return tuple(int(c * 255) for c in colorsys.hsv_to_rgb(hh / 360 % 1, s, v))
    cutout = path.endswith(".png") and not re.match(r"(logo|club)", name)   # props / hero object: shapes on transparency
    W, H = (900, 900) if path.endswith(".png") else (800, 1000)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0) if cutout else hsv(h, .55, .35) + (255,))
    d = ImageDraw.Draw(im)
    if cutout:
        d.rounded_rectangle((W * .12, H * .2, W * .88, H * .8), radius=80, fill=hsv(h, .5, .9) + (255,))
        d.ellipse((W * .3, H * .32, W * .7, H * .68), fill=hsv(h + 40, .6, .75) + (255,))
    else:
        for i in range(12):
            d.ellipse((-W * .3 + i * 40, H * .4 - i * 30, W * .9 + i * 40, H * 1.6 - i * 30), outline=hsv(h + i * 9, .6, .55 + i * .03) + (255,), width=14)
    try: f = ImageFont.truetype("assets/fonts/Archivo.ttf", 64)
    except OSError: f = ImageFont.load_default()
    d.text((W / 2, H - 90 if not cutout else H / 2), name, font=f, fill=(255, 255, 255, 230), anchor="mm")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.convert("RGB").save(path, quality=88) if path.endswith((".jpg", ".jpeg")) else im.save(path)

made = []
for rel in sorted(set(images(R))):
    p = rel   # project assets/img/... (mkslide copies them into each slide)
    if not os.path.exists(p): placeholder(p); made.append(p)
if made: print("placeholders:", ", ".join(made))

# ---- 3. pack artwork ----
def chrome():
    for p in (os.environ.get("CHROME_PATH"), os.environ.get("HYPERFRAMES_BROWSER_PATH"),
              r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"):
        if p and os.path.exists(p): return p
    return shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser") or shutil.which("chrome")

P = R["pack"]["print"]
os.makedirs("build/pack", exist_ok=True)
html = open("shared/pack-print.html", encoding="utf-8").read()
for k in ("title", "count", "side", "foot", "number"): html = html.replace("__" + k.upper() + "__", P.get(k, ""))
open("build/pack/print.html", "w", encoding="utf-8").write(html)
shutil.copy("assets/fonts/Archivo.ttf", "build/pack/Archivo.ttf")
c = chrome()
if c:
    out = os.path.abspath("build/pack/print.png")
    subprocess.run([c, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000",
                    "--window-size=1160,1680", f"--screenshot={out}", "file:///" + os.path.abspath("build/pack/print.html").replace("\\", "/")],
                   capture_output=True, timeout=60)
    from PIL import Image
    Image.open(out).convert("RGBA").resize((580, 840), Image.LANCZOS).save("assets/img/pack-print.png")
    print("pack artwork: build/pack/print.png")
else:
    print("WARN no Chrome found (set CHROME_PATH): pack artwork not rendered")

# ---- 4. slides: refresh assets, write the cards ----
def mkslide(name): subprocess.run(["sh", "shared/mkslide.sh", name], check=True)
for s in sorted(os.listdir("slides")):
    if not s.startswith("_") and os.path.isdir("slides/" + s): mkslide(s)

THEMES = {   # body colour, spine, stacked edges, holo strength, radar colours, fog tint: every rank gets its own
 "black-teal": dict(body="radial-gradient(120% 80% at 30% 18%, #2a2b30 0%, #0d0e11 70%)", spine="linear-gradient(180deg,#d6ff8a 0%,#7ef0d0 50%,#3fb6c9 100%)", stack=["#2f9fb3","#7ef0d0","#d6ff8a"], foil=.24, glitter=4200, radar="#c9ec7a", radarFill="rgba(201,236,122,.28)", fog="#2f9fb3", accent="#9ff0d8"),
 "hot-pink":   dict(body="linear-gradient(175deg,#ff7fc8 0%,#e23d9a 45%,#8e1460 100%)", back="linear-gradient(175deg,#e5489f 0%,#a91c70 55%,#6d0d4a 100%)", spine="linear-gradient(180deg,#ffe0f1 0%,#ffb3dc 50%,#ff86c6 100%)", stack=["#c22a82","#ff86c6","#ffe0f1"], foil=.40, glitter=2400, radar="#ffe0f1", radarFill="rgba(255,224,241,.3)", fog="#e23d9a", accent="#ff9fd4"),
 "silver":     dict(body="linear-gradient(172deg,#f4f6f9 0%,#c9ced6 16%,#9aa2ad 34%,#6c747f 56%,#3d434b 100%)", back="linear-gradient(175deg,#9aa2ad 0%,#5d646e 50%,#33383f 100%)", spine="linear-gradient(180deg,#ffffff 0%,#dfe3e9 45%,#aab2bd 100%)", stack=["#7d8590","#c3c9d1","#eef1f5"], foil=.5, glitter=3000, radar="#ffffff", radarFill="rgba(255,255,255,.25)", fog="#a7b4c6", accent="#dfe6f0"),
 "emerald":    dict(body="linear-gradient(178deg,#6fe0a6 0%,#23a86b 42%,#0c5a3a 100%)", back="linear-gradient(178deg,#2fb877 0%,#137a4d 55%,#0a4a30 100%)", spine="linear-gradient(180deg,#f3ffd6 0%,#c9f5a0 45%,#8fe08c 100%)", stack=["#178a55","#8fe08c","#f3ffd6"], foil=.40, glitter=2400, radar="#e7ffc4", radarFill="rgba(231,255,196,.3)", fog="#23a86b", accent="#9ff0b8"),
 "gold":       dict(body="linear-gradient(176deg,#fff1b8 0%,#f6d36b 14%,#d9a23a 36%,#a66f18 62%,#5c3a08 100%)", back="linear-gradient(176deg,#d9a23a 0%,#9a6512 55%,#553406 100%)", spine="linear-gradient(180deg,#fff6cf 0%,#ffe08a 40%,#f0b94a 100%)", stack=["#c8881f","#f6d36b","#fff1b8"], foil=.55, glitter=3200, radar="#fff1b8", radarFill="rgba(255,241,184,.32)", fog="#d9a23a", accent="#ffd36e"),
}
RANK_THEME = {5: "black-teal", 4: "hot-pink", 3: "silver", 2: "emerald", 1: "gold"}
WORD = {1: "1ST", 2: "2ND", 3: "3RD", 4: "4TH", 5: "5TH"}
C = R["cards"]; T = open("shared/card-slide.html", encoding="utf-8").read()
labels = C.get("statLabels", ["RATING", "JOINS", "EVENTS"])
for card in C["items"]:
    d = dict(card); rank = d["rank"]; folder = f"{13 - rank:02d}-card-{rank}"
    label, sub = d.pop("label"), d.pop("sub")
    th = THEMES[d.pop("theme", RANK_THEME[rank])]; d["theme"] = th
    d.setdefault("rankWord", WORD[rank])
    if "stats" in d: d["stats"] = [[labels[i], v] for i, v in enumerate(d["stats"][:3])]
    for k in ("brand", "rankLabel", "axesNames", "topLabel"):
        if k in C: d.setdefault(k, C[k])
    os.makedirs("slides/" + folder, exist_ok=True); mkslide(folder)
    html = (T.replace("__DATA__", json.dumps(d, ensure_ascii=True)).replace("__GOLD__", "true" if rank == 1 else "false")
             .replace("__LABEL__", label).replace("__SUB__", sub).replace("__ACCENT__", th["accent"]).replace("__FOG__", th["fog"]))
    open(f"slides/{folder}/index.html", "w", encoding="utf-8").write(html)
print("ok:", len([s for s in os.listdir("slides") if not s.startswith("_")]), "slides ready. Next: sh shared/render-all.sh")
