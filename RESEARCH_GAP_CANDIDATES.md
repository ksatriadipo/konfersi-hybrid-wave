# RESEARCH_GAP_CANDIDATES — kandidat celah riset (Research Phase 0)

> **Status seluruh dokumen: PENDING REVIEW.** Ini daftar kandidat, bukan klaim kebaruan.
> Kebaruan **belum diverifikasi secara sistematis**: belum ada penelusuran Scopus/Web of Science dengan string pencarian terdokumentasi.
> Pencarian semacam itu wajib dilakukan sebelum satu kandidat pun dipakai sebagai klaim di proposal atau naskah.

## Kategori

| Label | Arti |
|---|---|
| **ESTABLISHED** | Praktik atau fakta yang sudah ada di literatur yang dibaca. Bukan celah; dipakai sebagai acuan pembanding. |
| **AI HYPOTHESIS** | Dugaan AI bahwa ada celah. Belum diuji dan belum ditelusuri literaturnya. |
| **PROPOSED IMPROVEMENT** | Perbaikan teknis model kita. Bisa jadi sudah lazim di literatur, jadi belum tentu baru. |

Tingkat bukti mengikuti [LITERATURE_MATRIX](LITERATURE_MATRIX.md): [naskah] dibaca penuh, [abstrak], [dikutip] lewat naskah lain, [AI] pengetahuan umum AI tanpa naskah.

## Kandidat

| ID | Kandidat | Kategori | Dasar | Terkait | Yang harus dicek dulu |
|---|---|---|---|---|---|
| G-01 | Validasi model hibrida di daerah tanpa buoy dengan **validasi silang antar misi altimeter** (kalibrasi dengan sebagian misi, validasi dengan misi lain), lalu diuji terhadap buoy KMA di Laut Kuning | AI HYPOTHESIS | Camus 2013 [naskah] memvalidasi dengan buoy; Campos 2022 dan Lodise 2024 [naskah] memakai altimeter untuk menilai reanalisis, bukan model hibrida pesisir | DR-11, DR-41, T-12; F1d, F1b | Telusuri "hybrid downscaling" + "altimeter validation"; studi validasi SWAN dengan altimeter di pesisir |
| G-02 | Kalibrasi satelit-saja untuk perairan tanpa in situ (konteks Indonesia), diuji transferabilitasnya di lokasi yang punya buoy (Korea) | AI HYPOTHESIS (motivasi dari PI: Konfersi dan perairan Indonesia umumnya tanpa data in situ) | Camus 2013 [naskah] memakai satelit untuk kalibrasi tetapi buoy untuk validasi | DR-11–DR-18 | Studi kalibrasi reanalisis dengan altimeter di Asia Tenggara |
| G-03 | Pasut (muka air) sebagai variabel seleksi MDA di perairan makrotidal | AI HYPOTHESIS | Camus 2013 [naskah] tidak memakai muka air; Laut Kuning bagian timur, termasuk Teluk Gyeonggi, makrotidal [AI, perlu sumber] | DR-05 | Studi interaksi gelombang–pasut di Laut Kuning; downscaling hibrida yang menyertakan muka air |
| G-04 | Kalibrasi bergantung arah kontinu a(θ), b(θ) sebagai ganti 4 sektor tetap | ESTABLISHED (Mínguez dkk. 2011 [dikutip lewat Camus 2013]) → PROPOSED IMPROVEMENT untuk kita | Camus 2013 [naskah] | DR-13, DR-14 | Baca Mínguez 2011 penuh |
| G-05 | Syarat batas spektral (spektrum 2D ERA5) sebagai ganti JONSWAP parametrik per sisi | ESTABLISHED (Camus 2013 memakai spektrum berarah reanalisis [naskah]) → PROPOSED IMPROVEMENT | Camus 2013 [naskah] | DR-27, DR-29 | Ketersediaan spektrum 2D ERA5 untuk 30 tahun; biaya unduh |
| G-06 | Beberapa node batas sepanjang tepi dan angin tidak seragam | ESTABLISHED (Camus 2013: node tiap 0,5°, 4 node angin [naskah]) → PROPOSED IMPROVEMENT | Camus 2013 [naskah] | DR-03, DR-04 | Dimensi fitur naik; cek jumlah PC |
| G-07 | Kurva galat terhadap jumlah kasus M untuk menetapkan M = 200 | ESTABLISHED (Camus dkk. 2011 menguji M [dikutip]) → PROPOSED IMPROVEMENT | Camus 2013 [naskah] memakai M = 500 | DR-24, T-09 | Baca Camus 2011a/b penuh |
| G-08 | Representasi kejadian ekstrem (topan) oleh MDA + RBF, terutama ekor distribusi | AI HYPOTHESIS tentang besarnya masalah di Laut Kuning; keterbatasan ekstrapolasi RBF bersifat umum [AI] | — | DR-23, DR-38, T-08 | Studi hibrida untuk kondisi siklon tropis |
| G-09 | Kriteria otomatis keabsahan asumsi stasioner terhadap ukuran domain | PROPOSED IMPROVEMENT | Camus 2013 [naskah] membatasi domain ±50 km | DR-26, T-19 | — |
| G-10 | Penilaian kalibrasi dengan Hs < 1 m dibuang vs disertakan | PROPOSED IMPROVEMENT | Lodise 2024 [naskah] membuang Hs < 1 m | DR-18, T-17 | — |

