// Shared WebGL background for the year-recap carousel (1080x1350).
// Modes: 0 rings, 1 corner flames, 2 rainbow arcs, 3 violet streaks (bottom), 4 purple card glow.
// Two modes can be cross-faded in one frame: set modeA, modeB and mix (0 = A, 1 = B).
(function () {
  const FS = `
  precision highp float;
  uniform float uModeA, uModeB, uMix, uT, uFrame, uAmp, uDead, uSigma, uCone, uPhase, uCx, uCy, uLift, uRot, uFar;
  const vec2 RES = vec2(1080.0, 1350.0);
  float hash(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
  float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); vec2 u = f*f*(3.0-2.0*f);
    float a = hash(i), b = hash(i+vec2(1,0)), c = hash(i+vec2(0,1)), d = hash(i+vec2(1,1));
    return mix(mix(a,b,u.x), mix(c,d,u.x), u.y); }
  float fbm(vec2 p){ return 0.6*vnoise(p) + 0.3*vnoise(p*2.03+7.1) + 0.1*vnoise(p*4.1+3.3); }
  vec3 seg(float t, float a, float b, vec3 c0, vec3 c1){ return mix(c0, c1, smoothstep(a, b, t)); }
  vec3 rampViolet(float t){
    vec3 c0 = vec3(27.,27.,27.)/255., c1 = vec3(48.,36.,130.)/255., c2 = vec3(104.,84.,240.)/255.,
         c3 = vec3(84.,120.,250.)/255., c4 = vec3(70.,150.,95.)/255., c5 = vec3(140.,178.,40.)/255.,
         c6 = vec3(186.,236.,196.)/255., c7 = vec3(236.,252.,236.)/255.;
    t = clamp(t, 0.0, 1.0);
    if (t < .14) return seg(t,0.,.14,c0,c1); if (t < .30) return seg(t,.14,.30,c1,c2);
    if (t < .44) return seg(t,.30,.44,c2,c3); if (t < .56) return seg(t,.44,.56,c3,c4);
    if (t < .70) return seg(t,.56,.70,c4,c5); if (t < .86) return seg(t,.70,.86,c5,c6);
    return seg(t,.86,1.,c6,c7);
  }
  vec3 rampFire(float t){
    vec3 c0 = vec3(27.,27.,27.)/255., c1 = vec3(80.,22.,34.)/255., c2 = vec3(214.,58.,64.)/255.,
         c3 = vec3(236.,92.,80.)/255., c4 = vec3(70.,178.,96.)/255., c5 = vec3(64.,214.,214.)/255.,
         c6 = vec3(186.,246.,240.)/255., c7 = vec3(240.,255.,252.)/255.;
    t = clamp(t, 0.0, 1.0);
    if (t < .14) return seg(t,0.,.14,c0,c1); if (t < .30) return seg(t,.14,.30,c1,c2);
    if (t < .42) return seg(t,.30,.42,c2,c3); if (t < .56) return seg(t,.42,.56,c3,c4);
    if (t < .72) return seg(t,.56,.72,c4,c5); if (t < .88) return seg(t,.72,.88,c5,c6);
    return seg(t,.88,1.,c6,c7);
  }
  vec3 spectrum(float x){
    // outer edge red -> orange -> yellow -> green -> cyan -> blue -> violet inner edge
    vec3 c0 = vec3(232.,60.,70.)/255., c1 = vec3(246.,140.,60.)/255., c2 = vec3(240.,222.,90.)/255.,
         c3 = vec3(90.,206.,110.)/255., c4 = vec3(70.,214.,226.)/255., c5 = vec3(70.,110.,250.)/255., c6 = vec3(130.,80.,240.)/255.;
    x = clamp(x, 0.0, 1.0);
    if (x < .17) return seg(x,0.,.17,c0,c1); if (x < .33) return seg(x,.17,.33,c1,c2);
    if (x < .5) return seg(x,.33,.5,c2,c3); if (x < .66) return seg(x,.5,.66,c3,c4);
    if (x < .83) return seg(x,.66,.83,c4,c5); return seg(x,.83,1.,c5,c6);
  }
  vec3 bgc(){ return vec3(27.,27.,27.)/255.; }

  vec3 modeRings(vec2 p){
    vec2 C = vec2(uCx, uCy);
    float n = vnoise(p / 230.0 + vec2(uT * 0.25, 0.0)) - 0.5;
    vec2 q = vec2((p.x - C.x) / 1.2, p.y - C.y) + vec2(n * 18.0, n * 14.0);
    // uRot turns the beam: 0 = straight up/down, positive swings the top beam to the left
    float cr = cos(uRot), sr = sin(uRot);
    q = vec2(q.x * cr - q.y * sr, q.x * sr + q.y * cr);
    float d = length(q);
    float ang = atan(abs(q.x), abs(q.y));
    float spacing = 88.0;
    float k = (d - uDead) / spacing;
    float sigma = uSigma + 0.08 * max(k, 0.0);
    float cone = exp(-pow(ang / sigma, 2.0));
    if (uCone > 0.5 && uCone < 1.5) cone *= step(q.y, 0.0);      // 1 = top only
    if (uCone > 1.5) cone *= step(0.0, q.y);                       // 2 = bottom only
    float f = fract(k - uPhase) - 0.5;
    float w = 30.0 * (1.0 + 0.10 * max(k, 0.0));
    float band = exp(-pow(f * spacing / w, 2.0));
    float env = smoothstep(-0.5, 0.6, k) * (0.82 + 0.06 * min(k, 4.0));
    if (uFar > 0.0) env *= 1.0 - smoothstep(uFar * 0.55, uFar, d - uDead);   // short beam: rings die out with distance
    float t = pow(min(band * env * cone * uAmp, 1.0), 1.25);
    return rampViolet(t);
  }
  float flameSrc(vec2 p, vec2 S, float r0, float r1, float seed){
    vec2 q = p - S;
    float n = fbm(p / 260.0 + vec2(uT * 0.22 + seed, -uT * 0.15)) - 0.5;
    float d = length(q) + n * 130.0;
    float spacing = 150.0;
    float k = d / spacing - uPhase * 1.0;
    float f = fract(k) - 0.5;
    float band = exp(-pow(f / 0.44, 2.0));
    float env = smoothstep(r0 - 220.0, r0 + 40.0, d) * (1.0 - smoothstep(r1 - 40.0, r1 + 260.0, d));
    float core = 1.0 - smoothstep(r0 - 80.0, r1 + 60.0, d);
    return (0.45 * band + 0.55 * core) * env;
  }
  vec3 modeFlames(vec2 p){
    float a = flameSrc(p, vec2(-140.0, -120.0 + uLift), 230.0, 520.0, 0.0);
    float b = flameSrc(p, vec2(1220.0, 1470.0 - uLift), 230.0, 560.0, 5.7);
    float t = min(1.0, (a + b) * uAmp);
    return rampFire(pow(t, 1.1));
  }
  float ribbon(vec2 p, vec2 S, float R0, float W, out float hue){
    float n = fbm(p / 300.0 + vec2(uT * 0.18, uT * 0.1)) - 0.5;
    float d = length((p - S) * vec2(1.0, 1.08)) + n * 60.0;
    float x = (R0 - d) / W;                // 0 at outer edge, 1 at inner edge
    hue = x;
    return smoothstep(-0.30, 0.12, x) * (1.0 - smoothstep(0.86, 1.30, x));
  }
  vec3 modeRainbow(vec2 p){
    float h1, h2, h3;
    float wob = sin(uT * 0.9) * 22.0;
    float r1 = ribbon(p, vec2(1180.0, 1480.0), 560.0 + wob, 150.0, h1);
    float r2 = ribbon(p, vec2(1180.0, 1480.0), 330.0 + wob * 0.6, 90.0, h2);
    float r3 = ribbon(p, vec2(-180.0, -220.0 + uLift), 520.0 - wob, 140.0, h3);
    vec3 col = bgc();
    col = mix(col, spectrum(h3), r3 * 0.95 * uAmp);
    col = mix(col, spectrum(h1), r1 * 0.95 * uAmp);
    col = mix(col, spectrum(h2), r2 * 0.75 * uAmp);
    return col;
  }
  vec3 modeStreaks(vec2 p){
    vec2 C = vec2(540.0, 1700.0);
    float n = fbm(p / 200.0 + vec2(uT * 0.3, 0.0)) - 0.5;
    vec2 q = vec2((p.x - C.x) / 1.5, p.y - C.y) + vec2(n * 60.0, n * 40.0);
    float d = length(q);
    float ang = atan(q.x, -q.y);
    float k = d / 70.0 - uPhase * 1.5 + ang * 1.2;
    float f = fract(k) - 0.5;
    float band = exp(-pow(f / 0.28, 2.0));
    float env = 1.0 - smoothstep(420.0, 820.0, d);
    float t = band * env * exp(-pow(ang / 0.9, 2.0)) * uAmp;
    return rampViolet(min(t, 1.0) * 0.46);
  }
  vec3 modePurple(vec2 p){
    float y = p.y / RES.y;
    float n = fbm(p / 380.0 + vec2(uT * 0.12, 0.0));
    vec3 top = bgc();
    vec3 bot = vec3(64.,44.,170.)/255.;
    float g = smoothstep(0.25, 1.05, y + (n - 0.5) * 0.18);
    vec3 c = mix(top, bot, g * uAmp);
    float glow = exp(-pow(length((p - vec2(540.0, 1250.0)) / vec2(620.0, 340.0)), 2.0));
    c += vec3(90.,70.,220.)/255. * glow * 0.35 * uAmp;
    return c;
  }
  vec3 pick(float m, vec2 p){
    if (m < 0.5) return modeRings(p);
    if (m < 1.5) return modeFlames(p);
    if (m < 2.5) return modeRainbow(p);
    if (m < 3.5) return modeStreaks(p);
    return modePurple(p);
  }
  void main(){
    vec2 p = vec2(gl_FragCoord.x, RES.y - gl_FragCoord.y);
    vec3 col = pick(uModeA, p);
    if (uMix > 0.001) col = mix(col, pick(uModeB, p), uMix);
    col += (hash(p + uFrame * 17.31) - 0.5) * (12.0 / 255.0);
    gl_FragColor = vec4(col, 1.0);
  }`;
  const VS = `attribute vec2 a; void main(){ gl_Position = vec4(a,0.,1.); }`;
  const DEF = { modeA: 0, modeB: 0, mix: 0, amp: 0.9, dead: 330, sigma: 0.36, cone: 0, phase: 0, cx: 540, cy: 675, lift: 0, rot: 0, far: 0 };
  function create(canvas) {
    const gl = canvas.getContext("webgl", { preserveDrawingBuffer: true, antialias: false });
    const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; };
    const prog = gl.createProgram();
    gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS));
    gl.linkProgram(prog); gl.useProgram(prog);
    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const aLoc = gl.getAttribLocation(prog, "a"); gl.enableVertexAttribArray(aLoc); gl.vertexAttribPointer(aLoc, 2, gl.FLOAT, false, 0, 0);
    const names = { modeA: "uModeA", modeB: "uModeB", mix: "uMix", amp: "uAmp", dead: "uDead", sigma: "uSigma", cone: "uCone", phase: "uPhase", cx: "uCx", cy: "uCy", lift: "uLift", rot: "uRot", far: "uFar" };
    const loc = {}; for (const k in names) loc[k] = gl.getUniformLocation(prog, names[k]);
    const uT = gl.getUniformLocation(prog, "uT"), uFrame = gl.getUniformLocation(prog, "uFrame");
    gl.viewport(0, 0, canvas.width, canvas.height);
    return {
      render(t, opts) {
        const o = Object.assign({}, DEF, opts || {});
        if (!opts || opts.phase === undefined) o.phase = (t / 3.2) % 1;
        for (const k in names) gl.uniform1f(loc[k], o[k]);
        gl.uniform1f(uT, t); gl.uniform1f(uFrame, Math.round(t * 30));
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        gl.finish();
      },
    };
  }
  window.BG = { create };
  window.ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
})();
