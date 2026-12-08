# METHODOLOGICAL_DECISION_REGISTER

Dihasilkan dari `audit/register.py`. Kode yang dirujuk: tag `v0.1-exploratory-prototype` repo ksatriadipo/hybrid-wave.

**Human approval gate.** Kolom *Status* hanya diubah oleh Principal Investigator (PI). Semua keputusan dimulai dari **PENDING REVIEW**, termasuk yang berasal dari PI, sampai PI mengonfirmasi secara formal. Kolom *Usulan AI* tidak mengikat. Keputusan AI **tidak** dianggap metode yang disetujui.

Kategori asal: **C13** = Metode asli Camus et al. (2013) · **LIT** = Diadopsi dari literatur lain · **PI** = Keputusan eksplisit PI · **AI** = Keputusan independen AI · **UNJ** = Belum memiliki justifikasi ilmiah memadai.

## Ringkasan

47 keputusan. Metode asli Camus et al. (2013): 11, Keputusan eksplisit PI: 6, Keputusan independen AI: 37, Belum memiliki justifikasi ilmiah memadai: 15, Diadopsi dari literatur lain: 6.
Status: APPROVED 2, PENDING REVIEW 43, REQUIRES EXPERIMENT 2.

## Antrian tinjauan PI

| Antrian | ID | Keputusan | Status | Catatan PI |
|---|---|---|---|---|
| 1 | DR-11 | Data kalibrasi: altimeter IMOS (Ribal & Young 2019) | **REQUIRES EXPERIMENT** | PI 2026-12-08: "ini akan kita uji dengan pendekatan baru kita yaitu pakai buoy dan validasi silang satellite" → F1b (buoy KMA) + F1d (validasi silang antar misi). |
| 1 | DR-41 | Validasi satelit: segmen 5 titik 1 Hz, ≥ 5 km dari pantai, sel ≤ 1,5 km | **REQUIRES EXPERIMENT** | PI 2026-12-08: "ini akan kita uji dengan pendekatan baru kita yaitu pakai buoy dan validasi silang satellite" → F1b (buoy KMA) + F1d (validasi silang antar misi). |
| 2 | DR-33 | Kasus valid = berkas keluaran ada; run gagal bila valid < max(20; 0,8·M) | **PENDING REVIEW** | PI 2026-12-08: menunggu antrian 1 selesai, lalu dikerjakan berurutan (antrian 2 → 3 → 4 → 5). |
| 3 | DR-13 | Bentuk koreksi: pemetaan kuantil linear P1–P99 (a·x + b) | **PENDING REVIEW** | PI 2026-12-08: menunggu antrian 1 selesai, lalu dikerjakan berurutan (antrian 2 → 3 → 4 → 5). |
| 3 | DR-14 | Ketergantungan arah: 4 sektor 90° tetap, min 40 sampel, fallback global, butuh ≥ 3 sektor valid | **PENDING REVIEW** | PI 2026-12-08: menunggu antrian 1 selesai, lalu dikerjakan berurutan (antrian 2 → 3 → 4 → 5). |
| 4 | DR-27 | Syarat batas parametrik JONSWAP seragam per sisi | **PENDING REVIEW** | PI 2026-12-08: menunggu antrian 1 selesai, lalu dikerjakan berurutan (antrian 2 → 3 → 4 → 5). |
| 4 | DR-29 | Sebaran arah batas 25° | **PENDING REVIEW** | PI 2026-12-08: menunggu antrian 1 selesai, lalu dikerjakan berurutan (antrian 2 → 3 → 4 → 5). |
| 5 | DR-24 | Jumlah kasus M = 200 (UI) — default kode 500 | **PENDING REVIEW** | PI 2026-12-08: menunggu antrian 1 selesai, lalu dikerjakan berurutan (antrian 2 → 3 → 4 → 5). |

## K1 · Input & grid

