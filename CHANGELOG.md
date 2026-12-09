# Log pengembangan Konfersi Hybrid Wave

Catatan perubahan halaman dan metode, terbaru di atas. Setiap perubahan dicatat di sini **dan** di-commit,
sehingga riwayat lengkapnya juga bisa dilihat dengan `git log` di Codespaces.

Format tiap entri:

```
## [versi] — YYYY-MM-DD
### Ditambahkan | Diubah | Diperbaiki | Dihapus | Metode
- apa yang berubah, kenapa, dan berkas yang tersentuh
```

Bagian **Metode** dipakai untuk perubahan algoritma downscaling. Perubahan seperti itu juga wajib diterapkan di
`backend/` dan di paket `swan_hybrid` (repo `hybrid-wave`), lalu dicatat di sini dengan nomor commit kedua repo.

---

## [0.20.1] — 2026-12-09

### Metode
- **Syarat (1) DR-15 diputuskan PI.**
  - L4 012_006 dipakai **apa adanya, tanpa koreksi sambungan**. Koreksi lompatan ditolak karena "malah jadi aneh".
  - Penyimpangan dari aturan pra-registrasi homogenitas dicatat di `UJI_HOMOGENITAS.md`: lompatan ≤ 0,10 m/s diterima sebagai keterbatasan.
  - DR-15 tetap REQUIRES EXPERIMENT sampai syarat (2), uji angin di lebih banyak buoy, selesai.

## [0.20.0] — 2026-12-09

### Ditambahkan
- **Uji homogenitas sambungan CMEMS L4 012_006** (`riset/homogenitas.py`, `riset/homogenitas_L4.json`, gambar F1b-09). Ini syarat DR-15; pra-registrasi `UJI_HOMOGENITAS.md` (c867155).
  - Uji 1 (tumpang tindih 2007–2009) lulus di 4/4 titik: bias −0,13 … +0,07 m/s, rasio P99 0,98–1,00.
  - Δ lompatan (2008–2020 vs 1995–2007) ≤ 0,10 m/s di semua titik; lulus.
  - Uji Pettitt menemukan patahan signifikan dalam ±12 bulan dari sambungan di Deokjeokdo (2008-08) dan Pungdo (2007-03).
  - **Kesimpulan menurut aturan: tidak homogen (2/4), diserahkan ke PI.**
- Tab Calculation: entri **uji titik patah Pettitt**, contoh Deokjeokdo.

### Diubah
- **Riwayat repo ditulis ulang atas persetujuan PI** untuk menghapus cache IMOS (`data/`, ±550 MB) yang ikut ter-commit sejak a96a472.
  - Pembersihan dengan `git filter-repo`; repo kini 5,8 MB.
  - Backup lengkap sebelum penulisan ulang: `konfersi-hybrid-wave_backup_2026-12-09.bundle` di folder induk (lokal).
  - Hash commit sejak a96a472 berubah. Tag `phase0-start` tidak berubah.
  - Codespace lama perlu `git fetch && git reset --hard origin/main` atau dibuat ulang.

## [0.19.4] — 2026-12-09

### Metode
- **DR-15 → REQUIRES EXPERIMENT** (keputusan PI). Kandidat angin = CMEMS L4 012_006.
  - Dasar: F1b-08. L4 lebih baik dari ERA5 asli untuk angin kuat di 4/4 buoy domain A, dan tersedia di dekat pantai.
  - Syarat sebelum dipakai:
    1. uji homogenitas sambungan dataset 0,25° (1994–2009) dan 0,125° (2007–2026) di periode tumpang tindih 2007–2009;
    2. uji angin di lebih banyak buoy.
  - Antrian 1–5 tidak berubah.

## [0.19.3] — 2026-12-09

### Diubah
- Pendahuluan Choi dkk. (2022) dari teks yang ditempel PI:
  - Buoy KMA Donghae: anemometer ±5 m dan angin rata-rata 10 menit.
  - **Hs dan Tp dihitung dari spektrum** (FFT 1.024 sampel 1 Hz). Ini bertentangan dengan Kang dkk. (2015), yang menyebut H1/3.
  - Bukti DR-50 diperbarui; tetap PENDING. Tinggi 5 m terverifikasi dan berada dalam rentang sensitivitas uji angin, sehingga kesimpulannya tidak berubah.

## [0.19.2] — 2026-12-09

### Ditambahkan
- Matriks literatur: + Choi dkk. (2022), IJOPE, doi:10.17736/ijope.2022.hc26, tingkat abstrak (teks lengkap berbayar).
  - Makalah ini mengonversi angin dan gelombang buoy KMA ke periode acuan dan ketinggian berbeda dengan profil NPD (DNV GL).
  - Klaim tinggi sensor 5,0 m dari teks yang ditempel PI belum terverifikasi.
- `UJI_ANGIN.md`: batasan baru. Periode rata-rata (buoy 10 menit vs ERA5 per jam) belum dikoreksi.

