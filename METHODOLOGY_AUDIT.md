# METHODOLOGY_AUDIT — audit metodologi Hybrid Wave Model (Research Phase 0)

| | |
|---|---|
| Objek audit | tag `v0.1-exploratory-prototype` (commit `0043330`) repo ksatriadipo/hybrid-wave; salinan `backend/` platform (algoritma identik, beda impor & runner Docker) |
| Preservasi | tag Git `v0.1-exploratory-prototype` (model) dan `phase0-start` (dokumentasi) di GitHub; arsip `snapshots/backend_exploratory_prototype_2026-12-08.zip` + SHA-256 di folder UI Simulation |
| Tanggal | 2026-12-08 |
| Pelaksana | AI (Claude), untuk ditinjau Principal Investigator |
| Status | Tidak ada perubahan metode, parameter, atau hasil. Semua rekomendasi berstatus **PENDING REVIEW**. |

Dokumen terkait: [MODEL_ARCHITECTURE](MODEL_ARCHITECTURE.md) · [MATHEMATICAL_FOUNDATION](MATHEMATICAL_FOUNDATION.md) · [WORKED_CALCULATIONS](WORKED_CALCULATIONS.md) ·
[METHODOLOGICAL_DECISION_REGISTER](METHODOLOGICAL_DECISION_REGISTER.md) · [LITERATURE_MATRIX](LITERATURE_MATRIX.md) ·
[RESEARCH_GAP_CANDIDATES](RESEARCH_GAP_CANDIDATES.md) · [AI_CONTRIBUTION_LOG](AI_CONTRIBUTION_LOG.md) · [RESEARCH_PROGRESS_DASHBOARD](RESEARCH_PROGRESS_DASHBOARD.md).

## 1. Ringkasan untuk PI

1. **Inti metode sesuai Camus dkk. (2013)**, dibuktikan dari naskah lengkap: PCA pada forcing terstandardisasi, MDA max-min dengan kasus pertama = Hs terbesar,
   SWAN stasioner, RBF Gaussian dengan suku linear, c dari Rippa, dan interpolasi arah lewat komponen x/y.
2. **Beberapa bagian penting menyimpang dari Camus 2013 dan merupakan keputusan AI** yang belum Anda tinjau secara rinci:
   - bentuk kalibrasi (linear per 4 sektor, bukan pangkat kontinu terhadap arah);
   - syarat batas (JONSWAP parametrik dari satu titik per sisi, bukan spektrum per node);
   - angin seragam dari satu titik;
   - jumlah kasus 200 (Camus memakai 500);
   - validasi (satelit dan kasus uji, bukan buoy).
3. **Perhitungan inti benar secara matematis**: 14 dari 16 kalkulasi manual cocok persis dengan kode. Dua sisanya sengaja memperlihatkan perilaku yang menjadi temuan (T-03, T-08).
   Rumus Rippa terbukti eksak juga untuk sistem RBF yang diperbesar dengan suku linear.
4. **Ada atribusi literatur yang keliru di kode** (T-02): segmen validasi 5 titik disebut "standar Campos/Lodise", padahal kedua naskah tidak memuatnya.
5. **47 keputusan metodologis** terdaftar; 37 melibatkan AI sebagai asal, 15 belum memiliki justifikasi ilmiah memadai, 23 membutuhkan eksperimen.

## 2. Implementasi vs Camus dkk. (2013) — dari naskah lengkap

