# Where does a slide actually move? Prints frame-to-frame motion every 0.1 s so you can find still holds
# (title cards that sit, end holds after the last number lands) and write the PACE segments in stitch.py.
# The animated background never goes fully still: read "still" as the slide's own baseline (often 1-2), not 0.
# Run from the project root: python shared/motion.py 03-signups [04-communities ...]
import os, subprocess, sys
import numpy as np

for s in sys.argv[1:]:
    f = next((p for p in (f"renders/.nohint/{s}.mp4", f"renders/.silent/{s}.mp4", f"renders/{s}.mp4") if os.path.exists(p)), None)
    if not f: print(s, "no render"); continue
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", "scale=108:135,fps=10,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 135, 108).astype(float)
    d = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2))
    base = np.percentile(d, 25)
    print(f"{s}  (baseline {base:.1f}; '#' = moving)")
    for i in range(0, len(d), 10):
        row = d[i:i + 10]
        print(f"  {i / 10:4.1f}s " + " ".join(f"{x:4.1f}{'#' if x > base * 1.8 else ' '}" for x in row))
