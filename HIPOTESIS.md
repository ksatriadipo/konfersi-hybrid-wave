# HIPOTESIS — draf hipotesis penelitian

**Status: DRAFT · PENDING REVIEW.** Gagasan inti dari PI (2026-12-09). Rumusan uji, pembanding, dan ukuran disusun AI dan menunggu keputusan PI.

> Gagasan PI (asli): "data ERA5 yang sudah terkalibrasi dengan IMOS ini secara dinamik bisa dimasukan ke dalam SWAN dengan metode Camus 2013,
> dimana inputan ini akan menambah akurasi hasil dari metode tersebut, ditambah dengan adanya validasi dari masing-masing buoy. Selain itu,
> SWAN gue kira bisa dinamik, jadi untuk inputan angin dan pasang surut bisa sesuai dengan case pada nomor uji nya."

## Klarifikasi istilah "dinamik"

1. **Forcing berbeda per kasus**: setiap kasus MDA memakai gelombang batas, angin (u10, v10), dan muka air pasut jam yang diwakilinya.
   Ini sudah ada di metode. Camus dkk. (2013) memakai angin; muka air sebagai variabel seleksi adalah tambahan v0.1 (DR-05). Hipotesis H3 menguji ini.
2. **SWAN non-stasioner** (berjalan maju jam demi jam) **bukan** metode Camus, yang memakai SWAN stasioner. SWAN non-stasioner hanya dipakai
   sebagai pembanding di satu periode badai (kartu F0g), bila diperlukan.

## Hipotesis

| | Hipotesis (H₁) | Hipotesis nol (H₀) / pembanding | Lokasi uji |
|---|---|---|---|
| H1 | Hibrida Camus dengan forcing ERA5 terkalibrasi IMOS menghasilkan Hs pantai lebih akurat daripada dengan ERA5 tanpa kalibrasi | Tidak ada perbedaan; rantai sama dengan kalibrasi dimatikan | Buoy dalam domain A (2200101 Deokjeokdo, 2200303 Pungdo) |
| H1b (bila antrian 3 dikerjakan) | Kalibrasi nonlinear (pangkat atau QM penuh) lebih akurat di ekor sebaran daripada kalibrasi linear | Tidak ada perbedaan di P99 dan Hs tinggi | Buoy domain A |
| H2 | Hibrida lebih akurat di buoy pantai daripada ERA5 terkalibrasi langsung di titik terdekat (nilai tambah downscaling) | ERA5 terkalibrasi tanpa SWAN/RBF sama baiknya | Buoy dalam domain A |
| H3 | Angin dan muka air pasut per kasus meningkatkan akurasi di laut makrotidal | Rantai tanpa η (dan/atau tanpa angin) sama baiknya | Buoy dalam domain A |
| H4 | Keunggulan H1–H3 bertahan di domain C tanpa penyetelan ulang | Galat di C jauh lebih besar daripada di A | 2200102 Chilbaldo (domain C) |

## Ukuran

Bias, RMSE, SI (= RMSE/ō), r, rasio P99, dan bias pada Hs tinggi. Target dan ambang "lebih akurat" ditetapkan dan di-commit **sebelum** run
(sama seperti uji F1b-04, commit 6866d3d).

## Kebutuhan run (perkiraan)

| Run | Untuk | Durasi |
|---|---|---|
| A0 acuan (v0.1 apa adanya, dengan kalibrasi) | H1, H2, H3 | ±70 menit |
| A1 tanpa kalibrasi | H1 | ±70 menit |
| A2 tanpa η sebagai variabel | H3 | ±70 menit |
| C0 domain C, konfigurasi final dari A | H4 | ±70 menit |

Run berat dijalankan hanya dengan lampu hijau PI dan tidak paralel dengan run lain.

## Catatan

- H2 paling sering terlewat. Bila hibrida tidak lebih baik dari ERA5 terkalibrasi langsung, SWAN + RBF tidak memberi nilai tambah.
- H3 (bagian pasut) terkait kandidat celah riset G-03; kebaruannya belum ditelusuri secara sistematis.
- Bukti awal (F1b-04, F1b-07) menunjukkan H1 kemungkinan terbukti untuk kondisi rata-rata tetapi belum untuk ekstrem.
