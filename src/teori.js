// ================================================================ TEORI GELOMBANG: animasi & interaktif
(function () {
  if (!window.KWA || !document.getElementById('teori')) return;
  const { setup, pal, reg, txt, dot, arrowTo, cmap, rgb, rng, randn, clamp, ease, lerp, dec, RM, mean, LAND, waterRGB } = window.KWA;
  const $t = id => document.getElementById(id);
  const G = 9.81, TAU = 2 * Math.PI;
  // relasi dispersi: kh dari ω²h/g (Newton, tebakan awal Eckart)
  function khOf(y) { let x = y / Math.sqrt(Math.tanh(y)) || 1e-6; for (let i = 0; i < 4; i++) { const t = Math.tanh(x), f = x * t - y, d = t + x * (1 - t * t); x -= f / d; } return x; }
  function wave(T, h) { const w = TAU / T, kh = khOf(w * w * h / G), k = kh / h, c = w / k, n = 0.5 * (1 + 2 * kh / Math.sinh(2 * kh)); return { w, k, kh, L: TAU / k, c, cg: n * c, n }; }
  const L0 = T => G * T * T / TAU;
  function outv(id, s) { const o = $t(id + 'o'); if (o) o.textContent = s; }
  function playBtn(id, get, set) { const b = $t(id); const lab = () => b.textContent = get() ? '⏸ Jeda' : '▶ Putar'; b.onclick = () => { set(!get()); lab(); }; lab(); }
  function onInputs(ids, fn) { ids.forEach(id => $t(id).addEventListener('input', fn)); }

  // ================================================================ 0 · linimasa
  (function () {
    const ERA = { k: ['Klasik', '#2563eb'], n: ['Nonlinear', '#a16207'], s: ['Statistik & spektral', '#0e7c86'], m: ['Numerik', '#be123c'] };
    const E = [
      [1687, 'k', 'Isaac Newton', 'Upaya pertama menghitung kecepatan gelombang di <i>Principia</i> (Buku II), dengan analogi air berosilasi di pipa-U. Hasilnya c ∝ √L, yang kebetulan benar untuk laut dalam walau alasannya keliru.', 'Newton (1687)'],
      [1781, 'k', 'Joseph-Louis Lagrange', 'Menurunkan kecepatan gelombang panjang di air dangkal: <b>c = √(gh)</b>. Rumus ini masih dipakai untuk tsunami dan pasang surut.', 'Lagrange (1781); Craik (2004)'],
      [1802, 'n', 'Franz Gerstner', 'Solusi <b>eksak nonlinear</b> pertama: gelombang trokoid, dengan partikel berputar dalam lingkaran. Indah, tetapi alirannya berpusar (rotasional), jadi jarang dipakai di teknik.', 'Gerstner (1802)'],
      [1816, 'k', 'Cauchy & Poisson', 'Memecahkan masalah "batu dilempar ke kolam" (nilai awal). Menunjukkan bahwa gelombang dengan panjang berbeda menyebar dengan kecepatan berbeda: <b>dispersi</b>.', 'Craik (2004)'],
      [1834, 'n', 'John Scott Russell', 'Melihat satu gundukan air menjalar jauh tanpa berubah bentuk di kanal Union, Edinburgh, lalu mengejarnya dengan kuda. Ia menyebutnya <b>gelombang soliter</b> (laporan 1844).', 'Russell (1844)'],
      [1841, 'k', 'George Biddell Airy', 'Teori <b>linear lengkap</b> untuk kedalaman sembarang: relasi dispersi ω² = gk tanh(kh), orbit partikel, kecepatan. Fondasi hampir semua rekayasa pantai sampai sekarang.', 'Airy (1841)'],
      [1847, 'n', 'George Gabriel Stokes', 'Teori gelombang <b>nonlinear</b> orde tinggi: puncak tajam, lembah datar, dan sudut puncak 120° untuk gelombang tertinggi. Juga <i>Stokes drift</i>: air sebenarnya bergeser sedikit searah gelombang.', 'Stokes (1847)'],
      [1872, 'n', 'Joseph Boussinesq', 'Persamaan untuk gelombang panjang yang sedikit nonlinear dan sedikit dispersif, yang menjelaskan gelombang soliter Russell. Nenek moyang model Boussinesq modern.', 'Boussinesq (1872)'],
      [1893, 'n', 'J. H. Michell', 'Menghitung gelombang <b>tertinggi</b> yang mungkin di laut dalam: H/L ≈ 0,142. Lebih curam dari itu, gelombang pecah.', 'Michell (1893); McCowan (1894)'],
      [1895, 'n', 'Korteweg & de Vries', 'Persamaan KdV dengan solusi <b>cnoidal</b> (gelombang periodik dangkal) dan <b>soliton</b>. Kelak menjadi salah satu persamaan terpenting di fisika matematika.', 'Korteweg & de Vries (1895)'],
      [1928, 'm', 'Courant, Friedrichs & Lewy', 'Syarat <b>CFL</b>: dalam satu langkah waktu, informasi tidak boleh melompati lebih dari satu sel grid. Aturan dasar semua model numerik eksplisit.', 'Courant dkk. (1928)'],
      [1947, 's', 'Sverdrup & Munk', 'Metode <b>prakiraan gelombang</b> dari angin, dikembangkan untuk pendaratan amfibi Perang Dunia II (termasuk Normandia 1944). Memperkenalkan <b>tinggi gelombang signifikan</b>.', 'Sverdrup & Munk (1947)'],
      [1952, 's', 'Michael Longuet-Higgins', 'Membuktikan tinggi gelombang acak mengikuti <b>distribusi Rayleigh</b>, sehingga H<sub>maks</sub>, H<sub>1/10</sub>, dll. bisa diturunkan dari Hs.', 'Longuet-Higgins (1952)'],
      [1957, 's', 'Phillips & Miles', 'Dua teori <b>pembangkitan gelombang oleh angin</b>: resonansi dengan fluktuasi tekanan turbulen (Phillips), dan ketidakstabilan aliran geser (Miles).', 'Phillips (1957); Miles (1957)'],
      [1962, 's', 'Klaus Hasselmann', 'Interaksi <b>nonlinear empat gelombang</b> (kuadruplet) yang memindahkan energi antar frekuensi. Kunci model spektral modern; Hasselmann kemudian mendapat Nobel Fisika 2021 untuk riset iklim.', 'Hasselmann (1962)'],
      [1964, 's', 'Pierson & Moskowitz', 'Spektrum untuk laut yang <b>berkembang penuh</b> (angin bertiup cukup lama dan jauh).', 'Pierson & Moskowitz (1964)'],
      [1967, 'm', 'Howell Peregrine', 'Persamaan Boussinesq untuk <b>kedalaman bervariasi</b>: model phase-resolving pertama yang praktis untuk pantai.', 'Peregrine (1967)'],
      [1972, 'm', 'J. C. W. Berkhoff', 'Persamaan <b>mild-slope</b>: refraksi dan difraksi sekaligus. Standar untuk pelabuhan selama puluhan tahun.', 'Berkhoff (1972)'],
      [1973, 's', 'JONSWAP (Hasselmann dkk.)', 'Eksperimen besar di Laut Utara. Spektrum laut yang <b>masih tumbuh</b> punya puncak lebih tajam (γ ≈ 3,3), yaitu spektrum yang dipakai Konfersi Wave di batas SWAN.', 'Hasselmann dkk. (1973)'],
      [1978, 'm', 'Battjes & Janssen', 'Model <b>pecah gelombang acak</b> berbasis bore, yang masih dipakai di SWAN.', 'Battjes & Janssen (1978)'],
      [1988, 'm', 'WAMDI Group (WAM)', 'Model gelombang spektral <b>generasi ke-3</b> pertama: semua proses (angin, kuadruplet, whitecapping) dihitung eksplisit, tanpa rumus pertumbuhan empiris.', 'WAMDI Group (1988)'],
      [1999, 'm', 'Booij, Ris & Holthuijsen (SWAN)', 'Generasi ke-3 untuk <b>pesisir</b>: skema implisit (bebas syarat CFL), triad, dan pecah gelombang. Mesin di balik Konfersi Wave.', 'Booij dkk. (1999)'],
      [2011, 'm', 'Zijlema, Stelling & Smit (SWASH)', 'Model <b>non-hidrostatik</b> phase-resolving yang efisien untuk zona pecah dan pelabuhan.', 'Zijlema dkk. (2011)'],
      [2011, 'm', 'Camus, Mendez & Medina', '<b>Downscaling hibrida</b> (MDA + model + RBF): statistik puluhan tahun di pantai dengan ratusan run saja. Lihat tab Metode Konfersi Wave dan Silsilah.', 'Camus dkk. (2011)'],
    ];
    let cur = 5;
    $t('tlLegend').innerHTML = Object.values(ERA).map(([n, c]) => `<span><i style="background:${c}"></i>${n}</span>`).join('');
    function draw() {
      const svg = $t('tlSvg'), W = Math.max(svg.parentNode.clientWidth, 860), H = 150, x = y => 30 + (y - 1680) / (2030 - 1680) * (W - 60);
      svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.style.width = W + 'px';
      let s = `<line x1="20" x2="${W - 20}" y1="80" y2="80" stroke="var(--rule)" stroke-width="3"/>`;
      for (let y = 1700; y <= 2020; y += 50) s += `<line x1="${x(y)}" x2="${x(y)}" y1="74" y2="86" stroke="var(--faint)"/><text x="${x(y)}" y="104" class="axis" text-anchor="middle">${y}</text>`;
      const used = {};
      E.forEach((e, i) => {
        const bin = Math.round(x(e[0]) / 22); const lvl = used[bin] = (used[bin] || 0) + 1;
        const cy = 80 - 18 * lvl * (lvl % 2 ? 1 : -1) * 0 - (lvl - 1) * 16 - 0;
        const on = i === cur;
        s += `<g class="tl-dot" data-i="${i}" style="cursor:pointer"><line x1="${x(e[0])}" x2="${x(e[0])}" y1="80" y2="${cy - 14}" stroke="${ERA[e[1]][1]}" opacity=".4"/>`
          + `<circle cx="${x(e[0])}" cy="${cy - 18}" r="${on ? 9 : 6}" fill="${ERA[e[1]][1]}" stroke="${on ? 'var(--ink)' : 'var(--panel)'}" stroke-width="2"/>`
          + (on ? `<text x="${x(e[0])}" y="${cy - 32}" class="lbl" text-anchor="middle" style="font-weight:700">${e[0]}</text>` : '') + '</g>';
      });
      svg.innerHTML = s;
      const e = E[cur];
      $t('tlCard').innerHTML = `<div class="tl-y" style="color:${ERA[e[1]][1]}">${e[0]} · ${ERA[e[1]][0]}</div><b>${e[2]}</b><p>${e[3]}</p><div class="srcs">Sumber: ${e[4]}</div>`;
      const wrap = svg.parentNode, px = x(e[0]); if (px < wrap.scrollLeft + 40 || px > wrap.scrollLeft + wrap.clientWidth - 40) wrap.scrollLeft = px - wrap.clientWidth / 2;
    }
    $t('tlSvg').addEventListener('click', ev => { const g = ev.target.closest('.tl-dot'); if (g) { cur = +g.dataset.i; draw(); } });
    $t('tlPrev').onclick = () => { cur = Math.max(0, cur - 1); draw(); };
    $t('tlNext').onclick = () => { cur = Math.min(E.length - 1, cur + 1); draw(); };
    reg($t('t-sejarah'), { playing: () => false, tick: () => {}, redraw: draw });
  })();

  // ================================================================ 1 · stepper Navier–Stokes → Laplace
  (function () {
    const S = [
      ['Kekekalan massa', 'Bayangkan kotak kecil berisi air. Air yang masuk dikurangi yang keluar = perubahan massa di dalamnya.', '\\frac{\\partial\\rho}{\\partial t}+\\nabla\\cdot(\\rho\\,\\mathbf u)=0', 'Asumsi: air <b>tak termampatkan</b> (ρ konstan). Maka cukup: \\(\\nabla\\cdot\\mathbf u=\\frac{\\partial u}{\\partial x}+\\frac{\\partial w}{\\partial z}=0\\). Yang masuk dari samping harus keluar ke atas/bawah.'],
      ['Kekekalan momentum: Navier–Stokes', 'Hukum Newton (massa × percepatan = gaya) untuk sebongkah air. Kiri: percepatan (berubah di tempat + terbawa aliran). Kanan: gaya tekanan, gravitasi, gesekan dalam (viskositas).', '\\rho\\Big(\\underbrace{\\frac{\\partial\\mathbf u}{\\partial t}}_{\\text{lokal}}+\\underbrace{(\\mathbf u\\cdot\\nabla)\\mathbf u}_{\\text{adveksi}}\\Big)=\\underbrace{-\\nabla p}_{\\text{tekanan}}+\\underbrace{\\rho\\mathbf g}_{\\text{gravitasi}}+\\underbrace{\\mu\\nabla^2\\mathbf u}_{\\text{viskositas}}', 'Persamaan ini lengkap tapi sulit: nonlinear (suku adveksi) dan 3 komponen kecepatan + tekanan tak diketahui.'],
      ['Buang viskositas → persamaan Euler', 'Gelombang bermeter-meter; viskositas hanya terasa di lapisan milimeter dekat dasar. Jadi suku μ∇²u dibuang.', '\\rho\\Big(\\frac{\\partial\\mathbf u}{\\partial t}+(\\mathbf u\\cdot\\nabla)\\mathbf u\\Big)=-\\nabla p+\\rho\\mathbf g', 'Asumsi: <b>inviscid</b> (tanpa kekentalan). Gesekan dasar nanti dimasukkan kembali sebagai suku terpisah di model.'],
      ['Tanpa pusaran → potensial kecepatan φ', 'Air yang mula-mula diam dan hanya didorong gravitasi tidak membentuk pusaran. Kecepatan lalu bisa ditulis sebagai kemiringan satu fungsi skalar φ: tiga komponen diganti satu fungsi.', '\\nabla\\times\\mathbf u=0\\ \\Rightarrow\\ \\mathbf u=\\nabla\\phi\\ \\Rightarrow\\ \\nabla\\cdot\\nabla\\phi=\\nabla^2\\phi=0', 'Asumsi: <b>irotasional</b>. Hasilnya <b>persamaan Laplace</b>, persamaan yang sama dengan konduksi panas tunak dan medan listrik. Mudah dipecahkan!'],
      ['Tekanan dari Bernoulli', 'Persamaan Euler dengan u = ∇φ bisa diintegrasikan menjadi persamaan Bernoulli tak tunak. Ini memberi tekanan begitu φ diketahui.', '\\frac{\\partial\\phi}{\\partial t}+\\tfrac12|\\nabla\\phi|^2+\\frac p\\rho+gz=0', 'Di permukaan, tekanan = tekanan udara ≈ 0. Itu menjadi syarat batas <b>dinamik</b>.'],
      ['Tiga syarat batas', 'Laplace berlaku di dalam air. Gelombangnya muncul dari syarat di tepi: dasar tidak tembus, permukaan bergerak bersama air, tekanan di permukaan nol.', '\\left.\\frac{\\partial\\phi}{\\partial z}\\right|_{-h}=0,\\qquad \\frac{\\partial\\eta}{\\partial t}+u\\frac{\\partial\\eta}{\\partial x}=w\\Big|_{\\eta},\\qquad \\frac{\\partial\\phi}{\\partial t}+\\tfrac12|\\nabla\\phi|^2+g\\eta=0\\Big|_{\\eta}', 'Masalahnya: syarat permukaan <b>nonlinear</b> dan berlaku di η yang belum diketahui. Inilah yang membuat gelombang sulit.'],
      ['Linearisasi → teori Airy', 'Kalau gelombang kecil (H ≪ L dan H ≪ h), perkalian besaran kecil diabaikan dan syarat dipindah ke z = 0. Masalah menjadi linear dan punya solusi sinus yang rapi.', '\\frac{\\partial\\eta}{\\partial t}=\\frac{\\partial\\phi}{\\partial z},\\quad \\frac{\\partial\\phi}{\\partial t}+g\\eta=0\\ \\ (z=0)\\ \\Rightarrow\\ \\omega^2=gk\\tanh kh', 'Asumsi: <b>amplitudo kecil</b>. Hasil akhirnya relasi dispersi: lanjut ke bagian 2 dan 3. Gelombang yang melanggar asumsi ini → bagian 6 (nonlinear).'],
    ];
    let i = 0;
    function draw() {
      const s = S[i];
      $t('dsStep').innerHTML = `<div class="st-dots">${S.map((_, j) => `<span class="${j <= i ? 'on' : ''}"></span>`).join('')}</div><b class="st-t">${i + 1}. ${s[0]}</b><p>${s[1]}</p><div class="eq">$$${s[2]}$$</div><div class="tipbox">${s[3]}</div>`;
      $t('dsNum').textContent = `${i + 1} / ${S.length}`;
      $t('dsNext').textContent = i < S.length - 1 ? 'Langkah berikutnya ▶' : 'Kembali ke awal ↺';
      if (window.renderMathInElement) renderMathInElement($t('dsStep'), { delimiters: [{ left: '$$', right: '$$', display: true }, { left: '\\(', right: '\\)', display: false }], throwOnError: false });
    }
    $t('dsNext').onclick = () => { i = (i + 1) % S.length; draw(); };
    $t('dsPrev').onclick = () => { i = Math.max(0, i - 1); draw(); };
    draw(); window.addEventListener('load', draw);
  })();

  // ================================================================ 1b · medan kecepatan
  (function () {
    const root = $t('aFlow'); let tm = 0, playing = !RM;
    function draw() {
      const D = +$t('flD').value; outv('flD', dec(D)); const P = pal();
      const c = setup(root.querySelector('canvas'), w => { const Lp = w < 640 ? w * 0.9 : w / 2; return 40 + D * Lp + 26; }); if (!c) return; const { ctx, w, h } = c;
      const Lp = w < 640 ? w * 0.9 : w / 2, k = TAU / Lp, hp = D * Lp, y0 = 40, a = 0.05 * Lp, kh = k * hp, th = x => k * x - TAU * tm * 0.5;
      ctx.fillStyle = 'rgba(56,140,200,.18)'; ctx.beginPath(); ctx.moveTo(0, y0 + hp);
      for (let x = 0; x <= w; x += 3) ctx.lineTo(x, y0 - a * Math.cos(th(x))); ctx.lineTo(w, y0 + hp); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = P.acc; ctx.lineWidth = 2; ctx.beginPath(); for (let x = 0; x <= w; x += 3) x ? ctx.lineTo(x, y0 - a * Math.cos(th(x))) : ctx.moveTo(x, y0 - a * Math.cos(th(x))); ctx.stroke(); ctx.lineWidth = 1;
      ctx.fillStyle = rgb(LAND); ctx.fillRect(0, y0 + hp, w, 6);
      const nx = Math.round(w / 34), nz = Math.max(3, Math.round(hp / 30)), sc = 0.9 * (w / nx) / Math.max(1, Math.cosh(kh) / Math.sinh(kh));
      for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) {
        const x = (i + 0.5) * w / nx, z = -(j + 0.4) / nz * hp; if (-z < a * 0.2) continue;
        const u = Math.cosh(k * (z + hp)) / Math.sinh(kh) * Math.cos(th(x)), v = Math.sinh(k * (z + hp)) / Math.sinh(kh) * Math.sin(th(x));
        const L = Math.hypot(u, v) * sc; if (L < 2) { dot(ctx, x, y0 - z, 1.2, P.faint); continue; }
        arrowTo(ctx, x - u * sc / 2, y0 - z + v * sc / 2, x + u * sc / 2, y0 - z - v * sc / 2, P.teal, 1.4);
      }
      txt(ctx, 'rambat →', w - 8, 16, P.muted, { a: 'right', s: 11 }); txt(ctx, 'dasar laut', 8, y0 + hp + 20, P.muted, { s: 11 });
    }
    onInputs(['flD'], draw); playBtn('flPlay', () => playing, v => playing = v);
    reg(root, { playing: () => playing, tick: dt => { tm += dt; draw(); }, redraw: draw });
  })();

  // ================================================================ 2 · orbit partikel
  (function () {
    const root = $t('aOrbit'); let tm = 0, playing = !RM;
    function draw() {
      const D = +$t('orD').value, HL = +$t('orH').value; outv('orD', dec(D)); outv('orH', dec(HL, 3)); const P = pal();
      const c = setup(root.querySelector('canvas'), w => { const Lp = w < 640 ? w : w * 0.55; return 50 + Math.min(D, 0.6) * Lp + 30; }); if (!c) return; const { ctx, w, h } = c;
      const Lp = w < 640 ? w : w * 0.55, k = TAU / Lp, hp = D * Lp, y0 = 50, Hp = HL * Lp * 1.6, kh = k * hp, ph = TAU * tm * 0.4;
      const A = z => Hp / 2 * Math.cosh(k * (z + hp)) / Math.sinh(kh), B = z => Hp / 2 * Math.sinh(k * (z + hp)) / Math.sinh(kh);
      ctx.fillStyle = 'rgba(56,140,200,.16)'; ctx.beginPath(); ctx.moveTo(0, y0 + hp); for (let x = 0; x <= w; x += 3) ctx.lineTo(x, y0 - Hp / 2 * Math.cos(k * x - ph)); ctx.lineTo(w, y0 + hp); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = P.acc; ctx.lineWidth = 2; ctx.beginPath(); for (let x = 0; x <= w; x += 3) x ? ctx.lineTo(x, y0 - Hp / 2 * Math.cos(k * x - ph)) : ctx.moveTo(x, y0 - Hp / 2 * Math.cos(k * x - ph)); ctx.stroke(); ctx.lineWidth = 1;
      ctx.fillStyle = rgb(LAND); ctx.fillRect(0, y0 + hp, w, 8);
      const nx = Math.max(6, Math.round(w / 60)), nz = 5;
      for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) {
        const x0 = (i + 0.5) * w / nx, z0 = -j / (nz - 1) * hp * 0.98, a = A(z0), b = B(z0), th = k * x0 - ph;
        if ($t('orTrail').checked) { ctx.strokeStyle = P.rule; ctx.beginPath(); ctx.ellipse(x0, y0 - z0, Math.max(a, 0.3), Math.max(b, 0.3), 0, 0, TAU); ctx.stroke(); }
        const red = i === Math.floor(nx / 2) && j === 0;
        dot(ctx, x0 - a * Math.sin(th), y0 - z0 - b * Math.cos(th), red ? 5 : 3.4, red ? P.or : P.teal, 0.95);
      }
      const reg_ = D > 0.5 ? 'laut dalam (h/L > ½): orbit lingkaran, dasar tidak merasakan gelombang' : D < 0.05 ? 'laut dangkal (h/L < 1/20): elips sangat pipih, gerak hampir horizontal dan sama di semua kedalaman' : 'transisi: elips; dasar mulai merasakan gelombang';
      $t('orOut').innerHTML = `<span><b>${reg_}</b></span><span>gerak horizontal di dasar / di permukaan = <b>${dec(1 / Math.cosh(kh) * 100, 0)}%</b></span><span>titik oranye = satu partikel: berputar, <b>tidak</b> ikut pergi</span>`;
    }
    onInputs(['orD', 'orH', 'orTrail'], draw); $t('orTrail').addEventListener('change', draw); playBtn('orPlay', () => playing, v => playing = v);
    reg(root, { playing: () => playing, tick: dt => { tm += dt; draw(); }, redraw: draw });
  })();

  // ================================================================ 3 · kalkulator dispersi (SVG)
  (function () {
    function draw() {
      const T = +$t('dpT').value, h = +$t('dpH').value; outv('dpT', dec(T, 1) + ' s'); outv('dpH', dec(h, 1) + ' m');
      const svg = $t('dpSvg'), W = svg.clientWidth || 640, H = W < 640 ? 240 : 260, p = { l: 48, r: 14, t: 14, b: 36 };
      const hx = v => p.l + Math.log10(v / 0.5) / Math.log10(400) * (W - p.l - p.r), c0 = G * T / TAU, ym = c0 * 1.12, yv = v => H - p.b - v / ym * (H - p.t - p.b);
      let s = '';
      [0, c0 / 2, c0].forEach(v => s += `<line x1="${p.l}" x2="${W - p.r}" y1="${yv(v)}" y2="${yv(v)}" class="gl"/><text x="${p.l - 6}" y="${yv(v) + 4}" class="axis" text-anchor="end">${dec(v, 1)}</text>`);
      [0.5, 1, 2, 5, 10, 20, 50, 100, 200].forEach(v => s += `<text x="${hx(v)}" y="${H - p.b + 15}" class="axis" text-anchor="middle">${String(v).replace('.', ',')}</text>`);
      s += `<text x="${(W) / 2}" y="${H - 3}" class="axis" text-anchor="middle">kedalaman h (m, skala log)</text><text transform="translate(11 ${H / 2}) rotate(-90)" class="axis" text-anchor="middle">kecepatan (m/s)</text>`;
      const hs = Array.from({ length: 160 }, (_, i) => 0.5 * Math.pow(400, i / 159));
      const ln = f => hs.map((v, i) => (i ? 'L' : 'M') + hx(v).toFixed(1) + ' ' + yv(f(wave(T, v))).toFixed(1)).join('');
      const l0 = L0(T), xs = hx(Math.min(200, l0 / 20)), xd = hx(Math.min(200, l0 / 2));
      s += `<rect x="${p.l}" y="${p.t}" width="${Math.max(0, xs - p.l)}" height="${H - p.t - p.b}" fill="var(--c-ekstrem)" opacity=".06"/><rect x="${xd}" y="${p.t}" width="${Math.max(0, W - p.r - xd)}" height="${H - p.t - p.b}" fill="var(--accent)" opacity=".06"/>`;
      s += `<text x="${p.l + 4}" y="${H - p.b - 6}" class="sm">dangkal</text><text x="${W - p.r - 4}" y="${H - p.b - 6}" class="sm" text-anchor="end">dalam</text>`;
      s += `<path d="${hs.filter(v => Math.sqrt(G * v) <= ym).map((v, i) => (i ? 'L' : 'M') + hx(v).toFixed(1) + ' ' + yv(Math.sqrt(G * v)).toFixed(1)).join('')}" fill="none" stroke="var(--faint)" stroke-dasharray="3 4"/>`;
      s += `<path d="${ln(q => q.c)}" fill="none" stroke="var(--accent)" stroke-width="2.4"/><path d="${ln(q => q.cg)}" fill="none" stroke="var(--c-ekstrem)" stroke-width="2.4"/>`;
      const q = wave(T, h); s += `<line x1="${hx(h)}" x2="${hx(h)}" y1="${p.t}" y2="${H - p.b}" stroke="var(--ink)" stroke-dasharray="2 3"/><circle cx="${hx(h)}" cy="${yv(q.c)}" r="5" fill="var(--accent)"/><circle cx="${hx(h)}" cy="${yv(q.cg)}" r="5" fill="var(--c-ekstrem)"/>`;
      s += `<text x="${W - p.r - 4}" y="${yv(c0) + 16}" class="sm" text-anchor="end" style="fill:var(--accent)">c (fase)</text><text x="${W - p.r - 4}" y="${yv(c0 / 2) - 6}" class="sm" text-anchor="end" style="fill:var(--c-ekstrem)">c_g (grup, energi)</text>`;
      svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.innerHTML = s;
      const reg_ = h / q.L > 0.5 ? 'laut dalam' : h / q.L < 0.05 ? 'laut dangkal' : 'transisi';
      $t('dpOut').innerHTML = `<span>L = <b>${dec(q.L, 1)}</b> m (L₀ = ${dec(l0, 1)} m)</span><span>c = <b>${dec(q.c)}</b> m/s</span><span>c<sub>g</sub> = <b>${dec(q.cg)}</b> m/s</span><span>n = c<sub>g</sub>/c = <b>${dec(q.n)}</b></span><span>h/L = <b>${dec(h / q.L, 3)}</b> → <b>${reg_}</b></span><span>√(gh) = ${dec(Math.sqrt(G * h))} m/s</span>`;
    }
    onInputs(['dpT', 'dpH'], draw);
    reg($t('dpSvg').parentNode, { playing: () => false, tick: () => {}, redraw: draw });
  })();

  // ================================================================ 3b · kecepatan grup
  (function () {
    const root = $t('aGroup'); let tm = 0, playing = !RM;
    function draw() {
      const KH = +$t('grKH').value; outv('grKH', dec(KH, 1)); const P = pal();
      const c = setup(root.querySelector('canvas'), w => w < 640 ? 200 : 210); if (!c) return; const { ctx, w, h } = c;
      const dk = 1 / 6, k1 = 1 + dk / 2, k2 = 1 - dk / 2, hh = KH, om = k => Math.sqrt(G * k * Math.tanh(k * hh));
      const w1 = om(k1), w2 = om(k2), wm = om(1), cph = wm / 1, cg = (w1 - w2) / (k1 - k2), Wx = 24 * Math.PI;
      const t = tm * (Wx / 8) / cg, X = x => x / Wx * w, y0 = h / 2 - 4, A = h * 0.18;
      const eta = x => Math.cos(k1 * x - w1 * t) + Math.cos(k2 * x - w2 * t);
      ctx.strokeStyle = P.faint; ctx.setLineDash([4, 4]);
      [1, -1].forEach(sg => { ctx.beginPath(); for (let i = 0; i <= w; i += 3) { const x = i / w * Wx, e = 2 * Math.abs(Math.cos(dk / 2 * x - (w1 - w2) / 2 * t)); i ? ctx.lineTo(i, y0 - sg * e * A) : ctx.moveTo(i, y0 - sg * e * A); } ctx.stroke(); }); ctx.setLineDash([]);
      ctx.strokeStyle = P.acc; ctx.lineWidth = 2; ctx.beginPath(); for (let i = 0; i <= w; i += 2) { const x = i / w * Wx; i ? ctx.lineTo(i, y0 - eta(x) * A) : ctx.moveTo(i, y0 - eta(x) * A); } ctx.stroke(); ctx.lineWidth = 1;
      const xc = ((cph * t) % Wx + Wx) % Wx, xg = ((cg * t) % Wx + Wx) % Wx;
      dot(ctx, X(xc), y0 - eta(xc) * A, 6, P.or); [xg, (xg + Wx / 2) % Wx].forEach(x => dot(ctx, X(x), y0 - 2 * A - 12, 6, P.acc));
      txt(ctx, '● biru = pusat kelompok, bergerak dengan c_g', 8, h - 22, P.acc, { s: 11, b: 1 }); txt(ctx, '● oranye = satu puncak, bergerak dengan c (muncul di belakang kelompok, lenyap di depan)', 8, h - 6, P.or, { s: 11, b: 1 });
      $t('grOut').innerHTML = `<span>c<sub>g</sub>/c = <b>${dec(cg / cph)}</b></span><span>${KH > 2.5 ? 'laut dalam: puncak bergerak 2× lebih cepat dari kelompoknya' : KH < 0.4 ? 'hampir dangkal: puncak dan kelompok bergerak hampir bersama (dispersi hilang)' : 'transisi'}</span>`;
    }
    onInputs(['grKH'], draw); playBtn('grPlay', () => playing, v => playing = v);
    reg(root, { playing: () => playing, tick: dt => { tm += dt; draw(); }, redraw: draw });
  })();

  // ================================================================ 4 · shoaling & pecah
  (function () {
    const root = $t('aShoal'); let tm = 0, playing = !RM, prof = null;
    function build() {
      const T = +$t('shT').value, H0 = +$t('shH').value, s = +$t('shS').value; outv('shT', T + ' s'); outv('shH', dec(H0, 2) + ' m'); outv('shS', s);
      const l0 = L0(T), hoff = Math.min(0.5 * l0, 30), X = hoff * s, N = 700, cg0 = G * T / (4 * Math.PI);
      const xs = [], hs = [], Hs = [], ps = [], br = []; let ph = 0, broken = false, ib = -1;
      for (let i = 0; i < N; i++) {
        const x = i / (N - 1) * X * 0.985, hh = Math.max(0.05, hoff * (1 - x / X)), q = wave(T, hh);
        let Hh = H0 * Math.sqrt(cg0 / q.cg); if (!broken && Hh >= 0.78 * hh) { broken = true; ib = i; }
        if (broken) Hh = Math.min(Hh, 0.78 * hh);
        if (i) ph += q.k * (x - xs[i - 1]); xs.push(x); hs.push(hh); Hs.push(Hh); ps.push(ph); br.push(broken);
      }
      const xi = (1 / s) / Math.sqrt(H0 / l0);
      prof = { T, H0, s, X, hoff, xs, hs, Hs, ps, br, ib, xi, l0 };
      const tp = xi < 0.5 ? 'spilling (berbuih, bertahap)' : xi < 3.3 ? 'plunging (menggulung)' : 'surging (menjalar naik tanpa menggulung)';
      $t('shOut').innerHTML = ib >= 0 ? `<span>pecah di kedalaman <b>${dec(hs[ib], 1)} m</b>, ${Math.round(X - xs[ib])} m dari garis pantai</span><span>H<sub>b</sub> = <b>${dec(Hs[ib])} m</b> (${dec(Hs[ib] / H0)}× H₀)</span><span>Iribarren ξ₀ = <b>${dec(xi)}</b> → <b>${tp}</b></span>` : `<span>tidak pecah dalam domain</span>`;
      draw();
    }
    function draw() {
      if (!prof) return; const P = pal();
      const c = setup(root.querySelector('canvas'), w => w < 640 ? 230 : 260); if (!c) return; const { ctx, w, h } = c, q = prof;
      const top = 70, bot = h - 18, X = x => 10 + x / q.X * (w - 20), Yd = d => top + d / q.hoff * (bot - top), vs = Math.min(18, 50 / Math.max(...q.Hs));
      const om = TAU / q.T, ph = om * tm;
      ctx.fillStyle = 'rgba(56,140,200,.2)'; ctx.beginPath(); ctx.moveTo(X(0), Yd(q.hoff));
      q.xs.forEach((x, i) => ctx.lineTo(X(x), top - q.Hs[i] / 2 * vs * Math.cos(q.ps[i] - ph))); ctx.lineTo(X(q.X), top); ctx.lineTo(X(q.X), Yd(0)); ctx.closePath(); ctx.fill();
      ctx.fillStyle = rgb(LAND); ctx.beginPath(); ctx.moveTo(X(0), Yd(q.hoff)); ctx.lineTo(X(q.X), Yd(0)); ctx.lineTo(w, Yd(0) - 6); ctx.lineTo(w, h); ctx.lineTo(0, h); ctx.closePath(); ctx.fill();
      ctx.lineWidth = 2; for (let i = 1; i < q.xs.length; i++) { ctx.strokeStyle = q.br[i] ? '#9ad8ff' : P.acc; ctx.beginPath(); ctx.moveTo(X(q.xs[i - 1]), top - q.Hs[i - 1] / 2 * vs * Math.cos(q.ps[i - 1] - ph)); ctx.lineTo(X(q.xs[i]), top - q.Hs[i] / 2 * vs * Math.cos(q.ps[i] - ph)); ctx.stroke(); } ctx.lineWidth = 1;
      for (let i = 0; i < q.xs.length; i += 3) if (q.br[i] && Math.cos(q.ps[i] - ph) > 0.6) dot(ctx, X(q.xs[i]), top - q.Hs[i] / 2 * vs - 2, 2.5, '#fff', 0.9);
      ctx.setLineDash([3, 3]); ctx.strokeStyle = P.or; ctx.beginPath(); q.xs.forEach((x, i) => i ? ctx.lineTo(X(x), top - q.Hs[i] / 2 * vs - 10) : ctx.moveTo(X(x), top - q.Hs[i] / 2 * vs - 10)); ctx.stroke(); ctx.setLineDash([]);
      txt(ctx, 'tinggi gelombang H (oranye)', 10, 16, P.or, { s: 11, b: 1 }); txt(ctx, `laut lepas, h = ${q.hoff.toFixed(0)} m`, 10, h - 4, '#fff', { s: 11 }); txt(ctx, 'pantai →', w - 8, 16, P.muted, { a: 'right', s: 11 });
      if (q.ib >= 0) { const xb = X(q.xs[q.ib]); ctx.strokeStyle = P.ink; ctx.setLineDash([2, 3]); ctx.beginPath(); ctx.moveTo(xb, 22); ctx.lineTo(xb, Yd(q.hs[q.ib])); ctx.stroke(); ctx.setLineDash([]); txt(ctx, 'mulai pecah', xb, 34, P.ink, { a: xb > w - 90 ? 'right' : 'center', s: 11, b: 1 }); }
      txt(ctx, 'vertikal dibesar-besarkan', w - 8, h - 4, P.muted, { a: 'right', s: 10 });
    }
    onInputs(['shT', 'shH', 'shS'], build); playBtn('shPlay', () => playing, v => playing = v);
    reg(root, { playing: () => playing, tick: dt => { tm += dt; draw(); }, redraw: () => { if (!prof) build(); else draw(); } });
  })();

  // ================================================================ 5 · refraksi Snell
  (function () {
    const root = $t('aSnell'); let tm = 0, playing = !RM, F = null;
    const off = document.createElement('canvas'), NX = 200, NY = 130; off.width = NX; off.height = NY; const octx = off.getContext('2d'), img = octx.createImageData(NX, NY);
    function build() {
      const th0 = +$t('snA').value * Math.PI / 180, T = +$t('snT').value; outv('snA', Math.round(th0 * 180 / Math.PI) + '°'); outv('snT', T + ' s');
      const l0 = L0(T), hd = 0.5 * l0, Yl = 3 * l0, Xl = Yl * NX / NY, k0 = TAU / l0, kx = k0 * Math.sin(th0);
      const hy = j => 0.8 + (hd - 0.8) * j / (NY - 1); // j=0 pantai (atas)
      const ky = new Float32Array(NY), ps = new Float32Array(NY), hh = new Float32Array(NY), ang = new Float32Array(NY), kk = new Float32Array(NY);
      for (let j = 0; j < NY; j++) { const q = wave(T, hy(j)); kk[j] = q.k; hh[j] = hy(j); ky[j] = Math.sqrt(Math.max(q.k * q.k - kx * kx, 1e-9)); ang[j] = Math.asin(clamp(kx / q.k, -1, 1)); }
      const dy = Yl / (NY - 1); ps[NY - 1] = 0; for (let j = NY - 2; j >= 0; j--) ps[j] = ps[j + 1] + 0.5 * (ky[j] + ky[j + 1]) * dy;
      F = { T, kx, ky, ps, hh, ang, Xl, Yl, dy, th0, l0 };
      const j2 = hh.findIndex(v => v >= 2), a2 = ang[Math.max(0, j2)], q2 = wave(T, 2), cg0 = G * T / (4 * Math.PI);
      $t('snOut').innerHTML = `<span>sudut di laut dalam <b>${Math.round(th0 * 180 / Math.PI)}°</b></span><span>sudut di kedalaman 2 m <b>${(a2 * 180 / Math.PI).toFixed(0)}°</b></span><span>K<sub>r</sub> = √(cos θ₀/cos θ) = <b>${dec(Math.sqrt(Math.cos(th0) / Math.cos(a2)))}</b></span><span>K<sub>s</sub> (2 m) = <b>${dec(Math.sqrt(cg0 / q2.cg))}</b></span>`;
      draw();
    }
    function draw() {
      if (!F) return; const P = pal();
      const c = setup(root.querySelector('canvas'), w => w * NY / NX + 10); if (!c) return; const { ctx, w, h } = c, d = img.data, om = TAU / F.T, ph = om * tm;
      for (let j = 0; j < NY; j++) { const base = waterRGB(F.hh[j]); for (let i = 0; i < NX; i++) { const x = i / (NX - 1) * F.Xl, v = Math.cos(F.kx * x + F.ps[j] - ph), o = (j * NX + i) * 4; d[o] = base[0] + 50 * v; d[o + 1] = base[1] + 50 * v; d[o + 2] = base[2] + 50 * v; d[o + 3] = 255; } }
      octx.putImageData(img, 0, 0); const mh = h - 10; ctx.imageSmoothingEnabled = true; ctx.drawImage(off, 0, 6, w, mh - 6);
      ctx.fillStyle = rgb(LAND); ctx.fillRect(0, 0, w, 6);
      // sinar gelombang
      const sx = w / F.Xl, sy = (mh - 6) / F.Yl;
      [0.12, 0.42].forEach(f => { let x = f * F.Xl * (F.th0 > 0.5 ? 0.6 : 1), y = F.Yl; ctx.strokeStyle = P.or; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(x * sx, 6 + y * sy);
        for (let j = NY - 1; j > 0; j--) { x += F.kx / F.ky[j] * F.dy; y -= F.dy; ctx.lineTo(x * sx, 6 + y * sy); } ctx.stroke(); ctx.lineWidth = 1; });
      const lab = (s, x, y, a = 'left') => { ctx.save(); ctx.font = '600 12px system-ui,sans-serif'; ctx.textAlign = a; ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(0,0,0,.45)'; ctx.strokeText(s, x, y); ctx.fillStyle = '#fff'; ctx.fillText(s, x, y); ctx.restore(); };
      lab('pantai (h ≈ 1 m)', w / 2, 22, 'center'); lab(`laut dalam (h = ${F.hh[NY - 1].toFixed(0)} m)`, w / 2, mh - 6, 'center'); lab('garis oranye = arah rambat (sinar)', w - 8, mh - 22, 'right');
    }
    onInputs(['snA', 'snT'], build); playBtn('snPlay', () => playing, v => playing = v);
    reg(root, { playing: () => playing, tick: dt => { tm += dt; draw(); }, redraw: () => { if (!F) build(); else draw(); } });
  })();

  // ================================================================ 6 · Stokes & peta teori
  (function () {
    const root = $t('aStokes'); let tm = 0, playing = !RM;
    function draw() {
      const Hh = +$t('stkH').value, T = +$t('stkT').value, d = +$t('stkD').value; outv('stkH', dec(Hh, 1) + ' m'); outv('stkT', dec(T, 1) + ' s'); outv('stkD', dec(d, 1) + ' m');
      const P = pal(), c = setup(root.querySelector('canvas'), w => w < 640 ? 520 : 300); if (!c) return; const { ctx, w, h, mob } = c;
      const q = wave(T, d), kh = q.kh, L = q.L, Ur = Hh * L * L / d ** 3, HL = Hh / L, Hb = 0.142 * Math.tanh(kh) * L, br = Hh > Math.min(Hb, 0.78 * d);
      const c2 = Math.PI * Hh * Hh / (8 * L) * Math.cosh(kh) * (2 + Math.cosh(2 * kh)) / Math.sinh(kh) ** 3;
      // profil
      const A = mob ? { x: 10, y: 20, w: w - 20, h: 210 } : { x: 10, y: 20, w: w * 0.5 - 20, h: h - 40 };
      const vs = A.h * 0.32 / Math.max(Hh / 2 + Math.abs(c2), 0.3), y0 = A.y + A.h / 2, ph = TAU * tm / T * 0.5;
      const prof = (fn, col, dash, lw) => { ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.setLineDash(dash); ctx.beginPath(); for (let i = 0; i <= A.w; i += 2) { const th = TAU * 1.5 * i / A.w - ph, y = y0 - fn(th) * vs; i ? ctx.lineTo(A.x + i, y) : ctx.moveTo(A.x + i, y); } ctx.stroke(); ctx.setLineDash([]); ctx.lineWidth = 1; };
      ctx.strokeStyle = P.rule; ctx.beginPath(); ctx.moveTo(A.x, y0); ctx.lineTo(A.x + A.w, y0); ctx.stroke();
      prof(th => Hh / 2 * Math.cos(th), P.faint, [5, 4], 1.6); prof(th => Hh / 2 * Math.cos(th) + c2 * Math.cos(2 * th), br ? P.or : P.acc, [], 2.6);
      txt(ctx, 'putus-putus = Airy (linear) · tebal = Stokes orde 2', A.x, A.y - 4, P.muted, { s: 11 });
      if (br) txt(ctx, 'melewati batas pecah!', A.x + A.w, A.y + 14, P.or, { a: 'right', b: 1 });
      txt(ctx, `1,5 panjang gelombang (${Math.round(1.5 * L)} m)`, A.x + A.w, A.y + A.h, P.faint, { a: 'right', s: 10 });
      // peta pemilihan teori (gaya Le Méhauté)
      const B = mob ? { x: 52, y: 270, w: w - 70, h: h - 310 } : { x: w * 0.5 + 50, y: 20, w: w * 0.5 - 70, h: h - 60 };
      const xr = [-3.4, -0.6], yr = [-4.6, -1.3], bx = v => B.x + (v - xr[0]) / (xr[1] - xr[0]) * B.w, by = v => B.y + B.h - (v - yr[0]) / (yr[1] - yr[0]) * B.h;
      ctx.strokeStyle = P.rule; ctx.strokeRect(B.x, B.y, B.w, B.h);
      const curve = (f, col, dash) => { ctx.strokeStyle = col; ctx.setLineDash(dash); ctx.lineWidth = 2; ctx.beginPath(); let st = false; for (let i = 0; i <= 120; i++) { const lx = xr[0] + (xr[1] - xr[0]) * i / 120, v = f(Math.pow(10, lx)); if (!isFinite(v)) continue; const Y = by(Math.log10(v)); if (Y < B.y || Y > B.y + B.h) { st = false; continue; } st ? ctx.lineTo(bx(lx), Y) : ctx.moveTo(bx(lx), Y); st = true; } ctx.stroke(); ctx.setLineDash([]); ctx.lineWidth = 1; };
      // dimensi: x = h/gT², y = H/gT²; untuk T = 1, g = 1 → L/gT² dari dispersi
      const Lnd = hn => { const kh_ = khOf(TAU * TAU * hn); return TAU * hn / kh_; };
      curve(hn => Math.min(0.142 * Math.tanh(TAU * hn / Lnd(hn)) * Lnd(hn), 0.78 * hn), P.or, []);
      curve(hn => 26 * hn ** 3 / Lnd(hn) ** 2, P.teal, [5, 4]);
      [[1 / 20, 'dangkal | transisi'], [1 / 2, 'transisi | dalam']].forEach(([r, s]) => { let lo = 1e-4, hi = 1; for (let i = 0; i < 60; i++) { const m = Math.sqrt(lo * hi); (m / Lnd(m) < r) ? lo = m : hi = m; } const X = bx(Math.log10(lo)); ctx.strokeStyle = P.faint; ctx.setLineDash([2, 3]); ctx.beginPath(); ctx.moveTo(X, B.y); ctx.lineTo(X, B.y + B.h); ctx.stroke(); ctx.setLineDash([]); txt(ctx, s, X + 3, B.y + B.h - 4, P.faint, { s: 10 }); });
      txt(ctx, 'PECAH', bx(-1.2), by(-1.55), P.or, { b: 1, a: 'center' }); txt(ctx, 'Stokes', bx(-1.1), by(-2.6), P.acc, { b: 1, a: 'center' });
      txt(ctx, 'Linear (Airy)', bx(-1.4), by(-4.1), P.ink, { b: 1, a: 'center' }); txt(ctx, 'Cnoidal /', bx(-2.85), by(-3.6), P.teal, { b: 1, a: 'center' }); txt(ctx, 'Boussinesq', bx(-2.85), by(-3.6) + 14, P.teal, { b: 1, a: 'center' });
      txt(ctx, 'h / gT² →', B.x + B.w, B.y + B.h + 16, P.faint, { a: 'right', s: 11 }); ctx.save(); ctx.translate(B.x - 14, B.y + B.h / 2); ctx.rotate(-Math.PI / 2); txt(ctx, 'H / gT² →', 0, 0, P.faint, { a: 'center', s: 11 }); ctx.restore();
      txt(ctx, 'oranye = batas pecah · hijau putus = Ursell 26', B.x, B.y - 6, P.muted, { s: 10 });
      const px = Math.log10(d / (G * T * T)), py = Math.log10(Hh / (G * T * T));
      dot(ctx, bx(clamp(px, xr[0], xr[1])), by(clamp(py, yr[0], yr[1])), 7, P.ink); dot(ctx, bx(clamp(px, xr[0], xr[1])), by(clamp(py, yr[0], yr[1])), 4, '#fff');
      const rec = br ? 'gelombang ini <b>pecah</b>' : Ur > 26 ? '<b>cnoidal / Boussinesq</b> (U<sub>r</sub> &gt; 26)' : Hh / Math.min(Hb, 0.78 * d) < 0.1 ? '<b>linear (Airy)</b> sudah cukup' : '<b>Stokes</b> (orde 2 atau lebih)';
      $t('stkOut').innerHTML = `<span>L = <b>${dec(L, 1)}</b> m</span><span>H/L = <b>${dec(HL, 3)}</b> (maks ${dec(0.142 * Math.tanh(kh), 3)})</span><span>H/h = <b>${dec(Hh / d)}</b></span><span>U<sub>r</sub> = <b>${dec(Ur, 1)}</b></span><span>teori yang cocok: ${rec}</span>`;
    }
    onInputs(['stkH', 'stkT', 'stkD'], draw); playBtn('stkPlay', () => playing, v => playing = v);
    reg(root, { playing: () => playing, tick: dt => { tm += dt; draw(); }, redraw: draw });
  })();

  // ================================================================ 7 · zero-crossing
  (function () {
    const root = $t('aZero'); let seed = 3, rec = null, cur = 0, playing = !RM, waves = [], hold = 0;
    function make() {
      const r = rng(seed), Hs = 2, Tp = 8, fp = 1 / Tp, f = Array.from({ length: 160 }, (_, i) => fp * (0.5 + 3 * i / 159)), df = f[1] - f[0];
      let E = f.map(x => { const s = x <= fp ? 0.07 : 0.09; return Math.pow(x, -5) * Math.exp(-1.25 * Math.pow(x / fp, -4)) * Math.pow(3.3, Math.exp(-((x - fp) ** 2) / (2 * s * s * fp * fp))); });
      const m0 = E.reduce((s, v) => s + v * df, 0); E = E.map(v => v * (Hs / 4) ** 2 / m0);
      const comp = f.map((x, i) => [Math.sqrt(2 * E[i] * df), TAU * x, TAU * r()]), dt = 0.25, N = 4 * 1200;
      const y = new Float32Array(N); for (let n = 0; n < N; n++) { let s = 0; const t = n * dt; for (const [a, w, p] of comp) s += a * Math.cos(w * t + p); y[n] = s; }
      const sd = Math.sqrt(y.reduce((s, v) => s + v * v, 0) / N), zc = []; for (let n = 1; n < N; n++) if (y[n - 1] < 0 && y[n] >= 0) zc.push(n);
      const W = []; for (let i = 1; i < zc.length; i++) { let mx = -1e9, mn = 1e9; for (let n = zc[i - 1]; n < zc[i]; n++) { mx = Math.max(mx, y[n]); mn = Math.min(mn, y[n]); } W.push({ s: zc[i - 1], e: zc[i], H: mx - mn, mx, mn }); }
      rec = { y, dt, N, hm0: 4 * sd, W }; cur = 0; waves = []; hold = 0;
    }
    function draw() {
      if (!rec) make(); const P = pal();
      const c = setup(root.querySelector('canvas'), w => w < 640 ? 400 : 360); if (!c) return; const { ctx, w, h } = c;
      const T1 = { x: 36, y: 22, w: w - 48, h: 140 }, HG = { x: 40, y: T1.y + T1.h + 52, w: w - 56, h: h - (T1.y + T1.h + 52) - 30 };
      const win = 120 / rec.dt, n1 = Math.floor(cur), n0 = Math.max(0, n1 - win), X = n => T1.x + (n - n0) / win * T1.w, ym = 3, Y = v => T1.y + T1.h / 2 - v / ym * T1.h / 2;
      ctx.strokeStyle = P.rule; ctx.beginPath(); ctx.moveTo(T1.x, Y(0)); ctx.lineTo(T1.x + T1.w, Y(0)); ctx.stroke();
      rec.W.forEach((wv, i) => { if (wv.e > n1 || wv.e < n0) return; const big = waves.length && wv.H >= waves.slice().sort((a, b) => b - a)[Math.floor(waves.length / 3)]; ctx.fillStyle = i % 2 ? 'rgba(14,124,134,.10)' : 'rgba(28,45,107,.06)'; ctx.fillRect(X(wv.s), T1.y, X(wv.e) - X(wv.s), T1.h); ctx.strokeStyle = P.or; ctx.lineWidth = 2; const xm = (X(wv.s) + X(wv.e)) / 2; ctx.beginPath(); ctx.moveTo(xm, Y(wv.mx)); ctx.lineTo(xm, Y(wv.mn)); ctx.stroke(); ctx.lineWidth = 1; });
      ctx.strokeStyle = P.acc; ctx.lineWidth = 1.6; ctx.beginPath(); for (let n = n0; n <= n1; n++) n > n0 ? ctx.lineTo(X(n), Y(rec.y[n])) : ctx.moveTo(X(n), Y(rec.y[n])); ctx.stroke(); ctx.lineWidth = 1;
      rec.W.forEach(wv => { if (wv.s >= n0 && wv.s <= n1) dot(ctx, X(wv.s), Y(0), 3.5, P.ink); });
      txt(ctx, `muka air η(t) · 2 menit terakhir · titik hitam = zero up-crossing · garis oranye = tinggi tiap gelombang`, T1.x, T1.y - 8, P.muted, { s: 11 });
      // histogram vs Rayleigh
      const hs = rec.hm0, bw = 0.25, nb = 22, cnt = new Array(nb).fill(0); waves.forEach(H => cnt[Math.min(nb - 1, Math.floor(H / bw))]++);
      const n = waves.length || 1, pdf = H => 4 * H / (hs * hs) * Math.exp(-2 * H * H / (hs * hs)), pm = Math.max(...cnt.map(v => v / n / bw), pdf(hs / 2)) * 1.1;
      const bx = H => HG.x + H / (nb * bw) * HG.w, by = v => HG.y + HG.h - v / pm * HG.h;
      ctx.strokeStyle = P.rule; ctx.beginPath(); ctx.moveTo(HG.x, HG.y + HG.h); ctx.lineTo(HG.x + HG.w, HG.y + HG.h); ctx.stroke();
      cnt.forEach((v, i) => { if (v) { ctx.fillStyle = P.teal; ctx.globalAlpha = 0.7; ctx.fillRect(bx(i * bw) + 1, by(v / n / bw), HG.w / nb - 2, HG.y + HG.h - by(v / n / bw)); ctx.globalAlpha = 1; } });
      ctx.strokeStyle = P.or; ctx.lineWidth = 2.2; ctx.beginPath(); for (let H = 0; H <= nb * bw; H += 0.05) H ? ctx.lineTo(bx(H), by(pdf(H))) : ctx.moveTo(bx(H), by(pdf(H))); ctx.stroke(); ctx.lineWidth = 1;
      [0, 1, 2, 3, 4, 5].forEach(v => txt(ctx, `${v} m`, bx(v), HG.y + HG.h + 14, P.faint, { a: 'center', s: 10 }));
      txt(ctx, `histogram tinggi gelombang (${waves.length} gelombang) vs distribusi Rayleigh (oranye)`, HG.x - 4, HG.y - 8, P.muted, { s: 11 });
      const so = waves.slice().sort((a, b) => b - a), h13 = so.length >= 3 ? mean(so.slice(0, Math.max(1, Math.floor(so.length / 3)))) : NaN;
      $t('zcOut').innerHTML = `<span>gelombang terhitung <b>${waves.length}</b></span><span>H<sub>1/3</sub> (dari zero-crossing) <b>${isNaN(h13) ? '—' : dec(h13)}</b> m</span><span>H<sub>m0</sub> = 4√m₀ <b>${dec(hs)}</b> m</span><span>H<sub>maks</sub> <b>${so.length ? dec(so[0]) : '—'}</b> m (${so.length ? dec(so[0] / hs) : '—'}× Hs)</span>`;
    }
    function tick(dt) {
      if (!rec) make(); if (cur >= rec.N - 1) { hold += dt; if (hold > 4) { seed++; make(); } draw(); return; }
      cur = Math.min(rec.N - 1, cur + dt * 40 / rec.dt); waves = rec.W.filter(wv => wv.e <= cur).map(wv => wv.H); draw();
    }
    $t('zcReset').onclick = () => { seed++; make(); draw(); }; playBtn('zcPlay', () => playing, v => playing = v);
    reg(root, { playing: () => playing, tick, redraw: draw });
  })();

  // ================================================================ 8 · fetch
  (function () {
    const root = $t('aFetch'); let tm = 0, playing = !RM;
    function grow(U, Fm) { const cd = 0.001 * (1.1 + 0.035 * U), us = U * Math.sqrt(cd), x = G * Fm / (us * us); const Hm = Math.min(4.13e-2 * Math.sqrt(x), 211.5) * us * us / G, Tp = Math.min(0.651 * Math.cbrt(x), 239.8) * us / G; return { Hm, Tp, full: 4.13e-2 * Math.sqrt(x) >= 211.5, us }; }
    function draw() {
      const U = +$t('ftU').value, Fk = +$t('ftF').value; outv('ftU', U + ' m/s'); outv('ftF', Fk + ' km'); const P = pal();
      const c = setup(root.querySelector('canvas'), w => w < 640 ? 360 : 330); if (!c) return; const { ctx, w, h } = c, Fm = Fk * 1000, end = grow(U, Fm);
      const S = { x: 16, y: 50, w: w - 32, h: 120 }, y0 = S.y + S.h * 0.55, X = x => S.x + x / Fm * S.w, Hmax = Math.max(end.Hm, 0.5), vs = S.h * 0.4 / Hmax;
      // panah angin bergerak
      for (let i = 0; i < 9; i++) { const x = ((i / 9 + tm * U / 120) % 1) * (w - 60) + 20; arrowTo(ctx, x, 22 + (i % 3) * 8, x + 26 + U, 22 + (i % 3) * 8, P.faint, 1.5); }
      txt(ctx, `angin ${U} m/s →`, w - 16, 16, P.muted, { a: 'right', b: 1 });
      // permukaan: tinggi ∝ √x, periode ∝ x^(1/3)
      let ph = 0; ctx.fillStyle = 'rgba(56,140,200,.25)'; ctx.beginPath(); ctx.moveTo(S.x, S.y + S.h); const pts = [];
      for (let i = 0; i <= 400; i++) { const x = Math.max(1, i / 400 * Fm), g = grow(U, x), k = TAU / L0(g.Tp), dx = Fm / 400; ph += k * dx; pts.push([X(x), y0 - g.Hm / 2 * vs * Math.cos(ph / Math.max(1, Fm / 4000) - TAU * tm * 0.6)]); }
      pts.forEach(([x, y]) => ctx.lineTo(x, y)); ctx.lineTo(S.x + S.w, S.y + S.h); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = P.acc; ctx.lineWidth = 1.8; ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.stroke(); ctx.lineWidth = 1;
      ctx.setLineDash([3, 3]); ctx.strokeStyle = P.or; ctx.beginPath(); for (let i = 0; i <= 100; i++) { const x = Math.max(1, i / 100 * Fm), g = grow(U, x); i ? ctx.lineTo(X(x), y0 - g.Hm / 2 * vs - 6) : ctx.moveTo(X(x), y0 - g.Hm / 2 * vs - 6); } ctx.stroke(); ctx.setLineDash([]);
      txt(ctx, 'awal fetch (pantai angin)', S.x, S.y + S.h + 16, P.faint, { s: 11 }); txt(ctx, `${Fk} km →`, S.x + S.w, S.y + S.h + 16, P.faint, { a: 'right', s: 11 });
      txt(ctx, 'gelombang tidak digambar dengan skala horizontal sebenarnya', S.x, S.y - 6, P.muted, { s: 10 });
      // spektrum di ujung fetch
      const B = { x: 50, y: S.y + S.h + 40, w: w - 66, h: h - (S.y + S.h + 40) - 30 }, fp = 1 / end.Tp, fx = f => B.x + f / (3 * fp) * B.w;
      const jon = (f, g) => { const s = f <= fp ? 0.07 : 0.09; return Math.pow(f, -5) * Math.exp(-1.25 * Math.pow(f / fp, -4)) * Math.pow(g, Math.exp(-((f - fp) ** 2) / (2 * s * s * fp * fp))); };
      const fs = Array.from({ length: 200 }, (_, i) => fp * (0.4 + 2.6 * i / 199)), df = fs[1] - fs[0], m0 = fs.reduce((s, f) => s + jon(f, end.full ? 1 : 3.3) * df, 0), Es = fs.map(f => jon(f, end.full ? 1 : 3.3) * (end.Hm / 4) ** 2 / m0), em = Math.max(...Es) * 1.1;
      ctx.strokeStyle = P.rule; ctx.beginPath(); ctx.moveTo(B.x, B.y + B.h); ctx.lineTo(B.x + B.w, B.y + B.h); ctx.stroke();
      ctx.fillStyle = 'rgba(28,45,107,.12)'; ctx.beginPath(); ctx.moveTo(fx(fs[0]), B.y + B.h); fs.forEach((f, i) => ctx.lineTo(fx(f), B.y + B.h - Es[i] / em * B.h)); ctx.lineTo(fx(fs[fs.length - 1]), B.y + B.h); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = P.acc; ctx.lineWidth = 2; ctx.beginPath(); fs.forEach((f, i) => i ? ctx.lineTo(fx(f), B.y + B.h - Es[i] / em * B.h) : ctx.moveTo(fx(f), B.y + B.h - Es[i] / em * B.h)); ctx.stroke(); ctx.lineWidth = 1;
      txt(ctx, `spektrum di ujung fetch (${end.full ? 'Pierson–Moskowitz, berkembang penuh' : 'JONSWAP γ 3,3, masih tumbuh'})`, B.x - 34, B.y - 8, P.muted, { s: 11 });
      [0.5, 1, 1.5, 2, 2.5].forEach(m => txt(ctx, `${dec(m * fp, 2)} Hz`, fx(m * fp), B.y + B.h + 14, P.faint, { a: 'center', s: 10 }));
      $t('ftOut').innerHTML = `<span>Hs di ujung fetch <b>${dec(end.Hm)} m</b></span><span>Tp <b>${dec(end.Tp, 1)} s</b></span><span>u<sub>*</sub> = ${dec(end.us)} m/s</span><span>${end.full ? '<b>berkembang penuh</b>: fetch lebih panjang tidak menambah tinggi' : 'masih tumbuh: H ∝ √fetch, Tp ∝ fetch<sup>1/3</sup>'}</span>`;
    }
    onInputs(['ftU', 'ftF'], draw); playBtn('ftPlay', () => playing, v => playing = v);
    reg(root, { playing: () => playing, tick: dt => { tm += dt; draw(); }, redraw: draw });
  })();

  // ================================================================ 9 · CFL & beda hingga
  (function () {
    const root = $t('aCFL'); let playing = !RM, st = null;
    function init() {
      const C = +$t('cfC').value, n = +$t('cfN').value; outv('cfC', dec(C)); outv('cfN', n);
      const N = 10 * n, dx = 1 / N, dt = C * dx, eta = new Float64Array(N), u = new Float64Array(N + 1), sig = 0.05;
      for (let i = 0; i < N; i++) eta[i] = Math.exp(-((((i + 0.5) * dx - 0.5) / sig) ** 2));
      st = { C, n, N, dx, dt, eta, u, t: 0, sig, blow: false }; draw();
    }
    function step() {
      const s = st, r = s.dt / s.dx; // g = h = 1 → c = 1
      for (let i = 1; i < s.N; i++) s.u[i] -= r * (s.eta[i] - s.eta[i - 1]);
      s.u[0] = 0; s.u[s.N] = 0;
      for (let i = 0; i < s.N; i++) s.eta[i] -= r * (s.u[i + 1] - s.u[i]);
      s.t += s.dt; let m = 0; for (let i = 0; i < s.N; i++) m = Math.max(m, Math.abs(s.eta[i])); if (!(m < 1e6)) s.blow = true;
    }
    const exact = (x, t) => { const f = y => { let v = 0; for (let k = -3; k <= 3; k++) { v += Math.exp(-(((y + 2 * k - 0.5) / st.sig) ** 2)) + Math.exp(-(((-y + 2 * k - 0.5) / st.sig) ** 2)); } return v; }; return 0.5 * (f(x - t) + f(x + t)); };
    function draw() {
      if (!st) return; const P = pal(), c = setup(root.querySelector('canvas'), w => w < 640 ? 230 : 240); if (!c) return; const { ctx, w, h } = c;
      const p = { l: 40, r: 10, t: 20, b: 28 }, X = x => p.l + x * (w - p.l - p.r), Y = v => p.t + (h - p.t - p.b) * (1 - (clamp(v, -0.6, 1.2) + 0.6) / 1.8);
      ctx.strokeStyle = P.rule; ctx.beginPath(); ctx.moveTo(p.l, Y(0)); ctx.lineTo(w - p.r, Y(0)); ctx.stroke();
      ctx.fillStyle = P.faint; ctx.fillRect(p.l - 4, p.t, 4, h - p.t - p.b); ctx.fillRect(w - p.r, p.t, 4, h - p.t - p.b);
      ctx.strokeStyle = P.faint; ctx.lineWidth = 4; ctx.globalAlpha = 0.5; ctx.beginPath(); for (let i = 0; i <= 300; i++) { const x = i / 300, v = exact(x, st.t); i ? ctx.lineTo(X(x), Y(v)) : ctx.moveTo(X(x), Y(v)); } ctx.stroke(); ctx.globalAlpha = 1; ctx.lineWidth = 1;
      ctx.strokeStyle = st.blow || st.C > 1 ? P.or : P.acc; ctx.lineWidth = 2; ctx.beginPath(); for (let i = 0; i < st.N; i++) { const x = (i + 0.5) * st.dx; i ? ctx.lineTo(X(x), Y(st.eta[i])) : ctx.moveTo(X(x), Y(st.eta[i])); } ctx.stroke(); ctx.lineWidth = 1;
      if (st.N <= 120) for (let i = 0; i < st.N; i++) dot(ctx, X((i + 0.5) * st.dx), Y(st.eta[i]), 2, ctx.strokeStyle);
      txt(ctx, 'abu-abu tebal = solusi eksak · garis berwarna = hasil numerik · dinding memantulkan', p.l, 13, P.muted, { s: 11 });
      if (st.C > 1) txt(ctx, 'C > 1: TIDAK STABIL', w - 14, 34, P.or, { a: 'right', b: 1, s: 14 });
      let m = 0; for (let i = 0; i < st.N; i++) m = Math.max(m, Math.abs(st.eta[i]));
      $t('cfOut').innerHTML = `<span>Δx = <b>${dec(st.dx, 4)}</b>, Δt = <b>${dec(st.dt, 4)}</b></span><span>C = <b>${dec(st.C)}</b></span><span>|η| maks = <b>${m > 1e4 ? m.toExponential(1) : dec(m, 2)}</b></span><span>${st.C > 1 ? 'Gelombang melompati lebih dari satu sel per langkah: galat membesar eksponensial.' : st.n <= 5 ? 'Grid kasar: muncul riak palsu di belakang gundukan (dispersi numerik).' : 'Stabil dan cukup halus: numerik mengikuti solusi eksak.'}</span>`;
    }
    onInputs(['cfC', 'cfN'], init); $t('cfReset').onclick = init; playBtn('cfPlay', () => playing, v => playing = v);
    reg(root, { playing: () => playing, tick: dt => { if (!st) init(); if (!st.blow) { const n = Math.max(1, Math.round(0.25 * dt / st.dt)); for (let i = 0; i < n && !st.blow; i++) step(); if (st.t > 6) init(); } draw(); }, redraw: () => { if (!st) init(); else draw(); } });
  })();

  // ================================================================ pemilih model
  (function () {
    const R = {
      stat: { s: 'SWAN (domain kecil) atau SWAN hibrida seperti Konfersi Wave', m: '<b>SWAN</b> atau MIKE 21 SW, ditambah <b>metode hibrida</b> (MDA + RBF) untuk deret puluhan tahun. Ini persis pilihan Konfersi Wave.', l: '<b>WAVEWATCH III</b> / WAM / ERA5 untuk laut lepas, lalu SWAN bersarang (nesting) ke pesisir.' },
      harbor: { s: '<b>Boussinesq</b> (FUNWAVE, MIKE 21 BW) atau <b>SWASH</b>; mild-slope untuk resonansi linear. SWAN tidak cukup karena difraksi dan refleksi.', m: 'SWAN di luar pelabuhan → syarat batas untuk <b>Boussinesq/SWASH</b> di dalam pelabuhan.', l: 'Rantai bersarang: model regional → SWAN → Boussinesq/SWASH di pelabuhan.' },
      runup: { s: '<b>SWASH</b>, <b>XBeach</b> (non-hidrostatik), atau Boussinesq; untuk overtopping detail: CFD.', m: 'SWAN ke dekat pantai → <b>XBeach/SWASH</b> di profil pantai, atau metamodel seperti HySwash (tab Silsilah).', l: 'Statistik dari SWAN hibrida → run-up dengan rumus empiris atau metamodel per profil.' },
      force: { s: 'Teori gelombang (Stokes/cnoidal, bagian 6) + rumus Morison, atau <b>CFD</b> (OpenFOAM) untuk geometri rumit.', m: 'Kondisi desain (Hs, Tp, H<sub>maks</sub>) dari SWAN/statistik ekstrem → teori gelombang/CFD di struktur.', l: 'Kondisi desain dari hindcast regional + analisis nilai ekstrem.' },
      forecast: { s: 'Domain terlalu kecil untuk prakiraan mandiri: ambil dari model regional.', m: '<b>SWAN</b> bersarang dalam model global, digerakkan prakiraan angin.', l: '<b>WAVEWATCH III</b> atau WAM, digerakkan angin model cuaca (GFS/ECMWF).' },
    };
    const f = () => { $t('pmOut').innerHTML = R[$t('pmQ').value][$t('pmS').value]; };
    $t('pmQ').onchange = f; $t('pmS').onchange = f; f();
  })();

  // ================================================================ daftar pustaka
  (function () {
    const R = [
      ['Airy, G. B. (1841). Tides and waves. In <i>Encyclopaedia Metropolitana</i> (Vol. 5, pp. 241–396). London.'],
      ['Battjes, J. A. (1974). Surf similarity. <i>Coastal Engineering Proceedings</i>, 1(14), 466–480.', '10.9753/icce.v14.26'],
      ['Battjes, J. A., &amp; Groenendijk, H. W. (2000). Wave height distributions on shallow foreshores. <i>Coastal Engineering</i>, 40(3), 161–182.', '10.1016/S0378-3839(00)00007-7'],
      ['Battjes, J. A., &amp; Janssen, J. P. F. M. (1978). Energy loss and set-up due to breaking of random waves. <i>Coastal Engineering Proceedings</i>, 1(16), 569–587.', '10.9753/icce.v16.32'],
      ['Berkhoff, J. C. W. (1972). Computation of combined refraction–diffraction. <i>Coastal Engineering Proceedings</i>, 1(13), 471–490.', '10.9753/icce.v13.23'],
      ['Booij, N., Ris, R. C., &amp; Holthuijsen, L. H. (1999). A third-generation wave model for coastal regions: 1. Model description and validation. <i>Journal of Geophysical Research: Oceans</i>, 104(C4), 7649–7666.', '10.1029/98JC02622'],
      ['Boussinesq, J. (1872). Théorie des ondes et des remous qui se propagent le long d’un canal rectangulaire horizontal. <i>Journal de Mathématiques Pures et Appliquées</i>, 17, 55–108.'],
      ['Courant, R., Friedrichs, K., &amp; Lewy, H. (1928). Über die partiellen Differenzengleichungen der mathematischen Physik. <i>Mathematische Annalen</i>, 100, 32–74.', '10.1007/BF01448839'],
      ['Fenton, J. D., &amp; McKee, W. D. (1990). On calculating the lengths of water waves. <i>Coastal Engineering</i>, 14(6), 499–513.', '10.1016/0378-3839(90)90032-R'],
      ['Gerstner, F. J. (1802). Theorie der Wellen. <i>Abhandlungen der Königlichen Böhmischen Gesellschaft der Wissenschaften</i>, Prague.'],
      ['Hasselmann, K. (1962). On the non-linear energy transfer in a gravity-wave spectrum. Part 1. <i>Journal of Fluid Mechanics</i>, 12(4), 481–500.', '10.1017/S0022112062000373'],
      ['Hasselmann, K., dkk. (1973). Measurements of wind-wave growth and swell decay during the Joint North Sea Wave Project (JONSWAP). <i>Deutsche Hydrographische Zeitschrift</i>, Reihe A, 8(12).'],
      ['Korteweg, D. J., &amp; de Vries, G. (1895). On the change of form of long waves advancing in a rectangular canal, and on a new type of long stationary waves. <i>Philosophical Magazine</i>, 39(240), 422–443.', '10.1080/14786449508620739'],
      ['Lagrange, J.-L. (1781). Mémoire sur la théorie du mouvement des fluides. <i>Nouveaux Mémoires de l’Académie Royale des Sciences de Berlin</i>, 151–198.'],
      ['Longuet-Higgins, M. S. (1952). On the statistical distribution of the heights of sea waves. <i>Journal of Marine Research</i>, 11(3), 245–266.'],
      ['Madsen, P. A., &amp; Sørensen, O. R. (1992). A new form of the Boussinesq equations with improved linear dispersion characteristics. Part 2. <i>Coastal Engineering</i>, 18(3–4), 183–204.', '10.1016/0378-3839(92)90019-Q'],
      ['McCowan, J. (1894). On the highest wave of permanent type. <i>Philosophical Magazine</i>, 38(233), 351–358.', '10.1080/14786449408620643'],
      ['Michell, J. H. (1893). The highest waves in water. <i>Philosophical Magazine</i>, 36(222), 430–437.', '10.1080/14786449308620499'],
      ['Miles, J. W. (1957). On the generation of surface waves by shear flows. <i>Journal of Fluid Mechanics</i>, 3(2), 185–204.', '10.1017/S0022112057000567'],
      ['Munk, W. H., &amp; Arthur, R. S. (1952). Wave intensity along a refracted ray. In <i>Gravity Waves</i> (NBS Circular 521, pp. 95–108).'],
      ['Newton, I. (1687). <i>Philosophiæ Naturalis Principia Mathematica</i>, Buku II, Proposisi 45–46. London.'],
      ['Nwogu, O. (1993). Alternative form of Boussinesq equations for nearshore wave propagation. <i>Journal of Waterway, Port, Coastal, and Ocean Engineering</i>, 119(6), 618–638.', '10.1061/(ASCE)0733-950X(1993)119:6(618)'],
      ['Peregrine, D. H. (1967). Long waves on a beach. <i>Journal of Fluid Mechanics</i>, 27(4), 815–827.', '10.1017/S0022112067002605'],
      ['Phillips, O. M. (1957). On the generation of waves by turbulent wind. <i>Journal of Fluid Mechanics</i>, 2(5), 417–445.', '10.1017/S0022112057000233'],
      ['Pierson, W. J., &amp; Moskowitz, L. (1964). A proposed spectral form for fully developed wind seas based on the similarity theory of S. A. Kitaigorodskii. <i>Journal of Geophysical Research</i>, 69(24), 5181–5190.', '10.1029/JZ069i024p05181'],
      ['Russell, J. S. (1844). Report on waves. <i>Report of the 14th Meeting of the British Association for the Advancement of Science</i>, 311–390.'],
      ['Stokes, G. G. (1847). On the theory of oscillatory waves. <i>Transactions of the Cambridge Philosophical Society</i>, 8, 441–455.'],
      ['Sverdrup, H. U., &amp; Munk, W. H. (1947). <i>Wind, sea, and swell: Theory of relations for forecasting</i> (H.O. Pub. No. 601). U.S. Navy Hydrographic Office.'],
      ['Tolman, H. L. (1991). A third-generation model for wind waves on slowly varying, unsteady, and inhomogeneous depths and currents. <i>Journal of Physical Oceanography</i>, 21(6), 782–797.', '10.1175/1520-0485(1991)021<0782:ATGMFW>2.0.CO;2'],
      ['Ursell, F. (1953). The long-wave paradox in the theory of gravity waves. <i>Mathematical Proceedings of the Cambridge Philosophical Society</i>, 49(4), 685–694.', '10.1017/S0305004100028887'],
      ['WAMDI Group. (1988). The WAM model—A third generation ocean wave prediction model. <i>Journal of Physical Oceanography</i>, 18(12), 1775–1810.', '10.1175/1520-0485(1988)018<1775:TWMTGO>2.0.CO;2'],
      ['Zijlema, M., Stelling, G., &amp; Smit, P. (2011). SWASH: An operational public domain code for simulating wave fields and rapidly varied flows in coastal waters. <i>Coastal Engineering</i>, 58(10), 992–1012.', '10.1016/j.coastaleng.2011.05.015'],
    ];
    const esc = s => s.replace(/</g, '&lt;').replace(/>/g, '&gt;');
    $t('twRefs').innerHTML = R.map(([s, d]) => `<p class="apa">${s}${d ? ` <a href="https://doi.org/${encodeURI(d)}" target="_blank" rel="noopener">https://doi.org/${esc(d)}</a>` : ''}</p>`).join('');
  })();

  // ================================================================ progres
  (function () {
    const KEY = 'kw-teori'; let got = {}; try { got = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) { got = {}; }
    const boxes = [...document.querySelectorAll('#teori [data-got2]')];
    function prog() { const n = boxes.filter(b => b.checked).length; $t('twbar').style.width = (100 * n / boxes.length) + '%'; $t('twprog').textContent = n === boxes.length ? `Semua ${n} bagian dipahami. Mantap!` : `${n}/${boxes.length} bagian dipahami`; document.querySelectorAll('#twtoc a[data-k]').forEach(a => a.classList.toggle('done', !!got[a.dataset.k])); }
    boxes.forEach(b => { b.checked = !!got[b.dataset.got2]; b.addEventListener('change', () => { got[b.dataset.got2] = b.checked; try { localStorage.setItem(KEY, JSON.stringify(got)); } catch (e) {} prog(); }); });
    $t('twreset').onclick = () => { got = {}; boxes.forEach(b => b.checked = false); try { localStorage.removeItem(KEY); } catch (e) {} prog(); };
    $t('twall').onchange = e => document.querySelectorAll('#teori details.deep').forEach(d => d.open = e.target.checked);
    prog();
  })();
})();