## [0.19.1] — 2026-12-09

### Ditambahkan
- **Spesifikasi buoy KMA** dari Kang dkk. (2015), J. Environ. Sci. Int., doi:10.5322/JESI.2015.24.3.291:
  - Tinggi sensor angin 3,6–4,4 m, sehingga asumsi 4 m di uji angin terdukung.
  - **Hs KMA didefinisikan sebagai H1/3 (zero-crossing)**, bukan Hm0 spektral seperti model.
- **DR-50 baru (PENDING REVIEW)**: apakah Hs buoy dikonversi ke Hm0 sebelum validasi.
- Matriks literatur: + Kang dkk. (2015). `SUMBER_DATA_KOREA.md` dan `UJI_ANGIN.md` diperbarui.

## [0.19.0] — 2026-12-09

### Ditambahkan
- **Uji data angin terhadap buoy domain A** (`riset/angin.py`, `riset/angin_A.json`, gambar F1b-08), mengikuti pra-registrasi `UJI_ANGIN.md` (commit 10845ff).
  - Produk yang diuji: ERA5 asli, ERA5 + koreksi angin v0.1 (dari angin altimeter IMOS), dan CMEMS L4 012_006.
  - Bias pada angin kuat (U10 buoy ≥ 10 m/s), dengan anemometer diasumsikan setinggi 4 m:

    | Buoy | ERA5 asli | ERA5 + koreksi v0.1 | L4 012_006 |
    |---|---|---|---|
    | Incheon | −1,18 | −0,85 | **−0,64** |
    | KOB163 | −1,03 | **−0,27** | −0,56 |
    | Deokjeokdo | −1,02 | tidak tersedia (0 pasangan) | **−0,03** |
    | Pungdo | −1,60 | tidak tersedia (0 pasangan) | **−0,61** |

  - Semua produk meremehkan angin kuat. **ERA5 asli paling buruk di keempat buoy.** Urutannya sama untuk z = 3 m dan 5 m.
  - **L4 vs koreksi v0.1: tidak tegas** (aturan pra-registrasi): L4 lebih baik di Incheon, v0.1 lebih baik di KOB163.
  - Koreksi v0.1 tidak tersedia di dua buoy dekat pantai, karena tidak ada pasangan altimeter ≥ 20 km dari pantai dalam 25 km. L4 tersedia di semua titik.
  - RMSE keseluruhan justru terkecil pada ERA5 asli (selisih ≤ 0,15 m/s). Koreksi memperbaiki angin kuat dengan sedikit menambah sebaran.
  - **Tinggi anemometer tidak tercatat** dan pengaruhnya sebesar selisih antarproduk. Tanpa penyetaraan, bias angin kuat ERA5 asli di Incheon −0,18 m/s; dengan z = 4 m, −1,18 m/s. Spesifikasi buoy KMA perlu dicari.
- Tab Calculation: entri **penyetaraan tinggi angin (profil log)** dengan contoh buoy Incheon saat badai 27 Nov 2024. Tab Dokumen: kedua pra-registrasi.

## [0.18.0] — 2026-12-09

### Ditambahkan
- **Pembanding WAVERYS vs ERA5** (`riset/waverys.py`, `riset/waverys_A.json`, gambar F1b-06), atas permintaan PI. Ini diagnostik, bukan uji lulus/gagal.
  - WAVERYS = CMEMS GLOBAL_MULTIYEAR_WAV_001_032 (0,2°, tiap 3 jam), diinterpolasi ke per jam.
  - Buoy domain A dengan saringan S1 + S4; IMOS pada 1.233 pasangan kolokasi titik Incheon.

  | Terhadap | ERA5 asli (RMSE / r) | WAVERYS (RMSE / r) | ERA5 terkalibrasi (RMSE / r) |
  |---|---|---|---|
  | Buoy Incheon | 0,39 / 0,94 | 0,45 / 0,94 | **0,22 / 0,94** |
  | Buoy KOB163 | 0,40 / 0,94 | 0,52 / 0,92 | **0,23 / 0,94** |
  | Buoy Deokjeokdo | **0,20** / 0,89 | 0,22 / 0,87 | — |
  | Buoy Pungdo | **0,12** / 0,81 | 0,13 / 0,80 | — |
  | IMOS (tidak independen) | 0,46 / 0,88 | 0,40 / 0,91 | 0,32 / 0,89 (in-sample) |

  - **WAVERYS, walau gridnya lebih halus (0,2° vs 0,5°), tidak lebih baik dari ERA5 terhadap buoy.** Di buoy lepas pantai WAVERYS malah lebih rendah: rasio P99 0,57 (Incheon) vs ERA5 0,65.
  - Terhadap IMOS, WAVERYS sedikit lebih baik dari ERA5 asli. Ini wajar karena keduanya mengasimilasi altimeter, jadi bukan bukti independen.
  - ERA5 terkalibrasi tetap terbaik di buoy lepas pantai.
