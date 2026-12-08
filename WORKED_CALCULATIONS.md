# WORKED_CALCULATIONS — kalkulasi manual vs source code

Dihasilkan oleh `audit/worked.py` terhadap tag **`v0.1-exploratory-prototype`** (commit `0043330`) repo `ksatriadipo/hybrid-wave`. Semua data di dokumen ini adalah **data sintetis berlabel**, dibuat agar jawabannya bisa dihitung dengan tangan; bukan data observasi.

Setiap bagian menjelaskan tujuan, data sintetis, langkah manual, lalu tabel perbandingan antara hasil manual (rumus ditulis langsung) dan hasil fungsi asli. Status ✓ berarti sama sampai toleransi numerik; ✗ berarti berbeda, beserta penjelasannya.

## Ringkasan

| ID | Komponen | Hasil |
|---|---|---|
| W01 | Kolokasi | ✓ cocok |
| W02 | QM linear | ✓ cocok |
| W03 | Sektor arah | ✓ cocok |
| W04 | Koreksi angin | ✓ cocok |
| W05 | PCA | ✓ cocok |
| W06 | MDA | ✓ cocok |
| W07 | Syarat batas | ✓ cocok |
| W08 | Rasio JONSWAP | ✓ cocok |
| W09 | RBF | ✓ cocok |
| W10 | Rippa LOO | ✓ cocok |
| W11 | Arah | ✓ cocok |
| W12 | Kuantil histogram | ✗ BERBEDA |
| W13 | Metrik | ✓ cocok |
| W14 | Definisi SI | ✗ BERBEDA |
| W15 | n efektif | ✓ cocok |
| W16 | Grid | ✓ cocok |

Dua baris ✗ (W12, W14) bukan galat hitung: keduanya sengaja memperlihatkan perilaku kode yang menjadi temuan audit (kuantil atas terpotong; dua definisi SI).

## W01 · Kolokasi altimeter ke titik ERA5 (bobot jarak linear)

