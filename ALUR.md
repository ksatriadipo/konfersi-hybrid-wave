# Alur metode & riwayat intervensi

Dihasilkan dari `src/alur.py`; ubah di sana, bukan di berkas ini.

Simbol: kapsul biru tua = mulai/selesai · jajaran genjang = data masuk/keluar · persegi = proses · belah ketupat = keputusan (diambil dari kode) · oranye putus = jalur pengecualian · merah = berhenti dengan galat. Kotak bundar = intervensi, ditempel ke langkah yang diubah/ditambah: abu-abu putus = rencana · biru = berjalan · hijau ✓ = berhasil · merah ✗ dicoret = gagal · abu-abu ✗ dicoret = dibatalkan. Yang gagal tidak dihapus.

```mermaid
flowchart TD
  S0(["Mulai: konfigurasi run<br>bbox · periode · titik tujuan"])
  D1[/"ERA5 per jam per sisi laut<br>Hs · Tm−1,0 · arah · angin<br>FES2022 · batimetri · garis pantai"/]
  P1["1 · Grid SWAN & sisi laut<br>batimetri gabungan · grid 1 km"]
  Q1{"Ada sisi laut<br>terbuka?"}
  Q2{"Kalibrasi otomatis aktif dan<br>pasangan altimeter ≥ 60?"}
  P2["2 · Kalibrasi ERA5–IMOS<br>QM linear Hs per 4 sektor · U10 global"]
  P2x["Kalibrasi dilewati<br>bias ERA5 terbawa"]
  P3["3 · Fitur & PCA<br>19 variabel → z-score → PC 99% → 0–1"]
  P4["4 · MDA<br>200 kasus max-min + 50 kasus uji"]
  P5["5a · Syarat batas per kasus<br>JONSWAP γ 3,3 · Tp = Tm−1,0/0,90<br>angin & muka air seragam"]
  P6["5b · SWAN stasioner<br>paralel di Docker"]
  Q3{"Kasus valid ≥<br>max(20; 0,8·M)?"}
  P7["6 · RBF titik<br>Gaussian + linear · c Rippa LOO"]
  Q4{"Peta 2D<br>diminta?"}
  P8["7 · RBF 2D & statistik<br>koefisien transfer · histogram"]
  P9["8 · Validasi<br>silang 50 kasus · segmen satelit"]
  D2[/"Produk<br>deret per jam · peta · laporan"/]
  E0(["Selesai"])
  X1["Berhenti: tidak ada<br>sisi laut"]
  X2["Berhenti: terlalu banyak<br>kasus SWAN gagal"]
  S0 --> D1
  D1 --> P1
  P1 --> Q1
  Q1 -->|ya| Q2
  Q1 -->|tidak| X1
  Q2 -->|ya| P2
  Q2 -->|tidak| P2x
  P2 --> P3
  P2x --> P3
  P3 --> P4
  P4 --> P5
  P5 --> P6
  P6 --> Q3
  Q3 -->|ya| P7
  Q3 -->|tidak| X2
  P7 --> Q4
  Q4 -->|ya| P8
  Q4 -->|tidak| D2
  P8 --> P9
  P9 --> D2
  D2 --> E0
  classDef n_terminal fill:#1c2d6b,stroke:#1c2d6b,color:#ffffff
  classDef n_data fill:#e0f2fe,stroke:#0e7c86,stroke-width:2px,color:#0f172a
  classDef n_proses fill:#eef2ff,stroke:#1c2d6b,stroke-width:2px,color:#111827
  classDef n_keputusan fill:#fef3c7,stroke:#a16207,stroke-width:2px,color:#111827
  classDef n_lewat fill:#fff7ed,stroke:#c2410c,stroke-dasharray:4 3,color:#7c2d12
  classDef n_gagal fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
  class S0,E0 n_terminal
  class D1,D2 n_data
  class P1,P2,P3,P4,P5,P6,P7,P8,P9 n_proses
  class Q1,Q2,Q3,Q4 n_keputusan
  class P2x n_lewat
  class X1,X2 n_gagal
  classDef rencana fill:#f3f4f6,stroke:#9ca3af,stroke-dasharray:5 4,color:#374151
  classDef berjalan fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
  classDef berhasil fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
  classDef gagal fill:#fee2e2,stroke:#dc2626,stroke-dasharray:3 3,color:#7f1d1d
  classDef batal fill:#f3f4f6,stroke:#6b7280,stroke-dasharray:2 4,color:#6b7280
  H1("✓ H1 · Kalibrasi ERA5 dengan altimeter IMOS<br>berhasil · batasan no. 1")
  H1 -. menambah .-> P2
  class H1 berhasil
  S1("▶ S1 · Lokasi studi pindah ke Laut Kuning (pantai barat Korea)<br>berjalan · batasan no. 7, 30")
  S1 -. mengubah .-> S0
  class S1 berjalan
  F0a("F0a · Run acuan ulang + arsip data beku<br>usulan AI · PENDING REVIEW · batasan no. 8, 35")
  F0a -. menambah .-> P9
  class F0a rencana
  F0b("F0b · Catat versi & tanggal unduh ERA5/IMOS<br>usulan AI · PENDING REVIEW · batasan no. 8")
  F0b -. mengubah .-> D1
  class F0b rencana
  F0c("F0c · Cek konvergensi SWAN per kasus<br>usulan AI · PENDING REVIEW · batasan no. 17")
  F0c -. mengubah .-> P6
  class F0c rencana
  F0d("F0d · Peringatan ukuran domain vs stasioner<br>usulan AI · PENDING REVIEW · batasan no. 21")
  F0d -. menambah .-> P1
  class F0d rencana
  F0e("F0e · Kuantil peta tanpa batas atas (P²)<br>usulan AI · PENDING REVIEW · batasan no. 29")
  F0e -. mengubah .-> P8
  class F0e rencana
  F0f("F0f · Kolokasi angin di titik angin<br>usulan AI · PENDING REVIEW · batasan no. 5")
  F0f -. mengubah .-> P2
  class F0f rencana
  F0g("F0g · Benchmark badai tetap + kurva galat vs M<br>usulan AI · PENDING REVIEW · batasan no. 24, 27")
  F0g -. menambah .-> P9
  class F0g rencana
  F1a("✗ F1a · V̶a̶l̶i̶d̶a̶s̶i̶ i̶n̶ s̶i̶t̶u̶ (̶b̶u̶o̶y̶/̶A̶D̶C̶P̶)̶:̶ H̶s̶,̶ T̶p̶,̶ a̶r̶a̶h̶<br>dibatalkan · batasan no. 4, 7, 30")
  F1a -. menambah .-> P9
  class F1a batal
  F1b("▶ F1b · Validasi di lokasi analog: buoy CMEMS Australia utara & Korea<br>berjalan · batasan no. 7, 30")
  F1b -. menambah .-> P9
  class F1b berjalan
  F1c("F1c · Validasi Tp & arah dengan spektrum satelit (CMEMS 014_006)<br>usulan AI · PENDING REVIEW · batasan no. 4, 7, 13")
  F1c -. menambah .-> P9
  class F1c rencana
  F1d("F1d · Validasi multi-satelit: kalibrasi & validasi dari misi berbeda<br>usulan AI · PENDING REVIEW · batasan no. 7, 30")
  F1d -. mengubah .-> P9
  class F1d rencana
  F2a("F2a · Batas spektral per partisi (HyWaves)<br>usulan AI · PENDING REVIEW · batasan no. 13, 14, 26")
  F2a -. mengubah .-> P5
  class F2a rencana
  F3a("F3a · Residu muka air non-pasut (D-Flow FM)<br>usulan AI · PENDING REVIEW · batasan no. 10")
  F3a -. menambah .-> P3
  class F3a rencana
  F3b("F3b · Medan angin sebagai prediktor<br>usulan AI · PENDING REVIEW · batasan no. 9")
  F3b -. menambah .-> P3
  class F3b rencana
  F4a("F4a · Produk downtime / jendela kerja<br>usulan AI · PENDING REVIEW · batasan no. 32")
  F4a -. menambah .-> D2
  class F4a rencana
  F4b("F4b · Ekstrem: kejadian sintetik lewat RBF (Gouldby)<br>usulan AI · PENDING REVIEW · batasan no. 28")
  F4b -. menambah .-> P7
  class F4b rencana
```

