// ================================================================ METODE: animasi (canvas)
(function () {
  const $a = id => document.getElementById(id);
  const RM = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  const dec = (v, k = 2) => (+v).toFixed(k).replace('.', ',');
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const ease = q => { q = clamp(q); return q * q * (3 - 2 * q); };
  const lerp = (a, b, t) => a + (b - a) * t;
  function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function randn(r) { let u = 0; while (!u) u = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * r()); }
  const mean = a => a.reduce((s, v) => s + v, 0) / a.length;

  // ---- palet dari variabel CSS (ikut tema terang/gelap)
  let PAL = null, palT = 0;
  function pal() {
    const now = performance.now();
    if (!PAL || now - palT > 700) {
      const cs = getComputedStyle(document.documentElement), g = v => cs.getPropertyValue(v).trim();
      PAL = { bg: g('--panel'), soft: g('--soft'), ink: g('--ink'), muted: g('--muted'), faint: g('--faint'), rule: g('--rule'),
        acc: g('--accent'), or: g('--c-ekstrem'), teal: g('--c-offshore'), ok: g('--ok'), warn: g('--warn'), hl: g('--hl') };
      palT = now;
    }
    return PAL;
  }
  const VIR = [[68, 1, 84], [59, 82, 139], [33, 145, 140], [94, 201, 98], [253, 231, 37]];
  function cmap(v) { v = clamp(v) * 4; const i = Math.min(3, Math.floor(v)), t = v - i, a = VIR[i], b = VIR[i + 1]; return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; }
  const rgb = c => `rgb(${c[0] | 0},${c[1] | 0},${c[2] | 0})`;

  // ---- kanvas tajam (devicePixelRatio) dengan tinggi bergantung lebar
  function setup(cv, hfn) {
    const w = cv.parentNode.clientWidth; if (!w) return null;
    const h = Math.round(hfn(w)), dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); cv.style.height = h + 'px'; }
    const ctx = cv.getContext('2d'); ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, w, h);
    ctx.font = '12px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif'; ctx.textBaseline = 'alphabetic';
    return { ctx, w, h, mob: w < 640 };
  }
  function txt(ctx, s, x, y, col, o = {}) { ctx.save(); ctx.fillStyle = col; ctx.font = `${o.b ? '600 ' : ''}${o.s || 12}px system-ui,-apple-system,"Segoe UI",Roboto,sans-serif`; ctx.textAlign = o.a || 'left'; ctx.globalAlpha = o.al ?? 1; ctx.fillText(s, x, y); ctx.restore(); }
  function rrect(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
  function dot(ctx, x, y, r, col, al = 1) { ctx.globalAlpha = al; ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.2832); ctx.fill(); ctx.globalAlpha = 1; }
  function arrowTo(ctx, x0, y0, x1, y1, col, w = 2) {
    ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
    const a = Math.atan2(y1 - y0, x1 - x0); ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x1 - 9 * Math.cos(a - 0.4), y1 - 9 * Math.sin(a - 0.4)); ctx.lineTo(x1 - 9 * Math.cos(a + 0.4), y1 - 9 * Math.sin(a + 0.4)); ctx.fill();
  }

  // ---- mesin animasi: jalan hanya saat terlihat & diputar
  const AN = [];
  const io = new IntersectionObserver(es => es.forEach(e => { const a = AN.find(x => x.root === e.target); if (a) { a.vis = e.isIntersecting; if (a.vis) a.redraw(); } }), { threshold: 0.02 });
  const ro = new ResizeObserver(es => es.forEach(e => { const a = AN.find(x => x.root === e.target); if (a && e.contentRect.width) a.redraw(); }));
  function reg(root, o) { const a = Object.assign({ root, vis: false }, o); AN.push(a); io.observe(root); ro.observe(root); return a; }
  let last = performance.now();
  function loop(now) { const dt = Math.min(0.05, (now - last) / 1000); last = now; for (const a of AN) if (a.vis && a.playing()) a.tick(dt); requestAnimationFrame(loop); }
  requestAnimationFrame(loop);

  // ---- pengendali adegan (caption, tombol, titik)
  function scenes(root, S, render) {
    const st = { k: 0, p: 0, hold: 0, playing: !RM };
    const num = root.querySelector('.snum'), ti = root.querySelector('.stitle'), tx = root.querySelector('.stext'), dots = root.querySelector('.sdots'), pb = root.querySelector('[data-a=play]');
    dots.innerHTML = S.map((s, i) => `<button type="button" aria-label="Adegan ${i + 1}: ${s.t}"></button>`).join('');
    function cap() {
      num.textContent = `Adegan ${st.k + 1}/${S.length}`; ti.textContent = S[st.k].t; tx.innerHTML = S[st.k].x;
      [...dots.children].forEach((b, i) => b.classList.toggle('on', i === st.k)); pb.textContent = st.playing ? '⏸ Jeda' : '▶ Putar';
    }
    function go(k) { st.k = (k + S.length) % S.length; st.p = st.playing ? 0 : 1; st.hold = 0; cap(); render(st); }
    root.querySelector('[data-a=prev]').onclick = () => go(st.k - 1);
    root.querySelector('[data-a=next]').onclick = () => go(st.k + 1);
    root.querySelector('[data-a=replay]').onclick = () => { st.playing = true; go(st.k); };
    pb.onclick = () => { st.playing = !st.playing; cap(); };
    [...dots.children].forEach((b, i) => b.onclick = () => go(i));
    st.tick = dt => { if (st.p < 1) st.p = Math.min(1, st.p + dt / S[st.k].d); else { st.hold += dt; if (st.hold > (S[st.k].h ?? 3)) go(st.k + 1); } render(st); };
    if (!st.playing) st.p = 1;
    cap();
    reg(root, { playing: () => st.playing, tick: st.tick, redraw: () => render(st) });
    return st;
  }

  // ================================================================ model gelombang mini (refraksi + shoaling + pecah)
  const WM = (function () {
    const NX = 160, NY = 100, DX = 50, g = 9.81, cache = new Map();
    const coastJ = i => 9 + 13 * Math.exp(-(((i - 52) / 13) ** 2)) - 3 * Math.exp(-(((i - 128) / 16) ** 2));
    function depth(tide) {
      const h = new Float32Array(NX * NY);
      for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) {
        const dist = j - coastJ(i);
        let d = dist <= 0 ? dist * 0.5 : 0.6 + 34 * (1 - Math.exp(-dist / 30));
        if (dist > 0) d = Math.max(1.2, d - 15 * Math.exp(-((i - 112) ** 2 + (j - 52) ** 2) / (2 * 9 * 9)));
        const r = Math.hypot(i - 30, j - 62);
        if (r < 22) d = Math.min(d, r < 6 ? (r - 6) * 0.6 : 0.4 + (r - 6) * 0.9);
        h[j * NX + i] = d + tide;
      }
      return h;
    }
    function disp(T, h) { const w = 2 * Math.PI / T, y = w * w * h / g, kh = y / Math.sqrt(Math.tanh(y)), k = kh / h, c = w / k, n = 0.5 * (1 + 2 * kh / Math.sinh(2 * kh)); return [c, n * c]; }
    function compute(dir, T, tide) {
      const key = `${dir}|${T}|${tide}`; if (cache.has(key)) return cache.get(key);
      const h = depth(tide), N = NX * NY, land = new Uint8Array(N), C = new Float32Array(N), CG = new Float32Array(N);
      for (let q = 0; q < N; q++) { if (h[q] <= 0.05) { land[q] = 1; continue; } const [c, cg] = disp(T, h[q]); C[q] = c; CG[q] = cg; }
      const pr = (dir + 180) * Math.PI / 180, di = Math.sin(pr), dj = -Math.cos(pr);
      const c0 = g * T / (2 * Math.PI), cg0 = c0 / 2;
      // waktu tempuh: Dijkstra 16-tetangga dari tepi yang dimasuki gelombang
      const TT = new Float32Array(N).fill(Infinity), heap = [], hk = [];
      const push = (q, v) => { heap.push(q); hk.push(v); let i = heap.length - 1; while (i > 0) { const p = (i - 1) >> 1; if (hk[p] <= hk[i]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; [hk[p], hk[i]] = [hk[i], hk[p]]; i = p; } };
      const pop = () => { const q = heap[0], v = hk[0], lq = heap.pop(), lv = hk.pop(); if (heap.length) { heap[0] = lq; hk[0] = lv; let i = 0; for (;;) { const l = 2 * i + 1, r = l + 1; let m = i; if (l < heap.length && hk[l] < hk[m]) m = l; if (r < heap.length && hk[r] < hk[m]) m = r; if (m === i) break; [heap[m], heap[i]] = [heap[i], heap[m]]; [hk[m], hk[i]] = [hk[i], hk[m]]; i = m; } } return [q, v]; };
      const src = []; for (let i = 0; i < NX; i++) src.push([i, NY - 1]); if (di > 0.05) for (let j = 0; j < NY; j++) src.push([0, j]); if (di < -0.05) for (let j = 0; j < NY; j++) src.push([NX - 1, j]);
      let smin = Infinity; src.forEach(([i, j]) => { smin = Math.min(smin, (i * di + j * dj) * DX); });
      src.forEach(([i, j]) => { const q = j * NX + i; if (land[q]) return; const t0 = ((i * di + j * dj) * DX - smin) / c0; if (t0 < TT[q]) { TT[q] = t0; push(q, t0); } });
      const OFF = [[1, 0], [0, 1], [1, 1], [1, -1], [2, 1], [1, 2], [2, -1], [1, -2]].flatMap(([a, b]) => [[a, b], [-a, -b]]);
      while (heap.length) {
        const [q, v] = pop(); if (v > TT[q]) continue;
        const i = q % NX, j = (q / NX) | 0;
        for (const [a, b] of OFF) { const ii = i + a, jj = j + b; if (ii < 0 || jj < 0 || ii >= NX || jj >= NY) continue; const r = jj * NX + ii; if (land[r]) continue; const nv = v + Math.hypot(a, b) * DX * 0.5 * (1 / C[q] + 1 / C[r]); if (nv < TT[r]) { TT[r] = nv; push(r, nv); } }
      }
      // bayangan daratan: telusuri mundur melawan arah rambat
      let sh = new Float32Array(N);
      for (let q = 0; q < N; q++) { if (land[q]) continue; let x = q % NX, y = (q / NX) | 0, s = 1; for (let k = 0; k < 220; k++) { x -= di; y -= dj; const xi = Math.round(x), yi = Math.round(y); if (xi < 0 || yi < 0 || xi >= NX || yi >= NY) break; if (land[yi * NX + xi]) { s = 0.22; break; } } sh[q] = s; }
      for (let pass = 0; pass < 3; pass++) { const o = new Float32Array(N); for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) { let s = 0, n = 0; for (let b = -3; b <= 3; b++) for (let a = -3; a <= 3; a++) { const ii = i + a, jj = j + b; if (ii < 0 || jj < 0 || ii >= NX || jj >= NY) continue; s += sh[jj * NX + ii]; n++; } o[j * NX + i] = s / n; } sh = o; }
      const H = new Float32Array(N), brk = new Uint8Array(N);
      for (let q = 0; q < N; q++) { if (land[q]) continue; let v = Math.sqrt(cg0 / CG[q]) * sh[q]; const hb = 0.73 * h[q]; if (v >= hb) { v = hb; brk[q] = 1; } H[q] = v; }
      const res = { NX, NY, DX, h, land, TT, H, brk };
      if (cache.size > 40) cache.clear(); cache.set(key, res); return res;
    }
    return { compute, NX, NY, DX };
  })();
  function waterRGB(h) { const t = clamp(h / 36); return [lerp(96, 22, t), lerp(196, 92, t), lerp(214, 160, t)]; }
  const LAND = [214, 198, 160];

  // ================================================================ 1 · alur end-to-end
  (function () {
    const root = $a('aStory'); if (!root) return;
    const cv = root.querySelector('canvas'), N = 300, K = 18, r = rng(42);
    const hs = [], raw = [], dirNE = []; let ar = 0;
    for (let i = 0; i < N; i++) {
      const s = Math.cos(2 * Math.PI * i / N); ar = 0.88 * ar + 0.3 * randn(r);
      const v = (0.45 + 0.55 * Math.max(0, s) + 0.18 * Math.max(0, -s)) * Math.exp(0.33 * ar);
      hs.push(v); raw.push(0.68 * v); dirNE.push(s + 0.35 * randn(r) > 0 ? 1 : 0);
    }
    const hmax = Math.max(...hs) * 1.08;
    const p1 = hs.map(v => v / Math.max(...hs)), p2 = dirNE.map((d, i) => clamp(0.18 + 0.62 * d + 0.12 * randn(r), 0.02, 0.98));
    const coast = hs.map((v, i) => v * (dirNE[i] ? 0.78 : 0.42) * (0.9 + 0.2 * p2[i]));
    const d2 = (i, j) => (p1[i] - p1[j]) ** 2 + (p2[i] - p2[j]) ** 2;
    const sel = [hs.indexOf(Math.max(...hs))], D = hs.map((_, i) => d2(i, sel[0]));
    while (sel.length < K) { let j = 0; for (let i = 1; i < N; i++) if (D[i] > D[j]) j = i; sel.push(j); for (let i = 0; i < N; i++) D[i] = Math.min(D[i], d2(i, j)); }
    const near = hs.map((_, i) => { let b = sel[0]; for (const s of sel) if (d2(i, s) < d2(i, b)) b = s; return b; });
    const nd = hs.map((_, i) => Math.sqrt(d2(i, near[i]))), ndm = Math.max(...nd);
    const cmax = Math.max(...coast);
    const S = [
      { t: 'Data offshore per jam', d: 3.5, x: 'ERA5 memberi kondisi laut lepas <b>setiap jam</b>. Tiap titik di grafik atas = satu jam (di sini 300 jam sebagai contoh; aslinya 263 ribu jam untuk 30 tahun). Tinggi titik = Hs offshore.' },
      { t: 'Kalibrasi dengan satelit', d: 2.5, x: 'ERA5 di selat cenderung <b>kekecilan</b>. Kalibrasi menaikkan semua nilai dengan rumus a·Hs + b yang dicocokkan ke satelit. Garis abu-abu putus = sebelum kalibrasi.' },
      { t: 'Pindah ke ruang kondisi', d: 3.5, x: 'Setiap jam diringkas (PCA) menjadi satu <b>titik di ruang kondisi</b>. Jam dengan kondisi mirip (Hs, arah, angin) berdekatan, walau terjadi di tahun berbeda. Terbentuk dua kelompok: monsun timur laut dan barat daya.' },
      { t: 'MDA memilih kasus', d: 4.5, x: 'MDA memilih <b>kasus yang paling berbeda satu sama lain</b>: pertama jam dengan Hs terbesar, lalu berturut-turut titik yang paling jauh dari semua yang sudah terpilih. Hasilnya menutup tepi-tepi awan, termasuk badai.' },
      { t: 'SWAN hanya untuk kasus terpilih', d: 4.5, x: 'Hanya kasus terpilih yang dikirim ke <b>SWAN</b>. Setiap kasus menghasilkan satu peta gelombang lengkap di seluruh domain (kotak berwarna; makin kuning = makin tinggi). Asli: 200 kasus, ±1 jam.' },
      { t: 'RBF menyebarkan hasil', d: 3.5, x: 'Untuk setiap jam lain, <b>RBF</b> mencampur hasil SWAN dari kasus-kasus terdekat di ruang kondisi. Warna titik = Hs pantai hasil tebakan. Makin dekat ke kasus, makin cepat "terjawab".' },
      { t: 'Deret pantai 30 tahun', d: 4, h: 5, x: 'Semua jam kembali ke garis waktu sebagai <b>Hs di pantai</b> (biru), dibanding offshore (abu-abu). Dari deret ini dihitung statistik, peta, dan validasi. SWAN hanya dijalankan untuk kotak-kotak di kanan.' },
    ];
    function L(w, h, mob) {
      if (!mob) { const cw = (w - 120) * 0.47; return { TL: { x: 56, y: 40, w: w - 80, h: 100 }, CL: { x: 56, y: 196, w: cw, h: h - 222 }, SW: { x: 56 + cw + 48, y: 196, w: w - 56 - cw - 48 - 24, h: h - 222 } }; }
      return { TL: { x: 34, y: 36, w: w - 48, h: 96 }, CL: { x: 34, y: 186, w: w - 48, h: 150 }, SW: { x: 14, y: 386, w: w - 28, h: h - 400 } };
    }
    function render(st) {
      const c = setup(cv, w => w < 640 ? 600 : 410); if (!c) return; const { ctx, w, h, mob } = c, P = pal(), { TL, CL, SW } = L(w, h, mob), k = st.k, p = st.p;
      const tx = i => TL.x + i / (N - 1) * TL.w, ty = v => TL.y + TL.h - v / hmax * TL.h;
      const cx = i => CL.x + 8 + p1[i] * (CL.w - 16), cy = i => CL.y + CL.h - 8 - p2[i] * (CL.h - 16);
      const cols = 6, gap = 6, tw = (SW.w - gap * (cols - 1)) / cols, th = (SW.h - gap * 2) / 3;
      const tile = q => ({ x: SW.x + (q % cols) * (tw + gap), y: SW.y + Math.floor(q / cols) * (th + gap) });
      // panel
      const panel = (R, lab, on) => { ctx.globalAlpha = on ? 1 : 0.45; ctx.strokeStyle = P.rule; ctx.lineWidth = 1; rrect(ctx, R.x - 6, R.y - 6, R.w + 12, R.h + 12, 8); ctx.stroke(); txt(ctx, lab, R.x - 4, R.y - 14, P.muted, { b: 1 }); ctx.globalAlpha = 1; };
      panel(TL, k >= 6 ? 'Garis waktu · Hs pantai (biru) vs offshore (abu-abu)' : 'Garis waktu · Hs offshore ERA5 per jam', k <= 2 || k === 6);
      panel(CL, 'Ruang kondisi (PC1 ≈ Hs, PC2 ≈ arah)', k >= 2 && k <= 6);
      panel(SW, 'SWAN · satu peta per kasus terpilih', k >= 4);
      txt(ctx, 'waktu →', TL.x + TL.w, TL.y + TL.h + 16, P.faint, { a: 'right', s: 11 });
      txt(ctx, 'Hs', TL.x - 26, TL.y + 12, P.faint, { s: 11 });
      // garis waktu
      if (k <= 1) {
        const n = k === 0 ? Math.floor(ease(p) * N) : N, f = k === 1 ? ease(p) : 0;
        if (k === 1) { ctx.setLineDash([4, 4]); ctx.strokeStyle = P.faint; ctx.beginPath(); raw.forEach((v, i) => i ? ctx.lineTo(tx(i), ty(v)) : ctx.moveTo(tx(i), ty(v))); ctx.stroke(); ctx.setLineDash([]); }
        for (let i = 0; i < n; i++) dot(ctx, tx(i), ty(lerp(raw[i], hs[i], f)), 2.4, P.teal, 0.85);
        if (k === 1) txt(ctx, `× ${dec(1 / 0.68, 2)} (dikalibrasi)`, TL.x + TL.w - 4, TL.y + 14, P.or, { a: 'right', b: 1 });
      } else if (k < 6) {
        ctx.globalAlpha = 0.25; ctx.strokeStyle = P.teal; ctx.beginPath(); hs.forEach((v, i) => i ? ctx.lineTo(tx(i), ty(v)) : ctx.moveTo(tx(i), ty(v))); ctx.stroke(); ctx.globalAlpha = 1;
      }
      // tile SWAN
      if (k >= 4) sel.forEach((s, q) => {
        const T = tile(q), fill = k > 4 ? 1 : clamp((p * 2 - q / K - 0.75) * 3);
        ctx.strokeStyle = P.rule; ctx.strokeRect(T.x, T.y, tw, th);
        if (fill > 0) {
          ctx.globalAlpha = fill; const gr = ctx.createLinearGradient(0, T.y + th, 0, T.y);
          gr.addColorStop(0, rgb(cmap(0.25 + 0.75 * hs[s] / hmax))); gr.addColorStop(1, rgb(cmap(0.7 * coast[s] / cmax)));
          ctx.fillStyle = gr; ctx.fillRect(T.x, T.y, tw, th); ctx.fillStyle = rgb(LAND); ctx.fillRect(T.x, T.y, tw, Math.max(3, th * 0.14));
          ctx.globalAlpha = 1;
        }
        if (tw > 34) txt(ctx, 'c' + String(q + 1).padStart(2, '0'), T.x + 3, T.y + th - 4, '#fff', { s: 10, b: 1, al: fill });
      });
      // awan titik
      if (k === 2) {
        for (let i = 0; i < N; i++) { const q = ease(p * 1.6 - i / N * 0.6); dot(ctx, lerp(tx(i), cx(i), q), lerp(ty(hs[i]), cy(i), q), 2.4, P.teal, 0.85); }
      } else if (k >= 3 && k <= 5) {
        for (let i = 0; i < N; i++) {
          let col = P.faint, al = 0.7;
          if (k === 5) { const q = (ease(p) * 1.15 - nd[i] / ndm); if (q > 0) { col = rgb(cmap(coast[i] / cmax)); al = 1; } if (q > 0 && q < 0.12) { ctx.strokeStyle = P.acc; ctx.globalAlpha = 0.5; ctx.beginPath(); ctx.moveTo(cx(i), cy(i)); ctx.lineTo(cx(near[i]), cy(near[i])); ctx.stroke(); ctx.globalAlpha = 1; } }
          dot(ctx, cx(i), cy(i), 2.4, col, al);
        }
        const nsel = k === 3 ? Math.min(K, 1 + Math.floor(ease(p) * K)) : K;
        for (let q = 0; q < nsel; q++) {
          const s = sel[q], fresh = k === 3 && q === nsel - 1 && p < 1;
          ctx.strokeStyle = P.or; ctx.lineWidth = fresh ? 3 : 2; ctx.beginPath(); ctx.arc(cx(s), cy(s), fresh ? 6 + 6 * (1 - ((p * K) % 1)) : 6, 0, 6.2832); ctx.stroke();
          if (fresh && q > 0) { let b = sel[0]; for (let z = 0; z < q; z++) if (d2(s, sel[z]) < d2(s, b)) b = sel[z]; ctx.setLineDash([4, 3]); ctx.beginPath(); ctx.moveTo(cx(s), cy(s)); ctx.lineTo(cx(b), cy(b)); ctx.stroke(); ctx.setLineDash([]); }
        }
        if (k === 4) sel.forEach((s, q) => { const f = ease(p * 2 - q / K), T = tile(q); if (f > 0 && f < 1) dot(ctx, lerp(cx(s), T.x + tw / 2, f), lerp(cy(s), T.y + th / 2, f), 4, P.or); });
        ctx.lineWidth = 1;
      } else if (k === 6) {
        ctx.globalAlpha = 0.5; ctx.strokeStyle = P.faint; ctx.beginPath(); hs.forEach((v, i) => i ? ctx.lineTo(tx(i), ty(v)) : ctx.moveTo(tx(i), ty(v))); ctx.stroke(); ctx.globalAlpha = 1;
        let arrived = 0;
        for (let i = 0; i < N; i++) { const q = ease(p * 1.5 - i / N * 0.5); if (q >= 1) arrived = i; dot(ctx, lerp(cx(i), tx(i), q), lerp(cy(i), ty(coast[i]), q), 2.4, q >= 1 ? P.acc : rgb(cmap(coast[i] / cmax)), 0.9); }
        if (p > 0.3) { ctx.strokeStyle = P.acc; ctx.lineWidth = 1.6; ctx.beginPath(); for (let i = 0; i <= arrived; i++) i ? ctx.lineTo(tx(i), ty(coast[i])) : ctx.moveTo(tx(i), ty(coast[i])); ctx.stroke(); ctx.lineWidth = 1; }
      }
      if (k >= 4) txt(ctx, `${K} kasus SWAN → ${N} jam`, SW.x + SW.w, SW.y + SW.h + 18, P.muted, { a: 'right', s: 11 });
    }
    scenes(root, S, render);
  })();

  // ================================================================ 2 · cara kerja quantile mapping
  (function () {
    const root = $a('aQM'); if (!root) return;
    const cv = root.querySelector('canvas'), n = 24, r = rng(8);
    const sat = Array.from({ length: n }, () => 0.25 + 0.55 * Math.exp(0.45 * randn(r)));
    const era = Array.from({ length: n }, () => 0.62 * (0.25 + 0.55 * Math.exp(0.45 * randn(r))));
    const rank = a => { const o = a.map((v, i) => [v, i]).sort((x, y) => x[0] - y[0]); const rk = new Array(n); o.forEach(([, i], k) => rk[i] = k); return rk; };
    const rkE = rank(era), rkS = rank(sat), sE = [...era].sort((a, b) => a - b), sS = [...sat].sort((a, b) => a - b);
    const mx = mean(sE), my = mean(sS); let nu = 0, de = 0; sE.forEach((v, i) => { nu += (v - mx) * (sS[i] - my); de += (v - mx) ** 2; });
    const A = nu / de, B = my - A * mx, vmax = Math.max(...sat, ...era.map(v => A * v + B)) * 1.06;
    const S = [
      { t: 'Dua kumpulan data', d: 1.5, x: 'Atas: Hs dari <b>ERA5</b>. Bawah: Hs dari <b>satelit</b>. Keduanya dalam urutan waktu dan tidak harus dari jam yang sama. ERA5 terlihat lebih pendek.' },
      { t: 'Urutkan masing-masing', d: 2.5, x: 'Setiap baris diurutkan <b>dari kecil ke besar</b>, terpisah. Kita tidak lagi peduli kapan nilai itu terjadi; yang dibandingkan adalah <i>distribusinya</i>.' },
      { t: 'Pasangkan peringkat yang sama', d: 2.5, x: 'Nilai terkecil ERA5 dipasangkan dengan nilai terkecil satelit, kedua terkecil dengan kedua terkecil, dan seterusnya. Inilah pasangan <b>kuantil</b>.' },
      { t: 'Gambar di Q–Q plot, tarik garis', d: 3, x: 'Tiap pasangan menjadi satu titik (x = ERA5, y = satelit). Titik di atas garis 1:1 berarti ERA5 kekecilan. Garis lurus terbaik melalui titik-titik ini memberi <b>a</b> (kemiringan) dan <b>b</b> (titik potong).' },
      { t: 'Terapkan koreksi', d: 2.5, h: 4, x: 'Semua nilai ERA5 diubah: <b>Hs baru = a · Hs + b</b>. Batang ERA5 memanjang, dan titik di Q–Q plot bergeser ke garis 1:1. Distribusi kini cocok dengan satelit.' },
    ];
    function render(st) {
      const c = setup(cv, w => w < 640 ? 610 : 340); if (!c) return; const { ctx, w, mob } = c, P = pal(), k = st.k, p = st.p;
      const BA = mob ? { x: 46, y: 26, w: w - 60, h: 300 } : { x: 56, y: 26, w: w * 0.56 - 70, h: 290 };
      const QQ = mob ? { x: 56, y: 380, w: w - 84, h: 196 } : { x: w * 0.56 + 44, y: 30, w: w * 0.44 - 70, h: 256 };
      const y1 = BA.y + BA.h * 0.44, y2 = BA.y + BA.h * 0.94, bh = BA.h * 0.38, bw = BA.w / n * 0.72, X = idx => BA.x + (idx + 0.5) * BA.w / n;
      txt(ctx, 'ERA5', BA.x - 8, y1 - bh + 4, P.or, { a: 'right', b: 1 }); txt(ctx, 'Satelit', BA.x - 8, y2 - bh + 4, P.muted, { a: 'right', b: 1 });
      ctx.strokeStyle = P.rule; [y1, y2].forEach(y => { ctx.beginPath(); ctx.moveTo(BA.x, y + 0.5); ctx.lineTo(BA.x + BA.w, y + 0.5); ctx.stroke(); });
      const sortT = k === 0 ? 0 : k === 1 ? ease(p) : 1, fixT = k === 4 ? ease(p) : 0;
      for (let i = 0; i < n; i++) {
        const xe = lerp(X(i), X(rkE[i]), sortT), ve = lerp(era[i], A * era[i] + B, fixT), he = ve / vmax * bh;
        ctx.fillStyle = fixT > 0 ? P.acc : P.or; ctx.globalAlpha = 0.85; ctx.fillRect(xe - bw / 2, y1 - he, bw, he);
        const xs = lerp(X(i), X(rkS[i]), sortT), hs = sat[i] / vmax * bh; ctx.fillStyle = P.faint; ctx.fillRect(xs - bw / 2, y2 - hs, bw, hs); ctx.globalAlpha = 1;
      }
      if (k === 1 || k === 0) txt(ctx, k === 0 ? 'urutan waktu →' : 'diurutkan: kecil → besar', BA.x + BA.w, y2 + 16, P.faint, { a: 'right', s: 11 });
      if (k >= 2) {
        const m = k === 2 ? Math.floor(ease(p) * n) : n;
        for (let q = 0; q < m; q++) { const ve = lerp(sE[q], A * sE[q] + B, fixT); ctx.strokeStyle = P.acc; ctx.globalAlpha = k === 2 ? 0.8 : 0.25; ctx.beginPath(); ctx.moveTo(X(q), y1 - ve / vmax * bh); ctx.lineTo(X(q), y2 - sS[q] / vmax * bh); ctx.stroke(); ctx.globalAlpha = 1; }
      }
      // Q–Q plot
      const qa = k >= 3 ? 1 : 0.3, qx = v => QQ.x + v / vmax * QQ.w, qy = v => QQ.y + QQ.h - v / vmax * QQ.h;
      ctx.globalAlpha = qa; ctx.strokeStyle = P.rule; ctx.strokeRect(QQ.x, QQ.y, QQ.w, QQ.h);
      ctx.setLineDash([4, 4]); ctx.strokeStyle = P.faint; ctx.beginPath(); ctx.moveTo(qx(0), qy(0)); ctx.lineTo(qx(vmax), qy(vmax)); ctx.stroke(); ctx.setLineDash([]);
      txt(ctx, '1:1', qx(vmax * 0.86), qy(vmax * 0.86) + 16, P.faint, { s: 11 });
      txt(ctx, 'kuantil ERA5 →', QQ.x + QQ.w, QQ.y + QQ.h + 16, P.faint, { a: 'right', s: 11 });
      ctx.save(); ctx.translate(QQ.x - 10, QQ.y + QQ.h / 2); ctx.rotate(-Math.PI / 2); txt(ctx, 'kuantil satelit →', 0, 0, P.faint, { a: 'center', s: 11 }); ctx.restore();
      [0.5, 1, 1.5].forEach(v => { if (v < vmax) { txt(ctx, dec(v, 1), qx(v), QQ.y + QQ.h + 14, P.faint, { a: 'center', s: 10 }); txt(ctx, dec(v, 1), QQ.x - 4, qy(v) + 4, P.faint, { a: 'right', s: 10 }); } });
      ctx.globalAlpha = 1;
      if (k >= 3) {
        for (let q = 0; q < n; q++) {
          const f = k === 3 ? ease(p * 1.6 - q / n * 0.6) : 1, ve = lerp(sE[q], A * sE[q] + B, fixT);
          dot(ctx, lerp(X(q), qx(ve), f), lerp((y1 + y2) / 2 - bh / 2, qy(sS[q]), f), 3.6, fixT > 0 ? P.acc : P.or, 0.9);
        }
        const lt = k === 3 ? ease((p - 0.6) / 0.4) : 1;
        if (lt > 0 && fixT < 1) { ctx.strokeStyle = P.or; ctx.lineWidth = 2; ctx.globalAlpha = 1 - fixT; ctx.beginPath(); ctx.moveTo(qx(0), qy(B)); const xe = (vmax - B) / A * lt; ctx.lineTo(qx(xe), qy(A * xe + B)); ctx.stroke(); ctx.globalAlpha = 1; ctx.lineWidth = 1; }
        if (lt > 0) txt(ctx, `a = ${dec(A)} · b = ${dec(B)} m`, QQ.x + 8, QQ.y + 18, P.ink, { b: 1 });
      }
    }
    scenes(root, S, render);
  })();

  // ================================================================ 3 · PCA memutar sumbu
  (function () {
    const root = $a('aPCA'); if (!root) return;
    const cv = root.querySelector('canvas'), r = rng(12), N = 170;
    const X0 = [], Y0 = []; for (let i = 0; i < N; i++) { const a = randn(r), b = randn(r); X0.push(0.4 * a); Y0.push(1.5 * (0.8 * a + 0.6 * b)); }
    const mx = mean(X0), my = mean(Y0), xr = X0.map(v => v - mx), yr = Y0.map(v => v - my);
    const sx = Math.sqrt(mean(xr.map(v => v * v))), sy = Math.sqrt(mean(yr.map(v => v * v)));
    const xz = xr.map(v => v / sx), yz = yr.map(v => v / sy);
    const vr = th => mean(xz.map((x, i) => (x * Math.cos(th) + yz[i] * Math.sin(th)) ** 2));
    let th1 = 0, vb = 0; for (let a = 0; a < Math.PI; a += 0.002) { const v = vr(a); if (v > vb) { vb = v; th1 = a; } }
    const tot = mean(xz.map((x, i) => x * x + yz[i] * yz[i])), f1 = vb / tot;
    const S = [
      { t: 'Satuan mentah', d: 1.2, x: `Hs (m) di sumbu datar, periode (s) di sumbu tegak, <b>skala sama</b>. Awan titik memanjang ke atas hanya karena periode bervariasi ±${dec(sy, 1)} s sedangkan Hs ±${dec(sx, 1)} m. Tanpa penyetaraan, jarak antar jam hampir seluruhnya ditentukan periode.` },
      { t: 'Standardisasi (z-score)', d: 2.2, x: 'Tiap variabel dikurangi rata-rata lalu dibagi simpangan bakunya. Kini keduanya bervariasi ±1 dan <b>setara</b>. Terlihat jelas: Hs dan periode naik bersama (berkorelasi).' },
      { t: 'Cari arah variasi terbesar', d: 5, x: 'Sebuah garis diputar mengelilingi pusat. Untuk tiap sudut, titik-titik diproyeksikan ke garis (tanda kecil) dan dihitung <b>seberapa menyebar</b> proyeksinya (batang di samping). Sudut dengan sebaran terbesar = <b>PC1</b>.' },
      { t: 'Putar sumbu', d: 2.2, x: 'Seluruh awan diputar sehingga PC1 menjadi sumbu datar dan PC2 (tegak lurus) menjadi sumbu tegak. Tidak ada informasi yang hilang; hanya sudut pandangnya yang berubah.' },
      { t: 'Buang komponen kecil', d: 2.2, h: 4, x: `PC1 sendiri menyimpan <b>${(100 * f1).toFixed(0)}%</b> variasi. Kalau PC2 dibuang, titik-titik turun ke sumbu PC1: dua angka diwakili satu. Di Konfersi: 19 angka → 14 PC dengan 99% variasi tersimpan.` },
    ];
    function render(st) {
      const c = setup(cv, w => w < 640 ? 470 : 360); if (!c) return; const { ctx, w, h, mob } = c, P = pal(), k = st.k, p = st.p;
      const PW = mob ? w : w * 0.66, cx = PW / 2, cy = mob ? 175 : h / 2, R = Math.min(PW / 2, (mob ? 175 : h / 2)) - 22;
      const scR = R / 5, scZ = R / 3.3;
      const zt = k === 0 ? 0 : k === 1 ? ease(p) : 1, sc = lerp(scR, scZ, zt);
      const rotT = k === 3 ? ease(p) : k > 3 ? 1 : 0, projT = k === 4 ? ease(p) : 0;
      let ang = 0; if (k === 2) ang = p < 0.78 ? Math.PI * p / 0.78 : lerp(Math.PI, th1 + Math.PI, ease((p - 0.78) / 0.22)); else if (k > 2) ang = th1;
      const rot = -th1 * rotT, cr = Math.cos(rot), sr = Math.sin(rot);
      const pts = xr.map((x, i) => { let px = lerp(x, xz[i], zt), py = lerp(yr[i], yz[i], zt); const qx = px * cr - py * sr, qy = (px * sr + py * cr) * (1 - projT); return [qx, qy]; });
      // sumbu
      ctx.strokeStyle = P.rule; ctx.beginPath(); ctx.moveTo(cx - R, cy); ctx.lineTo(cx + R, cy); ctx.moveTo(cx, cy - R); ctx.lineTo(cx, cy + R); ctx.stroke();
      const lx = rotT > 0.5 ? 'PC1' : zt > 0.5 ? 'Hs (z-score)' : 'Hs (m)', ly = rotT > 0.5 ? 'PC2' : zt > 0.5 ? 'periode (z-score)' : 'periode (s)';
      txt(ctx, lx, cx + R, cy + 16, P.muted, { a: 'right', b: 1 }); txt(ctx, ly, cx + 6, cy - R + 12, P.muted, { b: 1 });
      if (zt < 0.5) [-4, -2, 2, 4].forEach(v => { txt(ctx, String(v), cx - 6, cy - v * sc + 4, P.faint, { a: 'right', s: 10 }); txt(ctx, String(v), cx + v * sc, cy + 14, P.faint, { a: 'center', s: 10 }); });
      pts.forEach(([x, y]) => dot(ctx, cx + x * sc, cy - y * sc, 2.6, P.teal, 0.6));
      if (k === 2 || (k === 3 && rotT < 1)) {
        const a2 = k === 3 ? th1 + rot : ang, dx = Math.cos(a2), dy = Math.sin(a2);
        ctx.strokeStyle = P.acc; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(cx - dx * R, cy + dy * R); ctx.lineTo(cx + dx * R, cy - dy * R); ctx.stroke(); ctx.lineWidth = 1;
        if (k === 2) { ctx.strokeStyle = P.or; ctx.globalAlpha = 0.6; pts.forEach(([x, y]) => { const t = x * dx + y * dy; const qx = cx + t * dx * sc, qy = cy - t * dy * sc; ctx.beginPath(); ctx.moveTo(qx - dy * 4, qy - dx * 4); ctx.lineTo(qx + dy * 4, qy + dx * 4); ctx.stroke(); }); ctx.globalAlpha = 1; }
      }
      if (k >= 3) { const L1 = 2 * Math.sqrt(vb) * scZ, L2 = 2 * Math.sqrt(tot - vb) * scZ, a1 = th1 + rot; arrowTo(ctx, cx, cy, cx + Math.cos(a1) * L1, cy - Math.sin(a1) * L1, P.acc, 3); if (projT < 0.9) arrowTo(ctx, cx, cy, cx - Math.sin(a1) * L2 * (1 - projT), cy - Math.cos(a1) * L2 * (1 - projT), P.or, 3); }
      // meter varians
      if (k === 2) {
        const M = mob ? { x: 30, y: 2 * cy + 26, w: w - 60, h: 16 } : { x: PW + 20, y: h / 2 - 8, w: w - PW - 50, h: 16 };
        const vcur = vr(ang % Math.PI), fr = vcur / tot;
        txt(ctx, `sebaran proyeksi pada garis: ${(100 * fr).toFixed(0)}% dari total`, M.x, M.y - 8, P.ink, { b: 1 });
        ctx.fillStyle = P.soft; ctx.fillRect(M.x, M.y, M.w, M.h); ctx.fillStyle = P.acc; ctx.fillRect(M.x, M.y, M.w * fr, M.h);
        ctx.strokeStyle = P.ok; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(M.x + M.w * f1, M.y - 4); ctx.lineTo(M.x + M.w * f1, M.y + M.h + 4); ctx.stroke(); ctx.lineWidth = 1;
        txt(ctx, `maksimum ${(100 * f1).toFixed(0)}% = PC1`, M.x + M.w * f1, M.y + M.h + 18, P.ok, { a: 'center', s: 11 });
        txt(ctx, `sudut garis: ${(((ang * 180 / Math.PI) % 180)).toFixed(0)}°`, M.x, M.y + M.h + 36, P.muted, { s: 11 });
      } else if (!mob) {
        const lines = k === 0 ? [`σ Hs = ${dec(sx)} m`, `σ periode = ${dec(sy)} s`, 'periode mendominasi'] : k === 1 ? ['σ Hs = 1', 'σ periode = 1', `korelasi r = ${dec(mean(xz.map((x, i) => x * yz[i])))}`] : [`PC1: ${(100 * f1).toFixed(0)}% variasi`, `PC2: ${(100 * (1 - f1)).toFixed(0)}% variasi`, k === 4 ? 'PC2 dibuang' : 'tidak ada yang hilang'];
        lines.forEach((s, i) => txt(ctx, s, PW + 20, h / 2 - 20 + i * 22, i === 2 ? P.acc : P.ink, { b: i === 2 }));
      }
    }
    scenes(root, S, render);
  })();

  // ================================================================ 5 · gelombang masuk ke pantai (refraksi, shoaling, pecah)
  (function () {
    const root = $a('aWave'); if (!root) return;
    const cv = root.querySelector('canvas'), off = document.createElement('canvas'); off.width = WM.NX; off.height = WM.NY;
    const octx = off.getContext('2d'), img = octx.createImageData(WM.NX, WM.NY);
    let tm = 0, playing = !RM, field = null;
    const ids = ['wvDir', 'wvT', 'wvTide'];
    function params() { return { dir: +$a('wvDir').value, T: +$a('wvT').value, tide: +$a('wvTide').value, hs: $a('wvHs').checked }; }
    function upd() {
      const q = params(); field = WM.compute(q.dir, q.T, q.tide);
      $a('wvDiro').textContent = q.dir + '°'; $a('wvTo').textContent = dec(q.T, 0) + ' s'; $a('wvTideo').textContent = (q.tide >= 0 ? '+' : '') + dec(q.tide, 1) + ' m';
      const nb = field.brk.reduce((s, v) => s + v, 0), L0 = 9.81 * q.T * q.T / (2 * Math.PI);
      $a('wvOut').innerHTML = `<span>panjang gelombang laut dalam <b>${L0.toFixed(0)} m</b></span><span>sel pecah <b>${(100 * nb / (WM.NX * WM.NY)).toFixed(1).replace('.', ',')}%</b></span><span>${q.hs ? 'Mode: Hs rata-rata (yang dihitung SWAN)' : 'Mode: puncak gelombang (ilustrasi fisika)'}</span>`;
      draw();
    }
    function draw() {
      const c = setup(cv, w => w / 1.6 + 30); if (!c || !field) return; const { ctx, w, h } = c, P = pal(), q = params(), F = field, d = img.data;
      for (let j = 0; j < WM.NY; j++) for (let i = 0; i < WM.NX; i++) {
        const k = j * WM.NX + i, o = k * 4; let col;
        if (F.land[k]) { const s = clamp(-F.h[k] / 6); col = [LAND[0] - 30 * s, LAND[1] - 30 * s, LAND[2] - 30 * s]; }
        else if (q.hs) col = cmap(F.H[k] / 1.6);
        else {
          col = waterRGB(F.h[k]); const ph = Math.cos(2 * Math.PI * (tm - F.TT[k]) / q.T), a = clamp(F.H[k] / 1.5) * 62;
          col = [col[0] + a * ph, col[1] + a * ph, col[2] + a * ph];
          if (F.brk[k]) { const f = 0.35 + 0.35 * (0.5 + 0.5 * ph); col = [lerp(col[0], 255, f), lerp(col[1], 255, f), lerp(col[2], 255, f)]; }
        }
        d[o] = col[0]; d[o + 1] = col[1]; d[o + 2] = col[2]; d[o + 3] = 255;
      }
      octx.putImageData(img, 0, 0);
      const mh = h - 30; ctx.imageSmoothingEnabled = true; ctx.drawImage(off, 0, 0, w, mh);
      const sx = w / WM.NX, sy = mh / WM.NY, lab = (s, i, j, o = {}) => { ctx.save(); ctx.font = '600 12px system-ui,sans-serif'; ctx.textAlign = o.a || 'center'; ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(0,0,0,.45)'; ctx.strokeText(s, i * sx, j * sy); ctx.fillStyle = '#fff'; ctx.fillText(s, i * sx, j * sy); ctx.restore(); };
      lab('daratan', 52, 4); lab('pulau', 30, 63); lab('dangkalan', 112, 47); lab('laut dalam', 150, 96, { a: 'right' });
      const pr = (q.dir + 180) * Math.PI / 180, ax = 80 * sx, ay = mh - 14, L = 34;
      arrowTo(ctx, ax - Math.sin(pr) * L, ay + Math.cos(pr) * L * 0.6, ax, ay - 4, '#fff', 3);
      lab(`datang dari ${q.dir}°`, 80 + 10, 96, { a: 'left' });
      // skala 1 km & legenda
      const km = 1000 / WM.DX * sx; ctx.fillStyle = P.ink; ctx.fillRect(10, h - 12, km, 3); txt(ctx, '1 km', 10 + km + 6, h - 7, P.muted, { s: 11 });
      if (q.hs) { const lw = Math.min(180, w * 0.4), lx = w - lw - 10; for (let i = 0; i < lw; i++) { ctx.fillStyle = rgb(cmap(i / lw)); ctx.fillRect(lx + i, h - 20, 1, 10); } txt(ctx, 'Hs relatif: 0', lx - 6, h - 11, P.muted, { a: 'right', s: 11 }); txt(ctx, '1,6×', lx + lw + 4, h - 11, P.muted, { s: 11 }); }
      else txt(ctx, 'terang = puncak · putih = pecah', w - 10, h - 8, P.muted, { a: 'right', s: 11 });
    }
    ids.concat(['wvHs']).forEach(id => $a(id).addEventListener('input', upd));
    $a('wvPlay').onclick = () => { playing = !playing; $a('wvPlay').textContent = playing ? '⏸ Jeda' : '▶ Putar'; };
    $a('wvPlay').textContent = playing ? '⏸ Jeda' : '▶ Putar';
    reg(root, { playing: () => playing && !params().hs, tick: dt => { tm += dt * params().T * 0.55; draw(); }, redraw: () => { if (!field) upd(); else draw(); } });
  })();

  // ================================================================ 5b · permukaan laut dari spektrum
  (function () {
    const root = $a('aSea'); if (!root) return;
    const cv = root.querySelector('canvas'); let comps = null, tm = 0, playing = !RM;
    function build() {
      const Hs = +$a('jsH').value, Tp = +$a('jsT').value, g = +$a('jsG').value, fp = 1 / Tp, r = rng(4);
      const f = Array.from({ length: 90 }, (_, i) => fp * (0.55 + 2.6 * i / 89)), df = f[1] - f[0];
      let E = f.map(x => { const s = x <= fp ? 0.07 : 0.09; return Math.pow(x, -5) * Math.exp(-1.25 * Math.pow(x / fp, -4)) * Math.pow(g, Math.exp(-((x - fp) ** 2) / (2 * s * s * fp * fp))); });
      const m0 = E.reduce((s, v) => s + v * df, 0), kk = (Hs / 4) ** 2 / m0; E = E.map(v => v * kk);
      comps = f.map((x, i) => { const w = 2 * Math.PI * x; return { a: Math.sqrt(2 * E[i] * df), w, k: w * w / 9.81, ph: 2 * Math.PI * r() }; });
      comps.Hs = Hs; comps.L = 7 * 9.81 * Tp * Tp / (2 * Math.PI);
      comps.top = [...comps].sort((a, b) => b.a - a.a).slice(0, 3);
      draw();
    }
    function draw() {
      const c = setup(cv, w => w < 640 ? 200 : 190); if (!c || !comps) return; const { ctx, w, h } = c, P = pal(), sh = $a('seaComp').checked;
      const base = sh ? h * 0.36 : h * 0.55, amp = (sh ? h * 0.2 : h * 0.3) / Math.max(comps.Hs, 0.3), nx = Math.min(420, Math.round(w));
      const eta = x => comps.reduce((s, q) => s + q.a * Math.cos(q.k * x - q.w * tm + q.ph), 0);
      ctx.beginPath(); ctx.moveTo(0, h);
      for (let i = 0; i <= nx; i++) { const x = i / nx * comps.L; ctx.lineTo(i / nx * w, base - eta(x) * amp); }
      ctx.lineTo(w, h); ctx.closePath(); const gr = ctx.createLinearGradient(0, base - 40, 0, h); gr.addColorStop(0, 'rgba(56,140,200,.85)'); gr.addColorStop(1, 'rgba(20,70,130,.95)'); ctx.fillStyle = gr; ctx.fill();
      ctx.setLineDash([4, 4]); ctx.strokeStyle = P.faint; ctx.beginPath(); ctx.moveTo(0, base); ctx.lineTo(w, base); ctx.stroke(); ctx.setLineDash([]);
      const hh = comps.Hs / 2 * amp; ctx.strokeStyle = P.or; ctx.beginPath(); ctx.moveTo(w - 18, base - hh); ctx.lineTo(w - 18, base + hh); ctx.stroke();
      txt(ctx, `Hs = ${dec(comps.Hs, 1)} m`, w - 24, base - hh - 6, P.or, { a: 'right', b: 1 });
      txt(ctx, `${comps.L.toFixed(0)} m →`, w - 8, 16, P.muted, { a: 'right', s: 11 });
      if (sh) comps.top.forEach((q, j) => {
        const yb = h * 0.68 + j * h * 0.11; ctx.strokeStyle = [P.acc, P.or, P.teal][j]; ctx.lineWidth = 1.6; ctx.beginPath();
        for (let i = 0; i <= nx; i++) { const x = i / nx * comps.L, y = yb - q.a * amp * Math.cos(q.k * x - q.w * tm + q.ph); i ? ctx.lineTo(i / nx * w, y) : ctx.moveTo(0, y); }
        ctx.stroke(); ctx.lineWidth = 1; txt(ctx, `komponen T = ${dec(2 * Math.PI / q.w, 1)} s`, 8, yb - 8, ctx.strokeStyle, { s: 11, b: 1 });
      });
    }
    ['jsH', 'jsT', 'jsG'].forEach(id => $a(id).addEventListener('input', build));
    $a('seaComp').addEventListener('change', draw);
    $a('seaPlay').onclick = () => { playing = !playing; $a('seaPlay').textContent = playing ? '⏸ Jeda' : '▶ Putar'; };
    $a('seaPlay').textContent = playing ? '⏸ Jeda' : '▶ Putar';
    reg(root, { playing: () => playing, tick: dt => { tm += dt; draw(); }, redraw: () => { if (!comps) build(); else draw(); } });
  })();

  // ================================================================ 7 · peta per jam + statistik streaming
  (function () {
    const root = $a('aStream'); if (!root) return;
    const cv = root.querySelector('canvas'), off = document.createElement('canvas'); off.width = WM.NX; off.height = WM.NY;
    const octx = off.getContext('2d'), img = octx.createImageData(WM.NX, WM.NY);
    const DIRS = [150, 180, 210]; let KF = null;
    const NH = 720, r = rng(31), Hoff = [], Doff = []; let a = 0, b = 0;
    for (let t = 0; t < NH; t++) { a = 0.95 * a + 0.3 * randn(r); b = 0.97 * b + 0.25 * randn(r); const storm = Math.exp(-(((t - 470) / 22) ** 2)) * 1.6; Hoff.push(Math.max(0.15, (0.75 + 0.25 * Math.sin(t / 60)) * Math.exp(0.35 * a) + storm)); Doff.push(clamp(180 + 40 * Math.tanh(b), 150, 210)); }
    let cell = null, hour = 0, hold = 0, playing = !RM, hist = new Array(60).fill(0), ser = [], sum = 0, BW = 0.05;
    function Kat(q, dir) { const u = (dir - 150) / 30, i = Math.min(1, Math.floor(u)), t = u - i; return lerp(KF[i].H[q], KF[i + 1].H[q], t); }
    function reset() { hour = 0; hold = 0; hist.fill(0); ser = []; sum = 0; }
    function step() {
      if (!KF) KF = DIRS.map(d => WM.compute(d, 8, 0));
      if (!cell) { cell = 30 * WM.NX + 80; for (let j = 26; j < 60; j++) if (!KF[1].land[j * WM.NX + 80]) { cell = (j + 3) * WM.NX + 80; break; } }
      const v = Hoff[hour] * Kat(cell, Doff[hour]); ser.push(v); sum += v; hist[Math.min(hist.length - 1, Math.floor(v / BW))]++; hour++;
    }
    const Q = p => { const n = ser.length; let c = 0; for (let i = 0; i < hist.length; i++) { c += hist[i]; if (c >= p * n) return (i + 0.5) * BW; } return hist.length * BW; };
    function draw() {
      if (!KF) step();
      const c = setup(cv, w => w < 640 ? (w - 24) / 1.6 + 380 : Math.max(0.55 * (w - 48) / 1.6, 220) + 190); if (!c) return; const { ctx, w, h, mob } = c, P = pal();
      const MW = mob ? w - 24 : (w - 48) * 0.55, MH = MW / 1.6, M = { x: 12, y: 24, w: MW, h: MH };
      const HG = mob ? { x: 46, y: M.y + MH + 44, w: w - 64, h: 150 } : { x: M.x + MW + 56, y: 24, w: w - MW - 90, h: MH - 20 };
      const SR = mob ? { x: 46, y: HG.y + HG.h + 60, w: w - 64, h: h - (HG.y + HG.h + 60) - 26 } : { x: 46, y: M.y + MH + 46, w: w - 64, h: h - (M.y + MH + 46) - 26 };
      const t = Math.max(0, hour - 1), d = img.data, F = KF[1];
      for (let q = 0; q < WM.NX * WM.NY; q++) { const o = q * 4; let col; if (F.land[q]) col = LAND; else col = cmap(Hoff[t] * Kat(q, Doff[t]) / 2.6); d[o] = col[0]; d[o + 1] = col[1]; d[o + 2] = col[2]; d[o + 3] = 255; }
      octx.putImageData(img, 0, 0); ctx.imageSmoothingEnabled = true; ctx.drawImage(off, M.x, M.y, M.w, M.h);
      txt(ctx, `Peta Hs jam ke-${t + 1} · dihitung dari koefisien transfer`, M.x, M.y - 8, P.muted, { b: 1 });
      const ci = cell % WM.NX, cj = (cell / WM.NX) | 0, px = M.x + (ci + 0.5) / WM.NX * M.w, py = M.y + (cj + 0.5) / WM.NY * M.h;
      ctx.strokeStyle = '#fff'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(px, py, 7, 0, 6.2832); ctx.stroke(); ctx.strokeStyle = P.or; ctx.lineWidth = 2; ctx.stroke(); ctx.lineWidth = 1;
      txt(ctx, 'klik peta untuk memilih sel', M.x + M.w - 6, M.y + M.h - 8, '#fff', { a: 'right', s: 11 });
      // histogram
      const hm = Math.max(1, ...hist), bw = HG.w / hist.length;
      txt(ctx, `Histogram Hs di sel terpilih · ${ser.length} jam diproses`, HG.x - 30, HG.y - 8, P.muted, { b: 1 });
      ctx.strokeStyle = P.rule; ctx.beginPath(); ctx.moveTo(HG.x, HG.y + HG.h + 0.5); ctx.lineTo(HG.x + HG.w, HG.y + HG.h + 0.5); ctx.stroke();
      hist.forEach((n, i) => { if (n) { const bh = n / hm * HG.h; ctx.fillStyle = P.teal; ctx.globalAlpha = 0.75; ctx.fillRect(HG.x + i * bw + 0.5, HG.y + HG.h - bh, bw - 1, bh); ctx.globalAlpha = 1; } });
      [0, 1, 2, 3].forEach(v => txt(ctx, `${v} m`, HG.x + v / BW * bw, HG.y + HG.h + 14, P.faint, { a: 'center', s: 10 }));
      if (ser.length > 5) {
        const marks = [['rata²', sum / ser.length, P.ink], ['P50', Q(0.5), P.acc], ['P90', Q(0.9), P.warn], ['P99', Q(0.99), P.or]];
        marks.forEach(([s, v, col], i) => { const x = HG.x + v / BW * bw; ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x, HG.y + 4); ctx.lineTo(x, HG.y + HG.h); ctx.stroke(); ctx.lineWidth = 1; txt(ctx, `${s} ${dec(v)}`, x + 3, HG.y + 14 + i * 14, col, { s: 11, b: 1 }); });
      }
      // deret
      const sxp = i => SR.x + i / (NH - 1) * SR.w, hmx = Math.max(...Hoff) * 1.05, syp = v => SR.y + SR.h - v / hmx * SR.h;
      txt(ctx, 'Deret: offshore (abu-abu) dan sel terpilih (biru)', SR.x - 30, SR.y - 8, P.muted, { b: 1 });
      ctx.strokeStyle = P.faint; ctx.globalAlpha = 0.6; ctx.beginPath(); Hoff.forEach((v, i) => i ? ctx.lineTo(sxp(i), syp(v)) : ctx.moveTo(sxp(i), syp(v))); ctx.stroke(); ctx.globalAlpha = 1;
      ctx.strokeStyle = P.acc; ctx.lineWidth = 1.6; ctx.beginPath(); ser.forEach((v, i) => i ? ctx.lineTo(sxp(i), syp(v)) : ctx.moveTo(sxp(i), syp(v))); ctx.stroke(); ctx.lineWidth = 1;
      ctx.strokeStyle = P.or; ctx.beginPath(); ctx.moveTo(sxp(t), SR.y - 2); ctx.lineTo(sxp(t), SR.y + SR.h); ctx.stroke();
      txt(ctx, 'jam →', SR.x + SR.w, SR.y + SR.h + 16, P.faint, { a: 'right', s: 11 });
      root.querySelector('.stext').innerHTML = hour >= NH ? `Selesai: ${NH} jam diproses. Peta per jam <b>tidak disimpan</b>; yang tersisa hanya histogram dan jumlah-jumlah, dari situ keluar rata-rata, P50, P90, P99. Badai sekitar jam 470 terlihat di ekor histogram (P99).`
        : `Tiap jam: (1) ambil kondisi offshore, (2) hitung peta Hs dari koefisien transfer (instan), (3) masukkan nilai tiap sel ke histogramnya, (4) buang peta itu. Arah gelombang berubah-ubah, jadi bayangan pulau dan tanjung ikut bergeser.`;
    }
    cv.addEventListener('click', e => {
      const rc = cv.getBoundingClientRect(), w = rc.width, mob = w < 640, MW = mob ? w - 24 : (w - 48) * 0.55, MH = MW / 1.6;
      const i = Math.floor((e.clientX - rc.left - 12) / MW * WM.NX), j = Math.floor((e.clientY - rc.top - 24) / MH * WM.NY);
      if (i >= 0 && j >= 0 && i < WM.NX && j < WM.NY && KF && !KF[1].land[j * WM.NX + i]) { cell = j * WM.NX + i; const n = hour; reset(); for (let k = 0; k < n; k++) step(); draw(); }
    });
    $a('stPlay').onclick = () => { playing = !playing; $a('stPlay').textContent = playing ? '⏸ Jeda' : '▶ Putar'; };
    $a('stPlay').textContent = playing ? '⏸ Jeda' : '▶ Putar';
    $a('stReset').onclick = () => { reset(); draw(); };
    let acc = 0;
    reg(root, { playing: () => playing, tick: dt => { if (hour >= NH) { hold += dt; if (hold > 4) reset(); draw(); return; } acc += dt * 30; while (acc >= 1 && hour < NH) { step(); acc -= 1; } draw(); }, redraw: draw });
  })();

  // ================================================================ 8 · lintasan satelit & segmen 5 titik
  (function () {
    const root = $a('aSat'); if (!root) return;
    const cv = root.querySelector('canvas'), DW = 160, DH = 100, r = rng(77);
    const coastY = x => 9 + 5 * Math.sin(x / 26) + 3 * Math.sin(x / 9);
    const model = (x, y) => 0.35 + 1.5 * Math.pow(clamp((y - coastY(x)) / 90), 0.7) + 0.15 * Math.sin(x / 22);
    const tracks = [[30, 13], [70, -15], [104, 14], [138, -12], [52, 8], [120, -9]].map(([x0, ang]) => {
      const a = ang * Math.PI / 180, pts = []; let x = x0, y = DH; const step = 7;
      while (y > 0 && x > 0 && x < DW) { pts.push({ x, y, near: y - coastY(x) < 5, obs: 0 }); x += step * Math.sin(a); y -= step * Math.cos(a); }
      const good = pts.filter(p => !p.near); good.forEach(p => { p.obs = model(p.x, p.y) - 0.04 + 0.22 * randn(r); });
      const segs = []; for (let s = 0; s + 5 <= good.length; s += 5) { const g = good.slice(s, s + 5); segs.push({ pts: g, x: mean(g.map(p => p.x)), y: mean(g.map(p => p.y)), o: mean(g.map(p => p.obs)), m: mean(g.map(p => model(p.x, p.y))), last: g[4] }); }
      good.forEach((p, i) => { p.seg = Math.floor(i / 5); if (p.seg >= segs.length) p.seg = -1; });
      return { pts, segs };
    });
    let tk = 0, prog = 0, playing = !RM, done = [], hold = 0;
    function draw() {
      const c = setup(cv, w => w < 640 ? (w - 24) / 1.6 + 330 : Math.max(0.58 * (w - 40) / 1.6, 220) + 50); if (!c) return; const { ctx, w, h, mob } = c, P = pal();
      const MW = mob ? w - 24 : (w - 40) * 0.58, MH = MW / 1.6, M = { x: 12, y: 26, w: MW, h: MH };
      const SC = mob ? { x: 52, y: M.y + MH + 50, s: Math.min(w - 80, 250) } : { x: M.x + MW + 58, y: 30, s: Math.min(w - MW - 100, MH + 10) };
      const X = x => M.x + x / DW * M.w, Y = y => M.y + y / DH * M.h;
      // latar: Hs model
      const cs = 4; for (let y = 0; y < DH; y += cs) for (let x = 0; x < DW; x += cs) { const land = y + cs / 2 < coastY(x + cs / 2); ctx.fillStyle = land ? rgb(LAND) : rgb(cmap(model(x + 2, y + 2) / 2.2)); ctx.fillRect(X(x), Y(y), M.w / DW * cs + 0.6, M.h / DH * cs + 0.6); }
      ctx.setLineDash([3, 3]); ctx.strokeStyle = 'rgba(255,255,255,.8)'; ctx.beginPath(); for (let x = 0; x <= DW; x += 2) { const y = coastY(x) + 5; x ? ctx.lineTo(X(x), Y(y)) : ctx.moveTo(X(x), Y(y)); } ctx.stroke(); ctx.setLineDash([]);
      txt(ctx, 'Lintasan altimeter · 1 titik ukur per ±7 km', M.x, M.y - 8, P.muted, { b: 1 });
      txt(ctx, 'garis putus = 5 km dari pantai', M.x + M.w - 6, M.y + 16, '#fff', { a: 'right', s: 11 });
      const segCol = s => s % 2 ? P.or : '#fff';
      tracks.forEach((T, ti) => {
        if (ti > tk) return; const n = ti < tk ? T.pts.length : Math.floor(prog * T.pts.length);
        ctx.strokeStyle = 'rgba(255,255,255,.35)'; ctx.beginPath(); ctx.moveTo(X(T.pts[0].x), Y(T.pts[0].y)); ctx.lineTo(X(T.pts[T.pts.length - 1].x), Y(T.pts[T.pts.length - 1].y)); ctx.stroke();
        for (let i = 0; i < n; i++) { const p = T.pts[i]; if (p.near) { ctx.strokeStyle = '#fff'; ctx.beginPath(); ctx.moveTo(X(p.x) - 4, Y(p.y) - 4); ctx.lineTo(X(p.x) + 4, Y(p.y) + 4); ctx.moveTo(X(p.x) + 4, Y(p.y) - 4); ctx.lineTo(X(p.x) - 4, Y(p.y) + 4); ctx.stroke(); } else dot(ctx, X(p.x), Y(p.y), 3.4, p.seg < 0 ? P.faint : segCol(p.seg)); }
        T.segs.forEach((s, si) => { if (ti < tk || T.pts.indexOf(s.last) < n) { ctx.strokeStyle = segCol(si); ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(X(s.x), Y(s.y), 8, 0, 6.2832); ctx.stroke(); ctx.lineWidth = 1; } });
        if (ti === tk && n < T.pts.length) { const p = T.pts[Math.max(0, n - 1)]; ctx.fillStyle = P.ink; ctx.fillRect(X(p.x) - 6, Y(p.y) - 3, 12, 6); ctx.fillRect(X(p.x) - 2, Y(p.y) - 8, 4, 16); }
      });
      // sebar obs vs model
      const vm = 2.2, sx = v => SC.x + v / vm * SC.s, sy = v => SC.y + SC.s - v / vm * SC.s;
      ctx.strokeStyle = P.rule; ctx.strokeRect(SC.x, SC.y, SC.s, SC.s); ctx.setLineDash([4, 4]); ctx.strokeStyle = P.faint; ctx.beginPath(); ctx.moveTo(sx(0), sy(0)); ctx.lineTo(sx(vm), sy(vm)); ctx.stroke(); ctx.setLineDash([]);
      txt(ctx, 'satelit (segmen) →', SC.x + SC.s, SC.y + SC.s + 16, P.faint, { a: 'right', s: 11 });
      ctx.save(); ctx.translate(SC.x - 12, SC.y + SC.s / 2); ctx.rotate(-Math.PI / 2); txt(ctx, 'model →', 0, 0, P.faint, { a: 'center', s: 11 }); ctx.restore();
      [0.5, 1, 1.5, 2].forEach(v => { txt(ctx, dec(v, 1), sx(v), SC.y + SC.s + 13, P.faint, { a: 'center', s: 10 }); });
      done.forEach(s => dot(ctx, sx(s.o), sy(s.m), 4, P.acc, 0.85));
      if (done.length > 2) { const b = mean(done.map(s => s.m - s.o)), rm = Math.sqrt(mean(done.map(s => (s.m - s.o) ** 2))); txt(ctx, `${done.length} segmen · bias ${dec(b)} · RMSE ${dec(rm)} m`, SC.x, SC.y - 8, P.ink, { b: 1 }); }
    }
    function tick(dt) {
      if (tk >= tracks.length) { hold += dt; if (hold > 4) { tk = 0; prog = 0; done = []; hold = 0; } draw(); return; }
      const T = tracks[tk]; prog = Math.min(1, prog + dt / 3.2);
      const n = Math.floor(prog * T.pts.length); T.segs.forEach(s => { if (T.pts.indexOf(s.last) < n && !done.includes(s)) done.push(s); });
      if (prog >= 1) { T.segs.forEach(s => { if (!done.includes(s)) done.push(s); }); tk++; prog = 0; }
      draw();
    }
    $a('satPlay').onclick = () => { playing = !playing; $a('satPlay').textContent = playing ? '⏸ Jeda' : '▶ Putar'; };
    $a('satPlay').textContent = playing ? '⏸ Jeda' : '▶ Putar';
    reg(root, { playing: () => playing, tick, redraw: draw });
  })();
  window.KWA = { setup, pal, reg, txt, dot, arrowTo, rrect, cmap, rgb, rng, randn, clamp, ease, lerp, dec, RM, mean, LAND, waterRGB };
})();
