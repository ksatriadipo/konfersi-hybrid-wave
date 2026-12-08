# AI_CONTRIBUTION_LOG — catatan kontribusi AI (Research Phase 0)

Tujuan: memisahkan apa yang diputuskan PI dari apa yang ditulis atau dipilih AI (Claude), termasuk kesalahan AI yang sudah dikoreksi.
Sumber: transkrip sesi, riwayat Git, dan [CHANGELOG](CHANGELOG.md). Bila tanggal persis tidak tercatat, ditulis rentangnya.

**Prinsip:** keputusan yang ditulis AI **bukan** keputusan yang sudah disetujui. Semua tercatat di
[METHODOLOGICAL_DECISION_REGISTER](METHODOLOGICAL_DECISION_REGISTER.md) dengan status PENDING REVIEW.

## 1. Pembagian peran

| Bagian | PI | AI |
|---|---|---|
| Pilihan metode hibrida MDA + SWAN + RBF, periode 30 tahun | memutuskan (27 Okt 2026) | mengimplementasikan |
| Lokasi uji Selat Singapura, lalu Laut Kuning | memutuskan (Laut Kuning: 8 Des 2026) | mengusulkan kandidat Korea dan domain A/C |
| Validasi satelit dan uji statistik | meminta | memilih prosedur, metrik, dan ambang |
| Kalibrasi terhadap altimeter | menyetujui secara umum ("Boleh", 28 Okt 2026) setelah AI menyajikan Campos 2022 dan Lodise 2024 | memilih bentuk koreksi, sektor, radius, ambang, dan uji silang; detail ini tidak ditinjau satu per satu |
| Parameter SWAN, PCA, MDA, RBF, peta | — | hampir semua nilai dipilih AI |
| Infrastruktur (Docker, API, UI, paket mandiri) | mengarahkan | membangun |
| Dokumentasi belajar dan halaman Codespace | meminta | menulis |

Rekap asal keputusan (47 butir): Camus 2013 11, literatur lain 6, PI 6, **AI 37**, belum berjustifikasi 15. Satu keputusan bisa punya lebih dari satu asal.

## 2. Kronologi

| Waktu | Kontribusi AI | Catatan |
|---|---|---|
| Okt 2026 | Implementasi rantai ERA5 → PCA → MDA → SWAN → RBF di backend platform, mengikuti Camus 2013 | Parameter SWAN dan RBF dipilih AI |
| 28 Okt 2026 | Menyajikan Campos 2022 dan Lodise 2024, lalu mengimplementasikan kalibrasi QM per sektor dengan IMOS | Bentuk kalibrasi menyimpang dari Camus 2013 (pangkat kontinu terhadap arah); penyimpangan ini tidak dijelaskan ke PI saat itu |
| Okt–Nov 2026 | Validasi satelit dengan segmen 5 titik, dengan label "standar Campos/Lodise" di kode | **Atribusi keliru**, ditemukan di audit ini (T-02) |
| Okt–Nov 2026 | Default `n_cases` diturunkan ke 200 dengan komentar "akurasi jenuh ±200" | Tidak ada uji terdokumentasi (T-09) |
| Nov 2026 | Paket mandiri `swan_hybrid` (repo hybrid-wave), dibuktikan identik dengan backend | 14 tes lulus |
| 1 Des 2026 | White paper v0.1 | Sebagian angka berasal dari run 500 kasus tanpa kalibrasi (T-09, T-20) |
| 2 Des 2026 | Halaman belajar (Teori, Metode), 36 batasan, peta solusi literatur | Lihat koreksi di §3 |
| 8 Des 2026 | Flowchart dan intervensi, pencarian buoy CMEMS, pindah ke Laut Kuning, gambar penelitian | Lihat koreksi di §3 |
| 8 Des 2026 | Research Phase 0: snapshot, audit, register, kalkulasi manual, dokumen ini | Tidak mengubah metode, parameter, atau hasil |

## 3. Kesalahan AI yang sudah dikoreksi

| Kapan ditemukan | Kesalahan | Koreksi |
|---|---|---|
| 2 Des 2026 | Cepat rambat di soal stasioneritas ditulis 45 km/jam, padahal itu cepat rambat fase | Diganti cepat rambat grup 22 km/jam (CHANGELOG 0.3.0) |
| 2 Des 2026 | Jumlah rujukan di CHANGELOG 0.5.0 salah | Commit `2bada70` |
| 8 Des 2026 | Pencarian buoy CMEMS hanya memakai kode VHM0/VAVH sehingga 36 buoy KMA berkode VGHS terlewat; kesimpulan awal "tidak ada buoy di Asia" terlalu luas | Diulang dengan VGHS (CHANGELOG 0.7.0, commit `63b4e70`) |
| 8 Des 2026 | Flowchart hanya ada di tab Metode sehingga PI tidak menemukannya | Dipindah ke tab Alur & Log |
| 8 Des 2026 (audit) | Halaman Metode menulis kolokasi sebagai "praktik umum di Campos, Lodise, Ribal & Young" | Teks dikoreksi; kini menyebut skema masing-masing naskah dan menandai pilihan AI (T-22) |
| 8 Des 2026 (audit) | Intervensi rencana ditampilkan sebagai "rencana", seolah sudah disepakati | Label diganti "usulan AI · PENDING REVIEW" |

## 4. Kesalahan yang ditemukan tetapi belum dikoreksi

Sengaja **tidak** dikoreksi karena brief Phase 0 melarang perubahan metode atau kode sebelum PI meninjau. Daftar lengkap ada di
[METHODOLOGY_AUDIT](METHODOLOGY_AUDIT.md) §3, antara lain T-01 (docstring usang), T-02 (atribusi di kode), T-03 (dua definisi SI), T-05 (kasus gagal bisa masuk sebagai Hs = 0), dan T-13 (unduhan gagal dilewati diam-diam).