## Daftar intervensi

| ID | Tanggal | Fase | Intervensi | Tipe | Langkah | Batasan | Status | Hasil / catatan | Commit |
|---|---|---|---|---|---|---|---|---|---|
| H1 | < 2026-12-02 | Riwayat | Kalibrasi ERA5 dengan altimeter IMOS | tambah | 2 · Kalibrasi ERA5–IMOS | #1 | berhasil | Masuk alur utama. Bias −0,10 → −0,04 m; Hs ≥ 1 m −0,28 → −0,16 m (Selat Singapura 30 tahun; dinilai dengan satelit yang sama). Uji independen pertama dengan buoy (2026-12-09, F1b-04, Incheon): bias rata-rata LULUS (−0,26 → +0,00 m), tetapi ekor GAGAL (rasio P99 0,65 → 0,95 < 0,95; bias Hs ≥ 3 m −1,52 → −0,54 m). Status dibiarkan: koreksi linear tidak cukup untuk ekstrem. | sebelum repo ini |
| S1 | 2026-12-08 | Lokasi | Lokasi studi pindah ke Laut Kuning (pantai barat Korea) | ubah | Mulai: konfigurasi run | #7, 30 | berjalan | Lokasi ditetapkan 2026-12-08; peta, inventaris buoy, dan lintasan altimeter dibuat (tab Penelitian). Domain disetujui PI 2026-12-08: A Teluk Gyeonggi (pengembangan) dan C barat daya (uji independen, tanpa disetel ulang). | — |
| F0a | 2026-12-08 | 0 | Run acuan ulang + arsip data beku | tambah | 8 · Validasi | #8, 35 | usulan AI · PENDING REVIEW | — | — |
| F0b | 2026-12-08 | 0 | Catat versi & tanggal unduh ERA5/IMOS | ubah | ERA5 per jam per sisi laut | #8 | usulan AI · PENDING REVIEW | — | — |
| F0c | 2026-12-08 | 0 | Cek konvergensi SWAN per kasus | ubah | 5b · SWAN stasioner | #17 | usulan AI · PENDING REVIEW | — | — |
| F0d | 2026-12-08 | 0 | Peringatan ukuran domain vs stasioner | tambah | 1 · Grid SWAN & sisi laut | #21 | usulan AI · PENDING REVIEW | — | — |
| F0e | 2026-12-08 | 0 | Kuantil peta tanpa batas atas (P²) | ubah | 7 · RBF 2D & statistik | #29 | usulan AI · PENDING REVIEW | — | — |
| F0f | 2026-12-08 | 0 | Kolokasi angin di titik angin | ubah | 2 · Kalibrasi ERA5–IMOS | #5 | usulan AI · PENDING REVIEW | — | — |
| F0g | 2026-12-08 | 0 | Benchmark badai tetap + kurva galat vs M | tambah | 8 · Validasi | #24, 27 | usulan AI · PENDING REVIEW | — | — |
| F1a | 2026-12-08 | 1 | ~~Validasi in situ (buoy/ADCP): Hs, Tp, arah~~ | tambah | 8 · Validasi | #4, 7, 30 | dibatalkan | Dibatalkan 2026-12-08: Konfersi tidak punya data in situ, dan katalog in situ CMEMS (013_030, 7 Des 2026) tidak memuat buoy gelombang TETAP di perairan Indonesia, Selat Malaka, maupun Laut Cina Selatan bagian selatan (dicek dengan VHM0, VAVH, dan VGHS). Hanya ada beberapa drifter yang melintas singkat (Laut Sawu Jan–Mar 2024, barat Sumatra 2024–25, Laut Sulu 2022–23). Diganti F1b dan F1c. | — |
| F1b | 2026-12-08 | 1 | Validasi di lokasi analog: buoy CMEMS Australia utara & Korea | tambah | 8 · Validasi | #7, 30 | berjalan | Disetujui PI 2026-12-08 sebagai antrian 1 (REQUIRES EXPERIMENT). Langkah 1 (2026-12-09, riset/buoy.py, gambar F1b-01): di CMEMS, data Hs valid kebanyakan buoy baru mulai Sep 2023 (2200303 Apr 2025, 2200307 Okt 2025); hanya 2200102 (domain C) yang panjang, 2007–2026. Tp baru ada sejak 20 Nov 2025. Ada spike yang lolos QC good (mis. 17,8 m di 2200307, 15,0 m di 2200102). Langkah 2 (2026-12-09, riset/representatif.py, F1b-02): jam berdata buoy di domain A lebih tenang dari iklim 1995–2024 (badai/tahun 8,9→6,7 di 2200185; Hs tertinggi di bawah semua 30 maksimum tahunan di 2200303); di C, 2200102 mewakili iklim (17 tahun efektif). Data KMA 1996–kini butuh keanggotaan; PI memilih pilihan c (DR-48). Langkah 3 (2026-12-09, riset/validasi_era5.py, F1b-03, domain A saja): ERA5 TANPA kalibrasi meremehkan Hs di buoy lepas pantai ±30 % (Incheon bias −0,26 m, kuantil ERA5/buoy ±0,69; KOB163 −0,29 m), makin besar pada Hs tinggi (−1,6 m di kelas 3,5–4 m); buoy dekat pantai bias ±0. Langkah 4 (2026-12-09, riset/uji_kalibrasi.py, F1b-04): kalibrasi v0.1 apa adanya vs target terkunci (commit 6866d3d) → 1 dari 3 target lulus di kedua buoy. Incheon: bias −0,26→+0,003 m ✓, rasio P99 0,65→0,946 ✗ (target ≥ 0,95), bias Hs ≥ 3 m −1,52→−0,54 m ✗. KOB163: bias −0,29→−0,015 m ✓, P99 0,61→0,88 ✗, bias Hs ≥ 3 m −2,10→−1,34 m ✗ (1 tahun data, spike belum disaring). Langkah 5 (2026-12-09, DR-49 S1 + S4 disetujui PI): ulang dengan saringan. Incheon tidak ada yang dibuang, hasil identik. KOB163 176 jam dibuang (Jul–Okt 2026): kalibrasi RMSE 0,42→0,25 m, r 0,84→0,94, rasio P99 0,88→0,91, bias Hs ≥ 3 m −1,34→−0,55 m, kini setara Incheon. Tetap 1 dari 3 target di kedua buoy: kegagalan ekor berasal dari bentuk koreksi linear, bukan dari spike. | — |
| F1c | 2026-12-08 | 1 | Validasi Tp & arah dengan spektrum satelit (CMEMS 014_006) | tambah | 8 · Validasi | #4, 7, 13 | usulan AI · PENDING REVIEW | — | — |
| F1d | 2026-12-08 | 1 | Validasi multi-satelit: kalibrasi & validasi dari misi berbeda | ubah | 8 · Validasi | #7, 30 | usulan AI · PENDING REVIEW | — | — |
| F2a | 2026-12-08 | 2 | Batas spektral per partisi (HyWaves) | ubah | 5a · Syarat batas per kasus | #13, 14, 26 | usulan AI · PENDING REVIEW | — | — |
| F3a | 2026-12-08 | 3 | Residu muka air non-pasut (D-Flow FM) | tambah | 3 · Fitur & PCA | #10 | usulan AI · PENDING REVIEW | — | — |
| F3b | 2026-12-08 | 3 | Medan angin sebagai prediktor | tambah | 3 · Fitur & PCA | #9 | usulan AI · PENDING REVIEW | — | — |
| F4a | 2026-12-08 | 4 | Produk downtime / jendela kerja | tambah | Produk | #32 | usulan AI · PENDING REVIEW | — | — |
| F4b | 2026-12-08 | 4 | Ekstrem: kejadian sintetik lewat RBF (Gouldby) | tambah | 6 · RBF titik | #28 | usulan AI · PENDING REVIEW | — | — |