**Tujuan:** membuktikan rumus rata-rata berbobot per lintasan dan pencocokan jam.  
**Lokasi kode:** [`calib.py` L26–51](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/calib.py#L26-L51)

Data sintetis berlabel: satu lintasan satelit dengan 6 titik pada jarak 5, 10, 20, 30, 45, 60 km dari titik model (lintang 1.25°), Hs 1, 1.1, 1.2, 1.3, 1.4, 1.5 m, waktu 06:10 UTC. Deret model ERA5 sintetis: 05:00 = 0,90; 06:00 = 1,00; 07:00 = 0,95 m. Radius R = 50 km, minimal 5 titik.

Langkah manual:

1. Titik 60 km dibuang (> R). Tersisa 5 titik.
2. Bobot w = max(1 − d/R; 10⁻³) = [0,900, 0,800, 0,600, 0,400, 0,100].
3. o = Σw·Hs / Σw = 3,1600 / 2,8000 = **1,1286 m**.
4. Waktu rata-rata lintasan 06:10 dibulatkan ke jam terdekat 06:00 (|Δt| = 10 menit ≤ 30 menit), jadi pasangan model = 1,00 m.

| Besaran | Manual | Source code | Selisih | Cocok |
|---|---|---|---|---|
| o (Hs satelit per lintasan, m) | 1,1286 | 1,1286 | 4.4e-16 | ✓ |
| Hs model terpasang (m) | 1,0000 | 1,0000 | 0.0e+00 | ✓ |
| jumlah titik | 5 | 5 | 0.0e+00 | ✓ |

Catatan audit: Campos dkk. (2022) memakai bobot **Gaussian** dan radius 25 km; kode ini memakai bobot **linear** dan radius 50 km untuk Hs. Itu keputusan AI (lihat DR-04), bukan metode Campos.

## W02 · Quantile mapping linear (QM)

**Tujuan:** membuktikan bahwa a, b adalah regresi linear kuantil P1–P99 model terhadap kuantil observasi.  
**Lokasi kode:** [`calib.py` L54–60](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/calib.py#L54-L60)

Data sintetis berlabel: observasi = 300 nilai merata 0,2–3,0 m; model = 0,75·observasi − 0,05 (artinya kebenaran: a = 1/0,75 = 1,3333, b = 0,05/0,75 = 0,0667).

Langkah manual: kuantil p = 0,01…0,99 kedua deret, lalu kuadrat terkecil biasa a = Σ(q_m−q̄_m)(q_o−q̄_o)/Σ(q_m−q̄_m)², b = q̄_o − a·q̄_m.

| Besaran | Manual | Source code | Selisih | Cocok |
|---|---|---|---|---|
| a | 1,3333 | 1,3333 | 2.2e-16 | ✓ |
| b (m) | 0,0667 | 0,0667 | 6.7e-16 | ✓ |
| a (kebenaran sintetis) | 1,3333 | 1,3333 | 2.2e-16 | ✓ |

Sensitivitas: varian QMp80 (hanya kuantil ≥ P80, Campos dkk. 2022) memberi a = 1,3333, b = 0,0667, sama karena data sintetis linear sempurna. Pada data nyata dengan ekor berbeda, QMp80 dan QM penuh akan berbeda; kode memakai QM penuh (q_min = 0).

## W03 · Kalibrasi per sektor arah + fallback

**Tujuan:** membuktikan penentuan sektor (termasuk sektor yang membungkus 0°) dan fallback < 40 sampel.  
**Lokasi kode:** [`calib.py` L68–99](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/calib.py#L68-L99)

Data sintetis berlabel: 120 sampel arah datang −40…40° (melintasi 0°) dengan model = 0,8·obs, dan 20 sampel arah 150–210° dengan model = 0,6·obs.

Langkah manual: sektor 315–45 memakai aturan (d ≥ 315) ATAU (d < 45); sektor lain (d ≥ batas bawah) DAN (d < batas atas). Sektor S hanya 20 sampel < 40 → memakai koefisien global (fallback).

| Besaran | Manual | Source code | Selisih | Cocok |
|---|---|---|---|---|
| n sektor U (315–45) | 120 | 120 | 0.0e+00 | ✓ |
| n sektor S (135–225) | 20 | 20 | 0.0e+00 | ✓ |
| a sektor U (kebenaran 1/0,8 = 1,25) | 1,2500 | 1,2500 | 4.4e-16 | ✓ |
| fallback sektor S (1 = ya) | 1 | 1,0000 | 0.0e+00 | ✓ |

Akibat fallback, sektor S memakai a global = 1,2724 (campuran 1,25 dan 1,67), bukan 1/0,6 = 1,6667. Ini contoh konkret kapan sektor dengan data sedikit dikoreksi kurang tepat.

## W04 · Koreksi kecepatan angin dengan arah dipertahankan

**Tujuan:** membuktikan faktor skala k pada (u, v).  
**Lokasi kode:** [`pipeline.py` L241–245](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L241-L245)

Data sintetis berlabel: tiga jam angin (u, v) = (−5, −5), (3, 4), (0,05; 0) m/s; koefisien QM angin sintetis a = 1,10, b = 0,30.

Langkah manual: U = [7,071, 5,000, 0,050]; U' = max(aU + b; 0) = [8,078, 5,800, 0,355]; k = U'/max(U; 0,1) bila U > 0,1, selain itu 1 → k = [1,1424, 1,1600, 1,0000]. Arah (u, v) dikalikan k yang sama sehingga arah tidak berubah; angin < 0,1 m/s tidak diubah.

| Besaran | Manual | Source code | Selisih | Cocok |
|---|---|---|---|---|
| U' (m/s) | [8,0782, 5,8000, 0,3550] | [8,0782, 5,8000, 0,3550] | 0.0e+00 | ✓ |
| arah sebelum = sesudah (°) | [-135,0000, 53,1301, 0,0000] | [-135,0000, 53,1301, 0,0000] | 7.1e-15 | ✓ |

## W05 · Standardisasi + PCA (SVD) + normalisasi 0–1

**Tujuan:** membuktikan bahwa jalur SVD di kode sama dengan PCA klasik (eigen dekomposisi matriks kovarians).  
**Lokasi kode:** [`hybrid.py` L38–50](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/hybrid.py#L38-L50)

Data sintetis berlabel: 6 jam dengan Hs (m) = 0,5 … 2,6; Tm (s) = 3,5 … 6,8; arah = 30, 45, 60, 200, 220, 250° (dua rezim: timur laut dan barat daya). Arah diubah ke (cos, sin) → 4 kolom.

Langkah manual: rata-rata = [1,450, 5,067, 0,004, 0,025]; simpangan baku (ddof 0) = [0,711, 1,125, 0,717, 0,696]; kovarians Z; nilai eigen = [3,5726, 0,2980, 0,1288, 0,0006]; fraksi kumulatif = [0,8931, 0,9676, 0,9998, 1,0000] → d = 3 komponen untuk ≥ 99 %.

| Besaran | Manual | Source code | Selisih | Cocok |
|---|---|---|---|---|
| jumlah komponen d | 3 | 3 | 0.0e+00 | ✓ |
| fraksi varians tersimpan | 0,9998 | 0,9998 | 2.2e-16 | ✓ |
| PC ternormalisasi (jam 1–6, komponen 1) | [0,0000, 0,0823, 0,2212, 0,7027, 0,8491, 1,0000] | [0,0000, 0,0823, 0,2212, 0,7027, 0,8491, 1,0000] | 1.1e-16 | ✓ |

Tanda komponen PCA tidak unik (vektor eigen boleh dikali −1); perbandingan menyamakan tanda dulu. Normalisasi min–max per komponen membuat komponen kecil berbobot setara dengan komponen pertama (temuan T-07).

## W06 · Maximum Dissimilarity Algorithm (max-min)

**Tujuan:** membuktikan urutan seleksi MDA langkah demi langkah.  
**Lokasi kode:** [`hybrid.py` L54–66](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/hybrid.py#L54-L66)

Data sintetis berlabel: 8 jam di ruang 2 PC, A(0,10; 0,20) … H(0,30; 0,30); C dianggap jam dengan Hs terbesar sehingga menjadi kasus pertama.

Langkah manual (jarak = jarak Euclid ke kasus terpilih TERDEKAT): langkah 2: pilih A (jarak 1,000); langkah 3: pilih E (jarak 0,707); langkah 4: pilih F (jarak 0,702).

| Besaran | Manual | Source code | Selisih | Cocok |
|---|---|---|---|---|
Urutan manual: C → A → E → F; urutan kode: C → A → E → F.

| urutan kasus (indeks) | [2, 0, 4, 5] | [2, 0, 4, 5] | 0.0e+00 | ✓ |

## W07 · Syarat batas SWAN per kasus

**Tujuan:** membuktikan Tp = Tm−1,0/0,90, batas minimum, dan arah datang angin nautika.  
**Lokasi kode:** [`pipeline.py` L369–372](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L369-L372)

Data sintetis berlabel: Hs = 1,2 m, Tm−1,0 = 5,4 s, angin u = −5, v = −5 m/s (bertiup ke barat daya, berarti datang dari timur laut).

Manual: Tp = max(5,4/0,90; 1,5) = 6,0 s. Arah datang = (270° − atan2(v, u)) mod 360 = (270 − (−135)) mod 360 = 45° (timur laut).

| Besaran | Manual | Source code | Selisih | Cocok |
|---|---|---|---|---|
| Tp (s) | 6,0000 | 6,0000 | 8.9e-16 | ✓ |
| kecepatan angin (m/s) | 7,0711 | 7,0711 | 0.0e+00 | ✓ |
| arah datang angin (°) | 45,0000 | 45,0000 | 0.0e+00 | ✓ |

Rumus arah di kode ditulis ulang dari pipeline.py L370 karena berada di dalam write_cases (tidak bisa dipanggil terpisah); konstanta TP_FROM_TM10 dibaca langsung dari source code bila tersedia.

## W08 · Verifikasi asumsi Tm−1,0/Tp = 0,90 (JONSWAP)

**Tujuan:** memeriksa angka 0,90 yang dipakai kode dengan integrasi numerik spektrum JONSWAP (bukan fungsi kode; SWAN membentuk spektrum sendiri).  
**Lokasi kode:** [`pipeline.py` L40](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L40)

Manual: E(f) ∝ f⁻⁵·exp(−1,25 (f/fp)⁻⁴)·γ^r, σ = 0,07/0,09; Tm−1,0 = m₋₁/m₀ dengan integrasi trapesium 0,01–2 Hz (200 000 titik).

| γ | Tm−1,0/Tp |
|---|---|
| 1,0 (Pierson–Moskowitz) | 0,8572 |
| 3,3 (JONSWAP rata-rata) | 0,9033 |
| 7,0 | 0,9312 |

| Besaran | Manual | Source code | Selisih | Cocok |
|---|---|---|---|---|
| Tm−1,0/Tp untuk γ = 3,3 vs konstanta kode 0,90 | 0,9033 | 0,9000 | 3.3e-03 | ✓ |

Asumsi 0,90 cocok untuk γ = 3,3 (selisih < 0,5 %), tetapi berubah ±5 % untuk γ = 1–7. Laut yang tidak berbentuk JONSWAP γ = 3,3 (swell tua, laut bimodal) membuat Tp batas meleset; lihat DR-11.

## W09 · Interpolasi RBF Gaussian + suku linear

**Tujuan:** membuktikan sistem linear RBF dan nilai interpolasi di titik baru.  
**Lokasi kode:** [`hybrid.py` L93–134](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/hybrid.py#L93-L134)

Data sintetis berlabel: 4 kasus di ruang 1 PC, x = 0; 0,3; 0,6; 1,0 dengan Hs pantai (anggap hasil SWAN) = 0,40; 0,55; 0,95; 1,60 m; c = 0,35.

Manual: Φᵢⱼ = exp(−(xᵢ−xⱼ)²/(2c²)); sistem [[Φ, P],[Pᵀ, 0]]·[a; b] = [F; 0] dengan P = [1, x]; diselesaikan → a = [0,2913, -0,4580, 0,0733, 0,0934], b = [0,4075, 1,1180]. Nilai di x = 0,45: f = 0,7142 m.

| Besaran | Manual | Source code | Selisih | Cocok |
|---|---|---|---|---|
| koefisien a | [0,2913, -0,4580, 0,0733, 0,0934] | [0,2913, -0,4580, 0,0733, 0,0934] | 1.1e-15 | ✓ |
| koefisien b | [0,4075, 1,1180] | [0,4075, 1,1180] | 2.2e-16 | ✓ |
| f(0,45) (m) | 0,7142 | 0,7142 | 1.2e-15 | ✓ |
| f di pusat = data (interpolasi) | [0,4000, 0,5500, 0,9500, 1,6000] | [0,4000, 0,5500, 0,9500, 1,6000] | 1.3e-15 | ✓ |

## W10 · Galat leave-one-out: rumus Rippa vs fitting ulang

**Tujuan:** memeriksa apakah rumus Rippa (e_k = c_k / (A⁻¹)_kk) tetap eksak untuk sistem RBF yang diperbesar dengan suku polinomial, dengan membandingkannya terhadap fitting ulang tanpa kasus k.  
**Lokasi kode:** [`hybrid.py` L124–126](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/hybrid.py#L124-L126)

Data sintetis berlabel: 5 kasus x = 0; 0,2; 0,45; 0,7; 1,0 dengan Hs = 0,40; 0,52; 0,80; 1,10; 1,60 m; c = 0,25.

Manual: untuk tiap k, kasus k dibuang, RBF dibangun dari 4 kasus lain, lalu ditanya nilai di x_k → galat e_k = F_k − prediksi.

| Besaran | Manual | Source code | Selisih | Cocok |
|---|---|---|---|---|
| e_k fitting ulang (m) | [0,1552, -0,0752, 0,0542, -0,0890, 0,2331] | [0,1552, -0,0752, 0,0542, -0,0890, 0,2331] | 9.4e-16 | ✓ |
| RMSE LOO (m) | 0,1378 | 0,1378 | 2.8e-16 | ✓ |

Hasil: rumus Rippa memberi galat leave-one-out yang SAMA PERSIS dengan fitting ulang, juga untuk sistem dengan suku linear. Tanda e_k: Rippa memberi F_k − prediksi; kode hanya memakai kuadratnya.

## W11 · Rekonstruksi arah dari komponen cos/sin

**Tujuan:** membuktikan atan2 pada komponen hasil interpolasi.  
**Lokasi kode:** [`pipeline.py` L461](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L461)

Data sintetis: dua kasus arah 350° dan 10° dengan bobot sama. Rata-rata angka biasa = 180° (salah); lewat komponen: cos̄ = 0,9848, sin̄ = 0 → 0°.

| Besaran | Manual | Source code | Selisih | Cocok |
|---|---|---|---|---|
| arah rata-rata (°) | 0,0000 | 0,0000 | 0.0e+00 | ✓ |

## W12 · Kuantil peta dari histogram 0,02 m × 250 kelas

**Tujuan:** membandingkan kuantil histogram dengan kuantil eksak dan menunjukkan batas atas.  
**Lokasi kode:** [`pipeline.py` L556–596](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L556-L596)

Data sintetis berlabel: 990 nilai Hs merata 0,1–2,0 m dan 10 nilai 5,5–7,0 m (1 % ekor di atas 5 m).

Manual: kelas = min(floor(Hs/0,02); 249); Q(p) = (indeks kelas pertama dengan CDF ≥ p + 0,5)·0,02.

| Besaran | Manual | Source code | Selisih | Cocok |
|---|---|---|---|---|
| P50 histogram vs eksak (m) | 1,0596 | 1,0500 | 9.6e-03 | ✓ |
| P99,5 histogram vs eksak (m) | 6,1675 | 4,9900 | 1.2e+00 | ✗ |

P50 cocok dalam resolusi kelas 0,02 m. P99,5 eksak = 6,17 m tetapi histogram memberi 4,99 m karena semua nilai ≥ 4,98 m masuk kelas terakhir → **kuantil atas terpotong** (batasan #29). Status ✗ di baris ini adalah perilaku kode yang memang demikian, bukan galat perhitungan.

## W13 · Metrik validasi

**Tujuan:** membuktikan rumus bias, RMSE, MAE, r, SI, Willmott d, slope₀.  
**Lokasi kode:** [`valstats.py` L18–36](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/valstats.py#L18-L36)

Data sintetis berlabel: observasi o = 1, 2, 3, 4 m; model m = 1,1; 1,9; 3,3; 3,8 m. Galat d = m − o = 0,1; −0,1; 0,3; −0,2.

| Besaran | Manual | Source code | Selisih | Cocok |
|---|---|---|---|---|
| bias | 0,0250 | 0,0250 | 0.0e+00 | ✓ |
| rmse | 0,1936 | 0,1936 | 0.0e+00 | ✓ |
| mae | 0,1750 | 0,1750 | 0.0e+00 | ✓ |
| r | 0,9854 | 0,9854 | 0.0e+00 | ✓ |
| si | 0,0768 | 0,0768 | 0.0e+00 | ✓ |
| willmott_d | 0,9922 | 0,9922 | 0.0e+00 | ✓ |
| slope0 | 1,0000 | 1,0000 | 0.0e+00 | ✓ |

## W14 · Dua definisi scatter index di kode

**Tujuan:** menunjukkan bahwa validasi silang titik dan validasi satelit memakai rumus SI yang berbeda.  
**Lokasi kode:** [`pipeline.py` L479](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L479) vs [`valstats.py` L31](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/valstats.py#L31)

Pada data W13: validasi silang memakai SI = RMSE / ō; valstats memakai SI = sd(m − o) / ō (tanpa bias).

| Besaran | Manual | Source code | Selisih | Cocok |
|---|---|---|---|---|
| SI validasi silang vs SI valstats | 0,0775 | 0,0768 | 6.5e-04 | ✗ |

SI_cv = 0,0775 dan SI_valstats = 0,0768 berbeda. Keduanya ada di literatur, tetapi angka SI dari dua bagian laporan tidak bisa dibandingkan langsung (temuan T-03). Status ✗ menandai inkonsistensi definisi, bukan galat hitung.

## W15 · Ukuran sampel efektif untuk uji bias

**Tujuan:** membuktikan n_eff = n(1 − ρ₁)/(1 + ρ₁).  
**Lokasi kode:** [`valstats.py` L39–45](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/valstats.py#L39-L45)

Data sintetis: 8 galat berurutan [0,10, 0,15, 0,12, 0,20, 0,18, 0,25, 0,22, 0,30]. ρ₁ (autokorelasi lag-1) = 0,5837 → n_eff = 8(1−ρ₁)/(1+ρ₁).

| Besaran | Manual | Source code | Selisih | Cocok |
|---|---|---|---|---|
| n_eff | 2,1027 | 2,1027 | 0.0e+00 | ✓ |

## W16 · Grid SWAN dari bbox

**Tujuan:** membuktikan jumlah titik dan jarak grid.  
**Lokasi kode:** [`swan_io.py` L55–61](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/swan_io.py#L55-L61)

Data: bbox Selat Singapura [103,4; 0,95; 104,75; 1,55], Δx = 1000 m (contoh TECHSPEC).

| Besaran | Manual | Source code | Selisih | Cocok |
|---|---|---|---|---|
| nx | 151 | 151 | 0.0e+00 | ✓ |
| ny | 68 | 68 | 0.0e+00 | ✓ |
| Δlon (°) | 0,0090 | 0,0090 | 0.0e+00 | ✓ |
| Δlat (°) | 0,0090 | 0,0090 | 0.0e+00 | ✓ |

