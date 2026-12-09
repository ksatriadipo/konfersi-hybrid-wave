# Pra-registrasi: uji homogenitas sambungan CMEMS L4 012_006 (F1b-09)

Disetujui PI 2026-12-09 (syarat DR-15). Di-commit **sebelum** data diunduh dan hasil dilihat.

## Data

- **L4 0,25°**: `cmems_obs-wind_glo_phy_my_l4_0.25deg_PT1H`, 1 Jun 1994 – 31 Okt 2009 (scatterometer ERS-1/2, QuikSCAT).
- **L4 0,125°**: `cmems_obs-wind_glo_phy_my_l4_0.125deg_PT1H`, 11 Jan 2007 – 21 Jul 2026 (ASCAT).
- **ERA5 asli**: U10 dari u10 dan v10 (cache uji angin F1b-08). Dipakai sebagai pembanding yang konsisten sepanjang waktu.
- **Titik**: empat lokasi buoy domain A (2200101, 2200303, 2200185, 2200307). Tiap dataset memakai sel laut terdekat masing-masing.
- **Kecepatan**: √(eastward_wind² + northward_wind²) per jam.

## Uji 1: tumpang tindih langsung (11 Jan 2007 – 31 Okt 2009)

Selisih per jam d = L4₀,₁₂₅ − L4₀,₂₅ pada jam yang sama. Target per titik:
- |rata-rata d| ≤ 0,2 m/s;
- rasio P99 (0,125° / 0,25°) dalam 0,97–1,03;
- |rata-rata d| pada angin kuat (rata-rata kedua dataset ≥ 10 m/s, bila ≥ 30 jam) ≤ 0,3 m/s.

## Uji 2: lompatan dalam deret gabungan

- **Aturan sambung**: 0,25° untuk 1995-01-01 s.d. 2007-12-31; 0,125° mulai 2008-01-01.
- D = L4 gabungan − ERA5 asli, per jam.
- **Δ** = rata-rata D pada 2008–2020 dikurangi rata-rata D pada 1995–2007 (dua jendela 13 tahun). Target |Δ| ≤ 0,2 m/s.
- **Δ angin kuat** = idem, hanya pada jam dengan ERA5 ≥ 10 m/s. Target |Δ| ≤ 0,3 m/s.
- **Uji titik patah Pettitt** pada anomali bulanan D (D bulanan dikurangi rata-rata bulan kalendernya), 1995–2020:
  - laporkan tanggal patahan dan nilai p;
  - target: **tidak ada** patahan signifikan (p < 0,05) dalam ±12 bulan dari 2008-01.

## Keputusan

- Sambungan dinyatakan **homogen** bila semua target uji 1 dan uji 2 lulus di ketiga atau keempat titik.
- Bila tidak, dilaporkan apa adanya dan diserahkan ke PI. Contoh pilihan: pakai L4 hanya mulai 2007, atau koreksi lompatan.

## Catatan yang diketahui sebelumnya

- ERA5 sendiri bisa punya ketidakhomogenan karena perubahan data asimilasi.
- L4 0,25° juga berganti sumber di dalamnya (ERS → QuikSCAT, 1999–2001). Patahan di luar 2008 dilaporkan, tetapi tidak dinilai lulus/gagal.

## Penyimpangan

(Diisi bila ada, dengan alasan.)
