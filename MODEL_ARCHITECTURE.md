# MODEL_ARCHITECTURE — dekomposisi metodologis Hybrid Wave Model

Dokumen Research Phase 0. Objek audit: tag **`v0.1-exploratory-prototype`** (commit `0043330`) repo
[ksatriadipo/hybrid-wave](https://github.com/ksatriadipo/hybrid-wave/tree/v0.1-exploratory-prototype). Salinan algoritma di `backend/`
platform diperiksa identik (beda hanya impor dan pemanggilan Docker). Status model: **prototipe eksploratif**. Tidak ada metode, parameter,
atau hasil yang diubah dalam audit ini.

Cara membaca: setiap tahap memuat tujuan ilmiah, dasar teori, input/output bersatuan, rujukan ke persamaan di
[MATHEMATICAL_FOUNDATION.md](MATHEMATICAL_FOUNDATION.md), algoritma numerik, lokasi kode, asumsi, sumber kesalahan, dan referensi.
Nomor **DR-xx** merujuk ke [METHODOLOGICAL_DECISION_REGISTER.md](METHODOLOGICAL_DECISION_REGISTER.md), **T-xx** ke temuan di
[METHODOLOGY_AUDIT.md](METHODOLOGY_AUDIT.md), dan **Wxx** ke [WORKED_CALCULATIONS.md](WORKED_CALCULATIONS.md).

Singkatan kode: `P` = `swan_hybrid/pipeline.py`, `H` = `hybrid.py`, `C` = `calib.py`, `V` = `valstats.py`, `A` = `altval.py`, `S` = `swan_io.py`.
Tautan berikut menunjuk baris pada tag yang diaudit.

```mermaid
flowchart LR
  A[/"ERA5 titik per sisi<br>FES2022 · batimetri · garis pantai"/] --> B["K1 Grid & sisi laut"]
  B --> C{"Kalibrasi?"}
  C -->|ya| D["K2 Kalibrasi QM<br>vs altimeter IMOS"]
  C -->|tidak| E
  D --> E["K3 Fitur → z-score → PCA → 0–1"]
  E --> F["K4 MDA (M kasus) + K kasus uji"]
  F --> G["K5 Syarat batas + SWAN stasioner"]
  G --> H["K6 RBF titik"]
  G --> I["K7 RBF 2D + statistik"]
  H --> J["K8 Validasi silang + satelit"]
  I --> J
  J --> K[/"Deret per jam · peta · laporan"/]
```

---

## K1 · Input, domain, dan grid

| Aspek | Uraian |
|---|---|
| Tujuan ilmiah | Menyediakan forcing laut lepas per jam, kedalaman, dan batas darat agar perambatan gelombang ke pantai bisa disimulasikan. |
| Dasar teori & fenomena | Gelombang laut lepas (*offshore wave climate*) masuk dari sisi domain yang terbuka; transformasi di perairan dangkal (refraksi, *shoaling*, gesekan dasar, pecah) bergantung pada batimetri. Pasut mengubah kedalaman efektif. |
| Input (satuan) | ERA5 *single-level timeseries*: `swh` Hs (m), `mwp` Tm−1,0 (s), `mwd` θ (° nautika, arah datang), `u10`, `v10` (m/s); pasut FES2022b (m terhadap MSL); GEBCO 2024 / BATNAS / data user (m MSL); garis pantai BIG atau klasifikasi citra. |
| Output (satuan) | `bottom.dep` kedalaman (m, positif ke bawah), grid reguler sferis (°), tabel per jam `{sisi}_hs` (m), `{sisi}_tm` (s), `{sisi}_dir` (°), `u10`, `v10` (m/s), `wl` (m). |
| Persamaan | [MF-1 momen spektral](MATHEMATICAL_FOUNDATION.md#mf-1), [MF-2 pasut harmonik](MATHEMATICAL_FOUNDATION.md#mf-2), [MF-3 blending batimetri](MATHEMATICAL_FOUNDATION.md#mf-3), [MF-4 grid](MATHEMATICAL_FOUNDATION.md#mf-4). |
| Algoritma numerik | Interpolasi linear batimetri ke grid; transisi linear berbasis *Euclidean distance transform*; prediksi pasut pyTMD dengan koreksi nodal; titik ERA5 per sisi dari median sel tepi berkedalaman > 5 m, dibulatkan ke 0,25° dan digeser keluar 0,25° hingga 5 kali bila ERA5 kosong. |
| Implementasi | [P L110–128](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L110-L128) titik batas · [P L155–174](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L155-L174) forcing · [S L55–89](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/swan_io.py#L55-L89) grid & sisi · [fes.py L58–92](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/data/fes.py#L58-L92) · [bathy.py L230–290](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/data/bathy.py#L230-L290) |
| Asumsi | Satu titik ERA5 mewakili seluruh sisi (DR-03); angin seragam (DR-04); muka air = pasut astronomis saja (DR-05); `mwp` ERA5 = Tm−1,0 (T-15). |
| Sumber kesalahan | Resolusi ERA5 kasar di selat; titik batas bisa tergeser ±140 km; galat batimetri dan garis pantai otomatis (dataran pasang surut luas di Laut Kuning); versi data ERA5T berubah. |
| Referensi | Hersbach dkk. 2020 (ERA5); FES2022 (Lyard dkk.); GEBCO 2024. Camus 2013 memakai GOW + spektrum batas, bukan ERA5 titik (lihat DR-02). |

## K2 · Kalibrasi forcing ERA5 terhadap altimeter

| Aspek | Uraian |
|---|---|
| Tujuan ilmiah | Mengurangi bias sistematis reanalisis (umumnya Hs terlalu rendah di perairan semi-tertutup) sebelum kasus dipilih, agar seluruh rantai mewarisi forcing yang lebih realistis. |
| Dasar teori | *Bias correction* berbasis distribusi (*quantile mapping*): memetakan fungsi distribusi kumulatif model ke observasi. Altimeter radar mengukur Hs sepanjang lintasan satelit. |
| Input | Deret Hs (m), arah (°), kecepatan angin (m/s) ERA5 per titik batas; altimeter IMOS: `SWH_KU_CAL`/`SWH_KA_CAL` (m), `WSPD_CAL` (m/s), QC flag, jarak ke pantai (m), waktu. |
| Output | Parameter (a, b) per sektor arah untuk Hs tiap titik batas dan (a, b) global untuk U10; `kalibrasi.json` termasuk metrik uji silang. |
| Persamaan | [MF-5 kolokasi](MATHEMATICAL_FOUNDATION.md#mf-5), [MF-6 QM linear](MATHEMATICAL_FOUNDATION.md#mf-6), [MF-7 sektor & penerapan](MATHEMATICAL_FOUNDATION.md#mf-7), [MF-8 koreksi angin](MATHEMATICAL_FOUNDATION.md#mf-8). |
| Algoritma numerik | Pengelompokan lintasan (jeda > 60 s atau satelit berganti); rata-rata berbobot jarak per lintasan; pencocokan jam terdekat (≤ 30 menit); kuantil 1–99 %; kuadrat terkecil orde 1 (`np.polyfit`); sektor 4 × 90° dengan *fallback*; uji silang tahun genap → ganjil. |
| Implementasi | [C L19–99](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/calib.py#L19-L99) · [P L176–248](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L176-L248) |
| Verifikasi | W01–W04 ✓ |
| Asumsi | Hubungan model–observasi linear per sektor (DR-13, DR-14); bias stasioner sepanjang 30 tahun; bobot jarak linear dan radius 50 km (DR-12); Hs < 1 m ikut (DR-18); kalibrasi angin di titik batas berlaku di titik angin (DR-15). |
| Sumber kesalahan | Derau altimeter pada Hs kecil; kontaminasi darat < 20 km dari pantai; sedikit lintasan di sektor tertentu (fallback global, W03); korelasi rendah (QM hanya membetulkan distribusi, bukan waktu kejadian); sumber data sama dengan validasi (T-12). |
| Referensi | Campos dkk. 2022 (QM linear untuk angin, 25 km/0,5 jam, bobot Gaussian — dibaca penuh); Lodise dkk. 2024 (IMOS QC 1–2, buang Hs < 1 m — dibaca penuh); Mínguez dkk. 2011a lewat Camus 2013 (bentuk pangkat kontinu terhadap arah); Ribal & Young 2019 (data). |

## K3 · Matriks fitur, standardisasi, PCA

| Aspek | Uraian |
|---|---|
| Tujuan ilmiah | Mengubah kondisi laut lepas per jam menjadi vektor berdimensi rendah tanpa redundansi, sehingga jarak antar jam mencerminkan kemiripan kondisi. |
| Dasar teori | *Principal component analysis* (PCA / EOF): rotasi ortogonal ke arah varians maksimum; variabel sirkular diwakili (cos θ, sin θ). |
| Input | Tabel per jam terkalibrasi (satuan campuran: m, s, −, m/s, m). |
| Output | PC ternormalisasi 0–1 (tak bersatuan), N × d; EOF, rata-rata, simpangan baku, batas min–max. |
| Persamaan | [MF-9 fitur](MATHEMATICAL_FOUNDATION.md#mf-9), [MF-10 z-score & SVD](MATHEMATICAL_FOUNDATION.md#mf-10), [MF-11 normalisasi](MATHEMATICAL_FOUNDATION.md#mf-11). |
| Algoritma numerik | SVD ekonomis pada Z terpusat; d terkecil dengan fraksi varians kumulatif ≥ 0,99. |
| Implementasi | [P L262–273](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L262-L273) · [H L38–50](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/hybrid.py#L38-L50) |
| Verifikasi | W05 ✓ (SVD = eigen dekomposisi kovarians) |
| Asumsi | Hubungan antar variabel cukup diwakili kombinasi linear; normalisasi min–max memberi bobot setara ke semua PC (DR-22, T-07). |
| Sumber kesalahan | Kriteria 99 % varians tidak menjamin galat rekonstruksi kecil untuk setiap variabel (Camus 2013 memakai kurva galat rekonstruksi, DR-21); PC ber-varians kecil ikut menentukan jarak. |
| Referensi | Camus 2013 §5 (dibaca penuh). |

## K4 · Seleksi kasus MDA dan kasus uji

| Aspek | Uraian |
|---|---|
| Tujuan ilmiah | Memilih M jam yang menutup seluruh ruang kondisi (termasuk ekstrem) agar interpolasi RBF bekerja di dalam, bukan di luar, sebaran data. |
| Dasar teori | *Maximum dissimilarity algorithm* (Kennard & Stone 1969; varian max-min efisien Polinsky dkk. 1996). |
| Input | PC ternormalisasi (N × d); Hs batas maksimum per jam (m). |
| Output | Indeks M kasus MDA dan K kasus uji. |
| Persamaan | [MF-12 max-min](MATHEMATICAL_FOUNDATION.md#mf-12), [MF-13 kasus uji](MATHEMATICAL_FOUNDATION.md#mf-13). |
| Algoritma numerik | Larik jarak minimum diperbarui inkremental, O(N·M·d); kasus uji acak berbiji 42 dengan seperlima dari jam ≥ P99. |
| Implementasi | [H L54–66](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/hybrid.py#L54-L66) · [P L276–290](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L276-L290) |
| Verifikasi | W06 ✓ |
| Asumsi | M = 200 cukup (DR-24, Camus 2013 memakai 500); jarak Euclid kuadrat di ruang PC 0–1 adalah ukuran kemiripan yang tepat. |
| Sumber kesalahan | M terlalu kecil untuk domain kompleks; *outlier* reanalisis ikut terpilih karena MDA mengutamakan tepi; kasus uji ekstrem hanya 10. |
| Referensi | Camus 2011a (abstrak), Camus 2013 §5 (dibaca penuh). |

## K5 · Syarat batas dan propagasi SWAN stasioner

| Aspek | Uraian |
|---|---|
| Tujuan ilmiah | Menghitung transformasi gelombang dari batas ke seluruh domain untuk tiap kasus terpilih dengan model spektral fisis. |
| Dasar teori | Persamaan keseimbangan aksi gelombang (*wave action balance*) mode stasioner; spektrum JONSWAP; sumber/sink: angin, *whitecapping*, interaksi kuadruplet dan triad, gesekan dasar, pecah akibat kedalaman. |
| Input | Per kasus: Hs (m), Tp (s), θ (°), σθ (°) per sisi terbuka; kecepatan (m/s) dan arah datang angin (°); muka air (m); `bottom.dep`. |
| Output | `swan_obs.tab` di titik tujuan (Hs m, Tps s, Dir °, Tm01 s); `swan_map.nc` peta Hs, Tps, Dir. |
| Persamaan | [MF-14 syarat batas](MATHEMATICAL_FOUNDATION.md#mf-14), [MF-15 JONSWAP & rasio Tp](MATHEMATICAL_FOUNDATION.md#mf-15), [MF-16 keseimbangan aksi](MATHEMATICAL_FOUNDATION.md#mf-16). |
| Algoritma numerik | SWAN 41.51 (Deltares build), grid reguler sferis, 36 arah × 30 frekuensi 0,03–1 Hz, iterasi stasioner bawaan SWAN; satu proses per kasus, paralel `xargs -P`. |
| Implementasi | [P L356–424](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L356-L424) · [S L136–189](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/swan_io.py#L136-L189) |
| Verifikasi | W07 ✓, W08 ✓ (0,90 tepat hanya untuk γ = 3,3) |
| Asumsi | Stasioner (domain kecil relatif waktu tempuh, DR-26); spektrum batas JONSWAP satu puncak seragam per sisi (DR-27); Tp = Tm−1,0/0,90 (DR-28); σθ = 25° (DR-29); tanpa arus, difraksi penuh, refleksi. |
| Sumber kesalahan | Laut bimodal; Tp batas meleset bila γ ≠ 3,3; konvergensi tidak diperiksa (DR-33, T-05); parameter fisika tidak dikalibrasi lokal. |
| Referensi | Booij dkk. 1999; van der Westhuysen dkk. 2007; Battjes & Janssen 1978; Hasselmann dkk. 1973; Zijlema dkk. 2012. Camus 2013 §6 memakai spektrum batas dari reanalisis, bukan JONSWAP parametrik. |

## K6 · Rekonstruksi RBF di titik tujuan

| Aspek | Uraian |
|---|---|
| Tujuan ilmiah | Membangun fungsi transfer dari kondisi laut lepas (ruang PC) ke parameter gelombang di titik pantai, lalu mengevaluasinya untuk semua N jam. |
| Dasar teori | Interpolasi *radial basis function* untuk data tersebar multidimensi; pemilihan *shape parameter* dengan galat *leave-one-out* (Rippa 1999). |
| Input | PC kasus valid (M × d); keluaran SWAN Hs, Tps, cos θ, sin θ per titik; PC semua jam (N × d). |
| Output | Deret per jam Hs (m), Tp (s), arah (°) per titik; model RBF (a, b, c). |
| Persamaan | [MF-17 RBF](MATHEMATICAL_FOUNDATION.md#mf-17), [MF-18 Rippa](MATHEMATICAL_FOUNDATION.md#mf-18), [MF-19 pasca-proses](MATHEMATICAL_FOUNDATION.md#mf-19). |
| Algoritma numerik | Invers matriks (M + d + 1)²; 28 kandidat c; lewati bila max|A⁻¹| > 10¹²; evaluasi per potongan 20 000 baris. |
| Implementasi | [H L69–134](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/hybrid.py#L69-L134) · [P L426–483](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L426-L483) |
| Verifikasi | W09 ✓, W10 ✓ (Rippa eksak untuk sistem diperbesar), W11 ✓ |
| Asumsi | Fungsi transfer mulus di ruang PC; kondisi baru berada di dalam awan kasus (ekstrapolasi tidak dijamin). |
| Sumber kesalahan | Ekstrapolasi di luar kasus; Tp yang melompat (bimodal) dihaluskan; pengisian median untuk kasus tenang. |
| Referensi | Camus 2013 §7 pers. (4)–(12) (dibaca penuh); Rippa 1999 (dikutip). |

## K7 · RBF 2D, koefisien transfer, statistik

| Aspek | Uraian |
|---|---|
| Tujuan ilmiah | Menghasilkan statistik iklim gelombang spasial dan kemampuan merekonstruksi deret per jam di sel mana pun tanpa menjalankan SWAN lagi. |
| Dasar teori | Sama dengan K6, diterapkan per sel; statistik deskriptif; kuantil dari histogram. |
| Input | Peta Hs, Tps, θ per kasus; PC semua jam. |
| Output | `stats_2d.nc` (Hs rata-rata, P50/P90/P99, maks, Tp rata-rata, arah rata-rata, peluang lampau, rata-rata musiman); `transfer_rbf.npz`. |
| Persamaan | [MF-20 c bersama & koefisien transfer](MATHEMATICAL_FOUNDATION.md#mf-20), [MF-21 statistik streaming](MATHEMATICAL_FOUNDATION.md#mf-21). |
| Algoritma numerik | Satu `np.linalg.solve` untuk semua sel × 4 variabel; float32; potongan 2000 jam; histogram 0,02 m × 250 kelas. |
| Implementasi | [P L520–627](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L520-L627) |
| Verifikasi | W12 ✗ (kuantil ≥ 4,98 m terpotong — perilaku kode) |
| Asumsi | Satu c (optimal untuk Hs) cukup untuk semua sel dan variabel (DR-38). |
| Sumber kesalahan | Deret titik (c per variabel) dan peta (c bersama) tidak identik di lokasi yang sama (T-04); kuantil atas terpotong; presisi float32. |
| Referensi | Desain AI; tidak ada rujukan langsung. |

## K8 · Validasi

| Aspek | Uraian |
|---|---|
| Tujuan ilmiah | Memisahkan galat interpolasi (RBF vs SWAN) dari galat rantai penuh (hasil vs observasi). |
| Dasar teori | Validasi silang *hold-out*; metrik kesalahan; uji signifikansi bias dengan ukuran sampel efektif; uji Kolmogorov–Smirnov; *bootstrap*. |
| Input | Kasus uji SWAN; titik altimeter dalam domain (Hs m, jarak ke pantai, waktu); koefisien transfer. |
| Output | Metrik per titik dan peta; `validasi_satelit_segmen.csv`; grup metrik (Hs ≥ 1 m, jarak pantai, musim). |
| Persamaan | [MF-22 metrik](MATHEMATICAL_FOUNDATION.md#mf-22), [MF-23 n efektif & uji](MATHEMATICAL_FOUNDATION.md#mf-23), [MF-24 segmen satelit](MATHEMATICAL_FOUNDATION.md#mf-24). |
| Implementasi | [P L465–483](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L465-L483) · [A L32–92](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/altval.py#L32-L92) · [V L18–93](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/valstats.py#L18-L93) · [report.py L15–60](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/report.py#L15-L60) |
| Verifikasi | W13 ✓, W14 ✗ (dua definisi SI), W15 ✓ |
| Asumsi | Altimeter ≥ 5 km dari pantai representatif; segmen 5 titik meredam derau (DR-41); bootstrap iid memadai. |
| Sumber kesalahan | Validasi satelit tidak independen dari kalibrasi (T-12); tidak ada validasi dekat pantai; atribusi segmen 5 titik keliru (T-02). |
| Referensi | Willmott 1981; Lodise 2024 (ambang Hs ≥ 1 m sebagai alasan derau). Camus 2013 memvalidasi dengan buoy. |