## Kartu belajar per intervensi

Setiap intervensi dibahas dulu sebelum dikerjakan: masalahnya apa, konsep yang perlu dipahami, dan ukuran berhasilnya.

### H1 · Kalibrasi ERA5 dengan altimeter IMOS

- **Status:** berhasil · **masuk di:** 2 · Kalibrasi ERA5–IMOS (menambah) · **batasan:** #1
- **Masalah:** ERA5 meremehkan Hs di selat karena gridnya terlalu kasar.
- **Konsep yang perlu dipahami:** Quantile mapping, kolokasi satelit–model (tab Metode tahap 2).
- **Ukuran berhasil:** Bias satelit mengecil di tahun uji (ganjil) yang tidak dipakai melatih.
- **Hasil:** Masuk alur utama. Bias −0,10 → −0,04 m; Hs ≥ 1 m −0,28 → −0,16 m (Selat Singapura 30 tahun; dinilai dengan satelit yang sama). Uji independen pertama dengan buoy (2026-12-09, F1b-04, Incheon): bias rata-rata LULUS (−0,26 → +0,00 m), tetapi ekor GAGAL (rasio P99 0,65 → 0,95 < 0,95; bias Hs ≥ 3 m −1,52 → −0,54 m). Status dibiarkan: koreksi linear tidak cukup untuk ekstrem.

