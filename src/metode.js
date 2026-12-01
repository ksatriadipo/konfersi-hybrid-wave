// ================================================================ METODE: demo interaktif & progres
(function () {
  const $m = s => document.getElementById(s);
  const C = { acc: 'var(--accent)', or: 'var(--c-ekstrem)', grey: 'var(--faint)', ok: 'var(--ok)', ink: 'var(--ink)', teal: 'var(--c-offshore)' };
  const dec = (v, k = 2) => (+v).toFixed(k).replace('.', ',');

  // ---- util
  function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function randn(r) { let u = 0; while (!u) u = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * r()); }
  function nice(x) { const e = Math.pow(10, Math.floor(Math.log10(x))); const f = x / e; return (f < 1.5 ? 1 : f < 3 ? 2 : f < 7 ? 5 : 10) * e; }
  function ticks([a, b], n = 5) { const st = nice((b - a) / n); const o = []; for (let v = Math.ceil(a / st - 1e-9) * st; v <= b + 1e-9; v += st) o.push(+v.toFixed(10)); return o; }
  const fmt = v => (Math.abs(v) >= 100 ? v.toFixed(0) : String(+v.toFixed(3))).replace('.', ',');
  // kerangka plot: kembalikan skala X/Y dan string SVG sumbu
  function frame(svg, W, H, xd, yd, o = {}) {
    // pakai lebar layar sebenarnya agar teks tetap ±11 px di HP maupun desktop
    const cw = svg.clientWidth;
    if (cw > 50) { H = Math.round(Math.min(Math.max(H * cw / W, 220), H * 1.15)); W = cw; }
    const p = { l: o.l ?? 44, r: o.r ?? 12, t: o.t ?? 12, b: o.b ?? 36 };
    const X = x => p.l + (x - xd[0]) / (xd[1] - xd[0]) * (W - p.l - p.r);
    const Y = y => H - p.b - (y - yd[0]) / (yd[1] - yd[0]) * (H - p.t - p.b);
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    let s = '';
    (o.ty || ticks(yd, 4)).forEach(v => { s += `<line x1="${p.l}" x2="${W - p.r}" y1="${Y(v)}" y2="${Y(v)}" class="gl"/><text x="${p.l - 6}" y="${Y(v) + 4}" class="axis" text-anchor="end">${(o.fy || fmt)(v)}</text>`; });
    (o.tx || ticks(xd, 5)).forEach(v => { s += `<text x="${X(v)}" y="${H - p.b + 15}" class="axis" text-anchor="middle">${(o.fx || fmt)(v)}</text>`; });
    s += `<line x1="${p.l}" x2="${W - p.r}" y1="${H - p.b}" y2="${H - p.b}" class="ax"/>`;
    if (o.xl) s += `<text x="${(p.l + W - p.r) / 2}" y="${H - 4}" class="axis" text-anchor="middle">${o.xl}</text>`;
    if (o.yl) s += `<text transform="translate(11 ${(p.t + H - p.b) / 2}) rotate(-90)" class="axis" text-anchor="middle">${o.yl}</text>`;
    return { X, Y, s, p, W, H };
  }
  const line = (pts, F) => pts.map((q, i) => (i ? 'L' : 'M') + F.X(q[0]).toFixed(1) + ' ' + F.Y(q[1]).toFixed(1)).join('');
  const clipPath = (id, F) => `<clipPath id="${id}"><rect x="${F.p.l}" y="${F.p.t}" width="${F.W - F.p.l - F.p.r}" height="${F.H - F.p.t - F.p.b}"/></clipPath>`;
  const redraws = [];
  function bind(ids, fn) { ids.forEach(id => { const el = $m(id); el.addEventListener('input', fn); el.addEventListener('change', fn); }); redraws.push(fn); fn(); }
  let lastW = 0;
  new ResizeObserver(() => { const w = $m('metode').clientWidth; if (w && w !== lastW) { lastW = w; redraws.forEach(f => f()); } }).observe($m('metode'));
  function out(id, txt) { const o = $m(id + 'o'); if (o) o.textContent = txt; }
  const mean = a => a.reduce((s, v) => s + v, 0) / a.length;
  const sd = a => { const m = mean(a); return Math.sqrt(mean(a.map(v => (v - m) ** 2))); };
  const corr = (a, b) => { const ma = mean(a), mb = mean(b); let s = 0, sa = 0, sb = 0; for (let i = 0; i < a.length; i++) { s += (a[i] - ma) * (b[i] - mb); sa += (a[i] - ma) ** 2; sb += (b[i] - mb) ** 2; } return s / Math.sqrt(sa * sb); };
  const quant = (a, p) => { const s = [...a].sort((x, y) => x - y); const i = p * (s.length - 1); const k = Math.floor(i); return s[k] + (s[Math.min(k + 1, s.length - 1)] - s[k]) * (i - k); };
  function polyfit1(x, y) { const mx = mean(x), my = mean(y); let n = 0, d = 0; x.forEach((v, i) => { n += (v - mx) * (y[i] - my); d += (v - mx) ** 2; }); const a = n / d; return [a, my - a * mx]; }
  function inv(A) {
    const n = A.length, M = A.map((r, i) => [...r, ...Array.from({ length: n }, (_, j) => +(i === j))]);
    for (let c = 0; c < n; c++) {
      let p = c; for (let r = c + 1; r < n; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r;
      if (Math.abs(M[p][c]) < 1e-300) return null;
      [M[c], M[p]] = [M[p], M[c]]; const d = M[c][c];
      for (let j = 0; j < 2 * n; j++) M[c][j] /= d;
      for (let r = 0; r < n; r++) if (r !== c) { const f = M[r][c]; if (f) for (let j = 0; j < 2 * n; j++) M[r][j] -= f * M[c][j]; }
    }
    return M.map(r => r.slice(n));
  }

  // ================================================================ demo QM
  (function () {
    if (!$m('dqm')) return;
    const r = rng(7), N = 2400;
    const z1 = [], z2 = []; let a1 = 0, a2 = 0;
    for (let i = 0; i < N; i++) { a1 = 0.97 * a1 + Math.sqrt(1 - 0.97 ** 2) * randn(r); a2 = 0.97 * a2 + Math.sqrt(1 - 0.97 ** 2) * randn(r); z1.push(a1); z2.push(a2); }
    const obs = z1.map(z => 0.15 + 0.55 * Math.exp(0.5 * z));
    function draw() {
      const s = +$m('qmS').value, rho = +$m('qmR').value; out('qmS', '×' + dec(s)); out('qmR', dec(rho));
      const lat = z1.map((z, i) => rho * z + Math.sqrt(1 - rho * rho) * z2[i]);
      const era = lat.map(z => 0.15 * s + s * 0.55 * Math.exp(0.5 * z));
      const ps = Array.from({ length: 99 }, (_, i) => (i + 1) / 100);
      const qo = ps.map(p => quant(obs, p)), qe = ps.map(p => quant(era, p));
      const [a, b] = polyfit1(qe, qo);
      const cal = era.map(v => Math.max(a * v + b, 0));
      const qc = ps.map(p => quant(cal, p));
      const mx = Math.max(qo[98], qe[98], qc[98]) * 1.08;
      // Q-Q
      let F = frame($m('qmQQ'), 360, 300, [0, mx], [0, mx], { xl: 'kuantil ERA5 (m)', yl: 'kuantil satelit (m)' });
      let g = `<path d="${line([[0, 0], [mx, mx]], F)}" stroke="${C.grey}" stroke-dasharray="4 4"/>`;
      g += `<text x="${F.X(mx * 0.72)}" y="${F.Y(mx * 0.72) - 6}" class="sm" transform="rotate(-38 ${F.X(mx * 0.72)} ${F.Y(mx * 0.72)})">1:1</text>`;
      g += `<path d="${line([[0, b], [mx, a * mx + b]].map(q => [q[0], q[1]]), F)}" stroke="${C.or}" stroke-width="1" opacity=".6"/>`;
      qe.forEach((v, i) => { g += `<circle cx="${F.X(v)}" cy="${F.Y(qo[i])}" r="2.6" fill="${C.or}"/>`; });
      qc.forEach((v, i) => { g += `<circle cx="${F.X(v)}" cy="${F.Y(qo[i])}" r="2.6" fill="${C.acc}"/>`; });
      $m('qmQQ').innerHTML = `<defs>${clipPath('qmc', F)}</defs>` + F.s + `<g clip-path="url(#qmc)">${g}</g>`;
      // deret waktu
      const i0 = 600, L = 240, sl = (arr) => arr.slice(i0, i0 + L).map((v, k) => [k / 24, v]);
      const ym = Math.max(...obs.slice(i0, i0 + L), ...era.slice(i0, i0 + L), ...cal.slice(i0, i0 + L)) * 1.1;
      F = frame($m('qmTS'), 360, 300, [0, 10], [0, ym], { xl: 'hari', yl: 'Hs (m)' });
      $m('qmTS').innerHTML = F.s + `<path d="${line(sl(obs), F)}" fill="none" stroke="${C.grey}" stroke-width="2.2"/>`
        + `<path d="${line(sl(era), F)}" fill="none" stroke="${C.or}" stroke-width="1.5" stroke-dasharray="4 3"/>`
        + `<path d="${line(sl(cal), F)}" fill="none" stroke="${C.acc}" stroke-width="1.6"/>`;
      const bias0 = mean(era) - mean(obs), bias1 = mean(cal) - mean(obs);
      const rr = corr(era, obs), rmse = arr => Math.sqrt(mean(arr.map((v, i) => (v - obs[i]) ** 2)));
      $m('qmOut').innerHTML = `<span>a = <b>${dec(a)}</b></span><span>b = <b>${dec(b)}</b> m</span>`
        + `<span>bias <b>${dec(bias0)}</b> → <b>${dec(bias1)}</b> m</span>`
        + `<span>P99 satelit <b>${dec(quant(obs, .99))}</b> · ERA5 <b>${dec(quant(era, .99))}</b> → <b>${dec(quant(cal, .99))}</b> m</span>`
        + `<span>RMSE per jam <b>${dec(rmse(era))}</b> → <b>${dec(rmse(cal))}</b> m</span>`
        + `<span>r <b>${dec(rr)}</b> → <b>${dec(corr(cal, obs))}</b> (tidak berubah)</span>`;
      $m('qmNote').innerHTML = rho < 0.6
        ? `<b>Korelasi rendah (${dec(rho)}).</b> Titik biru di Q–Q sudah menempel garis 1:1: distribusinya benar. Tapi lihat deret waktunya: biru tetap tidak mengikuti abu-abu. QM tidak bisa memperbaiki <i>kapan</i> badai terjadi. Inilah arti peringatan "ERA5 lemah di titik ini" di log.`
        : `<b>Korelasi baik (${dec(rho)}).</b> Setelah kalibrasi, titik biru menempel garis 1:1 dan deret biru mendekati abu-abu. Kemiringan a = ${dec(a)} berarti ERA5 di sini perlu dikali ±${dec(a, 1)}.`;
    }
    bind(['qmS', 'qmR'], draw);
  })();

  // ================================================================ demo PCA
  (function () {
    if (!$m('dpca')) return;
    const r = rng(11), N = 300, e1 = [], e2 = [];
    for (let i = 0; i < N; i++) { e1.push(randn(r)); e2.push(randn(r)); }
    function draw() {
      const rho = +$m('pcR').value, zs = $m('pcZ').checked, rot = $m('pcRot').checked; out('pcR', dec(rho));
      let x = e1.map(v => 0.4 * v), y = e1.map((v, i) => 1.5 * (rho * v + Math.sqrt(1 - rho * rho) * e2[i]));
      if (zs) { const sx = sd(x), sy = sd(y); x = x.map(v => v / sx); y = y.map(v => v / sy); }
      const mx = mean(x), my = mean(y); x = x.map(v => v - mx); y = y.map(v => v - my);
      const sxx = mean(x.map(v => v * v)), syy = mean(y.map(v => v * v)), sxy = mean(x.map((v, i) => v * y[i]));
      const tr = sxx + syy, det = sxx * syy - sxy * sxy, disc = Math.sqrt(Math.max(tr * tr / 4 - det, 0));
      const l1 = tr / 2 + disc, l2 = tr / 2 - disc;
      let v1 = Math.abs(sxy) > 1e-12 ? [l1 - syy, sxy] : (sxx >= syy ? [1, 0] : [0, 1]); const n1 = Math.hypot(...v1); v1 = [v1[0] / n1, v1[1] / n1];
      if (v1[0] < 0) v1 = [-v1[0], -v1[1]];
      const v2 = [-v1[1], v1[0]];
      const R = zs ? 4 : 5;
      const F = frame($m('pcSvg'), 640, 340, [-R * 640 / 340, R * 640 / 340], [-R, R], {
        xl: rot ? 'PC1' : (zs ? 'Hs (z-score)' : 'Hs − rata-rata (m)'), yl: rot ? 'PC2' : (zs ? 'periode (z-score)' : 'periode − rata-rata (s)'), l: 44 });
      let g = F.s + `<line x1="${F.X(0)}" x2="${F.X(0)}" y1="${F.p.t}" y2="${F.H - F.p.b}" class="gl"/>`;
      const px = rot ? x.map((v, i) => v * v1[0] + y[i] * v1[1]) : x, py = rot ? x.map((v, i) => v * v2[0] + y[i] * v2[1]) : y;
      px.forEach((v, i) => { g += `<circle cx="${F.X(v)}" cy="${F.Y(py[i])}" r="2.4" fill="${C.teal}" opacity=".55"/>`; });
      const arrow = (v, l, col, lab) => {
        const d = rot ? (lab === 'PC1' ? [1, 0] : [0, 1]) : v, L = 2 * Math.sqrt(l);
        return `<line x1="${F.X(0)}" y1="${F.Y(0)}" x2="${F.X(d[0] * L)}" y2="${F.Y(d[1] * L)}" stroke="${col}" stroke-width="3"/><text x="${F.X(d[0] * L) + 6}" y="${F.Y(d[1] * L) - 4}" class="lbl" style="fill:${col};font-weight:700">${lab}</text>`;
      };
      g += arrow(v1, l1, C.acc, 'PC1') + arrow(v2, l2, C.or, 'PC2');
      $m('pcSvg').innerHTML = g;
      const ang = Math.atan2(v1[1], v1[0]) * 180 / Math.PI;
      $m('pcOut').innerHTML = `<span>PC1 menjelaskan <b>${(100 * l1 / tr).toFixed(0)}%</b> variasi</span><span>PC2 <b>${(100 * l2 / tr).toFixed(0)}%</b></span>`
        + `<span>sudut PC1 dari sumbu Hs <b>${ang.toFixed(0)}°</b></span>`
        + `<span>${zs ? 'Dengan z-score kedua variabel setara.' : 'Tanpa z-score: PC1 hampir searah sumbu periode hanya karena angkanya lebih besar.'}</span>`;
    }
    bind(['pcR', 'pcZ', 'pcRot'], draw);
  })();

  // ================================================================ demo MDA
  (function () {
    if (!$m('dmda')) return;
    const r = rng(3), N = 900, P = [];
    for (let i = 0; i < N; i++) { const a = -Math.log(1 - r() * 0.995) * 0.9 + 0.1 * randn(r); const b = 0.45 * a + 0.5 * randn(r); P.push([a, b]); }
    const mins = [0, 1].map(k => Math.min(...P.map(p => p[k]))), maxs = [0, 1].map(k => Math.max(...P.map(p => p[k])));
    const Q = P.map(p => [(p[0] - mins[0]) / (maxs[0] - mins[0]), (p[1] - mins[1]) / (maxs[1] - mins[1])]);
    const d2 = (a, b) => (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2;
    const rr = rng(99), perm = Q.map((_, i) => i); for (let i = N - 1; i > 0; i--) { const j = Math.floor(rr() * (i + 1)); [perm[i], perm[j]] = [perm[j], perm[i]]; }
    let sel, D, curve, rcurve;
    function reset() {
      const first = Q.reduce((bi, q, i) => q[0] > Q[bi][0] ? i : bi, 0);
      sel = [first]; D = Q.map(q => d2(q, Q[first])); curve = [Math.sqrt(Math.max(...D))]; rcurve = [cover(perm.slice(0, 1))]; draw();
    }
    function cover(idx) { let m = 0; for (const q of Q) { let b = Infinity; for (const j of idx) b = Math.min(b, d2(q, Q[j])); m = Math.max(m, b); } return Math.sqrt(m); }
    function add(k) {
      for (let s = 0; s < k && sel.length < 120; s++) {
        let j = 0; for (let i = 1; i < N; i++) if (D[i] > D[j]) j = i;
        sel.push(j); for (let i = 0; i < N; i++) D[i] = Math.min(D[i], d2(Q[i], Q[j]));
        curve.push(Math.sqrt(Math.max(...D))); rcurve.push(cover(perm.slice(0, sel.length)));
      }
      draw();
    }
    function draw() {
      const showR = $m('mdaRand').checked;
      let F = frame($m('mdaSvg'), 380, 340, [-0.03, 1.03], [-0.03, 1.03], { xl: 'PC1 (≈ Hs, ternormalisasi)', yl: 'PC2', tx: [0, .5, 1], ty: [0, .5, 1] });
      const dmax = Math.max(...D); let g = F.s;
      if ($m('mdaCov').checked) {
        // jangkauan "lampu": lingkaran berjari-jari = jarak terjauh saat ini; gabungannya menutup semua titik
        const rad = curve[curve.length - 1], rx = Math.abs(F.X(rad) - F.X(0)), ry = Math.abs(F.Y(rad) - F.Y(0));
        g += `<defs>${clipPath('mdc', F)}</defs><g clip-path="url(#mdc)">`;
        sel.forEach(i => { g += `<ellipse cx="${F.X(Q[i][0])}" cy="${F.Y(Q[i][1])}" rx="${rx}" ry="${ry}" fill="var(--hl)" stroke="var(--warn)" stroke-opacity=".35" opacity=".55"/>`; });
        g += `</g>`;
      }
      Q.forEach((q, i) => { const w = Math.sqrt(D[i] / dmax); g += `<circle cx="${F.X(q[0])}" cy="${F.Y(q[1])}" r="2.3" fill="${w > 0.25 ? C.or : C.grey}" opacity="${(0.25 + 0.75 * w).toFixed(2)}"/>`; });
      if (showR) perm.slice(0, sel.length).forEach(i => { g += `<rect x="${F.X(Q[i][0]) - 3.5}" y="${F.Y(Q[i][1]) - 3.5}" width="7" height="7" fill="none" stroke="${C.ink}" stroke-width="1.3"/>`; });
      sel.forEach((i, k) => { g += `<circle cx="${F.X(Q[i][0])}" cy="${F.Y(Q[i][1])}" r="5" fill="none" stroke="${C.acc}" stroke-width="2.2"${k === sel.length - 1 && sel.length > 1 ? ' class="pulse"' : ''}/>`; if (k < 12) g += `<text x="${F.X(Q[i][0]) + 7}" y="${F.Y(Q[i][1]) - 5}" class="sm" style="fill:var(--accent);font-weight:700">${k + 1}</text>`; });
      let j = 0; for (let i = 1; i < N; i++) if (D[i] > D[j]) j = i;
      let nb = sel[0]; for (const s of sel) if (d2(Q[j], Q[s]) < d2(Q[j], Q[nb])) nb = s;
      g += `<line x1="${F.X(Q[j][0])}" y1="${F.Y(Q[j][1])}" x2="${F.X(Q[nb][0])}" y2="${F.Y(Q[nb][1])}" stroke="${C.or}" stroke-dasharray="4 3" stroke-width="1.5"/>`;
      g += `<path d="M${F.X(Q[j][0]) - 6} ${F.Y(Q[j][1]) - 6}l12 12m0 -12l-12 12" stroke="${C.or}" stroke-width="2.5"/>`;
      $m('mdaSvg').innerHTML = g;
      const K = Math.max(10, curve.length);
      F = frame($m('mdaCurve'), 380, 340, [1, K], [0, Math.max(curve[0], rcurve[0]) * 1.05], { xl: 'jumlah kasus', yl: 'jarak terjauh ke kasus terdekat' });
      let h = F.s + `<path d="${line(curve.map((v, i) => [i + 1, v]), F)}" fill="none" stroke="${C.acc}" stroke-width="2.2"/>`;
      if (showR) h += `<path d="${line(rcurve.map((v, i) => [i + 1, v]), F)}" fill="none" stroke="${C.ink}" stroke-width="1.6" stroke-dasharray="5 3"/>`;
      h += `<text x="${F.W - 16}" y="${F.p.t + 14}" class="sm" text-anchor="end" style="fill:var(--accent)">MDA</text>`;
      if (showR) h += `<text x="${F.W - 16}" y="${F.p.t + 30}" class="sm" text-anchor="end">acak (kotak)</text>`;
      $m('mdaCurve').innerHTML = h;
      const n = sel.length;
      $m('mdaOut').innerHTML = `<span>kasus terpilih <b>${n}</b></span><span>jarak terjauh MDA <b>${dec(curve[n - 1], 3)}</b></span>`
        + (showR ? `<span>acak <b>${dec(rcurve[n - 1], 3)}</b> (${(rcurve[n - 1] / curve[n - 1]).toFixed(1).replace('.', ',')}× lebih jauh)</span>` : '')
        + `<span>× = jam paling "gelap", akan jadi kasus ke-${n + 1}</span>`;
    }
    let timer = null;
    function stop() { clearInterval(timer); timer = null; $m('mdaPlay').textContent = '▶ Putar otomatis'; }
    $m('mdaPlay').onclick = () => {
      if (timer) return stop();
      if (sel.length >= 60) reset();
      $m('mdaPlay').textContent = '⏸ Jeda';
      timer = setInterval(() => { if (sel.length >= 60) return stop(); add(1); }, sel.length < 15 ? 600 : 350);
    };
    $m('mdaOne').onclick = () => add(1); $m('mdaTen').onclick = () => add(10); $m('mdaReset').onclick = () => { stop(); reset(); };
    $m('mdaRand').onchange = draw; $m('mdaCov').onchange = draw;
    redraws.push(draw);
    reset(); add(4);
  })();

  // ================================================================ demo JONSWAP
  (function () {
    if (!$m('djs')) return;
    const f = Array.from({ length: 1200 }, (_, i) => 0.02 + i * (1.2 - 0.02) / 1199);
    const swanF = Array.from({ length: 30 }, (_, i) => 0.03 * Math.pow(1 / 0.03, i / 29));
    const trap = (y) => { let s = 0; for (let i = 1; i < f.length; i++) s += 0.5 * (y[i] + y[i - 1]) * (f[i] - f[i - 1]); return s; };
    function spec(Hs, Tp, g) {
      const fp = 1 / Tp;
      const E0 = f.map(x => { const s = x <= fp ? 0.07 : 0.09; return Math.pow(x, -5) * Math.exp(-1.25 * Math.pow(x / fp, -4)) * Math.pow(g, Math.exp(-((x - fp) ** 2) / (2 * s * s * fp * fp))); });
      const k = (Hs / 4) ** 2 / trap(E0); return E0.map(v => v * k);
    }
    function draw() {
      const Hs = +$m('jsH').value, Tp = +$m('jsT').value, g = +$m('jsG').value;
      out('jsH', dec(Hs, 1) + ' m'); out('jsT', dec(Tp, 1) + ' s'); out('jsG', dec(g, 1));
      const E = spec(Hs, Tp, g), pm = spec(Hs, Tp, 1);
      const m0 = trap(E), mm1 = trap(E.map((v, i) => v / f[i])), m1 = trap(E.map((v, i) => v * f[i]));
      const Tm10 = mm1 / m0, Tm01 = m0 / m1, ratio = Tm10 / Tp;
      const ym = Math.max(...E) * 1.1;
      const F = frame($m('jsSvg'), 640, 300, [0, 0.6], [0, ym], { xl: 'frekuensi f (Hz)', yl: 'E(f) (m²/Hz)', fy: v => fmt(+v.toPrecision(2)) });
      let s = F.s + `<defs>${clipPath('jsc', F)}</defs><g clip-path="url(#jsc)">`;
      s += `<path d="${line(f.map((x, i) => [x, pm[i]]), F)}" fill="none" stroke="${C.grey}" stroke-width="1.5" stroke-dasharray="5 4"/>`;
      s += `<path d="${line(f.map((x, i) => [x, E[i]]), F)} L${F.X(1.2)} ${F.Y(0)} L${F.X(0.02)} ${F.Y(0)}Z" fill="var(--accent)" opacity=".12"/>`;
      s += `<path d="${line(f.map((x, i) => [x, E[i]]), F)}" fill="none" stroke="${C.acc}" stroke-width="2.4"/></g>`;
      swanF.filter(x => x <= 0.6).forEach(x => { s += `<line x1="${F.X(x)}" x2="${F.X(x)}" y1="${F.Y(0)}" y2="${F.Y(0) - 6}" stroke="${C.ink}" stroke-width="1"/>`; });
      const mk = (T, col, lab, dy) => `<line x1="${F.X(1 / T)}" x2="${F.X(1 / T)}" y1="${F.p.t}" y2="${F.Y(0)}" stroke="${col}" stroke-dasharray="3 3"/><text x="${F.X(1 / T) + 4}" y="${F.p.t + dy}" class="sm" style="fill:${col}">${lab}</text>`;
      s += mk(Tp, C.acc, `1/Tp`, 12) + mk(Tm10, C.or, `1/Tm−1,0`, 28);
      s += `<text x="${F.W - 16}" y="${F.p.t + 12}" class="sm" text-anchor="end">abu-abu putus = Pierson–Moskowitz (γ = 1), Hs sama</text>`;
      s += `<text x="${F.W - 16}" y="${F.Y(0) - 10}" class="sm" text-anchor="end">garis kecil di bawah = 30 bin frekuensi SWAN</text>`;
      $m('jsSvg').innerHTML = s;
      $m('jsOut').innerHTML = `<span>m₀ = <b>${dec(m0, 4)}</b> m² → 4√m₀ = <b>${dec(4 * Math.sqrt(m0))}</b> m</span>`
        + `<span>Tm−1,0 = <b>${dec(Tm10)}</b> s</span><span>Tm01 = <b>${dec(Tm01)}</b> s</span>`
        + `<span>Tm−1,0 / Tp = <b>${dec(ratio, 3)}</b></span>`;
      $m('jsNote').innerHTML = Math.abs(g - 3.3) < 0.05
        ? `Dengan γ = 3,3 rasio Tm−1,0/Tp ≈ <b>${dec(ratio, 2)}</b>. Inilah asal angka 0,90 di kode: Tp = Tm−1,0 / 0,90. Rasio ini tidak bergantung pada Hs atau Tp, hanya pada bentuk spektrum.`
        : `Dengan γ = ${dec(g, 1)} rasionya <b>${dec(ratio, 3)}</b>, bukan 0,90. Kalau laut sebenarnya ${g < 3.3 ? 'lebih landai (misalnya swell tua atau laut campuran)' : 'lebih tajam'}, Tp yang diturunkan kode meleset ±${Math.abs(100 * (0.9 / ratio - 1)).toFixed(0)}%. Inilah alasan asumsi Tp = Tm−1,0/0,90 masuk daftar keterbatasan.`;
    }
    bind(['jsH', 'jsT', 'jsG'], draw);
  })();

  // ================================================================ demo RBF
  (function () {
    if (!$m('drbf')) return;
    const truth = x => 0.25 + 1.3 * Math.pow(x, 1.6) + 0.18 * Math.sin(8 * x);
    const r = rng(5), pool = Array.from({ length: 500 }, () => Math.min(1, Math.max(0, 0.32 + 0.17 * randn(r) + (r() < 0.06 ? 0.4 * r() : 0))));
    function mda1(M) {
      const s = [pool.indexOf(Math.max(...pool))]; const D = pool.map(v => (v - pool[s[0]]) ** 2);
      while (s.length < M) { let j = 0; for (let i = 1; i < D.length; i++) if (D[i] > D[j]) j = i; s.push(j); for (let i = 0; i < D.length; i++) D[i] = Math.min(D[i], (pool[i] - pool[j]) ** 2); }
      return s.map(i => pool[i]);
    }
    function system(Cx, c) {
      const M = Cx.length, n = M + 2, A = Array.from({ length: n }, () => new Array(n).fill(0));
      for (let i = 0; i < M; i++) { for (let j = 0; j < M; j++) A[i][j] = Math.exp(-((Cx[i] - Cx[j]) ** 2) / (2 * c * c)); A[i][M] = A[M][i] = 1; A[i][M + 1] = A[M + 1][i] = Cx[i]; }
      return A;
    }
    function fit(Cx, Fv, c) {
      const Ai = inv(system(Cx, c)); if (!Ai) return null;
      let mx = 0; for (const row of Ai) for (const v of row) { if (!isFinite(v)) return null; mx = Math.max(mx, Math.abs(v)); }
      if (mx > 1e12) return null;
      const rhs = [...Fv, 0, 0], coef = Ai.map(row => row.reduce((s, v, j) => s + v * rhs[j], 0));
      const M = Cx.length, e = coef.slice(0, M).map((a, k) => a / Ai[k][k]);
      return { a: coef.slice(0, M), b0: coef[M], b1: coef[M + 1], loo: Math.sqrt(mean(e.map(v => v * v))), c, Cx };
    }
    const evalf = (m, x) => m.b0 + m.b1 * x + m.a.reduce((s, a, j) => s + a * Math.exp(-((x - m.Cx[j]) ** 2) / (2 * m.c * m.c)), 0);
    const xs = Array.from({ length: 301 }, (_, i) => i / 300);
    const rs = rng(21); let w = 0; const xt = Array.from({ length: 300 }, () => { w = 0.93 * w + 0.37 * randn(rs); return Math.min(1, Math.max(0, 0.34 + 0.2 * w)); });
    let best = null, A = null;
    function run(mode) {
      A = { mode, e: 0, err: [] }; let t0 = performance.now();
      const tick = now => { if (!A) { draw(); return; } A.e = (now - t0) / 1000; draw(); requestAnimationFrame(tick); };
      requestAnimationFrame(tick);
    }
    $m('rbBuild').onclick = () => run('build');
    $m('rbLooBtn').onclick = () => run('loo');
    function draw() {
      const M = +$m('rbM').value, lc = +$m('rbC').value, c = Math.pow(10, lc); out('rbM', M); out('rbC', dec(c, 3));
      const Cx = mda1(M), Fv = Cx.map(truth);
      const grid = Array.from({ length: 70 }, (_, i) => -2.2 + 2.5 * i / 69).map(l => { const m = fit(Cx, Fv, Math.pow(10, l)); return [l, m ? m.loo : null]; });
      best = grid.filter(q => q[1] != null).reduce((b, q) => (!b || q[1] < b[1] ? q : b), null);
      const m = fit(Cx, Fv, c);
      // kurva utama
      let F = frame($m('rbSvg'), 380, 320, [0, 1], [-0.6, 2.2], { xl: 'kondisi offshore x (PC, 0–1)', yl: 'Hs pantai (m)' });
      let s = F.s + `<defs>${clipPath('rbc', F)}</defs><g clip-path="url(#rbc)">`;
      s += `<path d="${line(xs.map(x => [x, truth(x)]), F)}" fill="none" stroke="${C.grey}" stroke-width="5" opacity=".45"/>`;
      const ease = q => q <= 0 ? 0 : q >= 1 ? 1 : q * q * (3 - 2 * q);
      let ghost = -1, cap = '';
      if (m && A && A.mode === 'build') {
        // animasi: bidang miring dulu, lalu gundukan tumbuh satu per satu, kurva biru = jumlah sementara
        const e = A.e, sl = ease(e / 1.2), sc = m.a.map((_, j) => ease((e - 1.4 - 0.5 * j) / 0.6));
        const k = sc.filter(v => v >= 1).length;
        s += `<path d="${line([[0, m.b0], [sl, m.b0 + m.b1 * sl]], F)}" stroke="${C.or}" stroke-width="2" stroke-dasharray="5 4"/>`;
        m.a.forEach((a, j) => { if (sc[j] > 0) s += `<path d="${line(xs.map(x => [x, sc[j] * a * Math.exp(-((x - Cx[j]) ** 2) / (2 * c * c))]), F)}" fill="none" stroke="${C.teal}" stroke-width="${sc[j] < 1 ? 2.5 : 1}" opacity=".8"/>`; });
        if (e > 1.2) s += `<path d="${line(xs.map(x => [x, m.b0 + m.b1 * x + m.a.reduce((t, a, j) => t + sc[j] * a * Math.exp(-((x - Cx[j]) ** 2) / (2 * c * c)), 0)]), F)}" fill="none" stroke="${C.acc}" stroke-width="2.4"/>`;
        cap = e < 1.3 ? '① Mulai dari <b>bidang miring</b> (oranye putus-putus): tren umum, belum melewati titik mana pun.'
          : k < M ? `② Tambahkan <b>gundukan ke-${Math.min(k + 1, M)}</b> dari ${M} (hijau tebal). Kurva biru = bidang miring + semua gundukan sejauh ini. Perhatikan kurva makin mendekati titik-titik hitam.`
          : '③ Semua gundukan terpasang: kurva biru <b>melewati semua kasus</b>. Tinggi tiap gundukan (a<sub>j</sub>) dihitung sekaligus dari sistem persamaan linear.';
        if (e > 1.4 + 0.5 * M + 2.5) A = null;
      } else if (m && A && A.mode === 'loo') {
        // animasi leave-one-out: sembunyikan kasus k, bangun RBF dari sisanya, ukur galat di kasus k
        const k = Math.floor(A.e / 1.5);
        if (k < M) {
          ghost = k;
          const Cm = Cx.filter((_, j) => j !== k), mk = fit(Cm, Cm.map(truth), c);
          if (mk) {
            const pk = evalf(mk, Cx[k]); A.err[k] = pk - truth(Cx[k]);
            s += `<path d="${line(xs.map(x => [x, evalf(mk, x)]), F)}" fill="none" stroke="${C.acc}" stroke-width="2" stroke-dasharray="6 4"/>`;
            s += `<line x1="${F.X(Cx[k])}" x2="${F.X(Cx[k])}" y1="${F.Y(pk)}" y2="${F.Y(truth(Cx[k]))}" stroke="${C.or}" stroke-width="3"/>`;
            s += `<circle cx="${F.X(Cx[k])}" cy="${F.Y(pk)}" r="4" fill="${C.or}"/>`;
          }
          cap = `Kasus ke-${k + 1} dari ${M} <b>disembunyikan</b> (lingkaran kosong). RBF dibangun dari ${M - 1} kasus lain (biru putus-putus), lalu ditanya nilai di posisi itu. Garis oranye = galat tebakannya: <b>${dec(A.err[k] ?? 0, 3)} m</b>.`;
        } else {
          const done = A.err.filter(v => v != null), rms = Math.sqrt(mean(done.map(v => v * v)));
          s += `<path d="${line(xs.map(x => [x, evalf(m, x)]), F)}" fill="none" stroke="${C.acc}" stroke-width="2.4"/>`;
          cap = `Selesai: akar rata-rata kuadrat ${M} galat = <b>${dec(rms, 4)} m</b>. Rumus Rippa memberi angka yang sama, <b>${dec(m.loo, 4)} m</b>, tapi dari satu matriks invers, tanpa ${M} kali membangun ulang. Ulangi untuk tiap kandidat c → kurva kanan.`;
          if (A.e > 1.5 * M + 6) A = null;
        }
      } else if (m) {
        if ($m('rbBumps').checked) m.a.forEach((a, j) => { s += `<path d="${line(xs.map(x => [x, a * Math.exp(-((x - Cx[j]) ** 2) / (2 * c * c))]), F)}" fill="none" stroke="${C.teal}" stroke-width="1" opacity=".7"/>`; });
        s += `<path d="${line([[0, m.b0], [1, m.b0 + m.b1]], F)}" stroke="${C.or}" stroke-width="1.5" stroke-dasharray="5 4"/>`;
        s += `<path d="${line(xs.map(x => [x, evalf(m, x)]), F)}" fill="none" stroke="${C.acc}" stroke-width="2.4"/>`;
        cap = 'Tekan salah satu tombol animasi untuk melihat cara RBF dibangun atau cara galat leave-one-out dihitung.';
      } else s += `<text x="${F.X(0.5)}" y="${F.Y(1)}" class="lbl" text-anchor="middle" style="fill:var(--c-ekstrem)">c terlalu besar: sistem hampir singular, ditolak</text>`;
      s += `</g>`; Cx.forEach((x, j) => { s += j === ghost ? `<circle cx="${F.X(x)}" cy="${F.Y(truth(x))}" r="6" fill="none" stroke="${C.ink}" stroke-width="2" stroke-dasharray="2 2"/>` : `<circle cx="${F.X(x)}" cy="${F.Y(truth(x))}" r="4.5" fill="${C.ink}"/>`; });
      $m('rbCap').innerHTML = cap;
      $m('rbSvg').innerHTML = s;
      // kurva LOO
      const vals = grid.filter(q => q[1] != null).map(q => Math.log10(Math.max(q[1], 1e-6)));
      const ylo = Math.floor(Math.min(...vals)), yhi = Math.ceil(Math.max(...vals));
      F = frame($m('rbLoo'), 380, 320, [-2.2, 0.3], [ylo, Math.max(yhi, ylo + 1)], { xl: 'lebar c (skala log)', yl: 'galat LOO E(c) (m, log)', fx: v => dec(Math.pow(10, v), 2), fy: v => fmt(+Math.pow(10, v).toPrecision(1)), tx: [-2, -1.5, -1, -0.5, 0] });
      let seg = [], h = F.s;
      grid.forEach(q => { if (q[1] == null) { if (seg.length) h += `<path d="${line(seg, F)}" fill="none" stroke="${C.acc}" stroke-width="2"/>`; seg = []; } else seg.push([q[0], Math.log10(Math.max(q[1], 1e-6))]); });
      if (seg.length) h += `<path d="${line(seg, F)}" fill="none" stroke="${C.acc}" stroke-width="2"/>`;
      if (best) h += `<path d="M${F.X(best[0])} ${F.Y(Math.log10(best[1])) - 9}l-6 -10h12z" fill="${C.ok}"/>`;
      if (m) h += `<circle cx="${F.X(lc)}" cy="${F.Y(Math.log10(Math.max(m.loo, 1e-6)))}" r="5" fill="${C.or}"/>`;
      $m('rbLoo').innerHTML = h;
      // deret waktu
      F = frame($m('rbTs'), 760, 200, [0, 299], [0, 1.8], { xl: 'jam', yl: 'Hs pantai (m)', l: 44 });
      let t = F.s + `<path d="${line(xt.map((x, i) => [i, truth(x)]), F)}" fill="none" stroke="${C.grey}" stroke-width="4" opacity=".5"/>`;
      let rm = null;
      if (m) { const yr = xt.map(x => Math.max(evalf(m, x), 0)); rm = Math.sqrt(mean(yr.map((v, i) => (v - truth(xt[i])) ** 2))); t += `<path d="${line(yr.map((v, i) => [i, v]), F)}" fill="none" stroke="${C.acc}" stroke-width="1.6"/>`; }
      $m('rbTs').innerHTML = t;
      $m('rbOut').innerHTML = `<span>M = <b>${M}</b> kasus</span><span>c = <b>${dec(c, 3)}</b></span>`
        + `<span>galat LOO sekarang <b>${m ? dec(m.loo, 3) : '—'}</b> m</span><span>c terbaik Rippa <b>${best ? dec(Math.pow(10, best[0]), 3) : '—'}</b> (LOO ${best ? dec(best[1], 3) : '—'} m)</span>`
        + `<span>RMSE deret 300 jam <b>${rm != null ? dec(rm, 3) : '—'}</b> m</span>`;
    }
    $m('rbBest').onclick = () => { if (best) { $m('rbC').value = best[0]; draw(); } };
    bind(['rbM', 'rbC', 'rbBumps'], draw);
  })();

  // ================================================================ demo metrik
  (function () {
    if (!$m('dmet')) return;
    const r = rng(17), N = 300, o = [], e = [];
    for (let i = 0; i < N; i++) { o.push(0.15 + 0.7 * Math.exp(0.55 * randn(r))); e.push(randn(r)); }
    function draw() {
      const B = +$m('mtB').value, S = +$m('mtS').value, Nn = +$m('mtN').value;
      out('mtB', (B >= 0 ? '+' : '') + dec(B)); out('mtS', '×' + dec(S)); out('mtN', dec(Nn));
      const m = o.map((v, i) => Math.max(S * v + B + Nn * e[i], 0));
      const d = m.map((v, i) => v - o[i]), ob = mean(o);
      const bias = mean(d), rmse = Math.sqrt(mean(d.map(v => v * v))), rr = corr(m, o), si = sd(d) / ob;
      const slope0 = o.reduce((s, v, i) => s + v * m[i], 0) / o.reduce((s, v) => s + v * v, 0);
      const dw = 1 - d.reduce((s, v) => s + v * v, 0) / m.reduce((s, v, i) => s + (Math.abs(v - ob) + Math.abs(o[i] - ob)) ** 2, 0);
      const mx = Math.max(...o, ...m) * 1.05;
      const F = frame($m('mtSvg'), 360, 320, [0, mx], [0, mx], { xl: 'observasi o (m)', yl: 'model m (m)' });
      let s = F.s + `<path d="${line([[0, 0], [mx, mx]], F)}" stroke="${C.grey}" stroke-dasharray="4 4"/>`;
      o.forEach((v, i) => { s += `<circle cx="${F.X(v)}" cy="${F.Y(m[i])}" r="2.4" fill="${C.acc}" opacity=".5"/>`; });
      s += `<path d="${line([[0, 0], [mx, slope0 * mx]], F)}" stroke="${C.or}" stroke-width="1.6"/>`;
      s += `<text x="${F.X(mx * 0.95)}" y="${F.Y(Math.min(slope0, 1.2) * mx * 0.95) - 6}" class="sm" text-anchor="end" style="fill:var(--c-ekstrem)">slope₀</text>`;
      $m('mtSvg').innerHTML = s;
      const row = (k, v, ideal, txt) => `<tr><td>${k}</td><td class="n"><b>${v}</b></td><td class="n" style="color:var(--faint)">${ideal}</td><td style="font-size:12.5px;color:var(--muted)">${txt}</td></tr>`;
      $m('mtTab').innerHTML = `<tr><th>Metrik</th><th>Nilai</th><th>Ideal</th><th>Bereaksi terhadap</th></tr>`
        + row('bias', dec(bias, 3), '0', 'geser rata-rata saja')
        + row('RMSE', dec(rmse, 3), '0', 'semua jenis galat')
        + row('r', dec(rr, 3), '1', 'derau; <i>tidak</i> peduli bias &amp; skala')
        + row('SI', dec(si, 3), '0', 'sebaran galat; tidak peduli bias')
        + row('slope₀', dec(slope0, 3), '1', 'skala (badai diremehkan?)')
        + row('Willmott d', dec(dw, 3), '1', 'gabungan, 0–1');
    }
    bind(['mtB', 'mtS', 'mtN'], draw);
  })();

  // ================================================================ progres & kontrol
  const KEY = 'kw-paham';
  let got = {}; try { got = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) { got = {}; }
  const boxes = [...document.querySelectorAll('#metode [data-got]')];
  function prog() {
    const n = boxes.filter(b => b.checked).length;
    $m('kwbar').style.width = (100 * n / boxes.length) + '%';
    $m('kwprog').textContent = n === boxes.length ? `Semua ${n} bagian dipahami. Mantap!` : `${n}/${boxes.length} bagian dipahami`;
    document.querySelectorAll('#kwtoc a[data-k]').forEach(a => a.classList.toggle('done', !!got[a.dataset.k]));
  }
  boxes.forEach(b => { b.checked = !!got[b.dataset.got]; b.addEventListener('change', () => { got[b.dataset.got] = b.checked; try { localStorage.setItem(KEY, JSON.stringify(got)); } catch (e) {} prog(); }); });
  $m('kwreset').onclick = () => { got = {}; boxes.forEach(b => b.checked = false); try { localStorage.removeItem(KEY); } catch (e) {} prog(); };
  $m('kwall').onchange = e => document.querySelectorAll('#metode details.deep').forEach(d => d.open = e.target.checked);
  prog();
})();