- Tab Calculation: entri **interpolasi waktu (3-jam → per jam)** dengan contoh WAVERYS saat badai 27 Nov 2024.

## [0.17.1] — 2026-12-09

### Ditambahkan
- Penelusuran awal literatur kalibrasi ERA5 dengan altimeter IMOS (`RESEARCH_GAP_CANDIDATES.md`). Matriks literatur: + Fanti dkk. (2023), tingkat abstrak, metadata dicek di Crossref.
- Temuan yang perlu diverifikasi:
  - IMOS dikalibrasi terhadap buoy > 50 km dari pantai.
  - ERA5 mengasimilasi Hs altimeter.

## [0.17.0] — 2026-12-09

### Metode
- **Validasi ERA5 dan uji kalibrasi diulang dengan saringan DR-49 (S1 + S4)**. Versi tanpa saringan tetap tercatat; target tidak berubah (commit 6866d3d).

  | Buoy | Jam dibuang | Kalibrasi: bias | RMSE | r | Rasio P99 (0,95–1,05) | Bias Hs ≥ 3 m (±0,3) |
  |---|---|---|---|---|---|---|
  | Incheon, tanpa / dengan saringan | 0 | +0,003 / +0,003 ✓ | 0,22 / 0,22 | 0,94 / 0,94 | 0,946 / 0,946 ✗ | −0,54 / −0,54 ✗ |
  | KOB163, tanpa / dengan saringan | 176 (2,6 %) | −0,015 / +0,007 ✓ | 0,42 / **0,25** | 0,84 / **0,94** | 0,881 / 0,912 ✗ | −1,34 / **−0,55** ✗ |

  - Sesudah saringan, KOB163 berperilaku sama dengan Incheon. Hasil KOB163 yang lebih buruk sebelumnya berasal dari periode sensor bermasalah (Jul–Okt 2026).
  - Kegagalan ekor (P99 dan Hs ≥ 3 m) tetap ada di kedua buoy. Penyebabnya bentuk koreksi linear (antrian 3, DR-13/14), bukan spike.

### Ditambahkan
- **Manual QARTOD gelombang (U.S. IOOS 2015, PDF dari PI) dibaca** untuk bagian uji LT (Test 14–21). Matriks literatur naik ke tingkat *penuh*.
  - S1 sejalan dengan Test 20 *Rate of Change* (wajib; contoh ambang 2 m antar-rekaman).
  - S4 sejalan dengan Test 18 *Low-Frequency Energy* (wajib) dan Test 19 rentang periode (contoh Tp maks 16 s).
  - **Perbedaan:**
    - QARTOD hanya memberi flag *suspect* pada Tp yang di luar rentang. Kita membuang seluruh jam, termasuk Hs.
    - Uji wajib Test 16 *Flat Line* dan Test 19 rentang Hs belum kita pakai.
    - Hitungan cepat (tidak dipakai): Flat Line akan menandai ribuan jam karena Hs dibulatkan 0,1 m, sehingga EPS harus dipilih hati-hati seperti peringatan manual. Hs > 8 m hanya 4 jam, seluruhnya di KOB163.
  - Semua ambang di manual bersifat *operator-defined, location dependent*.

## [0.16.1] — 2026-12-09

### Metode
- **DR-49 APPROVED (PI: "Boleh S1 + S4")**: saringan buoy tambahan terdiri atas S1 (Hs menyimpang > 3 m dari median ±3 jam) dan S4 (jam dengan Tp ≥ 20 s).
  - Hasil validasi selanjutnya dilaporkan dengan dan tanpa saringan.
  - Hasil F1b-04 tanpa saringan tetap tercatat.
- Matriks literatur: U.S. IOOS QARTOD (2015) ditambahkan dengan tingkat *metadata*.
  - Manual ini memuat kategori uji spike dan uji rentang, tetapi isinya belum dibaca.
  - Ambang kita bukan dari manual ini.

## [0.16.0] — 2026-12-09

### Ditambahkan
- **DR-49: lima kandidat saringan data buoy** (`riset/spike.py`, `riset/spike_A.json`, gambar F1b-05), dievaluasi di buoy domain A.
  - Kandidat dinilai dari **kewajaran data buoy sendiri, bukan dari efeknya pada skor validasi**, dan ERA5 tidak dipakai (agar tidak melingkar).
  - Temuan:
    - Hampel (S2) menandai puncak asli karena Hs dibulatkan 0,1 m.
    - Hmax < Hs (S3) hanya terjadi di laut tenang, akibat pembulatan.
    - **Tp ≥ 20 s (S4) menandai 176 jam KOB163, seluruhnya Juli–Oktober 2026**, termasuk Hs 17,8 m dan 8–9 m. Pada jam ber-Tp normal, Hs tertinggi KOB163 5,1 m. Kesimpulan: kemungkinan derau sensor frekuensi rendah.
    - Dua badai asli (Incheon 6 Nov 2023, KOB163 10 Jan 2026) tidak ditandai oleh kandidat mana pun.
