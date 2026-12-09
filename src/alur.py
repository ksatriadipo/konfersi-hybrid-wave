"""Flowchart metode Konfersi Wave + riwayat intervensi → ALUR.md (Mermaid) dan alur_section.html (tab Metode).

Cara memakai (setiap kali ada pekerjaan baru pada metode):
1. SEBELUM mengerjakan: tambah butir di INTERVENSI dengan status "rencana", lengkap dengan kartu belajarnya
   (masalah, konsep, uji). Kartu ini dibahas dulu bersama sampai jelas intervensi masuk ke langkah mana dan
   apa ukuran berhasilnya.
2. Saat dikerjakan: status "berjalan". Setelah diuji: "berhasil", "gagal", atau "batal", lalu isi hasil + commit.
   JANGAN hapus butir yang gagal/batal: butir itu tampil dicoret di diagram dan tabel, beserta alasannya.
3. Bila intervensi berhasil dan menjadi bagian alur utama, ubah juga label simpul di NODES.
4. Jalankan:  python src/alur.py src .   lalu build halaman seperti biasa, dan catat di CHANGELOG.md.
"""
import html
import sys
from pathlib import Path

# ---------------------------------------------------------------- flowchart alur utama (keadaan sekarang)
# bentuk: mulai/selesai = terminal, data = jajaran genjang, proses = persegi, keputusan = belah ketupat, gagal = proses merah
# (id, bentuk, label) — keputusan diambil dari swan_hybrid/pipeline.py
NODES = [
    ("S0", "terminal", "Mulai: konfigurasi run<br>bbox · periode · titik tujuan"),
    ("D1", "data", "ERA5 per jam per sisi laut<br>Hs · Tm−1,0 · arah · angin<br>FES2022 · batimetri · garis pantai"),
    ("P1", "proses", "1 · Grid SWAN & sisi laut<br>batimetri gabungan · grid 1 km"),
    ("Q1", "keputusan", "Ada sisi laut<br>terbuka?"),
    ("Q2", "keputusan", "Kalibrasi otomatis aktif dan<br>pasangan altimeter ≥ 60?"),
    ("P2", "proses", "2 · Kalibrasi ERA5–IMOS<br>QM linear Hs per 4 sektor · U10 global"),
    ("P2x", "lewat", "Kalibrasi dilewati<br>bias ERA5 terbawa"),
    ("P3", "proses", "3 · Fitur & PCA<br>19 variabel → z-score → PC 99% → 0–1"),
    ("P4", "proses", "4 · MDA<br>200 kasus max-min + 50 kasus uji"),
    ("P5", "proses", "5a · Syarat batas per kasus<br>JONSWAP γ 3,3 · Tp = Tm−1,0/0,90<br>angin & muka air seragam"),
    ("P6", "proses", "5b · SWAN stasioner<br>paralel di Docker"),
    ("Q3", "keputusan", "Kasus valid ≥<br>max(20; 0,8·M)?"),
    ("P7", "proses", "6 · RBF titik<br>Gaussian + linear · c Rippa LOO"),
    ("Q4", "keputusan", "Peta 2D<br>diminta?"),
    ("P8", "proses", "7 · RBF 2D & statistik<br>koefisien transfer · histogram"),
    ("P9", "proses", "8 · Validasi<br>silang 50 kasus · segmen satelit"),
    ("D2", "data", "Produk<br>deret per jam · peta · laporan"),
    ("E0", "terminal", "Selesai"),
    ("X1", "gagal", "Berhenti: tidak ada<br>sisi laut"),
    ("X2", "gagal", "Berhenti: terlalu banyak<br>kasus SWAN gagal"),
]
EDGES = [
    ("S0", "D1", ""), ("D1", "P1", ""), ("P1", "Q1", ""), ("Q1", "Q2", "ya"), ("Q1", "X1", "tidak"),
    ("Q2", "P2", "ya"), ("Q2", "P2x", "tidak"), ("P2", "P3", ""), ("P2x", "P3", ""), ("P3", "P4", ""), ("P4", "P5", ""),
    ("P5", "P6", ""), ("P6", "Q3", ""), ("Q3", "P7", "ya"), ("Q3", "X2", "tidak"), ("P7", "Q4", ""),
    ("Q4", "P8", "ya"), ("Q4", "D2", "tidak"), ("P8", "P9", ""), ("P9", "D2", ""), ("D2", "E0", ""),
]
SHAPE = {"terminal": ('(["', '"])'), "data": ('[/"', '"/]'), "proses": ('["', '"]'), "keputusan": ('{"', '"}'),
         "lewat": ('["', '"]'), "gagal": ('["', '"]')}

