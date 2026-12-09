# konfersi-hybrid-wave

Halaman belajar interaktif tentang gelombang laut dan metode downscaling hibrida Konfersi Wave. Semua isi ada dalam satu berkas
HTML mandiri, [`index.html`](index.html).

| Tab | Isi |
|---|---|
| **Teori Gelombang** | Sejarah 1687–2011, dasar hidrodinamika (Navier–Stokes → Laplace), teori linear Airy, dispersi, energi, shoaling dan pecah, refraksi, gelombang nonlinear, statistik gelombang acak, pembangkitan oleh angin, dan model numerik (CFL). Setiap bagian punya animasi atau kalkulator, soal cek pemahaman, dan sumber. |
| **Metode Konfersi Wave** | Rantai ERA5 → kalibrasi QM → PCA → MDA → SWAN stasioner → RBF → peta dan statistik → validasi. Setiap tahap dijelaskan dengan intuisi, animasi, demo interaktif, dan rumus lengkap. |
| **Dashboard Riset** | Research Phase 0: status komponen, pemahaman PI, verifikasi, dan register 47 keputusan metodologis (semua PENDING REVIEW). |
| **Calculation** | Setiap metode hitung riset (bab → metode → turunan): kenapa dipakai, rumus, dan contoh hitungan nyata dari data buoy/ERA5/satelit; tautan `#calc=rmse`. Metode baru ditambahkan di `riset/hitungan.py` sebelum dipakai di analisis. |
| **Dokumen** | Semua dokumen Markdown repo (brief dan deliverable Phase 0, alur, batasan, log) dibaca langsung di halaman; tautan `#doc=NAMA`. |
| **Ringkasan riset, Silsilah, Peta kata kunci, Bibliografi, Peneliti** | Riset yang menurunkan metode hibrida Camus dkk. (2011) sampai 2026, dihimpun dari OpenAlex dan dikurasi. |

Semua demo memakai data sintetis untuk ilustrasi. Angka acuan Selat Singapura berasal dari run Konfersi Wave 1995–2024.

## Membuka halaman

- **Online:** aktifkan GitHub Pages (Settings → Pages → *Deploy from a branch* → `main` / root). Alamatnya menjadi
  `https://ksatriadipo.github.io/konfersi-hybrid-wave/`.
- **Codespaces:** buka repo di Codespaces. Server statis berjalan otomatis di port 8000 (lihat `.devcontainer/`).
  Untuk membagikannya, ubah visibilitas port 8000 menjadi *Public* di tab **Ports**.
- **Lokal:** buka `index.html` langsung di browser, atau jalankan `python -m http.server 8000`.

Rumus dirender dengan KaTeX dari cdnjs, jadi butuh internet. Tanpa internet, rumus tampil sebagai teks LaTeX.

## Membangun ulang

```bash
python audit/worked.py               # kalkulasi manual vs kode → WORKED_CALCULATIONS.md
python audit/register.py             # register keputusan → *_REGISTER.md, LITERATURE_MATRIX.md, dashboard.json
python audit/dashboard_html.py       # tab Dashboard Riset
python riset/hitungan.py             # tab Calculation + CALCULATION.md (butuh cache riset/)
python audit/docs_html.py            # tab Dokumen (jalankan setelah semua .md diperbarui)
python riset/peta.py                 # gambar penelitian → riset/gambar/ + PENELITIAN.md (unduh data ke riset/cache)
python src/galeri.py src .           # galeri tab Penelitian dari manifest gambar
python src/alur.py src .             # flowchart + intervensi → ALUR.md + diagram di tab Alur & Log
python src/batasan.py src .          # register batasan → BATASAN.md + tabel di tab Metode
python src/splice_metode.py src      # sisipkan Teori, Metode, CSS, JS ke template
python src/build.py src index.html   # tanam data → halaman jadi
```

**Alur kerja setiap perubahan metode:** (1) tulis intervensi + kartu belajarnya (masalah, konsep, ukuran berhasil) di `src/alur.py` dengan status *rencana* (tampil "usulan AI · PENDING REVIEW") dan tunggu keputusan PI; (2) kerjakan → *berjalan*; (3) uji → *berhasil*, *gagal*, atau *batal*. Yang gagal/batal tidak dihapus, melainkan dicoret di [`ALUR.md`](ALUR.md). (4) Catat di [`CHANGELOG.md`](CHANGELOG.md) dan commit. Register asumsi dan batasan metode ada di
[`BATASAN.md`](BATASAN.md); ubah lewat `src/batasan.py`, bukan langsung di berkas Markdown.

Bila data riset diperbarui:

| Langkah | Perintah | Hasil |
|---|---|---|
| Ambil karya pengutip | `python src/fetch.py src/citing.json` | Daftar karya dari OpenAlex |
| Ambil karya pengutip tambahan | `python src/fetch2.py src` | Daftar karya tambahan |
| Ambil detail karya | `python src/details.py src` | Institusi dan abstrak |
| Gabung anotasi kurasi | `python src/annotate.py src` | `data.json` |
| Hitung peta kata kunci | `python src/network.py src` | Data jaringan di `data.json` |

## Research Phase 0

Audit metodologi model v0.1 (tag `v0.1-exploratory-prototype`). Mulai dari [`METHODOLOGY_AUDIT.md`](METHODOLOGY_AUDIT.md), lalu
[`METHODOLOGICAL_DECISION_REGISTER.md`](METHODOLOGICAL_DECISION_REGISTER.md) untuk keputusan yang perlu ditinjau PI.
Status APPROVED hanya diberikan oleh PI; keputusan PI dicatat di `REVIEW_PI` dalam `audit/register.py` beserta kutipan pesannya.

## Struktur

```
index.html                  halaman jadi; gambar penelitian dirujuk dari riset/gambar/, jadi sajikan dari akar repo
ALUR.md                     flowchart metode + riwayat intervensi (dihasilkan src/alur.py)
PENELITIAN.md               gambar penelitian per tahap (dihasilkan riset/peta.py)
riset/lokasi.json           lokasi studi aktif + kandidat domain
riset/peta.py               pembuat gambar/peta penelitian
riset/gambar/               gambar + manifest.json
CHANGELOG.md                log pengembangan
riset/buoy_cmems_asia.csv   kandidat buoy gelombang CMEMS di Asia–Australia utara
BATASAN.md                  register asumsi & batasan (dihasilkan src/batasan.py)
src/batasan.py              sumber register batasan
src/template.html           kerangka halaman + tab riset
src/teori_section.html      tab Teori Gelombang
src/teori.js                animasi dan interaksi Teori Gelombang
src/metode_section.html     tab Metode Konfersi Wave
src/metode.js               demo interaktif Metode
src/metode_anim.js          animasi canvas Metode + helper bersama (window.KWA)
src/metode.css              gaya bersama kedua tab
src/*.json, src/*.py        data dan skrip tab riset
```

## Sumber utama

- Holthuijsen, L. H. (2007). *Waves in Oceanic and Coastal Waters*. Cambridge University Press.
- Dean, R. G., & Dalrymple, R. A. (1991). *Water Wave Mechanics for Engineers and Scientists*. World Scientific.
- U.S. Army Corps of Engineers (2002). *Coastal Engineering Manual*, Part II.
- Camus, P., Mendez, F. J., & Medina, R. (2011). A hybrid efficient method to downscale wave climate to coastal areas. *Coastal Engineering*, 58(9), 851–862.

Daftar lengkap ada di halaman (tab Teori → Sumber, tab Metode → Rujukan, tab Bibliografi).