- Tab Calculation: "Deteksi spike" kini punya lima turunan (S1–S5) dengan contoh nyata. Termasuk rasio Hmax/Hs teori Rayleigh (≈ 1,63; median terukur 1,50–1,54) dan Tp dari kelas frekuensi spektrum.

## [0.15.0] — 2026-12-09

### Ditambahkan
- **Tab Calculation** (`riset/hitungan.py` → `src/calc_section.html`, versi teks `CALCULATION.md`), atas permintaan PI.
  - Halaman khusus berisi setiap metode hitung yang dipakai riset, tersusun bertingkat: **bab → metode → turunan**.
  - Empat bab:
    - *Data & Quality Control*: quality flag, kelengkapan, deteksi spike, kolokasi per jam dan kolokasi satelit.
    - *Distribution Statistics*: persentil, peluang terlampaui, declustering, representativitas, Q–Q.
    - *Calibration*: QM linear → menaksir a dan b, per sektor arah, regresi vs QM; uji silang genap → ganjil.
    - *Validation Metrics*: bias, RMSE, SI, r, rasio P99, bias per kelas Hs.
  - Setiap entri memuat: kenapa dipakai, rumus, variabel, **contoh hitungan nyata langkah demi langkah dari data kita**, hasil untuk seluruh data, batasan, dan tautan ke kode/MF/keputusan. Contoh yang dipakai: 6 jam badai Incheon 27 Nov 2024, lintasan CFOSAT saat badai yang sama, dan spike nyata Chilbaldo 2011.
  - Angka "seluruh data" dihitung ulang dan dicocokkan otomatis (assert) dengan `riset/uji_kalibrasi_A.json`.
  - Istilah Inggris dicantumkan untuk latihan IELTS.
- `riset/uji_kalibrasi.py` kini juga menyimpan pasangan kolokasi (`riset/kolokasi_titik_incheon.csv`) dan satu contoh lintasan. Hasil uji tidak berubah.

## [0.14.0] — 2026-12-09

### Metode
- **Uji independen pertama kalibrasi v0.1 terhadap buoy** (`riset/uji_kalibrasi.py`, `riset/uji_kalibrasi_A.json`, gambar F1b-04).
  - Kalibrasi dihitung dari satelit saja dengan kode v0.1 apa adanya: 1.233 lintasan, 17 misi, 4 sektor valid, kemiringan a = 1,17–1,55.
  - Buoy hanya menilai. Target dikunci sebelum uji (commit 6866d3d).
  - **Hasil: 1 dari 3 target lulus di kedua buoy.**

    | Buoy | Bias rata-rata | Rasio P99 (target 0,95–1,05) | Bias Hs ≥ 3 m (target ±0,3) |
    |---|---|---|---|
    | 2200185 Incheon | −0,262 → **+0,003 ✓** | 0,648 → **0,946 ✗** | −1,52 → **−0,54 ✗** |
    | 2200307 KOB163 | −0,286 → **−0,015 ✓** | 0,614 → **0,881 ✗** | −2,10 → **−1,34 ✗** |

  - Kesimpulan apa adanya: koreksi linear memperbaiki kondisi rata-rata (RMSE Incheon 0,40 → 0,22 m), tetapi gelombang besar masih diremehkan.
  - Rasio P99 Incheon 0,946 dicatat **gagal** walau hanya 0,004 di bawah target. Target tidak dibulatkan.
  - Bukti ini masuk antrian 3 (DR-13/14, bentuk kalibrasi). Tidak ada penyetelan yang dicoba.
  - Kartu H1 diberi catatan uji independen; status tidak diubah.

## [0.13.1] — 2026-12-09

### Metode
- **Target uji kalibrasi dikunci sebelum hasil dilihat** (pra-registrasi, kartu F1b):
  - Ruang lingkup: kalibrasi v0.1 diuji di buoy lepas pantai domain A (2200185, 2200307).
  - Target: |bias| ≤ 0,05 m; rasio P99 kalibrasi/buoy 0,95–1,05; |bias| pada Hs ≥ 3 m ≤ 0,3 m.
  - Kode kalibrasi dipakai apa adanya dari tag `v0.1-exploratory-prototype`, tanpa penyetelan. Hasil dilaporkan apa pun angkanya (permintaan PI).
  - Commit ini dibuat sebelum uji dijalankan.

## [0.13.0] — 2026-12-09

### Metode
- **DR-48 APPROVED (PI: "c aja")**: validasi in situ memakai CMEMS (2023–2026), 2200102 (2007–2026), dan altimeter terpisah per misi untuk kejadian ekstrem. Keterbatasan domain A pada badai besar dicatat.
- **DR-49 baru (PENDING REVIEW)**: saringan spike buoy selain QC CMEMS.