# ---------------------------------------------------------------- intervensi + kartu belajar
# status: rencana | berjalan | berhasil | gagal | batal ; tipe: ubah | tambah ; target: id simpul di NODES
INTERVENSI = [
    dict(id="H1", tanggal="< 2026-12-02", fase="Riwayat", judul="Kalibrasi ERA5 dengan altimeter IMOS", tipe="tambah", target="P2",
         batasan="1", status="berhasil",
         masalah="ERA5 meremehkan Hs di selat karena gridnya terlalu kasar.",
         konsep="Quantile mapping, kolokasi satelit–model (tab Metode tahap 2).",
         uji="Bias satelit mengecil di tahun uji (ganjil) yang tidak dipakai melatih.",
         hasil="Masuk alur utama. Bias −0,10 → −0,04 m; Hs ≥ 1 m −0,28 → −0,16 m (Selat Singapura 30 tahun; dinilai dengan satelit yang sama). Uji independen pertama dengan buoy (2026-12-09, F1b-04, Incheon): bias rata-rata LULUS (−0,26 → +0,00 m), tetapi ekor GAGAL (rasio P99 0,65 → 0,95 < 0,95; bias Hs ≥ 3 m −1,52 → −0,54 m). Status dibiarkan: koreksi linear tidak cukup untuk ekstrem.", commit="sebelum repo ini"),
    dict(id="S1", tanggal="2026-12-08", fase="Lokasi", judul="Lokasi studi pindah ke Laut Kuning (pantai barat Korea)", tipe="ubah", target="S0",
         batasan="7, 30", status="berjalan",
         masalah="Perairan Indonesia tidak punya buoy gelombang, jadi metode tidak bisa divalidasi in situ di sana. "
                 "Laut Kuning punya 36 buoy tetap KMA (2007–2026) dengan Hs, Tp, dan arah.",
         konsep="Lokasi analog: Laut Kuning dangkal, semi-tertutup, pasut besar (mirip Laut Jawa), tetapi beriklim sedang dengan "
                "musim dingin kuat dan topan. Desain uji: buoy lepas pantai menguji forcing ERA5, buoy di dalam domain menguji hasil downscaling.",
         uji="Domain dipilih bersama dari peta S1-01 (kandidat A Teluk Gyeonggi atau C barat daya) dengan syarat: ≥ 2 buoy aktif di dalam domain, "
             "≥ 1 buoy lepas pantai dekat batas, ukuran ≤ ±100 km (asumsi stasioner), dan lintasan altimeter memadai (S1-03).",
         hasil="Lokasi ditetapkan 2026-12-08; peta, inventaris buoy, dan lintasan altimeter dibuat (tab Penelitian). Domain disetujui PI 2026-12-08: A Teluk Gyeonggi (pengembangan) dan C barat daya (uji independen, tanpa disetel ulang).", commit=""),
    dict(id="F0a", tanggal="2026-12-08", fase="0", judul="Run acuan ulang + arsip data beku", tipe="tambah", target="P9",
         batasan="8, 35", status="rencana",
         masalah="Run acuan hilang, jadi tidak ada patokan untuk menilai perbaikan apa pun.",
         konsep="Reproduktibilitas: hasil = kode + konfigurasi + data. Ketiganya harus dibekukan.",
         uji="Run ulang dengan data beku memberi angka identik; angka dibanding acuan lama (RMSE 2D 0,042 m) dalam toleransi.",
         hasil="", commit=""),
    dict(id="F0b", tanggal="2026-12-08", fase="0", judul="Catat versi & tanggal unduh ERA5/IMOS", tipe="ubah", target="D1",
         batasan="8", status="rencana",
         masalah="ERA5T dan IMOS berubah dari waktu ke waktu; tanpa catatan, beda hasil tidak bisa dijelaskan.",
         konsep="Provenance data.",
         uji="summary.json memuat versi dan tanggal unduh setiap sumber.",
         hasil="", commit=""),
    dict(id="F0c", tanggal="2026-12-08", fase="0", judul="Cek konvergensi SWAN per kasus", tipe="ubah", target="P6",
         batasan="17", status="rencana",
         masalah="Kasus dianggap selesai bila berkas ada, walau iterasinya belum konvergen.",
         konsep="Iterasi SWAN stasioner dan kriteria berhenti (Zijlema & van der Westhuysen 2005).",
         uji="Setiap kasus punya status konvergensi; kasus tidak konvergen ditandai di log dan dihitung jumlahnya.",
         hasil="", commit=""),
    dict(id="F0d", tanggal="2026-12-08", fase="0", judul="Peringatan ukuran domain vs stasioner", tipe="tambah", target="P1",
         batasan="21", status="rencana",
         masalah="Tidak ada peringatan bila domain terlalu besar untuk asumsi stasioner.",
         konsep="Cepat rambat grup c_g dan waktu tempuh (tab Teori bagian 3).",
         uji="Log memberi peringatan bila waktu tempuh grup melintasi domain melebihi ambang.",
         hasil="", commit=""),
    dict(id="F0e", tanggal="2026-12-08", fase="0", judul="Kuantil peta tanpa batas atas (P²)", tipe="ubah", target="P8",
         batasan="29", status="rencana",
         masalah="Histogram berhenti di 4,98 m sehingga P99 di laut besar terpotong.",
         konsep="Kuantil streaming tanpa menyimpan data (Jain & Chlamtac 1985).",
         uji="P50/P90/P99 sama dengan kuantil eksak dari deret penuh di beberapa sel uji (selisih < 0,01 m).",
         hasil="", commit=""),
    dict(id="F0f", tanggal="2026-12-08", fase="0", judul="Kolokasi angin di titik angin", tipe="ubah", target="P2",
         batasan="5", status="rencana",
         masalah="Koefisien angin dihitung di titik batas tapi diterapkan di titik angin.",
         konsep="Kolokasi satelit di titik yang benar-benar dikoreksi.",
         uji="Bias angin terhadap satelit di titik angin mengecil pada tahun uji.",
         hasil="", commit=""),
    dict(id="F0g", tanggal="2026-12-08", fase="0", judul="Benchmark badai tetap + kurva galat vs M", tipe="tambah", target="P9",
         batasan="24, 27", status="rencana",
         masalah="Jumlah kasus 200 belum diuji untuk domain lain; kasus uji ekstrem hanya 10.",
         konsep="Konvergensi metamodel terhadap jumlah sampel (Camus dkk. 2011b).",
         uji="Kurva RMSE vs M (50–500) dan galat pada satu bulan badai SWAN penuh.",
         hasil="", commit=""),
    dict(id="F1a", tanggal="2026-12-08", fase="1", judul="Validasi in situ (buoy/ADCP): Hs, Tp, arah", tipe="tambah", target="P9",
         batasan="4, 7, 30", status="batal",
         masalah="Validasi hanya satelit (≥ 5 km dari pantai) yang juga dipakai kalibrasi; Tp dan arah tidak tervalidasi.",
         konsep="Validasi independen; statistik zero-crossing vs spektral (tab Teori bagian 7).",
         uji="Bias, RMSE, SI Hs/Tp/arah terhadap buoy; dibanding target yang disepakati sebelum dilihat.",
         hasil="Dibatalkan 2026-12-08: Konfersi tidak punya data in situ, dan katalog in situ CMEMS (013_030, 7 Des 2026) tidak memuat "
               "buoy gelombang TETAP di perairan Indonesia, Selat Malaka, maupun Laut Cina Selatan bagian selatan (dicek dengan VHM0, VAVH, dan VGHS). "
               "Hanya ada beberapa drifter yang melintas singkat (Laut Sawu Jan–Mar 2024, barat Sumatra 2024–25, Laut Sulu 2022–23). Diganti F1b dan F1c.", commit=""),
    dict(id="F1b", tanggal="2026-12-08", fase="1", judul="Validasi di lokasi analog: buoy CMEMS Australia utara & Korea", tipe="tambah", target="P9",
         batasan="7, 30", status="berjalan",
         masalah="Tidak ada buoy tetap di Indonesia, tetapi metode perlu diuji terhadap pengukuran in situ di perairan yang karakternya mirip.",
         konsep="Validasi di lokasi analog: rantai yang sama dijalankan di domain dengan buoy, lalu kesimpulannya dipindahkan dengan hati-hati. "
                "Kandidat tropis: Weipa 52121 (Teluk Carpentaria, laut dangkal semi-tertutup bermonsun, 2008–2026), Goodrich Bank (Laut Timor), "
                "Darwin/Fenton Patches dan Maningrida (Arafura), Cygnet Bay (Kimberley, pasut besar). "
                "Kandidat Korea: 36 buoy tetap KMA (2007–2026, Hs/Tp/arah) di Laut Kuning yang dangkal dan berpasut besar (analog Laut Jawa, "
                "tetapi beriklim sedang dengan musim dingin kuat dan topan), Selat Korea, dan Laut Timur. Drifter yang melintas Indonesia "
                "hanya pelengkap: singkat dan mutunya belum dicek.",
         uji="Bias, RMSE, SI Hs dan Tp di buoy; target disepakati sebelum hasil dilihat. Daftar kandidat: riset/buoy_cmems_asia.csv. TARGET TERKUNCI 2026-12-09 (disetujui PI sebelum hasil dilihat) untuk uji kalibrasi v0.1 di buoy lepas pantai domain A (2200185, 2200307): |bias| ≤ 0,05 m; rasio P99 kalibrasi/buoy 0,95–1,05; |bias| pada Hs buoy ≥ 3 m ≤ 0,3 m; dibandingkan dengan ERA5 tanpa kalibrasi. Kode kalibrasi dipakai apa adanya (tag v0.1-exploratory-prototype), tanpa penyetelan; hasil dilaporkan apa pun angkanya (PI: tidak cherry-picking).",
         hasil="Disetujui PI 2026-12-08 sebagai antrian 1 (REQUIRES EXPERIMENT). Langkah 1 (2026-12-09, riset/buoy.py, gambar F1b-01): di CMEMS, data Hs valid kebanyakan buoy baru mulai Sep 2023 (2200303 Apr 2025, 2200307 Okt 2025); hanya 2200102 (domain C) yang panjang, 2007–2026. Tp baru ada sejak 20 Nov 2025. Ada spike yang lolos QC good (mis. 17,8 m di 2200307, 15,0 m di 2200102). Langkah 2 (2026-12-09, riset/representatif.py, F1b-02): jam berdata buoy di domain A lebih tenang dari iklim 1995–2024 (badai/tahun 8,9→6,7 di 2200185; Hs tertinggi di bawah semua 30 maksimum tahunan di 2200303); di C, 2200102 mewakili iklim (17 tahun efektif). Data KMA 1996–kini butuh keanggotaan; PI memilih pilihan c (DR-48). Langkah 3 (2026-12-09, riset/validasi_era5.py, F1b-03, domain A saja): ERA5 TANPA kalibrasi meremehkan Hs di buoy lepas pantai ±30 % (Incheon bias −0,26 m, kuantil ERA5/buoy ±0,69; KOB163 −0,29 m), makin besar pada Hs tinggi (−1,6 m di kelas 3,5–4 m); buoy dekat pantai bias ±0. Langkah 4 (2026-12-09, riset/uji_kalibrasi.py, F1b-04): kalibrasi v0.1 apa adanya vs target terkunci (commit 6866d3d) → 1 dari 3 target lulus di kedua buoy. Incheon: bias −0,26→+0,003 m ✓, rasio P99 0,65→0,946 ✗ (target ≥ 0,95), bias Hs ≥ 3 m −1,52→−0,54 m ✗. KOB163: bias −0,29→−0,015 m ✓, P99 0,61→0,88 ✗, bias Hs ≥ 3 m −2,10→−1,34 m ✗ (1 tahun data, spike belum disaring). Langkah 5 (2026-12-09, DR-49 S1 + S4 disetujui PI): ulang dengan saringan. Incheon tidak ada yang dibuang, hasil identik. KOB163 176 jam dibuang (Jul–Okt 2026): kalibrasi RMSE 0,42→0,25 m, r 0,84→0,94, rasio P99 0,88→0,91, bias Hs ≥ 3 m −1,34→−0,55 m, kini setara Incheon. Tetap 1 dari 3 target di kedua buoy: kegagalan ekor berasal dari bentuk koreksi linear, bukan dari spike.", commit=""),
    dict(id="F1c", tanggal="2026-12-08", fase="1", judul="Validasi Tp & arah dengan spektrum satelit (CMEMS 014_006)", tipe="tambah", target="P9",
         batasan="4, 7, 13", status="rencana",
         masalah="Periode dan arah ERA5 di batas belum pernah diuji; data ini juga independen dari altimeter IMOS yang dipakai kalibrasi.",
         konsep="Spektrum gelombang dari SAR Sentinel-1 dan CFOSAT SWIM (produk L3 multi-tahun WAVE_GLO_PHY_SPC_L3_MY_014_006); "
                "partisi swell. Isi dan cakupan produk perlu dicek dulu (umumnya laut terbuka, swell panjang).",
         uji="Bias Tp dan arah ERA5 di titik batas terhadap spektrum satelit; menentukan perlu tidaknya kalibrasi periode (#4).",
         hasil="", commit=""),
    dict(id="F1d", tanggal="2026-12-08", fase="1", judul="Validasi multi-satelit: kalibrasi & validasi dari misi berbeda", tipe="ubah", target="P9",
         batasan="7, 30", status="rencana",
         masalah="IMOS sudah multi-misi, tetapi semua misi dipakai untuk kalibrasi sekaligus validasi, jadi validasi tidak independen. "
                 "Produk CMEMS lain (CCI 014_005, CNES 014_008, NRT 014_001) memproses ulang misi yang sama, sehingga hanya independen di pengolahan, bukan di pengukuran.",
         konsep="Validasi silang leave-one-mission-out: kalibrasi dengan satu kelompok misi (mis. Jason, CryoSat-2, SARAL), validasi dengan kelompok lain "
                "(mis. Sentinel-3A/B, Sentinel-6, SWOT nadir) yang tidak pernah dilihat kalibrasi, digabung dengan pemisahan tahun. "
                "Altimeter mode SAR (Sentinel-3/6, CryoSat-2) dan produk CMEMS 1 km umumnya lebih baik dekat pantai. Tetap hanya Hs (dan U10), bukan Tp atau arah.",
         uji="Bias, RMSE, SI, slope₀ Hs pada misi uji; dibanding validasi lama yang memakai misi sama. Bila selisihnya kecil, validasi lama tidak bias; "
             "bila besar, angka validasi lama terlalu optimis. Tambahan: perbandingan IMOS vs CCI pada lintasan yang sama sebagai ukuran ketidakpastian observasi.",
         hasil="", commit=""),
    dict(id="F2a", tanggal="2026-12-08", fase="2", judul="Batas spektral per partisi (HyWaves)", tipe="ubah", target="P5",
         batasan="13, 14, 26", status="rencana",
         masalah="Satu puncak JONSWAP dan Tp = Tm−1,0/0,90 untuk semua kondisi; laut bimodal dipaksa satu puncak.",
         konsep="Spektrum, partisi swell/wind sea, superposisi linear (tab Teori bagian 7–8).",
         uji="Galat Tp dan arah terhadap SWAN spektral penuh dan buoy turun dibanding alur sekarang; Hs tidak memburuk.",
         hasil="", commit=""),
    dict(id="F3a", tanggal="2026-12-08", fase="3", judul="Residu muka air non-pasut (D-Flow FM)", tipe="tambah", target="P3",
         batasan="10", status="rencana",
         masalah="Muka air hanya pasut; saat badai kedalaman diremehkan.",
         konsep="Komponen muka air: pasut, surge, musiman.",
         uji="Hs dekat pantai saat badai berubah sesuai muka air; validasi silang tidak memburuk.",
         hasil="", commit=""),
    dict(id="F3b", tanggal="2026-12-08", fase="3", judul="Medan angin sebagai prediktor", tipe="tambah", target="P3",
         batasan="9", status="rencana",
         masalah="Satu angin untuk seluruh domain.",
         konsep="Pembangkitan lokal oleh angin, fetch (tab Teori bagian 8); EOF medan angin.",
         uji="Galat terhadap benchmark non-stasioner (0,072 m) turun.",
         hasil="", commit=""),
    dict(id="F4a", tanggal="2026-12-08", fase="4", judul="Produk downtime / jendela kerja", tipe="tambah", target="D2",
         batasan="32", status="rencana",
         masalah="Belum ada produk persistensi dan jendela kerja yang diminta proyek.",
         konsep="Analisis persistensi dan kriteria operasi.",
         uji="Hasil cocok dengan perhitungan manual dari deret per jam di satu titik.",
         hasil="", commit=""),
    dict(id="F4b", tanggal="2026-12-08", fase="4", judul="Ekstrem: kejadian sintetik lewat RBF (Gouldby)", tipe="tambah", target="P7",
         batasan="28", status="rencana",
         masalah="30 tahun belum cukup untuk periode ulang panjang.",
         konsep="Nilai ekstrem multivariat; RBF sebagai fungsi transfer kejadian sintetik.",
         uji="Periode ulang dekat pantai stabil terhadap jumlah kejadian sintetik; kejadian di luar awan kasus ditandai.",
         hasil="", commit=""),
]