| ID | Keputusan | Nilai | Asal | Bukti klasifikasi | Kode | Status | Catatan PI | Usulan AI | Eksperimen |
|---|---|---|---|---|---|---|---|---|---|
| DR-01 | Pendekatan downscaling hibrida MDA + SWAN + RBF | Kerangka Camus dkk. (2011b, 2013) | C13, PI | PI: “pakai yang metode MDA… buatkan casenya 30 tahun” (27 Okt 2026); Camus 2013 dibaca penuh. | [pipeline.py L1–11](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L1-L11) | **PENDING REVIEW** | — | APPROVED oleh PI bila setuju (sudah keputusan PI) | — |
| DR-02 | Sumber forcing gelombang: deret titik ERA5 (CDS timeseries) | swh, mwd, mwp per jam | AI | Camus 2013 memakai reanalisis GOW (WW3) terkalibrasi + spektrum berarah di batas. Pilihan ERA5 dari AI karena tersedia global. | [pipeline.py L38–39](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L38-L39) | **PENDING REVIEW** | — | REVISE: catat versi; uji alternatif (WAVERYS/regional) | banding ERA5 vs hindcast regional di Laut Kuning |
| DR-03 | Satu titik ERA5 per sisi laut, digeser keluar 0,25° s.d. 5 kali | seragam sepanjang sisi | AI, UNJ | Camus 2013 memakai node tiap 0,5° sepanjang batas (n1 = 9) sehingga variasi spasial batas terwakili. Penyederhanaan oleh AI. | [pipeline.py L110–128](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L110-L128) | **PENDING REVIEW** | — | REQUIRES EXPERIMENT | banding 1 vs 2–3 titik per sisi terhadap buoy |
| DR-04 | Angin seragam dari satu titik ERA5 dekat pusat domain | u10, v10 satu titik | AI, UNJ | Camus 2013 memakai 4 node angin NCEP. Penyederhanaan oleh AI. | [pipeline.py L302–306](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L302-L306) | **PENDING REVIEW** | — | REQUIRES EXPERIMENT | beberapa titik angin / EOF medan angin |
| DR-05 | Muka air pasut FES2022 sebagai variabel seleksi dan SET LEVEL SWAN | wl per jam | AI | Tidak ada di Camus 2013 (variabel hanya Hs, Tm, θ, W10). Ditambahkan AI; relevan untuk perairan berpasut besar. | [pipeline.py L254–258](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L254-L258) | **PENDING REVIEW** | — | PENDING REVIEW (masuk akal untuk Laut Kuning) | sensitivitas Hs dekat pantai terhadap wl |
| DR-06 | Batimetri gabungan GEBCO → BATNAS → user, transisi linear 1 km | resolusi 6″, blend 1000 m | PI, AI | PI meminta batimetri user dan GEBCO untuk area di luar BATNAS (12 Okt 2026); lebar transisi 1 km dari AI. | [data/bathy.py L230–290](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/data/bathy.py#L230-L290) | **PENDING REVIEW** | — | PENDING REVIEW | — |
| DR-07 | Garis pantai otomatis BIG / klasifikasi citra Esri (QDA) | auto | AI | Fitur platform dari AI; di luar Indonesia (Korea) memakai klasifikasi citra. | [data/coastline.py L145–258](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/data/coastline.py#L145-L258) | **PENDING REVIEW** | — | REVISE untuk Laut Kuning (dataran pasang surut luas) | cek garis pantai vs citra di domain terpilih |
| DR-08 | Grid SWAN 1 km; sisi terbuka bila ≥ 30 % sel tepi > 5 m | dx 1000 m | AI, UNJ | Camus 2013: 0,01° × 0,008° (±1 km) + grid bersarang 0,005°. Ambang 30 %/5 m dari AI. | [swan_io.py L55–76](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/swan_io.py#L55-L76) | **PENDING REVIEW** | — | PENDING REVIEW | sensitivitas resolusi 1 km vs 500 m |
| DR-09 | Periode studi 30 tahun (minimum 1 tahun) | 1995–2024 | PI | PI: “buatkan casenya 30 tahun” (27 Okt 2026). Minimum 365 hari dari AI. | [config.py L40–41](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/config.py#L40-L41) | **PENDING REVIEW** | — | APPROVED oleh PI bila setuju | — |

## K2 · Kalibrasi ERA5–altimeter

| ID | Keputusan | Nilai | Asal | Bukti klasifikasi | Kode | Status | Catatan PI | Usulan AI | Eksperimen |
|---|---|---|---|---|---|---|---|---|---|
| DR-10 | Kalibrasi forcing sebelum seleksi kasus | calibrate → select | C13, PI | Camus 2013 Fig. 1 & §4: kalibrasi reanalisis sebelum seleksi. PI: “Boleh” setelah usulan AI (28 Okt 2026, persetujuan umum tanpa detail). | [pipeline.py L687–694](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L687-L694) | **PENDING REVIEW** | — | PENDING REVIEW (urutan didukung C13) | — |
| DR-11 | Data kalibrasi: altimeter IMOS (Ribal & Young 2019) | Hs Ku/Ka terkalibrasi, QC 1–2 | LIT, AI | Lodise dkk. 2024 memakai IMOS QC 1–2 (dibaca penuh). Camus 2013 memakai satelit (via Mínguez 2011a). | [data/imos.py L96–130](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/data/imos.py#L96-L130) | **REQUIRES EXPERIMENT** | PI 2026-12-08: "ini akan kita uji dengan pendekatan baru kita yaitu pakai buoy dan validasi silang satellite" → F1b (buoy KMA) + F1d (validasi silang antar misi). | PENDING REVIEW | — |
| DR-12 | Kolokasi: per lintasan, R = 50 km (Hs) / 25 km (U10), ±0,5 jam, ≥ 5 titik, bobot linear, ≥ 20 km dari pantai | lihat judul | LIT, AI, UNJ | Campos 2022 (dibaca penuh): 25 km, 0,5 jam, bobot GAUSSIAN di titik grid. Camus 2013: radius 1,5°. Radius 50 km, bobot linear, 20 km pantai = pilihan AI. | [calib.py L26–51](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/calib.py#L26-L51); [pipeline.py L193–198](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L193-L198) | **PENDING REVIEW** | — | REQUIRES EXPERIMENT | sensitivitas R (25/50/100 km) dan bobot (linear/Gaussian) |
| DR-13 | Bentuk koreksi: pemetaan kuantil linear P1–P99 (a·x + b) | QM linear | LIT, AI | Campos 2022 (dibaca penuh): QM linear untuk ANGIN ERA5. Penerapan ke Hs = perluasan AI. Camus 2013/Mínguez 2011: bentuk pangkat a(θ)·Hs^b(θ). | [calib.py L54–60](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/calib.py#L54-L60) | **PENDING REVIEW** | PI 2026-12-08: menunggu antrian 1 selesai, lalu dikerjakan berurutan (antrian 2 → 3 → 4 → 5). | REQUIRES EXPERIMENT | banding QM linear vs bentuk pangkat Mínguez di Laut Kuning |
| DR-14 | Ketergantungan arah: 4 sektor 90° tetap, min 40 sampel, fallback global, butuh ≥ 3 sektor valid | U/T/S/B | AI, UNJ | Camus 2013/Mínguez 2011: parameter kontinu terhadap arah. Breivik dkk. 2009 (dikutip C13) memakai 4 sektor untuk regresi downscaling, bukan kalibrasi. Ambang 40 & 3 dari AI. | [calib.py L68–99](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/calib.py#L68-L99); [pipeline.py L205–207](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L205-L207) | **PENDING REVIEW** | PI 2026-12-08: menunggu antrian 1 selesai, lalu dikerjakan berurutan (antrian 2 → 3 → 4 → 5). | REQUIRES EXPERIMENT | banding sektor tetap vs kontinu (spline) |
| DR-15 | Kalibrasi angin: QM global, pasangan dari titik batas, diterapkan di titik angin | global | AI, UNJ | Tidak ada di Camus 2013. Campos 2022 mengkalibrasi titik demi titik. | [pipeline.py L214–245](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L214-L245) | **PENDING REVIEW** | — | REVISE: kolokasi di titik angin | — |
| DR-16 | Uji silang kalibrasi tahun genap → ganjil | split tahun | AI | Desain AI; tidak dari literatur yang dibaca. | [pipeline.py L201–204](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L201-L204) | **PENDING REVIEW** | — | PENDING REVIEW | — |
| DR-17 | Ambang jumlah pasangan: 100 (dengan filter pantai), 60 minimum | 60 / 100 | AI, UNJ | Pilihan AI tanpa rujukan. | [pipeline.py L194–198](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L194-L198) | **PENDING REVIEW** | — | REQUIRES EXPERIMENT | stabilitas a, b vs jumlah pasangan (bootstrap) |
| DR-18 | Hs < 1 m ikut dalam kalibrasi | semua Hs > 0 | AI, UNJ | Lodise 2024 (dibaca penuh) membuang Hs < 1 m karena derau altimeter. Kode tetap memakainya. | [data/imos.py L105](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/data/imos.py#L105) | **PENDING REVIEW** | — | REVISE | banding kalibrasi dengan/tanpa Hs < 1 m |

## K3 · Matriks fitur & PCA

| ID | Keputusan | Nilai | Asal | Bukti klasifikasi | Kode | Status | Catatan PI | Usulan AI | Eksperimen |
|---|---|---|---|---|---|---|---|---|---|
| DR-19 | Vektor fitur: per sisi (Hs, Tm, cos θ, sin θ) + u10, v10 + wl | 19 variabel (4 sisi) | C13, AI | Camus 2013: Hs, Tm, θx, θy per node + W10x, W10y. Penambahan wl dari AI. | [pipeline.py L262–273](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L262-L273) | **PENDING REVIEW** | — | PENDING REVIEW | — |
| DR-20 | Standardisasi z-score per kolom | ddof 0 | C13 | Camus 2013 §5. | [hybrid.py L40–42](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/hybrid.py#L40-L42) | **PENDING REVIEW** | — | PENDING REVIEW | — |
| DR-21 | Jumlah PC: ≥ 99 % varians | 99 % | C13, AI | Camus 2013 memilih d dari kurva galat rekonstruksi per variabel dan berakhir di 99,0 %; kode memakai ambang varians tetap tanpa cek galat rekonstruksi. | [hybrid.py L44–46](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/hybrid.py#L44-L46) | **PENDING REVIEW** | — | REVISE: laporkan galat rekonstruksi per variabel | kurva galat rekonstruksi vs d |
| DR-22 | Normalisasi min–max PC ke 0–1, dipakai untuk MDA dan RBF | 0–1 per PC | C13, AI | Camus 2013 §7: normalisasi 0–1 untuk RBF. Untuk MDA tidak dinyatakan eksplisit. Efek: semua PC berbobot setara. | [hybrid.py L48–50](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/hybrid.py#L48-L50) | **PENDING REVIEW** | — | REQUIRES EXPERIMENT | MDA di PC ternormalisasi vs PC berskala varians |

## K4 · Seleksi MDA & kasus uji

| ID | Keputusan | Nilai | Asal | Bukti klasifikasi | Kode | Status | Catatan PI | Usulan AI | Eksperimen |
|---|---|---|---|---|---|---|---|---|---|
| DR-23 | MDA max-min; kasus pertama = jam dengan Hs batas terbesar | Polinsky max-min | C13 | Camus 2013 §5 (dibaca penuh): sama. | [hybrid.py L54–66](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/hybrid.py#L54-L66) | **PENDING REVIEW** | — | PENDING REVIEW | — |
| DR-24 | Jumlah kasus M = 200 (UI) — default kode 500 | 200 | AI, UNJ | Camus 2013 memakai M = 500; Camus 2011b: galat kecil pada M ≈ 100. Klaim “akurasi jenuh ±200” di config.py belum didukung uji yang terdokumentasi. | [config.py L21–22](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/config.py#L21-L22) | **PENDING REVIEW** | PI 2026-12-08: menunggu antrian 1 selesai, lalu dikerjakan berurutan (antrian 2 → 3 → 4 → 5). | REQUIRES EXPERIMENT | kurva galat vs M (50–500) di domain Laut Kuning |
| DR-25 | Kasus uji K = 50, seperlima dari 1 % Hs tertinggi, seed 42 | 50 | AI | Desain AI. Camus 2013 memvalidasi dengan buoy, bukan kasus uji. | [pipeline.py L282–286](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L282-L286) | **PENDING REVIEW** | — | PENDING REVIEW | — |

## K5 · Propagasi SWAN stasioner

| ID | Keputusan | Nilai | Asal | Bukti klasifikasi | Kode | Status | Catatan PI | Usulan AI | Eksperimen |
|---|---|---|---|---|---|---|---|---|---|
| DR-26 | SWAN mode stasioner, tiap kasus independen | COMPUTE STAT | C13 | Camus 2013 §2: stasioner, domain ±50 km searah propagasi utama. | [swan_io.py L185](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/swan_io.py#L185) | **PENDING REVIEW** | — | PENDING REVIEW (cek ukuran domain) | — |
| DR-27 | Syarat batas parametrik JONSWAP seragam per sisi | BOUNDSPEC PAR | AI, UNJ | Camus 2013 §6: spektrum berarah dari GOW tiap 0,1° di batas. Penyederhanaan AI karena ERA5 titik tidak memberi spektrum. | [swan_io.py L154–162](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/swan_io.py#L154-L162) | **PENDING REVIEW** | PI 2026-12-08: menunggu antrian 1 selesai, lalu dikerjakan berurutan (antrian 2 → 3 → 4 → 5). | REQUIRES EXPERIMENT | batas spektral (partisi ERA5) vs parametrik |
| DR-28 | Tp = Tm−1,0 / 0,90 | 0,90 | AI | Diturunkan AI dari bentuk JONSWAP γ = 3,3; W08 membuktikan 0,903 untuk γ = 3,3, 0,857 untuk γ = 1. | [pipeline.py L40](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L40) | **PENDING REVIEW** | — | REQUIRES EXPERIMENT | validasi Tp terhadap buoy KMA |
| DR-29 | Sebaran arah batas 25° | σθ = 25° | AI, UNJ | Pilihan AI tanpa rujukan. | [pipeline.py L77](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L77) | **PENDING REVIEW** | PI 2026-12-08: menunggu antrian 1 selesai, lalu dikerjakan berurutan (antrian 2 → 3 → 4 → 5). | REQUIRES EXPERIMENT | sensitivitas 15/25/35° |
| DR-30 | Batas bawah Hs 0,05 m dan Tp 1,5 s | 0,05 / 1,5 | AI | Stabilitas numerik; pilihan AI. | [pipeline.py L41](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L41); [pipeline.py L371](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L371) | **PENDING REVIEW** | — | PENDING REVIEW | — |
| DR-31 | Fisika SWAN: GEN3 Westhuysen, triad, Battjes–Janssen α 1 γ 0,73, gesekan JONSWAP 0,038 | lihat judul | LIT, AI | Parameter standar SWAN; 0,038 sesuai Zijlema dkk. 2012 (metadata Crossref, naskah belum dibaca). Pemilihan set oleh AI. | [swan_io.py L163–170](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/swan_io.py#L163-L170) | **PENDING REVIEW** | — | PENDING REVIEW | sensitivitas γ pecah (Salmon 2015) dan gesekan |
| DR-32 | Resolusi spektral 36 arah × 30 frekuensi (0,03–1 Hz) | 10° | AI | Pilihan AI umum. | [swan_io.py L141](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/swan_io.py#L141) | **PENDING REVIEW** | — | PENDING REVIEW | — |
| DR-33 | Kasus valid = berkas keluaran ada; run gagal bila valid < max(20; 0,8·M) | 0,8 | AI, UNJ | Tidak ada cek konvergensi; NaN Hs diganti 0 (pipeline.py L436) sehingga kasus bermasalah tetap “valid”. Lihat T-05. | [pipeline.py L426–441](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L426-L441) | **PENDING REVIEW** | PI 2026-12-08: menunggu antrian 1 selesai, lalu dikerjakan berurutan (antrian 2 → 3 → 4 → 5). | REVISE | cek konvergensi dari PRINT |

## K6 · Rekonstruksi RBF titik

| ID | Keputusan | Nilai | Asal | Bukti klasifikasi | Kode | Status | Catatan PI | Usulan AI | Eksperimen |
|---|---|---|---|---|---|---|---|---|---|
| DR-34 | RBF Gaussian + suku linear | φ = exp(−r²/2c²) | C13 | Camus 2013 pers. (4)–(6) (dibaca penuh). | [hybrid.py L93–100](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/hybrid.py#L93-L100) | **PENDING REVIEW** | — | PENDING REVIEW | — |
| DR-35 | Parameter bentuk c: Rippa LOO per keluaran, 28 kandidat log 10^−0,5…10^1,3 × median jarak tetangga; lewati bila max|A⁻¹| > 10¹² | lihat judul | C13, AI | Camus 2013: c optimal dengan Rippa. Grid kandidat & ambang singular dari AI. W10: rumus Rippa eksak untuk sistem diperbesar. | [hybrid.py L103–134](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/hybrid.py#L103-L134) | **PENDING REVIEW** | — | PENDING REVIEW | sensitivitas rentang grid c |
| DR-36 | Variabel yang diinterpolasi: Hs, Tps, cos θ, sin θ | 4 keluaran | C13 | Camus 2013 pers. (7)–(10): Hs, Tp, θx, θy. | [pipeline.py L426–441](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L426-L441) | **PENDING REVIEW** | — | PENDING REVIEW | — |
| DR-37 | Kasus tenang (Hs < 0,01 m) diisi median Tp/arah | median | AI | Stabilitas RBF; pilihan AI. | [pipeline.py L449–455](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L449-L455) | **PENDING REVIEW** | — | PENDING REVIEW | — |

## K7 · RBF 2D, koefisien transfer & statistik

| ID | Keputusan | Nilai | Asal | Bukti klasifikasi | Kode | Status | Catatan PI | Usulan AI | Eksperimen |
|---|---|---|---|---|---|---|---|---|---|
| DR-38 | Peta 2D: satu c bersama (median Rippa Hs dari 120 sel acak) untuk semua sel & variabel | c̄ | AI, UNJ | Efisiensi komputasi; berbeda dari titik (c per variabel) → T-04. | [pipeline.py L537–546](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L537-L546) | **PENDING REVIEW** | — | REQUIRES EXPERIMENT | galat peta dengan c bersama vs c per sel di sampel sel |
| DR-39 | Statistik streaming: histogram 0,02 m × 250 kelas; arah rata-rata berbobot Hs | 0,02 × 250 | AI | Pilihan AI; W12 menunjukkan kuantil atas terpotong di 4,98 m. | [pipeline.py L556–603](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L556-L603) | **PENDING REVIEW** | — | REVISE | — |

## K8 · Validasi

| ID | Keputusan | Nilai | Asal | Bukti klasifikasi | Kode | Status | Catatan PI | Usulan AI | Eksperimen |
|---|---|---|---|---|---|---|---|---|---|
| DR-40 | Validasi silang RBF vs SWAN langsung pada kasus uji | 50 kasus | AI | Camus 2011b membandingkan dengan SWAN penuh 8.784 jam (abstrak); kasus uji acak adalah desain AI. | [pipeline.py L465–483](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L465-L483) | **PENDING REVIEW** | — | PENDING REVIEW | — |
| DR-41 | Validasi satelit: segmen 5 titik 1 Hz, ≥ 5 km dari pantai, sel ≤ 1,5 km | 5 titik | AI, UNJ | Docstring menyebut “standar Campos/Lodise”, tetapi kedua naskah (dibaca penuh) tidak memuat segmen 5 titik → atribusi keliru (T-02). | [altval.py L73–92](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/altval.py#L73-L92) | **REQUIRES EXPERIMENT** | PI 2026-12-08: "ini akan kita uji dengan pendekatan baru kita yaitu pakai buoy dan validasi silang satellite" → F1b (buoy KMA) + F1d (validasi silang antar misi). | REVISE (atribusi) + REQUIRES EXPERIMENT | sensitivitas panjang segmen 1/3/5/10 |
| DR-42 | Set metrik & uji: bias, RMSE, MAE, r, SI, Willmott d, slope₀, uji-t (n_eff), KS, bootstrap | lihat judul | LIT, AI | Willmott 1981; metrik standar. Bootstrap dipanggil dengan blok 1 (iid) walau docstring menyebut blok (T-10). | [valstats.py L18–93](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/valstats.py#L18-L93) | **PENDING REVIEW** | — | PENDING REVIEW | — |
| DR-43 | Subgrup Hs ≥ 1 m dilaporkan sebagai metrik utama | ≥ 1 m | LIT, AI | Lodise 2024 membuang Hs < 1 m (derau). Menjadikannya metrik utama adalah pilihan AI. | [report.py L33–36](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/report.py#L33-L36) | **PENDING REVIEW** | — | PENDING REVIEW | — |

## K9 · Lokasi & desain studi

| ID | Keputusan | Nilai | Asal | Bukti klasifikasi | Kode | Status | Catatan PI | Usulan AI | Eksperimen |
|---|---|---|---|---|---|---|---|---|---|
| DR-44 | Lokasi studi: Laut Kuning, pantai barat Korea | buoy KMA | PI | PI: “penelitian kita sekarang pindah aja ke Laut Kuning” (8 Des 2026). | — | **PENDING REVIEW** | — | APPROVED oleh PI bila setuju | — |
| DR-45 | Kandidat domain A (Teluk Gyeonggi) dan C (barat daya) | riset/lokasi.json | AI | Usulan AI dari peta S1-01. | — | **APPROVED** | PI 2026-12-08: "A dan C oke, gue setuju, karena itu memperkuat penelitiannya untuk melihat independensi nya" → A = domain pengembangan, C = domain uji independen (rantai dari A dipakai tanpa disetel ulang). | PENDING REVIEW — PI memilih | cek ukuran domain vs asumsi stasioner |
| DR-46 | Kriteria pemilihan domain (≥ 2 buoy di dalam, ≥ 1 di luar, ≤ ±100 km) | kartu S1 | AI, UNJ | Usulan AI. | — | **APPROVED** | PI 2026-12-08 menyetujui kriteria yang direvisi: ≥ 2 buoy di dalam domain berlaku untuk A (domain pengembangan); C sebagai domain uji cukup 1 buoy di dalam (2200102) + 2 di tepi barat (2200298, 2200297); ≤ ±100 km untuk keduanya. | PENDING REVIEW | — |
| DR-47 | Lokasi uji awal Selat Singapura | 1995–2024 | PI | PI mengusulkan kasus Selat Singapura (27 Okt 2026). | — | **PENDING REVIEW** | — | (riwayat) | — |