| Tahap | Camus dkk. (2013) | Implementasi v0.1 | Status |
|---|---|---|---|
| Data offshore | Reanalisis GOW (WW3, NCEP), terkalibrasi | ERA5 titik (CDS timeseries) | Berbeda (DR-02) |
| Node batas | Node tiap 0,5° sepanjang batas (n₁ = 9) | 1 titik per sisi | Disederhanakan (DR-03) |
| Angin | 4 node NCEP (W10x, W10y) | 1 titik ERA5 | Disederhanakan (DR-04) |
| Muka air | tidak dipakai | pasut FES2022 sebagai variabel & SET LEVEL | Tambahan AI (DR-05) |
| Kalibrasi | Hs^C = a(θ)·[Hs^R]^{b(θ)} kontinu terhadap arah, satelit radius 1,5° | QM linear a·Hs + b per 4 sektor, radius 50 km | Berbeda (DR-12–DR-14) |
| Urutan | kalibrasi → seleksi | sama | Sesuai (DR-10) |
| Fitur | Hs, Tm, θx, θy per node + W10x, W10y | sama + η | Sesuai + tambahan |
| Standardisasi | z-score per variabel | sama | Sesuai |
| Jumlah PC | dari kurva galat rekonstruksi, berakhir di 99,0 % | ambang 99 % langsung | Sebagian (DR-21) |
| Seleksi | MDA di ruang PC, kasus pertama = Hs terbesar | sama | Sesuai (DR-23) |
| M | 500 | 200 (default UI) | Berbeda (DR-24) |
| Normalisasi PC 0–1 | untuk RBF | untuk MDA dan RBF | Sebagian (DR-22) |
| Propagasi | SWAN, **spektrum berarah reanalisis** di batas + angin | SWAN, **JONSWAP parametrik** + angin seragam | Berbeda (DR-27) |
| Stasioner | ya, domain ±50 km searah propagasi utama | ya | Sesuai (DR-26) |
| Variabel interpolasi | Hs, Tp, θx, θy | Hs, Tps, cos θ, sin θ | Sesuai |
| RBF | Gaussian + polinom orde 1, c Rippa | sama | Sesuai (DR-34, DR-35) |
| Validasi | buoy perairan dangkal (RMSE, ρ, BIAS, SI, Q–Q Gumbel, sebaran Hs–θ) | kasus uji SWAN + segmen altimeter | Berbeda (DR-40, DR-41) |

## 3. Temuan audit

Tingkat: **Tinggi** = dapat mengubah kesimpulan ilmiah atau angka yang dilaporkan; **Sedang** = memengaruhi akurasi atau keterlacakan;
**Rendah** = dokumentasi/kebersihan kode.