STATUS = {  # label, gaya mermaid
    "rencana": ("usulan AI · PENDING REVIEW", "fill:#f3f4f6,stroke:#9ca3af,stroke-dasharray:5 4,color:#374151"),
    "berjalan": ("berjalan", "fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a"),
    "berhasil": ("berhasil", "fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d"),
    "gagal": ("gagal", "fill:#fee2e2,stroke:#dc2626,stroke-dasharray:3 3,color:#7f1d1d"),
    "batal": ("dibatalkan", "fill:#f3f4f6,stroke:#6b7280,stroke-dasharray:2 4,color:#6b7280"),
}
CORET = {"gagal", "batal"}
NODE_STYLE = {
    "terminal": "fill:#1c2d6b,stroke:#1c2d6b,color:#ffffff",
    "data": "fill:#e0f2fe,stroke:#0e7c86,stroke-width:2px,color:#0f172a",
    "proses": "fill:#eef2ff,stroke:#1c2d6b,stroke-width:2px,color:#111827",
    "keputusan": "fill:#fef3c7,stroke:#a16207,stroke-width:2px,color:#111827",
    "lewat": "fill:#fff7ed,stroke:#c2410c,stroke-dasharray:4 3,color:#7c2d12",
    "gagal": "fill:#fee2e2,stroke:#dc2626,color:#7f1d1d",
}