### S1 · Lokasi studi pindah ke Laut Kuning (pantai barat Korea)

- **Status:** berjalan · **masuk di:** Mulai: konfigurasi run (mengubah) · **batasan:** #7, 30
- **Masalah:** Perairan Indonesia tidak punya buoy gelombang, jadi metode tidak bisa divalidasi in situ di sana. Laut Kuning punya 36 buoy tetap KMA (2007–2026) dengan Hs, Tp, dan arah.
- **Konsep yang perlu dipahami:** Lokasi analog: Laut Kuning dangkal, semi-tertutup, pasut besar (mirip Laut Jawa), tetapi beriklim sedang dengan musim dingin kuat dan topan. Desain uji: buoy lepas pantai menguji forcing ERA5, buoy di dalam domain menguji hasil downscaling.
- **Ukuran berhasil:** Domain dipilih bersama dari peta S1-01 (kandidat A Teluk Gyeonggi atau C barat daya) dengan syarat: ≥ 2 buoy aktif di dalam domain, ≥ 1 buoy lepas pantai dekat batas, ukuran ≤ ±100 km (asumsi stasioner), dan lintasan altimeter memadai (S1-03).
- **Hasil:** Lokasi ditetapkan 2026-12-08; peta, inventaris buoy, dan lintasan altimeter dibuat (tab Penelitian). Domain disetujui PI 2026-12-08: A Teluk Gyeonggi (pengembangan) dan C barat daya (uji independen, tanpa disetel ulang).

