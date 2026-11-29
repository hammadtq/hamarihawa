// The hour-by-hour animation at the top of the winter-night explainer.
// Every number it shows comes from data.json: the hourly PM2.5 city figure (entry lahore_hours) and the
// weather model's mixing-layer height (entry lid). The city, the haze and the dots are a drawing: the
// density of the dots follows the measured figure and the dashed line follows the model's height, not to scale.
// All words come from data- attributes on the .nightanim element, so each language carries its own.
(() => {
  const W = 720, H = 380, GROUND = 338, ROOF = 262, LID_TOP = 62, STEP_MS = 650, HOLD_MS = 1800;
  const CSS = `
  .nightanim { margin: 18px 0 6px; }
  .nightanim .na-stage { position: relative; border: 1.5px solid var(--line); border-radius: 8px; overflow: hidden; background: #1b2440; }
  .nightanim canvas { display: block; width: 100%; height: auto; }
  .nightanim .na-read { position: absolute; top: 10px; inset-inline-start: 12px; background: rgba(255,255,255,.93); color: #1d1d1f; border-radius: 8px; padding: 7px 12px 8px; max-width: 62%; line-height: 1.25; }
  .nightanim .na-when { font-size: 14px; font-weight: 600; }
  .nightanim .na-num { font-family: var(--hand); font-weight: 700; font-size: clamp(38px, 9vw, 60px); line-height: 1; color: var(--fire); font-variant-numeric: tabular-nums; }
  .nightanim .na-unit { font-size: 12.5px; color: #4a4a4c; }
  .nightanim .na-lid { position: absolute; inset-inline-end: 10px; transform: translateY(-115%); background: rgba(255,255,255,.9); color: #1d1d1f; border-radius: 6px; padding: 1px 8px; font-size: 12.5px; font-weight: 600; white-space: nowrap; }
  .nightanim .na-phase { min-height: 2.9em; margin: 8px 0 4px; font-weight: 600; font-size: 15.5px; line-height: 1.4; }
  .nightanim .na-ctl { display: flex; align-items: flex-start; gap: 10px; direction: ltr; }
  .nightanim .na-tl { flex: 1; min-width: 0; }
  .nightanim .na-btn { flex: none; margin-top: 22px; border: 1.5px solid var(--line); background: var(--bg); border-radius: 99px; padding: 5px 14px; font-weight: 600; font-size: 14px; cursor: pointer; min-width: 5.2em; }
  .nightanim .na-bars { display: flex; align-items: flex-end; gap: 1px; height: 54px; cursor: pointer; touch-action: none; }
  .nightanim .na-bars i { flex: 1; background: #c9b9a6; border-radius: 1px 1px 0 0; }
  .nightanim .na-bars i.past { background: #8d7458; }
  .nightanim .na-bars i.on { background: var(--fire); }
  .nightanim .na-ticks { position: relative; height: 1.6em; font-size: 11.5px; color: var(--ink-3); }
  .nightanim .na-ticks span { position: absolute; transform: translateX(-50%); white-space: nowrap; }
  html[lang="ur"] .nightanim .na-num { font-family: var(--hand); }
  html[lang="ur"] .nightanim .na-read { line-height: 1.9; }
  html[lang="ur"] .nightanim .na-num { line-height: 1; }
  @media (max-width: 560px) { .nightanim .na-ctl { flex-wrap: wrap; } .nightanim .na-tl { flex-basis: 100%; order: -1; } .nightanim .na-btn { margin-top: 0; } .nightanim .na-read { max-width: 80%; padding: 5px 9px 6px; } .nightanim .na-unit { font-size: 11.5px; } }
  @media print { .nightanim { display: none; } }`;

  const lerp = (a, b, t) => a + (b - a) * t;
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const mix = (c1, c2, t) => `rgb(${c1.map((v, i) => Math.round(lerp(v, c2[i], t))).join(",")})`;
  const half = (x) => Math.floor(x + 0.5); // halves round up, as in build_evidence.py
  function rng(seed) { let s = seed; return () => ((s = (s * 1664525 + 1013904223) % 4294967296) / 4294967296); }

  // The skyline, the stars and the dots are laid out once from a fixed seed, so every visit draws the same city.
  const R = rng(20261129);
  const BUILDINGS = []; { let x = -6; while (x < W) { const w = 16 + R() * 30, h = 18 + R() * (GROUND - ROOF - 22); BUILDINGS.push({ x, w, h, win: Array.from({ length: 12 }, () => R()) }); x += w + 1 + R() * 5; } }
  const STARS = Array.from({ length: 46 }, () => ({ x: R() * W, y: R() * 200, r: 0.5 + R() * 0.9 }));
  const DOTS = Array.from({ length: 1500 }, () => ({ x: R() * W, u: R(), k: R(), p: R() * 6.283, s: 0.4 + R() * 0.9 }));

  function init(el, DATA) {
    const d = el.dataset, HOURS = d.hours.split("|"), DAYS = d.days.split("|");
    const hours = DATA.lahore_hours.hours, lids = DATA.lid.hours, who = DATA.lahore_hours.who_24h_guideline, lowBelow = DATA.lid.night_below_m;
    const keys = Object.keys(hours).sort(), N = keys.length;
    const pm = keys.map((k) => hours[k]), lid = keys.map((k) => lids[k]), hod = keys.map((k) => +k.slice(11, 13)), day = keys.map((k) => +k.slice(8, 10));
    const maxPm = Math.max(...pm);
    const phase = (h) => (h >= 16 && h <= 19 ? d.phSunset : h >= 20 && h <= 22 ? d.phEvening : h >= 23 || h <= 5 ? d.phNight : h <= 8 ? d.phMorning : h <= 12 ? d.phLate : d.phAfternoon);

    el.innerHTML = `<div class="na-stage"><canvas width="${W}" height="${H}" role="img"></canvas>
      <div class="na-read"><div class="na-when"></div><div class="na-num" dir="ltr"></div><div class="na-unit"></div></div><div class="na-lid"></div></div>
      <div class="na-phase" aria-live="off"></div>
      <div class="na-ctl"><button type="button" class="na-btn"></button><div class="na-tl"><div class="na-bars">${pm.map((v) => `<i style="height:${Math.round((v / maxPm) * 100)}%"></i>`).join("")}</div><div class="na-ticks"></div></div></div>`;
    const cv = el.querySelector("canvas"), g = cv.getContext("2d"), q = (s) => el.querySelector(s);
    const dpr = Math.min(2, window.devicePixelRatio || 1); cv.width = W * dpr; cv.height = H * dpr; g.scale(dpr, dpr);
    cv.setAttribute("aria-label", d.alt);
    const when = q(".na-when"), num = q(".na-num"), unit = q(".na-unit"), lidLab = q(".na-lid"), ph = q(".na-phase"), btn = q(".na-btn"), bars = q(".na-bars"), cells = [...bars.children];
    q(".na-ticks").innerHTML = keys.map((k, i) => (i === 0 || [0, 7, 14].includes(hod[i]) ? `<span style="left:${((i + 0.5) / N) * 100}%">${HOURS[hod[i]]}</span>` : "")).join("");

    const lidY = (m) => lerp(ROOF - 8, LID_TOP, clamp(m, 0, 1000) / 1000);
    let pos = 0, playing = false, last = 0, hold = 0, shown = -1, visible = false, raf = 0;

    function draw(p, now) {
      const i = Math.min(N - 1, Math.floor(p)), f = Math.min(1, p - i), j = Math.min(N - 1, i + 1);
      const t = (hod[i] + f) % 24, cPm = lerp(pm[i], pm[j], f), cLid = lerp(lid[i], lid[j], f);
      const light = smooth(6.2, 7.6, t) * (1 - smooth(16.4, 17.8, t)), dusk = Math.max(smooth(5.8, 6.8, t) * (1 - smooth(6.8, 8, t)), smooth(15.8, 17, t) * (1 - smooth(17, 18.2, t)));
      // sky
      const sky = g.createLinearGradient(0, 0, 0, GROUND);
      sky.addColorStop(0, mix([22, 30, 58], [176, 208, 238], light));
      sky.addColorStop(1, mix(light > 0.5 ? [214, 230, 244] : [38, 48, 84], [236, 170, 120], dusk * 0.8));
      g.fillStyle = sky; g.fillRect(0, 0, W, H);
      g.fillStyle = "#fff"; for (const s of STARS) { g.globalAlpha = (1 - light) * 0.8; g.beginPath(); g.arc(s.x, s.y, s.r, 0, 6.3); g.fill(); } g.globalAlpha = 1;
      // sun by day (rises about 6:45 am, sets about 5 pm), moon by night
      if (t > 6.5 && t < 17.3) { const a = (t - 6.75) / 10.25, x = lerp(60, W - 60, a), y = GROUND - 40 - Math.sin(Math.PI * clamp(a, 0, 1)) * 250; g.fillStyle = "#f6c544"; g.beginPath(); g.arc(x, y, 17, 0, 6.3); g.fill(); }
      else { const tn = (t + 24 - 17.3) % 24, a = tn / 13.2, x = lerp(80, W - 80, a), y = GROUND - 60 - Math.sin(Math.PI * a) * 210; g.fillStyle = "#e9ecf3"; g.globalAlpha = 1 - light; g.beginPath(); g.arc(x, y, 12, 0, 6.3); g.fill(); g.fillStyle = mix([22, 30, 58], [176, 208, 238], light); g.beginPath(); g.arc(x + 5, y - 3, 11, 0, 6.3); g.fill(); g.globalAlpha = 1; }
      // city
      const lit = t >= 17 && t < 23 ? 0.7 : t >= 23 || t < 1 ? 0.35 : t < 5 ? 0.1 : t < 7.5 ? 0.4 : 0;
      for (const b of BUILDINGS) {
        g.fillStyle = mix([20, 22, 34], [92, 96, 108], light); g.fillRect(b.x, GROUND - b.h, b.w, b.h);
        if (light < 0.6) { g.fillStyle = "#ffd77a"; let n = 0; for (let wy = GROUND - b.h + 5; wy < GROUND - 6; wy += 9) for (let wx = b.x + 4; wx < b.x + b.w - 5; wx += 8) { if (b.win[n++ % 12] < lit) { g.globalAlpha = 0.9 * (1 - light); g.fillRect(wx, wy, 3.2, 4); } } g.globalAlpha = 1; }
      }
      g.fillStyle = mix([14, 15, 22], [70, 72, 80], light); g.fillRect(0, GROUND, W, H - GROUND);
      // the layer under the lid: haze and dots, both following the measured figure
      const y0 = lidY(cLid), depth = GROUND - y0, dens = cPm / maxPm;
      g.fillStyle = `rgba(126,100,74,${0.12 + 0.5 * dens})`; g.fillRect(0, y0, W, depth);
      const want = Math.min(DOTS.length, Math.round(dens * depth * W / 150));
      g.fillStyle = light > 0.5 ? "rgba(84,62,42,.75)" : "rgba(214,190,160,.8)";
      for (let n = 0; n < want; n++) { const o = DOTS[n], x = (o.x + Math.sin(now / 1900 * o.s + o.p) * 7 + W) % W, y = y0 + 3 + ((o.u + Math.sin(now / 2600 * o.s + o.p * 2) * 0.04 + 1) % 1) * (depth - 5); g.beginPath(); g.arc(x, y, 1.25, 0, 6.3); g.fill(); }
      // the lid
      g.strokeStyle = light > 0.5 ? "#1d1d1f" : "#fff"; g.lineWidth = 2; g.setLineDash([9, 6]); g.beginPath(); g.moveTo(0, y0); g.lineTo(W, y0); g.stroke(); g.setLineDash([]);
      lidLab.style.top = (y0 / H) * 100 + "%";
      if (i !== shown) {
        shown = i;
        when.textContent = DAYS[day[i] - day[0]] + (d.sep || ", ") + HOURS[hod[i]];
        num.textContent = half(pm[i]);
        unit.textContent = d.unit.replace("{x}", half(pm[i] / who));
        lidLab.textContent = lid[i] < lowBelow ? d.lidLow : d.lid.replace("{m}", (half(lid[i] / 50) * 50).toLocaleString("en"));
        ph.textContent = phase(hod[i]);
        cells.forEach((c, n) => { c.className = n === i ? "on" : n < i ? "past" : ""; });
      }
    }

    function frame(now) {
      raf = 0;
      if (playing) {
        const dt = clamp(now - last, 0, 100); last = now;
        if (hold > 0) { hold -= dt; if (hold <= 0) pos = 0; }
        else { pos += dt / STEP_MS; if (pos >= N - 1) { pos = N - 1; hold = HOLD_MS; } }
      }
      draw(pos, now);
      if (visible) raf = requestAnimationFrame(frame);
    }
    const kick = () => { if (!raf && visible) { last = performance.now(); raf = requestAnimationFrame(frame); } };
    const setPlay = (v) => { playing = v; btn.textContent = v ? d.pause : d.play; btn.setAttribute("aria-pressed", v ? "true" : "false"); last = performance.now(); kick(); };
    btn.addEventListener("click", () => { if (!playing && pos >= N - 1) pos = 0; hold = 0; setPlay(!playing); });
    const scrub = (e) => { const r = bars.getBoundingClientRect(); pos = clamp(Math.floor(((e.clientX - r.left) / r.width) * N), 0, N - 1); hold = 0; setPlay(false); };
    bars.addEventListener("pointerdown", (e) => { bars.setPointerCapture(e.pointerId); scrub(e); });
    bars.addEventListener("pointermove", (e) => { if (e.buttons) scrub(e); });

    const still = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
    let started = false;
    new IntersectionObserver((es) => {
      visible = es[0].isIntersecting;
      if (visible && !started) { started = true; if (still) { pos = 0; setPlay(false); } else setPlay(true); }
      kick();
    }, { threshold: 0.25 }).observe(el);
    btn.textContent = d.play; draw(0, 0);
  }

  async function start() {
    const els = [...document.querySelectorAll(".nightanim")];
    if (!els.length) return;
    try {
      const j = await (await fetch("data.json")).json(), DATA = {};
      for (const e of j.evidence) DATA[e.id] = e.value;
      const st = document.createElement("style"); st.textContent = CSS; document.head.appendChild(st);
      els.forEach((el) => init(el, DATA));
    } catch (err) { console.warn("night animation not started", err); }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