def strike(s: str) -> str:
    """Coret teks dengan karakter gabung U+0336 (terbaca di Mermaid GitHub dan di halaman)."""
    return "".join(ch + "̶" if ch != " " else ch for ch in s)


def q(s: str) -> str:
    return s.replace('"', "'")


def mermaid() -> str:
    L = ["flowchart TD"]
    for i, shape, lab in NODES:
        a, b = SHAPE[shape]
        L.append(f"  {i}{a}{q(lab)}{b}")
    for a, b, lab in EDGES:
        L.append(f"  {a} -->|{lab}| {b}" if lab else f"  {a} --> {b}")
    for k, st in NODE_STYLE.items():
        L.append(f"  classDef n_{k} {st}")
    for k in NODE_STYLE:
        ids = [i for i, s, _ in NODES if s == k]
        if ids:
            L.append(f"  class {','.join(ids)} n_{k}")
    for k, (_, st) in STATUS.items():
        L.append(f"  classDef {k} {st}")
    for v in INTERVENSI:
        j = v["judul"] if v["status"] not in CORET else strike(v["judul"])
        tanda = {"berhasil": "✓ ", "gagal": "✗ ", "batal": "✗ ", "berjalan": "▶ "}.get(v["status"], "")
        L.append(f'  {v["id"]}("{tanda}{v["id"]} · {q(j)}<br>{STATUS[v["status"]][0]} · batasan no. {v["batasan"]}")')
        verb = "mengubah" if v["tipe"] == "ubah" else "menambah"
        L.append(f'  {v["id"]} -. {verb} .-> {v["target"]}')
        L.append(f'  class {v["id"]} {v["status"]}')
    return "\n".join(L)