### F0a · Run acuan ulang + arsip data beku

- **Status:** usulan AI · PENDING REVIEW · **masuk di:** 8 · Validasi (menambah) · **batasan:** #8, 35
- **Masalah:** Run acuan hilang, jadi tidak ada patokan untuk menilai perbaikan apa pun.
- **Konsep yang perlu dipahami:** Reproduktibilitas: hasil = kode + konfigurasi + data. Ketiganya harus dibekukan.
- **Ukuran berhasil:** Run ulang dengan data beku memberi angka identik; angka dibanding acuan lama (RMSE 2D 0,042 m) dalam toleransi.
- **Hasil:** belum

### F0b · Catat versi & tanggal unduh ERA5/IMOS

- **Status:** usulan AI · PENDING REVIEW · **masuk di:** ERA5 per jam per sisi laut (mengubah) · **batasan:** #8
- **Masalah:** ERA5T dan IMOS berubah dari waktu ke waktu; tanpa catatan, beda hasil tidak bisa dijelaskan.
- **Konsep yang perlu dipahami:** Provenance data.
- **Ukuran berhasil:** summary.json memuat versi dan tanggal unduh setiap sumber.
- **Hasil:** belum

### F0c · Cek konvergensi SWAN per kasus

- **Status:** usulan AI · PENDING REVIEW · **masuk di:** 5b · SWAN stasioner (mengubah) · **batasan:** #17
- **Masalah:** Kasus dianggap selesai bila berkas ada, walau iterasinya belum konvergen.
- **Konsep yang perlu dipahami:** Iterasi SWAN stasioner dan kriteria berhenti (Zijlema & van der Westhuysen 2005).
- **Ukuran berhasil:** Setiap kasus punya status konvergensi; kasus tidak konvergen ditandai di log dan dihitung jumlahnya.
- **Hasil:** belum

### F0d · Peringatan ukuran domain vs stasioner

- **Status:** usulan AI · PENDING REVIEW · **masuk di:** 1 · Grid SWAN & sisi laut (menambah) · **batasan:** #21
- **Masalah:** Tidak ada peringatan bila domain terlalu besar untuk asumsi stasioner.
- **Konsep yang perlu dipahami:** Cepat rambat grup c_g dan waktu tempuh (tab Teori bagian 3).
- **Ukuran berhasil:** Log memberi peringatan bila waktu tempuh grup melintasi domain melebihi ambang.
- **Hasil:** belum

### F0e · Kuantil peta tanpa batas atas (P²)