| ID | Tingkat | Temuan | Bukti | Dampak | Rekomendasi (PENDING REVIEW) |
|---|---|---|---|---|---|
| T-01 | Rendah | Docstring `pipeline.py` menyatakan model "tanpa kalibrasi Hs ERA5", padahal kalibrasi ada | [P L8–10](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L8-L10) | Menyesatkan pembaca kode | Perbaiki docstring |
| T-02 | Sedang | Atribusi keliru: segmen 5 titik disebut "standar Campos/Lodise"; `altval.prepare()` (median 3 titik, ESA CCI) tidak dipakai | [A L1–7, L20–29, L75–76](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/altval.py#L1-L29); Campos 2022 & Lodise 2024 [naskah] | Klaim metode tidak berdasar di laporan | Koreksi atribusi; hapus/tandai kode mati |
| T-03 | Sedang | Dua definisi scatter index (RMSE/ō vs sd/ō) | W14; [P L479](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L479), [V L31](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/valstats.py#L31) | SI dua bagian laporan tak sebanding | Satukan definisi, tulis di laporan |
| T-04 | Sedang | Deret titik (c per variabel) ≠ deret dari koefisien transfer peta (c bersama) di lokasi sama | DR-38; [P L456 vs L537–546](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L537-L546) | Dua produk berbeda untuk titik yang sama | Ukur selisihnya; dokumentasikan |
| T-05 | Tinggi | "Kasus valid" hanya mengecek berkas ada; Hs NaN diganti 0; konvergensi SWAN tidak dicek | [P L426–441](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L426-L441) | Kasus gagal/tidak konvergen bisa masuk RBF sebagai Hs = 0 | Cek konvergensi & nilai −9 terpisah dari sel kering |
| T-06 | Rendah | Keputusan "≥ 3 sektor valid" memakai fit tahun genap, fit final pada semua data | [P L205–207](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L205-L207) | Inkonsistensi kecil | Dokumentasikan atau samakan |
| T-07 | Sedang | Normalisasi min–max PC → semua PC berbobot setara dalam MDA & RBF | MF-11; DR-22 | Seleksi dipengaruhi PC ber-varians kecil | Eksperimen pembobotan |
| T-08 | Sedang | Kuantil peta terpotong di 4,98 m | W12; [P L556–596](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L556-L596) | P99 salah di laut berombak besar (Laut Kuning saat topan) | Histogram dinamis / P² |
| T-09 | Sedang | Default `n_cases` 500 (dataclass) vs 200 (UI/config) dengan komentar "akurasi jenuh ±200" tanpa uji terdokumentasi; angka benchmark white paper berasal dari run 500 kasus tanpa kalibrasi | [config.py L21–22](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/config.py#L21-L22), [P L72](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L72) | Angka acuan tercampur antar konfigurasi | Kurva galat vs M; label konfigurasi pada setiap angka |
| T-10 | Rendah | Bootstrap dipanggil dengan blok 1 (iid), docstring menyebut bootstrap blok | [V L1–10, L70–89](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/valstats.py#L70-L89) | Selang kepercayaan bisa terlalu sempit bila segmen berkorelasi | Tetapkan panjang blok atau ubah docstring |
| T-11 | Sedang | Kalibrasi angin dari kolokasi di titik batas, diterapkan di titik angin | DR-15 | Koreksi angin bisa salah lokasi | Kolokasi di titik angin |
| T-12 | Tinggi | Altimeter IMOS dipakai untuk kalibrasi **dan** validasi | DR-11, DR-41 | Validasi satelit tidak independen → terlalu optimis | Pisah misi (F1d) / buoy KMA (F1b) |
| T-13 | Rendah | `riset/peta.py` melewati unduhan gagal tanpa peringatan → jumlah titik altimeter tidak deterministik (Sentinel-3B 7.275 vs 7.721) | riset/peta.py fungsi `altimeter` | Gambar penelitian bisa tidak konsisten | Laporkan kotak yang gagal; ulangi unduh |
| T-14 | Rendah | Docstring ERA5 menyebut grid 0,25°; grid model gelombang ERA5 0,5° | [era5.py L1–4, L68](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/data/era5.py#L1-L4) | Salah paham resolusi forcing | Verifikasi apa yang dikembalikan dataset timeseries untuk variabel gelombang |
| T-15 | Sedang | Asumsi `mwp` ERA5 = T_{m−1,0} belum diverifikasi ke dokumentasi ECMWF | [P L38–40](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L38-L40) | Bila salah, rasio Tp 0,90 salah dasar | Cek ECMWF Parameter Database |
| T-16 | Rendah | Batas bawah Tp berbeda: 1,5 s di batas, 1,0 s saat rekonstruksi | [P L371](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L371), [P L460](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L460) | Kecil | Dokumentasikan |
| T-17 | Sedang | Kalibrasi memakai Hs < 1 m, padahal Lodise 2024 membuangnya karena derau | DR-18; [imos.py L105](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/data/imos.py#L105) | Kuantil bawah dipengaruhi derau | Eksperimen dengan/tanpa |
| T-18 | Sedang | Jumlah PC tanpa cek galat rekonstruksi per variabel (Camus 2013 memakainya) | DR-21 | Variabel tertentu bisa hilang informasinya | Laporkan galat rekonstruksi |
| T-19 | Sedang | Tidak ada cek otomatis ukuran domain vs asumsi stasioner; kandidat A Laut Kuning ±75 × 78 km | DR-26; riset/lokasi.json | Asumsi bisa dilanggar tanpa disadari | Hitung waktu tempuh grup |
| T-20 | Rendah | Angka di white paper v0.1 sebagian berasal dari konfigurasi berbeda (lihat AI_CONTRIBUTION_LOG) | review white paper 1 Des 2026 | Keterlacakan angka | Label konfigurasi di setiap angka |
| T-21 | Info | Salinan `backend/` identik secara algoritma dengan paket | diff 8 Des 2026 | — | Pertahankan sinkron |
| T-22 | Sedang | Halaman Metode (tab) menulis kolokasi sebagai "praktik umum di Campos, Lodise, Ribal & Young"; hanya Campos yang memakai skema kolokasi grid serupa | Campos 2022, Lodise 2024 [naskah] | Atribusi terlalu luas | Koreksi teks halaman (dilakukan di commit audit) |

## 4. Verifikasi yang sudah dilakukan

| Jenis | Hasil |
|---|---|
| Kalkulasi manual vs kode | 16 komponen; 14 cocok persis, 2 memperlihatkan temuan (W12, W14) |
| Naskah dibaca penuh | Camus 2013, Campos 2022, Lodise 2024, Camus 2014 |
| Naskah belum dibaca (hanya abstrak/kutipan/metadata) | Camus 2011a/b, Mínguez 2011a, Rippa 1999, Ribal & Young 2019, Booij 1999, Zijlema 2012, Battjes & Janssen 1978, Willmott 1981, JONSWAP 1973, Hersbach 2020 |
| Kesetaraan backend vs paket | algoritma identik |
| DOI | rujukan berDOI diperiksa di Crossref (sesi 2 dan 8 Des 2026) |

## 5. Yang belum diaudit (dan alasannya)

- Algoritma klasifikasi garis pantai citra (`coastline.py`) dan pengolahan batimetri user: di luar inti metode hibrida; perlu audit terpisah bila domain Laut Kuning memakai klasifikasi citra.
- Pengaturan iterasi dan konvergensi internal SWAN: butuh membaca keluaran `PRINT` dari run nyata; run acuan tidak tersedia (lihat batasan #35).
- Produk pasca-run (`products.py`, `api.py`): tidak memengaruhi metode.