LEGENDA = ("Simbol: kapsul biru tua = mulai/selesai · jajaran genjang = data masuk/keluar · persegi = proses · "
           "belah ketupat = keputusan (diambil dari kode) · oranye putus = jalur pengecualian · merah = berhenti dengan galat. "
           "Kotak bundar = intervensi, ditempel ke langkah yang diubah/ditambah: abu-abu putus = rencana · biru = berjalan · "
           "hijau ✓ = berhasil · merah ✗ dicoret = gagal · abu-abu ✗ dicoret = dibatalkan. Yang gagal tidak dihapus.")


def md() -> str:
    lab = {i: l.split("<br>")[0] for i, _, l in NODES}
    out = ["# Alur metode & riwayat intervensi", "",
           "Dihasilkan dari `src/alur.py`; ubah di sana, bukan di berkas ini.", "", LEGENDA, "",
           "```mermaid", mermaid(), "```", "",
           "## Daftar intervensi", "",
           "| ID | Tanggal | Fase | Intervensi | Tipe | Langkah | Batasan | Status | Hasil / catatan | Commit |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for v in INTERVENSI:
        j = f"~~{v['judul']}~~" if v["status"] in CORET else v["judul"]
        out.append(f'| {v["id"]} | {v["tanggal"]} | {v["fase"]} | {j} | {v["tipe"]} | {lab[v["target"]]} | #{v["batasan"]} | '
                   f'{STATUS[v["status"]][0]} | {v["hasil"] or "—"} | {v["commit"] or "—"} |')
    out += ["", "## Kartu belajar per intervensi", "",
            "Setiap intervensi dibahas dulu sebelum dikerjakan: masalahnya apa, konsep yang perlu dipahami, dan ukuran berhasilnya.", ""]
    for v in INTERVENSI:
        j = f"~~{v['judul']}~~" if v["status"] in CORET else v["judul"]
        out += [f"### {v['id']} · {j}", "",
                f"- **Status:** {STATUS[v['status']][0]} · **masuk di:** {lab[v['target']]} ({'mengubah' if v['tipe'] == 'ubah' else 'menambah'}) · **batasan:** #{v['batasan']}",
                f"- **Masalah:** {v['masalah']}",
                f"- **Konsep yang perlu dipahami:** {v['konsep']}",
                f"- **Ukuran berhasil:** {v['uji']}",
                f"- **Hasil:** {v['hasil'] or 'belum'}", ""]
    out += ["Nomor batasan merujuk ke [BATASAN.md](BATASAN.md). Riwayat perubahan ada di [CHANGELOG.md](CHANGELOG.md)."]
    return "\n".join(out) + "\n"


def section() -> str:
    e = html.escape
    lab = {i: l.split("<br>")[0] for i, _, l in NODES}
    rows = []
    for v in INTERVENSI:
        j = f"<s>{e(v['judul'])}</s>" if v["status"] in CORET else e(v["judul"])
        rows.append(
            f'<tr class="st-{v["status"]}"><td>{e(v["id"])}</td><td>{j}<details class="kartu"><summary>kartu belajar</summary>'
            f'<p><b>Masalah:</b> {e(v["masalah"])}</p><p><b>Konsep:</b> {e(v["konsep"])}</p><p><b>Ukuran berhasil:</b> {e(v["uji"])}</p></details></td>'
            f'<td>{"mengubah" if v["tipe"] == "ubah" else "menambah"} · {e(lab[v["target"]])}</td>'
            f'<td>#{e(v["batasan"])}</td><td><span class="badge st-{v["status"]}">{e(STATUS[v["status"]][0])}</span></td><td>{e(v["hasil"] or "—")}</td></tr>')
    return f'''<p class="count" style="margin-top:0">{e(LEGENDA)} Sumber: <code>src/alur.py</code>; salinan di <code>ALUR.md</code>.</p>
    <div class="mm-wrap"><pre class="mermaid" id="alurMm">{e(mermaid())}</pre></div>
    <div class="tscroll"><table class="t bt alur"><tr><th>ID</th><th>Intervensi</th><th>Masuk di</th><th>Batasan</th><th>Status</th><th>Hasil</th></tr>{"".join(rows)}</table></div>
    <script>
    (function () {{
      const el = document.getElementById('alurMm'); let done = false;
      function go() {{
        if (done || !el.offsetParent) return; done = true;
        const draw = () => {{
          const t = document.documentElement.dataset.theme, dark = t ? t === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
          mermaid.initialize({{ startOnLoad: false, theme: dark ? 'dark' : 'default', securityLevel: 'strict', flowchart: {{ htmlLabels: true, useMaxWidth: false }} }});
          mermaid.run({{ nodes: [el] }}).catch(err => {{ el.insertAdjacentText('beforebegin', 'Diagram gagal dirender: ' + err.message); }});
        }};
        if (window.mermaid) return draw();
        const s = document.createElement('script');
        s.src = 'https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js';
        s.onload = draw;
        document.head.appendChild(s);
      }}
      // render saat diagram terlihat; tab yang tersembunyi tidak memicu IntersectionObserver secara andal, jadi cek berkala juga
      new IntersectionObserver(es => {{ if (es.some(x => x.isIntersecting)) go(); }}).observe(el.parentNode);
      const tm = setInterval(() => {{
        if (done) return clearInterval(tm);
        const r = el.parentNode.getBoundingClientRect();
        if (el.offsetParent && r.top < innerHeight && r.bottom > 0) go();
      }}, 700);
    }})();
    </script>'''


def changelog_html(path: Path) -> str:
    """CHANGELOG.md → HTML sederhana (judul ##/###, daftar bertingkat, **tebal**, `kode`, [tautan](url))."""
    e = html.escape

    def inline(t: str) -> str:
        t = e(t)
        t = __import__("re").sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
        t = __import__("re").sub(r"`([^`]+)`", r"<code>\1</code>", t)
        return __import__("re").sub(r"\[([^\]]+)\]\(([^)]+)\)", r"<a href='\2'>\1</a>", t)

    out, depth, para = [], 0, []

    def close_lists(to=0):
        nonlocal depth
        while depth > to:
            out.append("</li></ul>")
            depth -= 1

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()

    # blok kode (contoh format entri) tidak dirender di halaman
    lines = __import__("re").sub(r"```.*?```\n?", "", path.read_text(encoding="utf-8"), flags=__import__("re").S).splitlines()
    start = next((i for i, l in enumerate(lines) if l.startswith("## [")), 0)   # lewati pendahuluan
    for l in lines[start:]:
        s = l.strip()
        if l.startswith("## ") or l.startswith("### ") or s == "---" or not s:
            flush()
            close_lists()
            if l.startswith("## "):
                out.append(f"<h3>{inline(l[3:])}</h3>")
            elif l.startswith("### "):
                out.append(f"<h4>{inline(l[4:])}</h4>")
            continue
        if s.startswith("- "):
            flush()
            lvl = (len(l) - len(l.lstrip())) // 2 + 1
            if lvl > depth:
                while depth < lvl:
                    out.append("<ul><li>")
                    depth += 1
            else:
                close_lists(lvl)
                out.append("</li><li>")
            out.append(inline(s[2:]))
        elif depth:
            out.append(" " + inline(s))
        else:
            para.append(s)
    flush()
    close_lists()
    return "\n".join(out)


if __name__ == "__main__":
    src = Path(sys.argv[1])
    ids = {i for i, _, _ in NODES}
    for a, b, _ in EDGES:
        assert a in ids and b in ids, (a, b)
    seen = set()
    for v in INTERVENSI:
        assert v["target"] in ids, f"target tidak dikenal: {v['id']}"
        assert v["status"] in STATUS and v["tipe"] in ("ubah", "tambah"), v["id"]
        assert v["id"] not in seen, f"id ganda: {v['id']}"
        for k in ("masalah", "konsep", "uji"):
            assert v.get(k), f"{v['id']}: kartu belajar '{k}' kosong"
        seen.add(v["id"])
    (src / "alur_section.html").write_text(section(), encoding="utf-8", newline="\n")
    if len(sys.argv) > 2:
        root = Path(sys.argv[2])
        (root / "ALUR.md").write_text(md(), encoding="utf-8", newline="\n")
        if (root / "CHANGELOG.md").exists():
            (src / "changelog_section.html").write_text(changelog_html(root / "CHANGELOG.md"), encoding="utf-8", newline="\n")
    print(len(NODES), "simpul,", len(INTERVENSI), "intervensi")