- **Status:** usulan AI · PENDING REVIEW · **masuk di:** 7 · RBF 2D & statistik (mengubah) · **batasan:** #29
- **Masalah:** Histogram berhenti di 4,98 m sehingga P99 di laut besar terpotong.
- **Konsep yang perlu dipahami:** Kuantil streaming tanpa menyimpan data (Jain & Chlamtac 1985).
- **Ukuran berhasil:** P50/P90/P99 sama dengan kuantil eksak dari deret penuh di beberapa sel uji (selisih < 0,01 m).
- **Hasil:** belum

### F0f · Kolokasi angin di titik angin

- **Status:** usulan AI · PENDING REVIEW · **masuk di:** 2 · Kalibrasi ERA5–IMOS (mengubah) · **batasan:** #5
- **Masalah:** Koefisien angin dihitung di titik batas tapi diterapkan di titik angin.
- **Konsep yang perlu dipahami:** Kolokasi satelit di titik yang benar-benar dikoreksi.
- **Ukuran berhasil:** Bias angin terhadap satelit di titik angin mengecil pada tahun uji.
- **Hasil:** belum

### F0g · Benchmark badai tetap + kurva galat vs M

- **Status:** usulan AI · PENDING REVIEW · **masuk di:** 8 · Validasi (menambah) · **batasan:** #24, 27
- **Masalah:** Jumlah kasus 200 belum diuji untuk domain lain; kasus uji ekstrem hanya 10.
- **Konsep yang perlu dipahami:** Konvergensi metamodel terhadap jumlah sampel (Camus dkk. 2011b).
- **Ukuran berhasil:** Kurva RMSE vs M (50–500) dan galat pada satu bulan badai SWAN penuh.
- **Hasil:** belum

### F1a · ~~Validasi in situ (buoy/ADCP): Hs, Tp, arah~~

- **Status:** dibatalkan · **masuk di:** 8 · Validasi (menambah) · **batasan:** #4, 7, 30
- **Masalah:** Validasi hanya satelit (≥ 5 km dari pantai) yang juga dipakai kalibrasi; Tp dan arah tidak tervalidasi.
- **Konsep yang perlu dipahami:** Validasi independen; statistik zero-crossing vs spektral (tab Teori bagian 7).
- **Ukuran berhasil:** Bias, RMSE, SI Hs/Tp/arah terhadap buoy; dibanding target yang disepakati sebelum dilihat.
- **Hasil:** Dibatalkan 2026-12-08: Konfersi tidak punya data in situ, dan katalog in situ CMEMS (013_030, 7 Des 2026) tidak memuat buoy gelombang TETAP di perairan Indonesia, Selat Malaka, maupun Laut Cina Selatan bagian selatan (dicek dengan VHM0, VAVH, dan VGHS). Hanya ada beberapa drifter yang melintas singkat (Laut Sawu Jan–Mar 2024, barat Sumatra 2024–25, Laut Sulu 2022–23). Diganti F1b dan F1c.

### F1b · Validasi di lokasi analog: buoy CMEMS Australia utara & Korea

