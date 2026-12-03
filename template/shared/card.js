// Spotify-style trading card with a pokemon-style hologram. Card.build(host, d) -> controller.
(function () {
  const AXES_DEFAULT = ["Hype", "Squad", "Demand", "Streak", "Vibes"];
  // front outlines (spine on the right); the back uses the mirror image
  const SIL = "M0,110 A110,110 0 0 1 110,0 L578,0 A22,22 0 0 1 600,22 L600,818 A22,22 0 0 1 578,840 L22,840 A22,22 0 0 1 0,818 Z";
  const BODY = "M0,110 A110,110 0 0 1 110,0 L494,0 A22,22 0 0 1 516,22 L516,344 C516,378 536,378 536,408 L536,818 A22,22 0 0 1 514,840 L22,840 A22,22 0 0 1 0,818 Z";
  const SPINE = "M520,22 A22,22 0 0 1 542,0 L578,0 A22,22 0 0 1 600,22 L600,818 A22,22 0 0 1 578,840 L540,840 L540,408 C540,378 520,378 520,344 Z";
  // mirror a path left-right inside the 600px box (arcs flip their sweep flag)
  function mir(p) {
    return p
      .replace(/A([\d.]+),([\d.]+) ([\d.]+) ([01]) ([01]) ([\d.]+),([\d.]+)/g, (m, rx, ry, r, l, s, x, y) => `A${rx},${ry} ${r} ${l} ${1 - s} @${600 - x},${y}`)
      .replace(/([MLC ])(-?[\d.]+),(-?[\d.]+)/g, (m, c, x, y) => `${c}${600 - x},${y}`)
      .replace(/@/g, "");
  }
  const clip = (p) => `clip-path: path('${p}')`;
  const hh = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  function glitter(cv, seed, dense) {
    const g = cv.getContext("2d"); g.clearRect(0, 0, 600, 840);
    for (let i = 0; i < dense; i++) {
      const x = hh(seed + i * 3.1) * 600, y = hh(seed + i * 7.7) * 840, a = Math.pow(hh(seed + i * 1.3), 3);
      g.fillStyle = `rgba(255,255,255,${a.toFixed(3)})`; g.fillRect(x, y, 1.6, 1.6);
    }
  }
  function build(host, d) {
    const th = d.theme;
    const fx = () => `<div class="foil"></div><canvas class="glitter" width="600" height="840"></canvas><div class="glare"></div>`;
    const spine = (back) => `
      <div class="part" style="${clip(back ? mir(SPINE) : SPINE)};background:${th.spine}">
        <div class="spine-in${back ? " bk" : ""}" style="left:${back ? 0 : 520}px">
          <div class="sp-dot"></div>
          <div class="sp-brand">${d.brand || "2026 RECAP"}</div>
          <div class="sp-rank">${d.rankWord} ${d.rankLabel || "TOP COMMUNITY"}</div>
          <div class="sp-num">${String(d.ovr).padStart(3, "0")}</div>
        </div>${fx()}
      </div>`;
    const two = d.name.includes("<br>");
    const stack = [3, 2, 1].map((k) => `<div class="stackl" style="transform:translate(${k * 9}px,${k * 7}px);${clip(SIL)};background:${th.stack[k - 1]}"></div>`).join("");
    host.innerHTML = `${stack}
      <div class="card">
        <div class="face front"><div class="clip" style="${clip(SIL)}">
          <div class="part" style="${clip(BODY)};background:${th.body}">
            <div class="photo"><i style="background-image:url(${d.logo});background-color:${d.logoBg || "#fff"};background-size:${d.logoFit || "cover"}"></i></div>
            <div class="name" style="font-size:${d.fs || 96}px">${d.name}</div>
            <div class="rule" style="bottom:150px"></div>
            <div class="stats">
              ${(d.stats || [["RATING", d.ovr], ["JOINS", d.joins], ["EVENTS", d.events]]).map(([k, v]) => `<div class="stat"><b>${k}</b><span>${v}</span></div>`).join("")}
            </div>${fx()}
          </div>${spine(0)}
        </div></div>
        <div class="face back"><div class="clip" style="${clip(mir(SIL))}">
          <div class="part" style="${clip(mir(BODY))};background:${th.back || th.body}">
            <div class="bk-name" style="font-size:${Math.round((d.fs || 96) * 0.78)}px">${d.name}</div>
            <div class="bk-sig" style="top:${two ? 196 : 130}px">${d.sig}</div>
            <div class="rule" style="left:100px;right:40px;top:${two ? 244 : 178}px"></div>
            <svg class="radar" viewBox="0 0 460 380" style="top:${two ? 262 : 212}px"></svg>
            <div class="bk-top"><i style="background-image:url(${d.topImg})"></i><div><b>${d.topLabel || "TOP EVENT"}</b><span>${d.topName}</span></div></div>
            ${fx()}
          </div>${spine(1)}
        </div></div>
      </div>`;
    host.querySelectorAll("canvas.glitter").forEach((cv, i) => glitter(cv, d.rank * 31 + i * 7, th.glitter || 2600));
    // radar on the back
    const svg = host.querySelector(".radar");
    const C = [222, 196], R = 118, N = 5;
    const pt = (i, r) => { const a = -Math.PI / 2 + (i * 2 * Math.PI) / N; return [C[0] + Math.cos(a) * r, C[1] + Math.sin(a) * r]; };
    let g = "";
    [0.25, 0.5, 0.75, 1].forEach((f) => { g += `<polygon points="${[0, 1, 2, 3, 4].map((i) => pt(i, R * f).join(",")).join(" ")}" fill="none" stroke="rgba(255,255,255,0.3)" stroke-width="1.5"/>`; });
    for (let i = 0; i < N; i++) { const [x, y] = pt(i, R); g += `<line x1="${C[0]}" y1="${C[1]}" x2="${x}" y2="${y}" stroke="rgba(255,255,255,0.3)" stroke-width="1.5"/>`; }
    g += `<polygon class="shape" points="" fill="${th.radarFill}" stroke="${th.radar}" stroke-width="4" stroke-linejoin="round"/>`;
    for (let i = 0; i < N; i++) {
      const [x, y] = pt(i, R + 32);
      const anchor = Math.abs(x - C[0]) < 10 ? "middle" : x > C[0] ? "start" : "end";
      const dy = i === 0 ? -34 : i >= 2 && i <= 3 ? 8 : -6;
      g += `<text x="${x}" y="${y + dy}" text-anchor="${anchor}">${(d.axesNames || AXES_DEFAULT)[i].toUpperCase()}</text>`;
      g += `<text class="v" x="${x}" y="${y + dy + 28}" text-anchor="${anchor}">${d.axes[i]}</text>`;
    }
    svg.innerHTML = g;
    const shape = svg.querySelector(".shape"), vals = svg.querySelectorAll("text.v");
    const card = host.querySelector(".card");
    return {
      card,
      setRadar(k) {
        shape.setAttribute("points", d.axes.map((v, i) => pt(i, (R * v / 10) * k).join(",")).join(" "));
        vals.forEach((el) => (el.style.opacity = String(Math.max(0, Math.min(1, (k - 0.6) / 0.4)))));
      },
      // pointer in 0..100 (% of card) drives foil, glare and tilt; flip 0..1 turns the card over
      setPointer(mx, my, flip) {
        card.style.setProperty("--mx", mx + "%"); card.style.setProperty("--my", my + "%");
        card.style.setProperty("--px", (37 + mx / 4) + "%"); card.style.setProperty("--py", (33 + my / 3) + "%");
        const dist = Math.min(1, Math.hypot(mx - 50, my - 50) / 50);
        card.style.setProperty("--foil", String(th.foil * (0.55 + 0.45 * dist)));
        card.style.setProperty("--mpos", (100 - mx) + "%");
        card.style.setProperty("--glit", String(0.25 + 0.5 * dist));
        const ry = flip * 180 + (mx - 50) * 0.32, rx = -(my - 50) * 0.24;
        card.style.transform = `rotateY(${ry}deg) rotateX(${rx}deg)`;
      },
    };
  }
  window.Card = { build };
})();