### Ditambahkan
- **F1b langkah 3: validasi Hs ERA5 tanpa kalibrasi terhadap buoy, khusus domain A** (`riset/validasi_era5.py`, `riset/validasi_era5_A.json`, gambar F1b-03).
  - Domain C sengaja tidak dilihat agar tetap independen.
  - Buoy lepas pantai: ERA5 **meremehkan** Hs sekitar 30 %, dan selisihnya makin besar pada Hs tinggi (bias −1,6 m di kelas 3,5–4 m).
    - Incheon: bias −0,26 m, RMSE 0,40 m, r 0,94.
    - KOB163: bias −0,29 m.
  - Buoy dekat pantai: bias mendekati 0. Perbandingan ini kurang bermakna karena titik ERA5 berjarak 19–26 km dan buoy berada di perairan yang sudah tertransformasi.
  - Aturan spike sederhana (> 3 m dari median ±3 jam) hanya menemukan 1 titik. Spike yang terisolasi, misalnya 17,8 m, tidak tertangkap karena tidak punya tetangga; ini dicatat untuk DR-49.

## [0.12.0] — 2026-12-09

### Ditambahkan
- **F1b langkah 2: cek representativitas** (`riset/representatif.py`, `riset/representatif.json`, gambar F1b-02).
  - Sebaran Hs ERA5 di titik tiap buoy dibandingkan antara iklim 1995–2024 dan jam-jam yang benar-benar punya data buoy valid.
  - Domain A: periode data buoy **lebih tenang** dari iklim.
    - 2200185: badai/tahun 8,9 → 6,7; Hs tertinggi hanya peringkat 28 dari 30 maksimum tahunan.
    - 2200303: badai/tahun 9,9 → 4,6; Hs tertinggi di bawah semua 30 maksimum tahunan.
  - Domain C: 2200102 (17 tahun efektif) mewakili iklim dengan baik. 2200298/2200297 belum mencakup kejadian topan besar: Hs tertinggi ERA5 di sana 9,5 dan 11,3 m, sedangkan periode buoy maksimum ±5 m.
  - Catatan T-14: dataset ERA5 timeseries mengembalikan Hs di titik grid **0,5°** (mis. 125,5°BT 37,0°LU), bukan 0,25°. 2200185 dan 2200307 berbagi satu titik ERA5.
- `SUMBER_DATA_KOREA.md` (tab Dokumen): data buoy KMA tersedia **1996–kini** di KMA Open MET Data Portal (gratis, wajib login, unduhan jam maks. 1 tahun per permintaan) dan lewat Open API data.go.kr (dataset 15139440, butuh kunci API). Dilengkapi pemetaan kode CMEMS → nomor stasiun KMA.

## [0.11.0] — 2026-12-09

### Ditambahkan
- **F1b langkah 1: mengenali data buoy** (`riset/buoy.py`, `riset/buoy_inventaris.csv/.json`, gambar F1b-01 di tab Penelitian). Ini hanya analisis data; model tidak diubah.
  - Tujuh buoy KMA dari berkas riwayat CMEMS: domain A (2200101, 2200303 di dalam; 2200185, 2200307 lepas pantai) dan domain C (2200102 di dalam; 2200298, 2200297 di tepi).
  - Temuan: periode di katalog (2007–2026) **tidak sama** dengan data Hs valid.
    - Di CMEMS, sebagian besar buoy baru punya data sejak Sep 2023; 2200303 sejak Apr 2025, 2200307 sejak Okt 2025.
    - Hanya 2200102 (domain C) yang punya rekaman panjang, 2007–2026, dengan kelengkapan 86 %.
  - Tp baru tersedia sejak 20 Nov 2025 di semua buoy, sehingga validasi Tp hanya bisa memakai ±1 tahun data.
  - Ada spike Hs yang lolos QC "good" (17,8 m di 2200307; 15,0 m dan 11,0 m di 2200102). Saringan tambahan perlu diputuskan PI sebelum validasi.
- Kartu F1b berstatus *berjalan*.

## [0.10.1] — 2026-12-09

### Ditambahkan
- `ENGLISH_LOG.md`: latihan bahasa Inggris akademik PI (target IELTS 7) yang diambil dari pertanyaan riset. Tiap jawaban dinilai terpisah untuk sains dan bahasa (TR, CC, LR, GRA), disertai versi band 7+ dan tabel pola kesalahan. Tampil di tab Dokumen, grup *Bahasa Inggris*. Entri pertama: E-01 (domain A vs C).

## [0.10.0] — 2026-12-09

### Diubah
- **Tata letak halaman dirombak** atas permintaan PI (tampilan sebelumnya berantakan):
  - 11 tab dalam satu baris yang terpotong diganti **sidebar navigasi berkelompok**: Riset aktif (Dashboard, Alur & log, Penelitian, Dokumen), Belajar (Teori, Metode), Literatur. Di HP sidebar menjadi menu laci (☰).
  - App bar tetap di atas dengan nama tab aktif; halaman pertama kini Dashboard riset.
  - Judul halaman seragam di semua tab (tanpa kotak); konten tidak lagi menempel ke menu (padding `main` sebelumnya tertimpa `.wrap`).
