# RESEARCH_PROGRESS_DASHBOARD

Versi teks dashboard; versi interaktif ada di tab **Dashboard Riset** halaman. Dihasilkan dari `audit/register.py`.

| Komponen | Pemahaman PI | Verifikasi | Keputusan | PENDING | Asal AI | Tanpa justifikasi | Butuh eksperimen |
|---|---|---|---|---|---|---|---|
| K1 Input & grid | belum dikonfirmasi | W16 ✓ (grid) | 9 | 9 | 7 | 3 | 6 |
| K2 Kalibrasi ERA5–altimeter | belum dikonfirmasi | W01–W04 ✓; literatur: Campos 2022 & Lodise 2024 dibaca penuh (sebagian mendukung) | 9 | 8 | 8 | 5 | 5 |
| K3 Matriks fitur & PCA | belum dikonfirmasi | W05 ✓; Camus 2013 dibaca penuh (mendukung) | 4 | 4 | 3 | 0 | 2 |
| K4 Seleksi MDA & kasus uji | belum dikonfirmasi | W06 ✓; Camus 2013 (mendukung MDA, M = 500) | 3 | 3 | 2 | 1 | 1 |
| K5 Propagasi SWAN stasioner | belum dikonfirmasi | W07 ✓, W08 ✓ (rasio 0,90 hanya untuk γ = 3,3) | 8 | 8 | 7 | 3 | 5 |
| K6 Rekonstruksi RBF titik | belum dikonfirmasi | W09 ✓, W10 ✓ (Rippa eksak), W11 ✓ | 4 | 4 | 2 | 0 | 1 |
| K7 RBF 2D, koefisien transfer & statistik | belum dikonfirmasi | W12 ✗ (kuantil atas terpotong — perilaku kode) | 2 | 2 | 2 | 1 | 1 |
| K8 Validasi | belum dikonfirmasi | W13 ✓, W14 ✗ (dua definisi SI), W15 ✓ | 6 | 3 | 5 | 2 | 3 |
| K9 Lokasi & desain studi | belum dikonfirmasi | peta S1-01–S1-03 (tab Penelitian) | 4 | 2 | 2 | 1 | 1 |

Pemahaman PI diisi oleh PI di `audit/register.py` (KOMPONEN → paham_pi).