- **Status:** berjalan · **masuk di:** 8 · Validasi (menambah) · **batasan:** #7, 30
- **Masalah:** Tidak ada buoy tetap di Indonesia, tetapi metode perlu diuji terhadap pengukuran in situ di perairan yang karakternya mirip.
- **Konsep yang perlu dipahami:** Validasi di lokasi analog: rantai yang sama dijalankan di domain dengan buoy, lalu kesimpulannya dipindahkan dengan hati-hati. Kandidat tropis: Weipa 52121 (Teluk Carpentaria, laut dangkal semi-tertutup bermonsun, 2008–2026), Goodrich Bank (Laut Timor), Darwin/Fenton Patches dan Maningrida (Arafura), Cygnet Bay (Kimberley, pasut besar). Kandidat Korea: 36 buoy tetap KMA (2007–2026, Hs/Tp/arah) di Laut Kuning yang dangkal dan berpasut besar (analog Laut Jawa, tetapi beriklim sedang dengan musim dingin kuat dan topan), Selat Korea, dan Laut Timur. Drifter yang melintas Indonesia hanya pelengkap: singkat dan mutunya belum dicek.
- **Ukuran berhasil:** Bias, RMSE, SI Hs dan Tp di buoy; target disepakati sebelum hasil dilihat. Daftar kandidat: riset/buoy_cmems_asia.csv. TARGET TERKUNCI 2026-12-09 (disetujui PI sebelum hasil dilihat) untuk uji kalibrasi v0.1 di buoy lepas pantai domain A (2200185, 2200307): |bias| ≤ 0,05 m; rasio P99 kalibrasi/buoy 0,95–1,05; |bias| pada Hs buoy ≥ 3 m ≤ 0,3 m; dibandingkan dengan ERA5 tanpa kalibrasi. Kode kalibrasi dipakai apa adanya (tag v0.1-exploratory-prototype), tanpa penyetelan; hasil dilaporkan apa pun angkanya (PI: tidak cherry-picking).
- **Hasil:** Disetujui PI 2026-12-08 sebagai antrian 1 (REQUIRES EXPERIMENT). Langkah 1 (2026-12-09, riset/buoy.py, gambar F1b-01): di CMEMS, data Hs valid kebanyakan buoy baru mulai Sep 2023 (2200303 Apr 2025, 2200307 Okt 2025); hanya 2200102 (domain C) yang panjang, 2007–2026. Tp baru ada sejak 20 Nov 2025. Ada spike yang lolos QC good (mis. 17,8 m di 2200307, 15,0 m di 2200102). Langkah 2 (2026-12-09, riset/representatif.py, F1b-02): jam berdata buoy di domain A lebih tenang dari iklim 1995–2024 (badai/tahun 8,9→6,7 di 2200185; Hs tertinggi di bawah semua 30 maksimum tahunan di 2200303); di C, 2200102 mewakili iklim (17 tahun efektif). Data KMA 1996–kini butuh keanggotaan; PI memilih pilihan c (DR-48). Langkah 3 (2026-12-09, riset/validasi_era5.py, F1b-03, domain A saja): ERA5 TANPA kalibrasi meremehkan Hs di buoy lepas pantai ±30 % (Incheon bias −0,26 m, kuantil ERA5/buoy ±0,69; KOB163 −0,29 m), makin besar pada Hs tinggi (−1,6 m di kelas 3,5–4 m); buoy dekat pantai bias ±0. Langkah 4 (2026-12-09, riset/uji_kalibrasi.py, F1b-04): kalibrasi v0.1 apa adanya vs target terkunci (commit 6866d3d) → 1 dari 3 target lulus di kedua buoy. Incheon: bias −0,26→+0,003 m ✓, rasio P99 0,65→0,946 ✗ (target ≥ 0,95), bias Hs ≥ 3 m −1,52→−0,54 m ✗. KOB163: bias −0,29→−0,015 m ✓, P99 0,61→0,88 ✗, bias Hs ≥ 3 m −2,10→−1,34 m ✗ (1 tahun data, spike belum disaring). Langkah 5 (2026-12-09, DR-49 S1 + S4 disetujui PI): ulang dengan saringan. Incheon tidak ada yang dibuang, hasil identik. KOB163 176 jam dibuang (Jul–Okt 2026): kalibrasi RMSE 0,42→0,25 m, r 0,84→0,94, rasio P99 0,88→0,91, bias Hs ≥ 3 m −1,34→−0,55 m, kini setara Incheon. Tetap 1 dari 3 target di kedua buoy: kegagalan ekor berasal dari bentuk koreksi linear, bukan dari spike.

### F1c · Validasi Tp & arah dengan spektrum satelit (CMEMS 014_006)