- **Dashboard riset** disusun ulang menurut hierarki: angka utama (keputusan disetujui PI) dengan bar komposisi status → tiga ringkasan → antrian tinjauan PI bertahap → kartu komponen K1–K9 (kemajuan tinjauan, hitungan, lokasi kode dilipat) → register keputusan dengan pencarian, saringan komponen/status/asal, dan rincian yang bisa dibuka per baris. Status selalu memakai ikon + label, bukan warna saja. Tautan langsung ke satu keputusan: `#dr=DR-11`.
- **Dokumen**: dua panel (daftar dokumen di kiri, isi di kanan); di HP daftar menjadi menu pilihan. Dokumen pertama langsung terbuka (sebelumnya tertahan "Memuat…").
- Tab Penelitian: domain A dan C ditampilkan beserta perannya.

## [0.9.2] — 2026-12-08

### Metode
- **Domain studi disetujui PI** (DR-45, DR-46 → APPROVED): dua domain dengan peran berbeda.
  - **A, Teluk Gyeonggi:** domain pengembangan. Kalibrasi, validasi, dan penyetelan dilakukan di sini.
  - **C, barat daya (Mokpo–Jindo):** domain uji independen. Rantai dari A dipakai tanpa disetel ulang, untuk melihat apakah metode tetap bekerja di lokasi yang tidak ikut dipakai saat pengembangan.
  - `riset/lokasi.json` mencatat peran tiap domain; kartu S1 diperbarui.

## [0.9.1] — 2026-12-08

### Ditambahkan
- Tab **Dokumen**: semua dokumen Markdown repo dibaca langsung di halaman (rumus, tabel, dan diagram ikut dirender).
  Isinya brief Phase 0 (`BRIEF_PHASE0.md`, teks asli dari PI), sembilan deliverable Phase 0, serta ALUR, BATASAN, PENELITIAN, CHANGELOG, dan README.
  Tautan langsung: `index.html#doc=NAMA`. Sumber: `audit/docs_html.py`.
- **Tinjauan PI pertama** dicatat di `audit/register.py` (`REVIEW_PI`) dan tampil di register serta tab Dashboard Riset (kolom *Catatan PI*, saringan *antrian PI*):
  - antrian 1: DR-11 dan DR-41 → **REQUIRES EXPERIMENT**, diuji dengan buoy KMA (F1b) dan validasi silang antar misi satelit (F1d);
  - antrian 2: DR-33 (cek kasus SWAN gagal/konvergensi), setelah antrian 1 selesai;
  - antrian 3: DR-13, DR-14 (bentuk kalibrasi); antrian 4: DR-27, DR-29 (syarat batas spektral); antrian 5: DR-24 (jumlah kasus M).
  - Antrian 2–5 tetap PENDING REVIEW sampai giliran.

### Diperbaiki
- Log pengembangan di tab Alur & Log menampilkan sisa blok kode contoh format; blok kode kini dilewati.

## [0.9.0] — 2026-12-08

### Ditambahkan
- **Research Phase 0: audit metodologi dan alih pengetahuan.** Model dibekukan sebagai *exploratory prototype*:
  - tag `v0.1-exploratory-prototype` di repo hybrid-wave (commit `0043330`) dan `phase0-start` di repo ini;
  - arsip backend + SHA-256 di folder UI Simulation.
- Dokumen Phase 0: `MODEL_ARCHITECTURE.md`, `METHODOLOGY_AUDIT.md` (temuan T-01–T-22), `MATHEMATICAL_FOUNDATION.md` (MF-1–MF-24),
  `WORKED_CALCULATIONS.md` (16 kalkulasi manual vs kode), `METHODOLOGICAL_DECISION_REGISTER.md` (DR-01–DR-47),
  `LITERATURE_MATRIX.md`, `RESEARCH_GAP_CANDIDATES.md`, `AI_CONTRIBUTION_LOG.md`, `RESEARCH_PROGRESS_DASHBOARD.md`.
- Tab **Dashboard Riset**: status komponen, pemahaman PI, verifikasi, dan 47 keputusan dengan saringan per asal.
- Skrip `audit/worked.py`, `audit/register.py`, `audit/dashboard_html.py`.

### Diperbaiki
- Tab Metode: atribusi kolokasi ke "Campos, Lodise, Ribal & Young" terlalu luas. Kini menyebut skema tiap naskah dan menandai pilihan AI (DR-12).
- Status intervensi "rencana" diganti "usulan AI · PENDING REVIEW", karena belum ada yang disetujui PI.

### Metode
- Tidak ada perubahan metode, parameter, atau hasil. Semua 47 keputusan berstatus PENDING REVIEW.

## [0.8.0] — 2026-12-08

