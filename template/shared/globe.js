// Heat-mapped orthographic globe on a 2D canvas (needs d3-array, d3-geo, topojson-client, land-50m).
// Land is blurred into a soft field and mapped through a colour ramp, like the Wrapped globes.
(function () {
  const RAMPS = {
    violet: [[0, [27, 27, 27]], [.14, [48, 36, 130]], [.30, [104, 84, 240]], [.44, [84, 120, 250]], [.56, [70, 150, 95]], [.70, [140, 178, 40]], [.86, [186, 236, 196]], [1, [236, 252, 236]]],
    // pink / lavender / cyan, as on the "you have a twin" globe
    twin: [[0, [27, 27, 27]], [.16, [70, 40, 110]], [.34, [214, 92, 150]], [.5, [246, 140, 150]], [.64, [170, 150, 250]], [.8, [110, 220, 240]], [.92, [200, 250, 250]], [1, [245, 255, 255]]],
  };
  function lut(stops) {
    const L = new Uint8ClampedArray(256 * 3);
    for (let i = 0; i < 256; i++) {
      const t = i / 255; let c = stops[stops.length - 1][1];
      for (let j = 1; j < stops.length; j++) if (t <= stops[j][0]) {
        const [t0, c0] = stops[j - 1], [t1, c1] = stops[j]; const k = (t - t0) / (t1 - t0), s = k * k * (3 - 2 * k);
        c = [c0[0] + (c1[0] - c0[0]) * s, c0[1] + (c1[1] - c0[1]) * s, c0[2] + (c1[2] - c0[2]) * s]; break;
      }
      L[i * 3] = c[0]; L[i * 3 + 1] = c[1]; L[i * 3 + 2] = c[2];
    }
    return L;
  }
  function create(canvas, opt) {
    const GS = canvas.width, GC = GS / 2;
    const gx = canvas.getContext("2d", { willReadFrequently: true });
    const off = document.createElement("canvas"); off.width = GS; off.height = GS;
    const ox = off.getContext("2d", { willReadFrequently: true });
    const land = topojson.feature(LAND, LAND.objects.land);
    const proj = d3.geoOrthographic().translate([GC, GC]).clipAngle(90).precision(0.4);
    const path = d3.geoPath(proj, ox);
    const L = lut(RAMPS[(opt && opt.ramp) || "violet"]);
    const landMul = (opt && opt.landMul) || 0.7;
    const noise = (opt && opt.noise) || 0;
    return {
      proj,
      draw({ lon, lat, R, blur = 9, rim = 0.3, pin = 0, pinPulse = 0, pinAt = [114.17, 22.3], disc = true }) {
        proj.scale(R).rotate([-lon, -lat, 0]);
        ox.setTransform(1, 0, 0, 1, 0, 0);
        ox.filter = "none"; ox.clearRect(0, 0, GS, GS);
        ox.filter = `blur(${blur}px)`; ox.fillStyle = "#fff"; ox.beginPath(); path(land); ox.fill();
        const src = ox.getImageData(0, 0, GS, GS).data;
        const img = gx.createImageData(GS, GS), out = img.data;
        for (let y = 0, i = 0; y < GS; y++) for (let x = 0; x < GS; x++, i += 4) {
          const dx = (x - GC) / R, dy = (y - GC) / R, r2 = dx * dx + dy * dy;
          if (r2 >= 1) continue;
          const sh = 0.55 + 0.45 * Math.sqrt(1 - r2);
          let a = src[i + 3] / 255;
          if (noise > 0 && a > 0.02) a *= 1 - noise * (0.5 + 0.5 * Math.sin(x * 0.045 + Math.sin(y * 0.03) * 2.2) * Math.cos(y * 0.04 - x * 0.012));
          const v = Math.min(255, Math.round(a * landMul * 255));
          out[i] = L[v * 3] * sh; out[i + 1] = L[v * 3 + 1] * sh; out[i + 2] = L[v * 3 + 2] * sh;
          out[i + 3] = disc ? 255 : Math.round(Math.min(1, a * 3) * 255);
        }
        gx.putImageData(img, 0, 0);
        if (rim > 0) {
          const g = gx.createRadialGradient(GC, GC, R * 0.82, GC, GC, R);
          g.addColorStop(0, "rgba(104,84,240,0)"); g.addColorStop(1, `rgba(104,84,240,${rim})`);
          gx.fillStyle = g; gx.beginPath(); gx.arc(GC, GC, R, 0, Math.PI * 2); gx.fill();
        }
        const pt = proj(pinAt);
        if (pin > 0 && pt) {
          const r = 26 * (1 + 0.35 * pinPulse);
          const g = gx.createRadialGradient(pt[0], pt[1], 0, pt[0], pt[1], r);
          g.addColorStop(0, `rgba(240,255,190,${0.95 * pin})`); g.addColorStop(0.35, `rgba(190,240,90,${0.55 * pin})`); g.addColorStop(1, "rgba(190,240,90,0)");
          gx.fillStyle = g; gx.beginPath(); gx.arc(pt[0], pt[1], r, 0, Math.PI * 2); gx.fill();
        }
      },
    };
  }
  window.Globe = { create };
})();
