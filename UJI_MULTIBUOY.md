# Pra-registrasi: uji kalibrasi v0.1 di banyak buoy (F1b-07)

Disetujui PI 2026-12-09: "Boleh, kayaknya bisa diperluas, jadi konteksnya bisa lebih luas juga".
Dokumen ini di-commit **sebelum** data diunduh dan hasil dilihat. Aturannya tidak diubah setelah hasil keluar. Bila ada yang
terpaksa berubah (mis. berkas tidak tersedia), perubahannya dicatat di bagian *Penyimpangan* beserta alasannya.

## Tujuan

Menguji apakah kalibrasi ERA5 v0.1 (QM linear per sektor dari altimeter IMOS), yang di Incheon lolos 1 dari 3 target, berperilaku
sama di banyak lokasi dan jenis perairan, dan membandingkannya dengan ERA5 asli serta WAVERYS. Ini diagnostik: hasilnya menjadi
bukti untuk antrian 3 (DR-13/14) dan DR-02. Tidak ada parameter yang disetel.

## Aturan pemilihan buoy

1. Semua buoy **tetap** (`jenis = tetap`) di `riset/buoy_cmems_asia.csv`: Korea, Taiwan, Australia utara, Pasifik barat.
2. **Dikeluarkan**:
   - buoy yang berjarak **< 100 km dari kotak domain C** (domain C = uji independen akhir);
   - buoy domain A (2200101, 2200303, 2200185, 2200307), yang sudah diuji di F1b-04.
3. Wajib punya **≥ 8.766 jam (1 tahun) Hs valid** setelah saringan, dalam periode 1995-01-01 s.d. 2026-09-30 (batas akhir WAVERYS).
4. **Semua** buoy yang lolos dipakai; tidak ada pemilihan manual. Buoy yang gagal diunduh dilaporkan.

## Data per buoy

- **Hs buoy**: variabel pertama yang tersedia dengan urutan VHM0 (spektral, Hm0) → VAVH (H1/3) → VGHS (generik). Variabel yang dipakai dicatat per buoy.
- **QC**: flag 1–2.
- **Saringan DR-49**:
  - S1 (menyimpang > 3 m dari median ±3 jam) di semua buoy;
  - S4 (Tp ≥ 20 s) **hanya** di buoy Laut Kuning (bujur ≤ 127° BT dan lintang ≥ 33° LU), karena ambang 20 s disetujui untuk laut semi-tertutup. Di laut terbuka swell 20 s wajar.
- **ERA5**: Hs dan arah di titik grid terdekat (dataset timeseries CDS).
- **Kalibrasi v0.1 di titik ERA5 itu**, dengan prosedur `calibrate_auto` apa adanya:
  - IMOS kotak ±1°, 1995–2024, R 50 km, ≥ 5 titik, ±0,5 jam, ≥ 20 km dari pantai;
  - bila < 100 pasangan, ulang tanpa syarat pantai; < 60 → "kalibrasi tidak tersedia";
  - per sektor bila ≥ 3 sektor valid.
- **WAVERYS**: sel laut terdekat (0,2°), diinterpolasi ke per jam.

## Yang dinilai (pada jam yang sama untuk semua produk)

- Per buoy dan per produk (ERA5 asli, ERA5 terkalibrasi, WAVERYS): bias, RMSE, SI (= RMSE/ō), r, rasio P99, bias Hs buoy ≥ 3 m (bila ≥ 10 jam).
- **Target terkunci (sama dengan commit 6866d3d)**, untuk ERA5 terkalibrasi: |bias| ≤ 0,05 m; rasio P99 0,95–1,05; |bias Hs ≥ 3 m| ≤ 0,3 m.
- Ringkasan per kawasan:
  - jumlah buoy yang lolos tiap target;
  - median RMSE tiap produk;
  - jumlah buoy di mana ERA5 terkalibrasi punya RMSE lebih kecil dari ERA5 asli dan dari WAVERYS.

## Penyimpangan

1. **Sel ERA5 daratan (2026-12-09).** Di 52121 Albatross Bay (Weipa), sel ERA5 gelombang terdekat (142,0°BT; 13,0°LS) adalah daratan
   (Hs kosong), sehingga uji gagal dengan error. Diperbaiki dengan memakai **sel ERA5 laut terdekat dalam ≤ 1°** (langkah 0,5°), dan
   jaraknya dicatat per buoy (`jarak_era5_km`). Bila tidak ada, buoy dikeluarkan ("ERA5 kosong"). Ini setara aturan v0.1 yang menggeser
   titik batas ke laut (batasan #2). Perbaikan dibuat **sebelum** hasil buoy-buoy itu dilihat (sebelumnya hanya error).
2. **Jam bersama < 1 tahun.** Aturan 3 kini juga diterapkan pada jam bersama buoy–ERA5–WAVERYS, bukan hanya data buoy. Buoy dengan
   kurang dari 8.766 jam bersama dikeluarkan dengan alasan tercatat.
3. **Buoy tanpa data valid** (mis. 4804181) dikeluarkan oleh aturan 3; sebelumnya memicu error di saringan spike.

Hasil buoy yang sudah selesai sebelum perbaikan (40 buoy pertama yang diuji atau dikeluarkan) tidak dihitung ulang, karena perbaikan
tidak mengubah jalur mereka. Empat hasil "gagal" dihapus dan dijalankan ulang.