- **Status:** usulan AI · PENDING REVIEW · **masuk di:** 8 · Validasi (menambah) · **batasan:** #4, 7, 13
- **Masalah:** Periode dan arah ERA5 di batas belum pernah diuji; data ini juga independen dari altimeter IMOS yang dipakai kalibrasi.
- **Konsep yang perlu dipahami:** Spektrum gelombang dari SAR Sentinel-1 dan CFOSAT SWIM (produk L3 multi-tahun WAVE_GLO_PHY_SPC_L3_MY_014_006); partisi swell. Isi dan cakupan produk perlu dicek dulu (umumnya laut terbuka, swell panjang).
- **Ukuran berhasil:** Bias Tp dan arah ERA5 di titik batas terhadap spektrum satelit; menentukan perlu tidaknya kalibrasi periode (#4).
- **Hasil:** belum

### F1d · Validasi multi-satelit: kalibrasi & validasi dari misi berbeda

- **Status:** usulan AI · PENDING REVIEW · **masuk di:** 8 · Validasi (mengubah) · **batasan:** #7, 30
- **Masalah:** IMOS sudah multi-misi, tetapi semua misi dipakai untuk kalibrasi sekaligus validasi, jadi validasi tidak independen. Produk CMEMS lain (CCI 014_005, CNES 014_008, NRT 014_001) memproses ulang misi yang sama, sehingga hanya independen di pengolahan, bukan di pengukuran.
- **Konsep yang perlu dipahami:** Validasi silang leave-one-mission-out: kalibrasi dengan satu kelompok misi (mis. Jason, CryoSat-2, SARAL), validasi dengan kelompok lain (mis. Sentinel-3A/B, Sentinel-6, SWOT nadir) yang tidak pernah dilihat kalibrasi, digabung dengan pemisahan tahun. Altimeter mode SAR (Sentinel-3/6, CryoSat-2) dan produk CMEMS 1 km umumnya lebih baik dekat pantai. Tetap hanya Hs (dan U10), bukan Tp atau arah.
- **Ukuran berhasil:** Bias, RMSE, SI, slope₀ Hs pada misi uji; dibanding validasi lama yang memakai misi sama. Bila selisihnya kecil, validasi lama tidak bias; bila besar, angka validasi lama terlalu optimis. Tambahan: perbandingan IMOS vs CCI pada lintasan yang sama sebagai ukuran ketidakpastian observasi.
- **Hasil:** belum

### F2a · Batas spektral per partisi (HyWaves)

- **Status:** usulan AI · PENDING REVIEW · **masuk di:** 5a · Syarat batas per kasus (mengubah) · **batasan:** #13, 14, 26
- **Masalah:** Satu puncak JONSWAP dan Tp = Tm−1,0/0,90 untuk semua kondisi; laut bimodal dipaksa satu puncak.
- **Konsep yang perlu dipahami:** Spektrum, partisi swell/wind sea, superposisi linear (tab Teori bagian 7–8).
- **Ukuran berhasil:** Galat Tp dan arah terhadap SWAN spektral penuh dan buoy turun dibanding alur sekarang; Hs tidak memburuk.
- **Hasil:** belum

### F3a · Residu muka air non-pasut (D-Flow FM)

- **Status:** usulan AI · PENDING REVIEW · **masuk di:** 3 · Fitur & PCA (menambah) · **batasan:** #10
- **Masalah:** Muka air hanya pasut; saat badai kedalaman diremehkan.
- **Konsep yang perlu dipahami:** Komponen muka air: pasut, surge, musiman.
- **Ukuran berhasil:** Hs dekat pantai saat badai berubah sesuai muka air; validasi silang tidak memburuk.
- **Hasil:** belum

### F3b · Medan angin sebagai prediktor

- **Status:** usulan AI · PENDING REVIEW · **masuk di:** 3 · Fitur & PCA (menambah) · **batasan:** #9
- **Masalah:** Satu angin untuk seluruh domain.
- **Konsep yang perlu dipahami:** Pembangkitan lokal oleh angin, fetch (tab Teori bagian 8); EOF medan angin.
- **Ukuran berhasil:** Galat terhadap benchmark non-stasioner (0,072 m) turun.
- **Hasil:** belum

### F4a · Produk downtime / jendela kerja

- **Status:** usulan AI · PENDING REVIEW · **masuk di:** Produk (menambah) · **batasan:** #32
- **Masalah:** Belum ada produk persistensi dan jendela kerja yang diminta proyek.
- **Konsep yang perlu dipahami:** Analisis persistensi dan kriteria operasi.
- **Ukuran berhasil:** Hasil cocok dengan perhitungan manual dari deret per jam di satu titik.
- **Hasil:** belum

### F4b · Ekstrem: kejadian sintetik lewat RBF (Gouldby)

- **Status:** usulan AI · PENDING REVIEW · **masuk di:** 6 · RBF titik (menambah) · **batasan:** #28
- **Masalah:** 30 tahun belum cukup untuk periode ulang panjang.
- **Konsep yang perlu dipahami:** Nilai ekstrem multivariat; RBF sebagai fungsi transfer kejadian sintetik.
- **Ukuran berhasil:** Periode ulang dekat pantai stabil terhadap jumlah kejadian sintetik; kejadian di luar awan kasus ditandai.
- **Hasil:** belum

Nomor batasan merujuk ke [BATASAN.md](BATASAN.md). Riwayat perubahan ada di [CHANGELOG.md](CHANGELOG.md).
