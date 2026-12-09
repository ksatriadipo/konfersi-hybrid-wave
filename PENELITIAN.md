# Penelitian: gambar per tahap progres

Lokasi studi: **Laut Kuning — pantai barat Korea** (lokasi ditetapkan 2026-12-08; domain A (pengembangan) dan C (uji independen) disetujui PI 2026-12-08).

Dihasilkan oleh `riset/peta.py`; jalankan ulang setelah tiap progres. Gambar yang sama tampil di tab Penelitian halaman.

## F1b · Validasi dengan buoy KMA

### F1b-01 · Kelengkapan data buoy di domain A dan C

![Kelengkapan data buoy di domain A dan C](riset/gambar/f1b_01_kelengkapan_buoy.png)

Kelengkapan bulanan Hs (QC 1–2) dari berkas riwayat CMEMS untuk tujuh buoy yang dipakai menguji domain A (pengembangan) dan C (uji independen). Menentukan periode validasi yang mungkin.

_Dibuat 2026-12-09._

### F1b-02 · Representativitas periode buoy terhadap iklim 30 tahun

![Representativitas periode buoy terhadap iklim 30 tahun](riset/gambar/f1b_02_representativitas.png)

Sebaran Hs ERA5 di titik tiap buoy: iklim 1995–2024 dibanding periode buoy punya data valid. Menilai apakah tahun-tahun validasi termasuk tahun biasa, tenang, atau berbadai.

_Dibuat 2026-12-09._

### F1b-03 · Validasi Hs ERA5 terhadap buoy, domain A

![Validasi Hs ERA5 terhadap buoy, domain A](riset/gambar/f1b_03_validasi_era5_A.png)

Pasangan per jam ERA5 vs buoy KMA di domain A (Incheon sebagai panel utama), Q–Q, dan bias per kelas Hs. Domain C sengaja tidak dilihat agar tetap menjadi uji independen.

_Dibuat 2026-12-09._

### F1b-04 · Uji kalibrasi v0.1 terhadap buoy, domain A

![Uji kalibrasi v0.1 terhadap buoy, domain A](riset/gambar/f1b_04_uji_kalibrasi_A.png)

Kalibrasi QM linear per sektor dari altimeter IMOS (kode v0.1 apa adanya) dinilai terhadap buoy lepas pantai domain A. Target dikunci sebelum uji (commit 6866d3d).

_Dibuat 2026-12-09._

### F1b-05 · Kandidat saringan data buoy (DR-49)

![Kandidat saringan data buoy (DR-49)](riset/gambar/f1b_05_kandidat_saringan.png)

Lima kandidat saringan diterapkan ke buoy domain A, dinilai dari kewajaran data buoy sendiri (bukan skor validasi). Dua badai asli dipakai sebagai cek: saringan yang baik tidak membuangnya.

_Dibuat 2026-12-09._

### F1b-06 · WAVERYS vs ERA5 terhadap buoy dan IMOS

![WAVERYS vs ERA5 terhadap buoy dan IMOS](riset/gambar/f1b_06_waverys.png)

Pembanding diagnostik: WAVERYS (0,2°) dan ERA5 (asli & terkalibrasi) terhadap buoy domain A (saringan S1+S4) dan altimeter IMOS di titik Incheon. Perbandingan IMOS tidak independen (asimilasi altimeter).

_Dibuat 2026-12-09._

### F1b-08 · Uji data angin terhadap buoy domain A

![Uji data angin terhadap buoy domain A](riset/gambar/f1b_08_angin.png)

ERA5 asli, ERA5 + koreksi angin v0.1, dan CMEMS L4 012_006 dibandingkan dengan angin buoy KMA domain A (tinggi anemometer diasumsikan 4 m, sensitivitas 3–5 m). Pra-registrasi UJI_ANGIN.md.

_Dibuat 2026-12-09._

### F1b-09 · Homogenitas sambungan angin CMEMS L4 012_006

![Homogenitas sambungan angin CMEMS L4 012_006](riset/gambar/f1b_09_homogenitas_l4.png)

Tumpang tindih 0,25° vs 0,125° (2007–2009) dan lompatan L4 − ERA5 di sambungan 2008 (Δ dan uji Pettitt) di titik buoy domain A. Syarat DR-15; pra-registrasi UJI_HOMOGENITAS.md.

_Dibuat 2026-12-09._

## S1 · Lokasi studi Laut Kuning

### S1-01 · Peta regional lokasi studi

![Peta regional lokasi studi](riset/gambar/s1_01_peta_regional.png)

Batimetri GEBCO, buoy gelombang KMA dari katalog CMEMS, titik grid ERA5 0,5°, dan dua kandidat domain SWAN. Domain belum diputuskan; kandidat A (Teluk Gyeonggi) punya dua buoy di dalam domain, kandidat C (barat daya) satu.

_Dibuat 2026-12-08._

### S1-02 · Inventaris periode data buoy

![Inventaris periode data buoy](riset/gambar/s1_02_inventaris_buoy.png)

Periode data tiap buoy menurut katalog. Celah data belum terlihat; perlu unduh data buoy pada tahap F1b.

_Dibuat 2026-12-08._

### S1-03 · Lintasan altimeter per misi

![Lintasan altimeter per misi](riset/gambar/s1_03_lintasan_altimeter.png)

Titik ukur altimeter IMOS satu tahun per misi, radius kolokasi 50 km di sekitar buoy aktif, dan kandidat domain. Bahan untuk validasi multi-satelit (F1d): misi mana yang melintas dekat buoy.

_Dibuat 2026-12-08._