### Metode
- **S1 — lokasi studi pindah ke Laut Kuning (pantai barat Korea)** karena perairan Indonesia tidak punya buoy gelombang.
  - Dipilih karena ada 36 buoy tetap KMA (2007–2026) dengan Hs, Tp, dan arah.
  - Dua kandidat domain SWAN: A (Teluk Gyeonggi) dan C (pesisir barat daya). Domain belum diputuskan; syarat pemilihannya ada di kartu S1.

### Ditambahkan
- **Gambar penelitian otomatis** (`riset/peta.py`). Setiap gambar dicatat di `riset/gambar/manifest.json` beserta tahap progresnya, lalu tampil di tab **Penelitian** dan di `PENELITIAN.md`.
  - Kaidah kartografi tiap peta: grid koordinat, panah utara, skala batang, legenda, peta indeks, proyeksi/datum, sumber data, dan tanggal.
  - S1-01: peta regional dengan batimetri GEBCO, buoy KMA, titik grid ERA5 0,5°, dan kandidat domain.
  - S1-02: inventaris periode data buoy.
  - S1-03: titik ukur altimeter IMOS tahun 2024 per misi, dengan radius kolokasi 50 km.
- Codespaces memasang dependensi gambar (`riset/requirements.txt`) dan membuka `PENELITIAN.md`.

### Catatan data
- Posisi buoy 2200108 tidak konsisten antar katalog: 126,25°BT di indeks berkas vs 125,75°BT di indeks platform. Di peta ditandai segitiga terbalik dengan panah.

## [0.7.0] — 2026-12-08

### Ditambahkan
- Tab **Alur & Log** di halaman: flowchart, daftar intervensi dengan kartu belajar, dan log pengembangan ini (dirender dari `CHANGELOG.md`). Sebelumnya flowchart tersembunyi di bawah tab Metode.
- Rencana **F1d — validasi multi-satelit**:
  - kalibrasi dan validasi memakai kelompok misi altimeter yang berbeda (leave-one-mission-out), digabung dengan pemisahan tahun;
  - perbandingan IMOS vs produk CMEMS (CCI 014_005, CNES 014_008, NRT 014_001 termasuk versi 1 km) sebagai ukuran ketidakpastian observasi.

### Diperbaiki
- Pencarian buoy CMEMS sebelumnya hanya memakai kode `VHM0`/`VAVH`, sehingga buoy berkode `VGHS` (dipakai KMA Korea, Taiwan, dan banyak drifter) terlewat.
  - Diulang dengan ketiga kode. Kesimpulan tetap: tidak ada buoy tetap di perairan Indonesia, Selat Malaka, maupun Laut Cina Selatan bagian selatan.
  - Ada beberapa drifter yang melintas singkat di Laut Sawu, barat Sumatra, dan Laut Sulu.
  - `riset/buoy_cmems_asia.csv` diperluas ke 25°S–45°N, 90–160°E dan dikelompokkan per wilayah serta jenis (tetap/drifter).
- F1b menambah kandidat Korea: 36 buoy tetap KMA, 2007–2026.

## [0.6.0] — 2026-12-08

### Ditambahkan
- **Flowchart metode + riwayat intervensi** (`ALUR.md`, diagram di tab Metode; sumber `src/alur.py`).
  - Alur utama memakai simbol standar: terminal, data, proses, dan keputusan. Keputusannya diambil dari `pipeline.py`: sisi laut terbuka, pasangan altimeter ≥ 60, kasus valid ≥ max(20; 0,8·M), peta 2D diminta.
  - Tiap intervensi menempel ke langkah yang diubah atau ditambah, dengan status rencana, berjalan, berhasil, gagal, atau batal. Yang gagal/batal dicoret, tidak dihapus.
  - Tiap intervensi punya kartu belajar (masalah, konsep, ukuran berhasil) yang disepakati sebelum dikerjakan.
  - Codespaces membuka `ALUR.md` lebih dulu dan memasang ekstensi Mermaid.
- `riset/buoy_cmems_asia.csv`: 40 platform gelombang tetap di 25°S–35°N, 60–160°E dari katalog in situ CMEMS (013_030, 7 Des 2026).

### Metode (rencana)
- **F1a dibatalkan.** Validasi in situ di Indonesia tidak mungkin: Konfersi tidak punya data, dan CMEMS tidak memuat buoy gelombang di perairan Indonesia, Selat Malaka, atau Laut Cina Selatan.
- Penggantinya:
  - **F1b:** validasi di lokasi analog tropis Australia utara (Weipa 52121, Goodrich Bank, Darwin/Arafura, Kimberley).
  - **F1c:** validasi Tp dan arah ERA5 di batas dengan spektrum satelit CMEMS `WAVE_GLO_PHY_SPC_L3_MY_014_006` (SAR/SWIM). Isi produknya masih perlu dicek.

## [0.5.0] — 2026-12-02