## Catatan

- G-04 sampai G-07, G-09, dan G-10 kemungkinan besar **bukan kebaruan ilmiah**, melainkan langkah mendekatkan model ke praktik yang sudah mapan. Nilainya ada pada mutu model, bukan pada klaim kebaruan.
- Kandidat yang paling mungkin menjadi kontribusi ilmiah adalah G-01 sampai G-03. Ketiganya masih AI HYPOTHESIS dan bisa gugur setelah penelusuran literatur.
- Tidak ada kandidat yang boleh dikerjakan sebelum keputusan terkait di [register](METHODOLOGICAL_DECISION_REGISTER.md) ditinjau PI.

## Penelusuran awal 2026-12-09 (belum sistematis)

Pertanyaan PI: adakah penelitian yang mengkalibrasi ERA5 dengan IMOS, dan bagaimana hasilnya?

| Penelitian | Tingkat baca | Isi yang relevan |
|---|---|---|
| Campos dkk. (2022) | naskah | Mengkalibrasi **angin** ERA5 dengan altimeter dan scatterometer IMOS; buoy disisakan untuk penilaian akhir, desain yang sama dengan kita. LR baik untuk angin lemah–sedang, QM lebih baik untuk persentil atas (> 15 m/s). |
| Lodise dkk. (2024) | naskah | **Menilai** (bukan mengkalibrasi) Hs dan angin ERA5 dengan altimeter IMOS dalam siklon ekstratropis: Hs dan angin diremehkan di pusat badai (bias hingga 8 % untuk Hs dan 45 % untuk angin); sumber galat utama adalah angin. |
| Fanti dkk. (2023) | abstrak | ERA5 meremehkan Hs ekstrem di 326 buoy pesisir; kalibrasi memakai buoy. |
| Ribal & Young (2019) | ringkasan penelusuran | Kalibrasi tiap misi altimeter memakai buoy yang berjarak **> 50 km dari pantai**, sehingga kalibrasi IMOS belum tentu berlaku di laut semi-tertutup. |
| ERA5 mengasimilasi Hs altimeter | ringkasan penelusuran | ERA5 dan IMOS tidak sepenuhnya independen. Perlu dicek di Hersbach dkk. (2020). |

**Belum ditemukan** studi yang mengkalibrasi **Hs** ERA5 dengan IMOS di laut semi-tertutup lalu memvalidasinya dengan buoy independen. Ini mendukung G-01/G-02 sebagai kandidat, tetapi **belum** membuktikan kebaruan: penelusurannya hanya dua kueri web, belum Scopus/WoS.
