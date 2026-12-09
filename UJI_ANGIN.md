# Pra-registrasi: uji data angin terhadap buoy KMA domain A (F1b-08)

Diminta PI 2026-12-09: "untuk benar benar menguji data yang akan kita pakai". Di-commit **sebelum** data diunduh dan hasil dilihat.

## Pembanding (tiga produk angin)

1. **ERA5 asli**: U10 dari u10, v10 (dataset timeseries CDS, titik grid terdekat).
2. **ERA5 + koreksi angin v0.1**:
   - QM linear global dari kolokasi angin altimeter IMOS (`wspd`, R 25 km, ≥ 5 titik, ±0,5 jam, ≥ 20 km dari pantai), periode 1995–2024;
   - dihitung di titik ERA5 tiap buoy. Pipeline v0.1 menggabungkan pasangan dari titik-titik batas, jadi ini adalah pendekatan satu titik.
3. **CMEMS WIND_GLO_PHY_L4_MY_012_006**:
   - dataset `cmems_obs-wind_glo_phy_my_l4_0.125deg_PT1H`, sel laut terdekat;
   - kecepatan dari eastward_wind dan northward_wind (*stress-equivalent wind*), tersedia hingga 21 Jul 2026.

## Pengamatan

- **Buoy domain A** (2200101, 2200303, 2200185, 2200307). Domain C tidak dipakai.
- WSPD dengan QC 1–2. Bila satu jam punya nilai di lebih dari satu level, dipakai rata-ratanya.
- **Tinggi anemometer tidak tercatat di berkas CMEMS.**
  - Analisis utama: diasumsikan **4 m** (asumsi AI), disetarakan ke 10 m dengan profil log netral, z₀ = 0,0002 m:
    U10 = U_z · ln(10/z₀) / ln(z/z₀).
  - Sensitivitas: z = 3 m dan 5 m, serta tanpa penyesuaian.
- Saringan spike untuk angin tidak diterapkan (DR-49 berlaku untuk Hs). Nilai ekstrem dilaporkan.

## Ukuran

Pada jam yang sama untuk ketiga produk:
- bias, RMSE, r, rasio P99;
- bias pada angin kuat (U10 buoy ≥ 10 m/s);
- bias pada angin sangat kuat (≥ 15 m/s) bila ≥ 30 jam.

## Aturan menilai (ditetapkan sebelum hasil)

Urutan pertimbangan:
1. **bias pada angin kuat**, karena terkait ekor gelombang (Lodise dkk. 2024: angin adalah sumber galat utama);
2. RMSE;
3. r.

Rasio P99 dan hasil sensitivitas tinggi anemometer dilaporkan. Bila urutan produk berubah antara z = 3 m dan z = 5 m, kesimpulan dinyatakan **tidak tegas**. Keputusan memakai produk mana tetap di tangan PI.

## Penyimpangan

Tidak ada. Catatan setelah uji (2026-12-09): Kang dkk. (2015) melaporkan tinggi sensor angin buoy KMA 3,6–4,4 m, sehingga asumsi 4 m dan rentang sensitivitas 3–5 m terdukung. Buoy 2015 ke atas (Incheon, Pungdo, KOB163) tidak tercakup tabel itu.


Catatan kedua (2026-12-09): uji ini **tidak** mengoreksi perbedaan periode rata-rata. Angin buoy KMA adalah rata-rata 10 menit (Kang dkk. 2015), sedangkan ERA5 adalah nilai model per jam. Choi dkk. (2022) mengonversi keduanya dengan profil angin NPD (DNV GL). Koreksi ini kemungkinan sedikit mengurangi bias negatif ERA5 di angin kuat; besarnya belum dihitung.

Catatan ketiga (2026-12-09): Choi dkk. (2022) melaporkan anemometer buoy KMA Donghae ±5 m dari draft. Nilai ini di batas atas rentang sensitivitas (3–5 m); urutan produk pada z = 5 m sama dengan pada z = 4 m, jadi kesimpulan tidak berubah.