### Ditambahkan
- **Peta solusi dari literatur** untuk 33 batasan non-infrastruktur. Setiap batasan dipetakan ke penelitian yang sudah
  mengatasinya, apa yang dilakukan, implikasi untuk Konfersi, dan prioritas (Tinggi/Sedang/Rendah).
  - Muncul di tab Metode (bagian "Solusi dari literatur") dan di `BATASAN.md`.
  - Sumbernya `SOL` dan `REFS` di `src/batasan.py`; 61 rujukan (60 berDOI, 1 tesis).
  - Karya di luar kurasi diperiksa di Crossref: Zijlema dkk. 2012, Salmon dkk. 2015, Zijlema & van der Westhuysen 2005, Dietrich dkk. 2011, Jain & Chlamtac 1985.
  - Butir tanpa rujukan spesifik ditandai apa adanya (2, 4, 23).

## [0.4.0] — 2026-12-02

### Ditambahkan
- **Register asumsi & batasan** (36 butir): 10 dari daftar awal tim, 26 tambahan hasil telaah kode pipeline.
  Satu sumber di `src/batasan.py` yang menghasilkan `BATASAN.md` dan tabel di tab Metode (bagian "Batasan").
- **Rujukan kalibrasi** di tab Metode, tahap 2 ("Dari mana metode ini?"). Setiap komponen dipetakan ke sumbernya:
  data IMOS (Ribal & Young 2019), kolokasi (Campos dkk. 2022; Lodise dkk. 2024), pemetaan kuantil linear
  (Campos dkk. 2022; preseden Cavaleri & Sclavo 2006, Caires & Sterl 2005), koreksi bergantung arah (Mínguez dkk. 2011),
  dan urutan kalibrasi sebelum downscaling (Camus dkk. 2013). Bagian yang merupakan pilihan desain Konfersi ditandai.
  Semua DOI dicek di Crossref.
- Log pengembangan ini (`CHANGELOG.md`).

## [0.3.0] — 2026-12-02

### Ditambahkan
- Tab **Teori Gelombang** (10 bagian):
  - sejarah 1687–2011 dan penurunan dasar hidrodinamika (Navier–Stokes → Laplace);
  - teori linear Airy, dispersi, energi dan shoaling, refraksi, nonlinear (Stokes/Ursell);
  - statistik gelombang acak, pembangkitan oleh angin, model numerik (CFL);
  - animasi, kuis, dan 32 rujukan (24 DOI dicek di Crossref).
- Animasi canvas di tab Metode: alur end-to-end, quantile mapping, PCA, refraksi dan shoaling di domain contoh, permukaan laut dari spektrum, statistik streaming, dan segmen satelit.
- Animasi RBF (dibangun gundukan per gundukan; leave-one-out), MDA putar otomatis dengan jangkauan.
- Repo publik `ksatriadipo/konfersi-hybrid-wave` dengan konfigurasi Codespaces (server statis port 8000).

### Diubah
- Grafik digambar ulang sesuai lebar layar sehingga terbaca di HP (diuji di lebar 390 px).
- Judul halaman menjadi "Konfersi Hybrid Wave"; tab Teori Gelombang menjadi tab pertama.

### Diperbaiki
- Cepat rambat grup di soal stasioneritas: 22 km/jam (bukan 45 km/jam, yang merupakan cepat rambat fase).
- Ukuran koefisien transfer: ±20 MB untuk 4 variabel.

## [0.2.0] — 2026-12-02

### Ditambahkan
- Tab **Metode Konfersi Wave** sebagai modul belajar: 8 tahap dengan intuisi, demo interaktif (QM, PCA, MDA, JONSWAP, RBF, metrik),
  rumus lengkap, kuis, dan pelacak progres.

## [0.1.0] — 2026-12-02

### Ditambahkan
- Halaman silsilah riset metode hibrida Camus:
  - 698 karya pengutip dari OpenAlex, 82 karya terkurasi dalam 11 cabang;
  - bibliografi dengan ekspor APA/BibTeX;
  - peneliti dan institusi;
  - peta kata kunci gaya VOSviewer.

---

## Riwayat sebelum log ini (tanggal persis tidak tercatat)

- Mesin downscaling hibrida dipisah dari dashboard menjadi paket mandiri `swan_hybrid` (repo `ksatriadipo/hybrid-wave`, commit `0043330`):
  - terbukti identik bit demi bit dengan versi dashboard (14 tes lulus);
  - dilengkapi `TECHSPEC.md`.
- Dokumen PDF *Hybrid Wave Downscaling – Methodology and System Specification* (25 halaman) di folder Proposal konfersi-metocean-plugin-new.
- White paper tim *Konfersi-Metode-Hybrid-Wave v0.1*.
- Kalibrasi ERA5 dengan altimeter IMOS (QM linear per 4 sektor arah untuk Hs, global untuk U10) ditambahkan ke pipeline, sebelum seleksi kasus.
- Angka acuan Selat Singapura 1995–2024 (200 kasus, terkalibrasi): validasi silang 2D RMSE 0,042 m; vs SWAN non-stasioner RMSE 0,072 m.
