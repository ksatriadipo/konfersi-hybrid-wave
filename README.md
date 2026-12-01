# konfersi-hybrid-wave

Halaman belajar interaktif tentang gelombang laut dan metode downscaling hibrida Konfersi Wave. Semua isi ada dalam satu berkas
HTML mandiri, [`index.html`](index.html).

| Tab | Isi |
|---|---|
| **Teori Gelombang** | Sejarah 1687–2011, dasar hidrodinamika (Navier–Stokes → Laplace), teori linear Airy, dispersi, energi, shoaling dan pecah, refraksi, gelombang nonlinear, statistik gelombang acak, pembangkitan oleh angin, dan model numerik (CFL). Setiap bagian punya animasi atau kalkulator, soal cek pemahaman, dan sumber. |
| **Metode Konfersi Wave** | Rantai ERA5 → kalibrasi QM → PCA → MDA → SWAN stasioner → RBF → peta dan statistik → validasi. Setiap tahap dijelaskan dengan intuisi, animasi, demo interaktif, dan rumus lengkap. |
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
# sisipkan bagian Teori, Metode, CSS, dan JS ke template, lalu tanam data
python src/splice_metode.py src
python src/build.py src index.html
```

Bila data riset diperbarui:

| Langkah | Perintah | Hasil |
|---|---|---|
| Ambil karya pengutip | `python src/fetch.py src/citing.json` | Daftar karya dari OpenAlex |
| Ambil karya pengutip tambahan | `python src/fetch2.py src` | Daftar karya tambahan |
| Ambil detail karya | `python src/details.py src` | Institusi dan abstrak |
| Gabung anotasi kurasi | `python src/annotate.py src` | `data.json` |
| Hitung peta kata kunci | `python src/network.py src` | Data jaringan di `data.json` |

## Struktur

```
index.html                  halaman jadi (mandiri, ±530 KB)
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
