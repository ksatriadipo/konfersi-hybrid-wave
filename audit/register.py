"""Register audit Phase 0: komponen, keputusan metodologis, temuan, literatur → dokumen Markdown + data dashboard.

Jalankan:  python audit/register.py
Menghasilkan METHODOLOGICAL_DECISION_REGISTER.md, LITERATURE_MATRIX.md, RESEARCH_PROGRESS_DASHBOARD.md, dan
audit/dashboard.json (dipakai tab "Dashboard Riset").

HUMAN APPROVAL GATE
- Kolom `status` HANYA boleh diubah oleh Principal Investigator (PI): PENDING REVIEW, APPROVED, REVISE, REJECTED,
  REQUIRES EXPERIMENT. AI tidak boleh mengisi APPROVED.
- Kolom `usulan_ai` adalah saran AI dan tidak mengikat.
- `paham_pi` pada KOMPONEN diisi PI: "belum", "sebagian", "paham". Nilai awal selalu "belum dikonfirmasi".
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAG = "v0.1-exploratory-prototype"
GH = f"https://github.com/ksatriadipo/hybrid-wave/blob/{TAG}/swan_hybrid/"
STATUS_SAH = {"PENDING REVIEW", "APPROVED", "REVISE", "REJECTED", "REQUIRES EXPERIMENT"}

# Kategori asal (brief §3)
ASAL = {"C13": "Metode asli Camus et al. (2013)", "LIT": "Diadopsi dari literatur lain", "PI": "Keputusan eksplisit PI",
        "AI": "Keputusan independen AI", "UNJ": "Belum memiliki justifikasi ilmiah memadai"}


def k(f, a, b=None):
    return f"{f} L{a}{'–' + str(b) if b else ''}|{GH}{f}#L{a}{'-L' + str(b) if b else ''}"


# ---------------------------------------------------------------- komponen (untuk dashboard)
KOMPONEN = [
    dict(id="K1", nama="Input & grid", kode=[k("pipeline.py", 110, 128), k("swan_io.py", 55, 89), k("data/bathy.py", 230, 290)],
         verifikasi="W16 ✓ (grid)", keputusan=["DR-02", "DR-03", "DR-04", "DR-05", "DR-06", "DR-07", "DR-08", "DR-09"], paham_pi="belum dikonfirmasi"),
    dict(id="K2", nama="Kalibrasi ERA5–altimeter", kode=[k("calib.py", 19, 99), k("pipeline.py", 176, 248)],
         verifikasi="W01–W04 ✓; literatur: Campos 2022 & Lodise 2024 dibaca penuh (sebagian mendukung)",
         keputusan=["DR-10", "DR-11", "DR-12", "DR-13", "DR-14", "DR-15", "DR-16", "DR-17", "DR-18"], paham_pi="belum dikonfirmasi"),
    dict(id="K3", nama="Matriks fitur & PCA", kode=[k("pipeline.py", 262, 273), k("hybrid.py", 38, 50)],
         verifikasi="W05 ✓; Camus 2013 dibaca penuh (mendukung)", keputusan=["DR-19", "DR-20", "DR-21", "DR-22"], paham_pi="belum dikonfirmasi"),
    dict(id="K4", nama="Seleksi MDA & kasus uji", kode=[k("hybrid.py", 54, 66), k("pipeline.py", 276, 290)],
         verifikasi="W06 ✓; Camus 2013 (mendukung MDA, M = 500)", keputusan=["DR-23", "DR-24", "DR-25"], paham_pi="belum dikonfirmasi"),
    dict(id="K5", nama="Propagasi SWAN stasioner", kode=[k("pipeline.py", 356, 424), k("swan_io.py", 136, 189)],
         verifikasi="W07 ✓, W08 ✓ (rasio 0,90 hanya untuk γ = 3,3)", keputusan=["DR-26", "DR-27", "DR-28", "DR-29", "DR-30", "DR-31", "DR-32", "DR-33"],
         paham_pi="belum dikonfirmasi"),
    dict(id="K6", nama="Rekonstruksi RBF titik", kode=[k("hybrid.py", 69, 134), k("pipeline.py", 426, 483)],
         verifikasi="W09 ✓, W10 ✓ (Rippa eksak), W11 ✓", keputusan=["DR-34", "DR-35", "DR-36", "DR-37"], paham_pi="belum dikonfirmasi"),
    dict(id="K7", nama="RBF 2D, koefisien transfer & statistik", kode=[k("pipeline.py", 520, 627)],
         verifikasi="W12 ✗ (kuantil atas terpotong — perilaku kode)", keputusan=["DR-38", "DR-39"], paham_pi="belum dikonfirmasi"),
    dict(id="K8", nama="Validasi", kode=[k("pipeline.py", 465, 483), k("altval.py", 32, 92), k("valstats.py", 18, 93), k("report.py", 15, 60)],
         verifikasi="W13 ✓, W14 ✗ (dua definisi SI), W15 ✓", keputusan=["DR-40", "DR-41", "DR-42", "DR-43", "DR-48", "DR-49", "DR-50"], paham_pi="belum dikonfirmasi"),
    dict(id="K9", nama="Lokasi & desain studi", kode=[], verifikasi="peta S1-01–S1-03 (tab Penelitian)", keputusan=["DR-44", "DR-45", "DR-46", "DR-47"],
         paham_pi="belum dikonfirmasi"),
]

# ---------------------------------------------------------------- keputusan metodologis
# asal: daftar kode ASAL; bukti: dasar klasifikasi; usulan_ai: saran AI (tidak mengikat); eksperimen: yang dibutuhkan bila ada
D = lambda **kw: dict(status="PENDING REVIEW", **kw)  # noqa: E731
KEPUTUSAN = [
    D(id="DR-01", komp="K1", judul="Pendekatan downscaling hibrida MDA + SWAN + RBF", nilai="Kerangka Camus dkk. (2011b, 2013)",
      asal=["C13", "PI"], bukti="PI: “pakai yang metode MDA… buatkan casenya 30 tahun” (27 Okt 2026); Camus 2013 dibaca penuh.",
      kode=k("pipeline.py", 1, 11), usulan_ai="APPROVED oleh PI bila setuju (sudah keputusan PI)", eksperimen=""),
    D(id="DR-02", komp="K1", judul="Sumber forcing gelombang: deret titik ERA5 (CDS timeseries)", nilai="swh, mwd, mwp per jam",
      asal=["AI"], bukti="Camus 2013 memakai reanalisis GOW (WW3) terkalibrasi + spektrum berarah di batas. Pilihan ERA5 dari AI karena tersedia global.",
      kode=k("pipeline.py", 38, 39), usulan_ai="REVISE: catat versi; uji alternatif (WAVERYS/regional)", eksperimen="banding ERA5 vs hindcast regional di Laut Kuning"),
    D(id="DR-03", komp="K1", judul="Satu titik ERA5 per sisi laut, digeser keluar 0,25° s.d. 5 kali", nilai="seragam sepanjang sisi",
      asal=["AI", "UNJ"], bukti="Camus 2013 memakai node tiap 0,5° sepanjang batas (n1 = 9) sehingga variasi spasial batas terwakili. Penyederhanaan oleh AI.",
      kode=k("pipeline.py", 110, 128), usulan_ai="REQUIRES EXPERIMENT", eksperimen="banding 1 vs 2–3 titik per sisi terhadap buoy"),
    D(id="DR-04", komp="K1", judul="Angin seragam dari satu titik ERA5 dekat pusat domain", nilai="u10, v10 satu titik",
      asal=["AI", "UNJ"], bukti="Camus 2013 memakai 4 node angin NCEP. Penyederhanaan oleh AI.", kode=k("pipeline.py", 302, 306),
      usulan_ai="REQUIRES EXPERIMENT", eksperimen="beberapa titik angin / EOF medan angin"),
    D(id="DR-05", komp="K1", judul="Muka air pasut FES2022 sebagai variabel seleksi dan SET LEVEL SWAN", nilai="wl per jam",
      asal=["AI"], bukti="Tidak ada di Camus 2013 (variabel hanya Hs, Tm, θ, W10). Ditambahkan AI; relevan untuk perairan berpasut besar.",
      kode=k("pipeline.py", 254, 258), usulan_ai="PENDING REVIEW (masuk akal untuk Laut Kuning)", eksperimen="sensitivitas Hs dekat pantai terhadap wl"),
    D(id="DR-06", komp="K1", judul="Batimetri gabungan GEBCO → BATNAS → user, transisi linear 1 km", nilai="resolusi 6″, blend 1000 m",
      asal=["PI", "AI"], bukti="PI meminta batimetri user dan GEBCO untuk area di luar BATNAS (12 Okt 2026); lebar transisi 1 km dari AI.",
      kode=k("data/bathy.py", 230, 290), usulan_ai="PENDING REVIEW", eksperimen=""),
    D(id="DR-07", komp="K1", judul="Garis pantai otomatis BIG / klasifikasi citra Esri (QDA)", nilai="auto",
      asal=["AI"], bukti="Fitur platform dari AI; di luar Indonesia (Korea) memakai klasifikasi citra.", kode=k("data/coastline.py", 145, 258),
      usulan_ai="REVISE untuk Laut Kuning (dataran pasang surut luas)", eksperimen="cek garis pantai vs citra di domain terpilih"),
    D(id="DR-08", komp="K1", judul="Grid SWAN 1 km; sisi terbuka bila ≥ 30 % sel tepi > 5 m", nilai="dx 1000 m",
      asal=["AI", "UNJ"], bukti="Camus 2013: 0,01° × 0,008° (±1 km) + grid bersarang 0,005°. Ambang 30 %/5 m dari AI.", kode=k("swan_io.py", 55, 76),
      usulan_ai="PENDING REVIEW", eksperimen="sensitivitas resolusi 1 km vs 500 m"),
    D(id="DR-09", komp="K1", judul="Periode studi 30 tahun (minimum 1 tahun)", nilai="1995–2024", asal=["PI"],
      bukti="PI: “buatkan casenya 30 tahun” (27 Okt 2026). Minimum 365 hari dari AI.", kode=k("config.py", 40, 41), usulan_ai="APPROVED oleh PI bila setuju", eksperimen=""),
    D(id="DR-10", komp="K2", judul="Kalibrasi forcing sebelum seleksi kasus", nilai="calibrate → select",
      asal=["C13", "PI"], bukti="Camus 2013 Fig. 1 & §4: kalibrasi reanalisis sebelum seleksi. PI: “Boleh” setelah usulan AI (28 Okt 2026, persetujuan umum tanpa detail).",
      kode=k("pipeline.py", 687, 694), usulan_ai="PENDING REVIEW (urutan didukung C13)", eksperimen=""),
    D(id="DR-11", komp="K2", judul="Data kalibrasi: altimeter IMOS (Ribal & Young 2019)", nilai="Hs Ku/Ka terkalibrasi, QC 1–2",
      asal=["LIT", "AI"], bukti="Lodise dkk. 2024 memakai IMOS QC 1–2 (dibaca penuh). Camus 2013 memakai satelit (via Mínguez 2011a).",
      kode=k("data/imos.py", 96, 130), usulan_ai="PENDING REVIEW", eksperimen=""),
    D(id="DR-12", komp="K2", judul="Kolokasi: per lintasan, R = 50 km (Hs) / 25 km (U10), ±0,5 jam, ≥ 5 titik, bobot linear, ≥ 20 km dari pantai",
      nilai="lihat judul", asal=["LIT", "AI", "UNJ"],
      bukti="Campos 2022 (dibaca penuh): 25 km, 0,5 jam, bobot GAUSSIAN di titik grid. Camus 2013: radius 1,5°. Radius 50 km, bobot linear, 20 km pantai = pilihan AI.",
      kode=k("calib.py", 26, 51) + ";" + k("pipeline.py", 193, 198), usulan_ai="REQUIRES EXPERIMENT", eksperimen="sensitivitas R (25/50/100 km) dan bobot (linear/Gaussian)"),
    D(id="DR-13", komp="K2", judul="Bentuk koreksi: pemetaan kuantil linear P1–P99 (a·x + b)", nilai="QM linear",
      asal=["LIT", "AI"], bukti="Campos 2022 (dibaca penuh): QM linear untuk ANGIN ERA5. Penerapan ke Hs = perluasan AI. Camus 2013/Mínguez 2011: bentuk pangkat a(θ)·Hs^b(θ).",
      kode=k("calib.py", 54, 60), usulan_ai="REQUIRES EXPERIMENT", eksperimen="banding QM linear vs bentuk pangkat Mínguez di Laut Kuning"),
    D(id="DR-14", komp="K2", judul="Ketergantungan arah: 4 sektor 90° tetap, min 40 sampel, fallback global, butuh ≥ 3 sektor valid",
      nilai="U/T/S/B", asal=["AI", "UNJ"], bukti="Camus 2013/Mínguez 2011: parameter kontinu terhadap arah. Breivik dkk. 2009 (dikutip C13) memakai 4 sektor untuk regresi downscaling, bukan kalibrasi. Ambang 40 & 3 dari AI.",
      kode=k("calib.py", 68, 99) + ";" + k("pipeline.py", 205, 207), usulan_ai="REQUIRES EXPERIMENT", eksperimen="banding sektor tetap vs kontinu (spline)"),
    D(id="DR-15", komp="K2", judul="Kalibrasi angin: QM global, pasangan dari titik batas, diterapkan di titik angin", nilai="global",
      asal=["AI", "UNJ"], bukti="Tidak ada di Camus 2013. Campos 2022 mengkalibrasi titik demi titik.", kode=k("pipeline.py", 214, 245),
      usulan_ai="REVISE: kolokasi di titik angin", eksperimen=""),
    D(id="DR-16", komp="K2", judul="Uji silang kalibrasi tahun genap → ganjil", nilai="split tahun", asal=["AI"],
      bukti="Desain AI; tidak dari literatur yang dibaca.", kode=k("pipeline.py", 201, 204), usulan_ai="PENDING REVIEW", eksperimen=""),
    D(id="DR-17", komp="K2", judul="Ambang jumlah pasangan: 100 (dengan filter pantai), 60 minimum", nilai="60 / 100",
      asal=["AI", "UNJ"], bukti="Pilihan AI tanpa rujukan.", kode=k("pipeline.py", 194, 198), usulan_ai="REQUIRES EXPERIMENT", eksperimen="stabilitas a, b vs jumlah pasangan (bootstrap)"),
    D(id="DR-18", komp="K2", judul="Hs < 1 m ikut dalam kalibrasi", nilai="semua Hs > 0", asal=["AI", "UNJ"],
      bukti="Lodise 2024 (dibaca penuh) membuang Hs < 1 m karena derau altimeter. Kode tetap memakainya.", kode=k("data/imos.py", 105),
      usulan_ai="REVISE", eksperimen="banding kalibrasi dengan/tanpa Hs < 1 m"),
    D(id="DR-19", komp="K3", judul="Vektor fitur: per sisi (Hs, Tm, cos θ, sin θ) + u10, v10 + wl", nilai="19 variabel (4 sisi)",
      asal=["C13", "AI"], bukti="Camus 2013: Hs, Tm, θx, θy per node + W10x, W10y. Penambahan wl dari AI.", kode=k("pipeline.py", 262, 273),
      usulan_ai="PENDING REVIEW", eksperimen=""),
    D(id="DR-20", komp="K3", judul="Standardisasi z-score per kolom", nilai="ddof 0", asal=["C13"], bukti="Camus 2013 §5.", kode=k("hybrid.py", 40, 42),
      usulan_ai="PENDING REVIEW", eksperimen=""),
    D(id="DR-21", komp="K3", judul="Jumlah PC: ≥ 99 % varians", nilai="99 %", asal=["C13", "AI"],
      bukti="Camus 2013 memilih d dari kurva galat rekonstruksi per variabel dan berakhir di 99,0 %; kode memakai ambang varians tetap tanpa cek galat rekonstruksi.",
      kode=k("hybrid.py", 44, 46), usulan_ai="REVISE: laporkan galat rekonstruksi per variabel", eksperimen="kurva galat rekonstruksi vs d"),
    D(id="DR-22", komp="K3", judul="Normalisasi min–max PC ke 0–1, dipakai untuk MDA dan RBF", nilai="0–1 per PC", asal=["C13", "AI"],
      bukti="Camus 2013 §7: normalisasi 0–1 untuk RBF. Untuk MDA tidak dinyatakan eksplisit. Efek: semua PC berbobot setara.", kode=k("hybrid.py", 48, 50),
      usulan_ai="REQUIRES EXPERIMENT", eksperimen="MDA di PC ternormalisasi vs PC berskala varians"),
    D(id="DR-23", komp="K4", judul="MDA max-min; kasus pertama = jam dengan Hs batas terbesar", nilai="Polinsky max-min", asal=["C13"],
      bukti="Camus 2013 §5 (dibaca penuh): sama.", kode=k("hybrid.py", 54, 66), usulan_ai="PENDING REVIEW", eksperimen=""),
    D(id="DR-24", komp="K4", judul="Jumlah kasus M = 200 (UI) — default kode 500", nilai="200", asal=["AI", "UNJ"],
      bukti="Camus 2013 memakai M = 500; Camus 2011b: galat kecil pada M ≈ 100. Klaim “akurasi jenuh ±200” di config.py belum didukung uji yang terdokumentasi.",
      kode=k("config.py", 21, 22), usulan_ai="REQUIRES EXPERIMENT", eksperimen="kurva galat vs M (50–500) di domain Laut Kuning"),
    D(id="DR-25", komp="K4", judul="Kasus uji K = 50, seperlima dari 1 % Hs tertinggi, seed 42", nilai="50", asal=["AI"],
      bukti="Desain AI. Camus 2013 memvalidasi dengan buoy, bukan kasus uji.", kode=k("pipeline.py", 282, 286), usulan_ai="PENDING REVIEW", eksperimen=""),
    D(id="DR-26", komp="K5", judul="SWAN mode stasioner, tiap kasus independen", nilai="COMPUTE STAT", asal=["C13"],
      bukti="Camus 2013 §2: stasioner, domain ±50 km searah propagasi utama.", kode=k("swan_io.py", 185), usulan_ai="PENDING REVIEW (cek ukuran domain)", eksperimen=""),
    D(id="DR-27", komp="K5", judul="Syarat batas parametrik JONSWAP seragam per sisi", nilai="BOUNDSPEC PAR", asal=["AI", "UNJ"],
      bukti="Camus 2013 §6: spektrum berarah dari GOW tiap 0,1° di batas. Penyederhanaan AI karena ERA5 titik tidak memberi spektrum.",
      kode=k("swan_io.py", 154, 162), usulan_ai="REQUIRES EXPERIMENT", eksperimen="batas spektral (partisi ERA5) vs parametrik"),
    D(id="DR-28", komp="K5", judul="Tp = Tm−1,0 / 0,90", nilai="0,90", asal=["AI"],
      bukti="Diturunkan AI dari bentuk JONSWAP γ = 3,3; W08 membuktikan 0,903 untuk γ = 3,3, 0,857 untuk γ = 1.", kode=k("pipeline.py", 40),
      usulan_ai="REQUIRES EXPERIMENT", eksperimen="validasi Tp terhadap buoy KMA"),
    D(id="DR-29", komp="K5", judul="Sebaran arah batas 25°", nilai="σθ = 25°", asal=["AI", "UNJ"], bukti="Pilihan AI tanpa rujukan.",
      kode=k("pipeline.py", 77), usulan_ai="REQUIRES EXPERIMENT", eksperimen="sensitivitas 15/25/35°"),
    D(id="DR-30", komp="K5", judul="Batas bawah Hs 0,05 m dan Tp 1,5 s", nilai="0,05 / 1,5", asal=["AI"], bukti="Stabilitas numerik; pilihan AI.",
      kode=k("pipeline.py", 41) + ";" + k("pipeline.py", 371), usulan_ai="PENDING REVIEW", eksperimen=""),
    D(id="DR-31", komp="K5", judul="Fisika SWAN: GEN3 Westhuysen, triad, Battjes–Janssen α 1 γ 0,73, gesekan JONSWAP 0,038",
      nilai="lihat judul", asal=["LIT", "AI"], bukti="Parameter standar SWAN; 0,038 sesuai Zijlema dkk. 2012 (metadata Crossref, naskah belum dibaca). Pemilihan set oleh AI.",
      kode=k("swan_io.py", 163, 170), usulan_ai="PENDING REVIEW", eksperimen="sensitivitas γ pecah (Salmon 2015) dan gesekan"),
    D(id="DR-32", komp="K5", judul="Resolusi spektral 36 arah × 30 frekuensi (0,03–1 Hz)", nilai="10°", asal=["AI"], bukti="Pilihan AI umum.",
      kode=k("swan_io.py", 141), usulan_ai="PENDING REVIEW", eksperimen=""),
    D(id="DR-33", komp="K5", judul="Kasus valid = berkas keluaran ada; run gagal bila valid < max(20; 0,8·M)", nilai="0,8", asal=["AI", "UNJ"],
      bukti="Tidak ada cek konvergensi; NaN Hs diganti 0 (pipeline.py L436) sehingga kasus bermasalah tetap “valid”. Lihat T-05.", kode=k("pipeline.py", 426, 441),
      usulan_ai="REVISE", eksperimen="cek konvergensi dari PRINT"),
    D(id="DR-34", komp="K6", judul="RBF Gaussian + suku linear", nilai="φ = exp(−r²/2c²)", asal=["C13"], bukti="Camus 2013 pers. (4)–(6) (dibaca penuh).",
      kode=k("hybrid.py", 93, 100), usulan_ai="PENDING REVIEW", eksperimen=""),
    D(id="DR-35", komp="K6", judul="Parameter bentuk c: Rippa LOO per keluaran, 28 kandidat log 10^−0,5…10^1,3 × median jarak tetangga; lewati bila max|A⁻¹| > 10¹²",
      nilai="lihat judul", asal=["C13", "AI"], bukti="Camus 2013: c optimal dengan Rippa. Grid kandidat & ambang singular dari AI. W10: rumus Rippa eksak untuk sistem diperbesar.",
      kode=k("hybrid.py", 103, 134), usulan_ai="PENDING REVIEW", eksperimen="sensitivitas rentang grid c"),
    D(id="DR-36", komp="K6", judul="Variabel yang diinterpolasi: Hs, Tps, cos θ, sin θ", nilai="4 keluaran", asal=["C13"],
      bukti="Camus 2013 pers. (7)–(10): Hs, Tp, θx, θy.", kode=k("pipeline.py", 426, 441), usulan_ai="PENDING REVIEW", eksperimen=""),
    D(id="DR-37", komp="K6", judul="Kasus tenang (Hs < 0,01 m) diisi median Tp/arah", nilai="median", asal=["AI"], bukti="Stabilitas RBF; pilihan AI.",
      kode=k("pipeline.py", 449, 455), usulan_ai="PENDING REVIEW", eksperimen=""),
    D(id="DR-38", komp="K7", judul="Peta 2D: satu c bersama (median Rippa Hs dari 120 sel acak) untuk semua sel & variabel", nilai="c̄",
      asal=["AI", "UNJ"], bukti="Efisiensi komputasi; berbeda dari titik (c per variabel) → T-04.", kode=k("pipeline.py", 537, 546),
      usulan_ai="REQUIRES EXPERIMENT", eksperimen="galat peta dengan c bersama vs c per sel di sampel sel"),
    D(id="DR-39", komp="K7", judul="Statistik streaming: histogram 0,02 m × 250 kelas; arah rata-rata berbobot Hs", nilai="0,02 × 250",
      asal=["AI"], bukti="Pilihan AI; W12 menunjukkan kuantil atas terpotong di 4,98 m.", kode=k("pipeline.py", 556, 603), usulan_ai="REVISE", eksperimen=""),
    D(id="DR-40", komp="K8", judul="Validasi silang RBF vs SWAN langsung pada kasus uji", nilai="50 kasus", asal=["AI"],
      bukti="Camus 2011b membandingkan dengan SWAN penuh 8.784 jam (abstrak); kasus uji acak adalah desain AI.", kode=k("pipeline.py", 465, 483),
      usulan_ai="PENDING REVIEW", eksperimen=""),
    D(id="DR-41", komp="K8", judul="Validasi satelit: segmen 5 titik 1 Hz, ≥ 5 km dari pantai, sel ≤ 1,5 km", nilai="5 titik", asal=["AI", "UNJ"],
      bukti="Docstring menyebut “standar Campos/Lodise”, tetapi kedua naskah (dibaca penuh) tidak memuat segmen 5 titik → atribusi keliru (T-02).",
      kode=k("altval.py", 73, 92), usulan_ai="REVISE (atribusi) + REQUIRES EXPERIMENT", eksperimen="sensitivitas panjang segmen 1/3/5/10"),
    D(id="DR-42", komp="K8", judul="Set metrik & uji: bias, RMSE, MAE, r, SI, Willmott d, slope₀, uji-t (n_eff), KS, bootstrap", nilai="lihat judul",
      asal=["LIT", "AI"], bukti="Willmott 1981; metrik standar. Bootstrap dipanggil dengan blok 1 (iid) walau docstring menyebut blok (T-10).",
      kode=k("valstats.py", 18, 93), usulan_ai="PENDING REVIEW", eksperimen=""),
    D(id="DR-43", komp="K8", judul="Subgrup Hs ≥ 1 m dilaporkan sebagai metrik utama", nilai="≥ 1 m", asal=["LIT", "AI"],
      bukti="Lodise 2024 membuang Hs < 1 m (derau). Menjadikannya metrik utama adalah pilihan AI.", kode=k("report.py", 33, 36), usulan_ai="PENDING REVIEW", eksperimen=""),
    D(id="DR-44", komp="K9", judul="Lokasi studi: Laut Kuning, pantai barat Korea", nilai="buoy KMA", asal=["PI"],
      bukti="PI: “penelitian kita sekarang pindah aja ke Laut Kuning” (8 Des 2026).", kode="", usulan_ai="APPROVED oleh PI bila setuju", eksperimen=""),
    D(id="DR-45", komp="K9", judul="Kandidat domain A (Teluk Gyeonggi) dan C (barat daya)", nilai="riset/lokasi.json", asal=["AI"],
      bukti="Usulan AI dari peta S1-01.", kode="", usulan_ai="PENDING REVIEW — PI memilih", eksperimen="cek ukuran domain vs asumsi stasioner"),
    D(id="DR-46", komp="K9", judul="Kriteria pemilihan domain (≥ 2 buoy di dalam, ≥ 1 di luar, ≤ ±100 km)", nilai="kartu S1", asal=["AI", "UNJ"],
      bukti="Usulan AI.", kode="", usulan_ai="PENDING REVIEW", eksperimen=""),
    D(id="DR-47", komp="K9", judul="Lokasi uji awal Selat Singapura", nilai="1995–2024", asal=["PI"],
      bukti="PI mengusulkan kasus Selat Singapura (27 Okt 2026).", kode="", usulan_ai="(riwayat)", eksperimen=""),
    D(id="DR-48", komp="K8", judul="Sumber data validasi in situ: CMEMS (2023–2026) + 2200102 (2007–2026) + altimeter terpisah per misi untuk ekstrem",
      nilai="riset/buoy.py, SUMBER_DATA_KOREA.md pilihan c", asal=["PI"],
      bukti="Data KMA 1996–kini butuh keanggotaan/afiliasi (dicek PI 2026-12-09); empat pilihan a–d disajikan AI.", kode="",
      usulan_ai="c sekarang; a/d bisa menyusul", eksperimen="keterbatasan: domain A tidak teruji pada badai besar (F1b-02)"),
    D(id="DR-49", komp="K8", judul="Saringan spike data buoy selain QC CMEMS 1–2",
      nilai="belum ada (hanya QC CMEMS)", asal=["AI", "UNJ"],
      bukti="F1b-01: Hs 15,0 m (2200102) dan 17,8 m (2200307) lolos QC good padahal jam di sekitarnya 0,2–0,4 m.", kode="",
      usulan_ai="PENDING REVIEW — 5 kandidat dinilai dari kewajaran data, bukan skor (riset/spike.py, F1b-05, tab Calculation): "
                "S1 median-absolut, S2 Hampel (membuang puncak asli → tidak disarankan), S3 Hmax<Hs (efek pembulatan, kecil), "
                "S4 Tp ≥ 20 s (176 jam KOB163 Jul–Okt 2026, termasuk 17,8 m; sensor bermasalah), S5 terisolasi (hanya dihitung). "
                "Usulan AI: S1 + S4, laporkan dengan & tanpa saringan",
      eksperimen="tidak ada — pilihan berdasarkan kewajaran data; skor validasi tidak dipakai untuk memilih"),
    D(id="DR-50", komp="K8", judul="Definisi Hs buoy KMA (H1/3 zero-crossing) vs Hm0 spektral model: dikonversi atau tidak",
      nilai="belum dikonversi (dibandingkan apa adanya)", asal=["AI", "UNJ"],
      bukti="Sumber bertentangan: Kang dkk. (2015) menyebut Hs KMA = H1/3 zero-crossing (KMA 2014b); Choi dkk. (2022) menyebut buoy KMA Donghae "
            "menghitung Hs dan Tp dari spektrum (FFT 1.024 sampel 1 Hz). Tp di berkas CMEMS bertangga (kelas frekuensi), ciri pengolahan spektral. "
            "ERA5, WAVERYS, dan SWAN memakai Hm0 = 4√m0. Di perairan dalam Hm0 ≈ 1,05 × H1/3 [AI, perlu rujukan].", kode="",
      usulan_ai="PENDING REVIEW — usulan: pastikan definisi per buoy (pedoman observasi KMA atau tanya KMA); sementara laporkan validasi dengan dan tanpa konversi",
      eksperimen="sensitivitas metrik F1b-03/04/07 terhadap konversi H1/3 → Hm0"),
]

# ---------------------------------------------------------------- tinjauan PI
# Diisi HANYA dari keputusan PI yang tertulis (kutip pesannya). antrian = urutan pengerjaan yang ditetapkan PI.
_T1 = 'PI 2026-12-08: "ini akan kita uji dengan pendekatan baru kita yaitu pakai buoy dan validasi silang satellite"'
_TQ = "PI 2026-12-08: menunggu antrian 1 selesai, lalu dikerjakan berurutan (antrian 2 → 3 → 4 → 5)"
REVIEW_PI = {
    "DR-11": dict(status="REQUIRES EXPERIMENT", antrian=1, catatan=_T1 + " → F1b (buoy KMA) + F1d (validasi silang antar misi)."),
    "DR-41": dict(status="REQUIRES EXPERIMENT", antrian=1, catatan=_T1 + " → F1b (buoy KMA) + F1d (validasi silang antar misi)."),
    "DR-33": dict(antrian=2, catatan=_TQ + "."),
    "DR-13": dict(antrian=3, catatan=_TQ + "."),
    "DR-14": dict(antrian=3, catatan=_TQ + "."),
    "DR-27": dict(antrian=4, catatan=_TQ + "."),
    "DR-29": dict(antrian=4, catatan=_TQ + "."),
    "DR-24": dict(antrian=5, catatan=_TQ + "."),
    "DR-45": dict(status="APPROVED", catatan='PI 2026-12-08: "A dan C oke, gue setuju, karena itu memperkuat penelitiannya untuk melihat '
                  'independensi nya" → A = domain pengembangan, C = domain uji independen (rantai dari A dipakai tanpa disetel ulang).'),
    "DR-46": dict(status="APPROVED", catatan="PI 2026-12-08 menyetujui kriteria yang direvisi: ≥ 2 buoy di dalam domain berlaku untuk A "
                  "(domain pengembangan); C sebagai domain uji cukup 1 buoy di dalam (2200102) + 2 di tepi barat (2200298, 2200297); "
                  "≤ ±100 km untuk keduanya."),
    "DR-15": dict(status="REQUIRES EXPERIMENT", catatan='PI 2026-12-09: "Yes bisa kita catat untuk itu, tetep perlu uji homogenitas sambungan '
                  '2007-2009" → kandidat angin = CMEMS L4 012_006 (F1b-08: lebih baik dari ERA5 asli untuk angin kuat di 4/4 buoy, tersedia di dekat pantai). '
                  "Syarat sebelum dipakai: (1) uji homogenitas sambungan dataset 0,25° (1994–2009) dan 0,125° (2007–2026); (2) uji angin di lebih banyak buoy. "
                  "Hasil (1), F1b-09: menurut aturan tidak homogen (2/4 titik; Pettitt signifikan di dua titik dekat pantai), tetapi semua lompatan ≤ 0,10 m/s. "
                  'Keputusan PI 2026-12-09 atas syarat (1): "Pake yang 1 aja" → L4 dipakai apa adanya, tanpa koreksi sambungan (koreksi ditolak: '
                  '"Gak usah deh, malah jadi aneh"); penyimpangan dari aturan pra-registrasi dicatat. Syarat (2) uji angin di lebih banyak buoy masih terbuka.'),
    "DR-48": dict(status="APPROVED", catatan='PI 2026-12-09: "c aja" → validasi memakai CMEMS (2023–2026), 2200102 (2007–2026), dan altimeter '
                  "terpisah per misi untuk ekstrem; keterbatasan domain A pada badai besar dicatat."),
    "DR-49": dict(status="APPROVED", catatan='PI 2026-12-09: "Boleh S1 + S4" → buang Hs yang menyimpang > 3 m dari median ±3 jam (S1) dan jam dengan '
                  "Tp ≥ 20 s (S4); dipilih dari kewajaran data, bukan skor; hasil validasi dilaporkan dengan & tanpa saringan."),
}
for _d in KEPUTUSAN:
    _r = REVIEW_PI.get(_d["id"], {})
    _d["catatan_pi"], _d["antrian"] = _r.get("catatan", ""), _r.get("antrian")
    if "status" in _r:
        _d["status"] = _r["status"]

# ---------------------------------------------------------------- matriks literatur
# tingkat: "penuh" = naskah lengkap dibaca; "abstrak" = abstrak/metadata; "dikutip" = hanya lewat kutipan di naskah lain; "metadata" = Crossref saja
LIT = [
    dict(ref="Choi, Kim, Lee & Yuck (2022) Conversion of wind and waves with reference periods for the Donghae gas field. Int. J. Offshore Polar Eng. 32(1):97–106",
         doi="10.17736/ijope.2022.hc26", tingkat="abstrak",
         mendukung="UJI_ANGIN: data buoy KMA berbeda ketinggian ukur dan periode rata-rata dari model, sehingga perlu konversi (profil angin NPD, DNV GL); DR-50: koreksi Hs untuk periode acuan berbeda",
         tidak="Uji angin kita belum mengoreksi periode rata-rata (buoy 10 menit vs ERA5 per jam)",
         catatan="Metadata Crossref dan abstrak dicek 2026-12-09; pendahuluan dibaca dari teks yang ditempel PI (OnePetro berbayar). Isi pendahuluan: "
                 "buoy gelombang KMA Donghae memberi Hs 17 menit (1.024 sampel 1 Hz, transformasi Fourier → Hs dan Tp spektral) dan angin 10 menit "
                 "di ±5 m dari draft; interval 30 menit atau 1 jam. Bertentangan dengan Kang dkk. (2015) soal definisi Hs (H1/3)."),
    dict(ref="Kang, Seuk, Bang & Kim (2015) Seasonal characteristics of sea surface winds and significant wave heights observed by marine meteorological buoys and lighthouse AWSs near the Korean Peninsula. J. Environ. Sci. Int. 24(3):291–302",
         doi="10.5322/JESI.2015.24.3.291", tingkat="abstrak",
         mendukung="UJI_ANGIN: tinggi sensor angin buoy KMA 4,3/3,6 m (Deokjeokdo, Chilbaldo, dst.) dan 4,4/3,9 m (Laut Timur, Jeju), sehingga asumsi 4 m tepat",
         tidak="Validasi Hs: KMA mendefinisikan Hs sebagai H1/3 (zero-crossing; merujuk KMA 2014b), sedangkan ERA5/WAVERYS/SWAN memakai Hm0 (DR-50)",
         catatan="Dibaca: abstrak, Tabel 1, dan paragraf metode (2026-12-09). Buoy 2015 ke atas (Incheon, Pungdo, KOB163) tidak ada di tabel."),
    dict(ref="Fanti, Ferreira, Kümmerer & Loureiro (2023) Improved estimates of extreme wave conditions in coastal areas from calibrated global reanalyses. Commun. Earth Environ.",
         doi="10.1038/s43247-023-00819-0", tingkat="abstrak",
         mendukung="F1b-03/F1b-04: ERA5 meremehkan Hs pada persentil tinggi di pesisir (dari ringkasan: 326 buoy pesisir, bias relatif negatif di atas P95 pada 78 % lokasi)",
         tidak="Kalibrasinya memakai buoy in situ, bukan altimeter",
         catatan="Metadata dicek Crossref 2026-12-09; isi dari ringkasan penelusuran web, naskah belum dibaca."),
    dict(ref="U.S. IOOS (2015) Manual for Real-Time Quality Control of In-Situ Surface Wave Data, v2.0 (QARTOD)", doi="", tingkat="penuh",
         mendukung="DR-49: S1 sejalan dengan Test 20 Rate of Change (wajib; |Hs(n) − Hs(n−1)| > MAXHSDIFF, contoh 2 m, 'can also be considered a spike test'); "
                   "S4 sejalan dengan Test 18 Low-Frequency Energy (wajib) dan Test 19 rentang periode (contoh MAXWP 16 s)",
         tidak="DR-49 S4: QARTOD hanya memberi flag 'suspect' pada parameter periode bila Tp di luar rentang, dan menolak seluruh rekaman hanya bila Hs "
               "di luar rentang; kita membuang seluruh jam (lebih ketat). Uji wajib yang BELUM kita pakai: Test 16 Flat Line, Test 19 rentang Hs "
               "(contoh MAXWH 8 m), Test 20 antar-jam berurutan",
         catatan="PDF dari PI, dibaca 2026-12-09 (bagian 3.3.3, Test 14–21). Semua ambang di manual 'operator-defined, location dependent'; angka contoh "
                 "bukan standar. Test 1–13 untuk data mentah (tidak berlaku untuk produk CMEMS per jam). Test 21 Neighbor Check (disarankan) "
                 "relevan untuk Incheon–KOB163."),
    dict(ref="Camus, Mendez, Medina, Tomas & Izaguirre (2013) Coastal Eng. 72:56–68", doi="10.1016/j.coastaleng.2012.09.002", tingkat="penuh",
         mendukung="DR-01, DR-10, DR-19–DR-23, DR-26, DR-34–DR-36", tidak="DR-02–DR-05, DR-13, DR-14, DR-24 (C13 memakai M = 500), DR-27",
         catatan="Kalibrasi pangkat a(θ)·Hs^b(θ); spektrum batas per node; 4 node angin; validasi buoy."),
    dict(ref="Camus, Mendez & Medina (2011b) Coastal Eng. 58:851–862", doi="10.1016/j.coastaleng.2011.05.007", tingkat="abstrak",
         mendukung="DR-01, DR-24 (galat kecil di M ≈ 100), DR-40 (banding SWAN penuh)", tidak="—", catatan="Naskah lengkap belum dibaca."),
    dict(ref="Camus, Mendez, Medina & Cofiño (2011a) Coastal Eng. 58:453–462", doi="10.1016/j.coastaleng.2011.02.003", tingkat="abstrak",
         mendukung="DR-23 (MDA menangkap tepi/ekstrem)", tidak="—", catatan="Naskah lengkap belum dibaca."),
    dict(ref="Mínguez dkk. (2011a) J. Atmos. Oceanic Technol. 28:1466–1485", doi="10.1175/JTECH-D-11-00008.1", tingkat="dikutip",
         mendukung="DR-10 (kalibrasi berarah)", tidak="DR-13, DR-14 (bentuk & diskretisasi berbeda)", catatan="Dibaca lewat uraian Camus 2013; naskah lengkap belum dibaca."),
    dict(ref="Campos dkk. (2022) Remote Sensing 14:4918", doi="10.3390/rs14194918", tingkat="penuh",
         mendukung="DR-13 (QM linear, untuk angin), DR-12 sebagian (25 km, 0,5 jam)", tidak="DR-12 (bobot linear, 50 km), DR-41 (segmen 5 titik)",
         catatan="Bobot Gaussian; kalibrasi titik demi titik; varian QMp80."),
    dict(ref="Lodise dkk. (2024) Coastal Eng. J. 66:89–114", doi="10.1080/21664250.2023.2301181", tingkat="penuh",
         mendukung="DR-11 (IMOS QC 1–2), DR-43 sebagian (buang Hs < 1 m)", tidak="DR-18, DR-41 (segmen 5 titik)", catatan="Konteks siklon ekstratropis, radius 500 km dari pusat badai."),
    dict(ref="Ribal & Young (2019) Scientific Data 6:77", doi="10.1038/s41597-019-0083-9", tingkat="metadata",
         mendukung="DR-11 (sumber data)", tidak="—", catatan="Nama variabel diverifikasi dari berkas data; naskah belum dibaca."),
    dict(ref="Rippa (1999) Adv. Comput. Math. 11:193–210", doi="", tingkat="dikutip",
         mendukung="DR-35", tidak="—", catatan="Naskah belum dibaca; rumus diverifikasi numerik (W10), termasuk untuk sistem diperbesar."),
    dict(ref="Kennard & Stone (1969) Technometrics 11:137–148; Polinsky dkk. (1996)", doi="", tingkat="dikutip",
         mendukung="DR-23", tidak="—", catatan="Dikutip Camus 2013 sebagai asal MDA dan versi efisiennya."),
    dict(ref="Breivik dkk. (2009) J. Marine Systems 78:S235–S243", doi="", tingkat="dikutip",
         mendukung="DR-14 sebagian (4 sektor arah, tetapi untuk regresi downscaling)", tidak="—", catatan="Dikutip Camus 2013."),
    dict(ref="Booij, Ris & Holthuijsen (1999) JGR 104:7649–7666", doi="10.1029/98JC02622", tingkat="metadata", mendukung="DR-26, DR-31", tidak="—",
         catatan="Deskripsi SWAN; naskah belum dibaca dalam audit ini."),
    dict(ref="Zijlema, van Vledder & Holthuijsen (2012) Coastal Eng. 65:19–26", doi="10.1016/j.coastaleng.2012.03.002", tingkat="metadata",
         mendukung="DR-31 (gesekan 0,038)", tidak="—", catatan="Klaim nilai 0,038 dari pengetahuan umum SWAN; perlu dicek di naskah."),
    dict(ref="Battjes & Janssen (1978) ICCE 16:569–587", doi="10.9753/icce.v16.32", tingkat="metadata", mendukung="DR-31", tidak="—", catatan="—"),
    dict(ref="Willmott (1981) Physical Geography 2:184–194", doi="", tingkat="metadata", mendukung="DR-42", tidak="—", catatan="—"),
    dict(ref="Hasselmann dkk. (1973) JONSWAP", doi="", tingkat="metadata", mendukung="DR-27, DR-28 (bentuk spektrum)", tidak="—",
         catatan="Rasio 0,90 adalah turunan AI, diverifikasi numerik W08."),
    dict(ref="Hersbach dkk. (2020) QJRMS 146:1999–2049", doi="10.1002/qj.3803", tingkat="metadata", mendukung="DR-02", tidak="—",
         catatan="Perlu cek definisi mwp (Tm−1,0) di dokumentasi parameter ECMWF (T-15)."),
    dict(ref="Camus dkk. (2014) JGR Oceans (weather type)", doi="10.1002/2014jc010141", tingkat="penuh", mendukung="— (tidak dipakai)", tidak="—",
         catatan="Alternatif statistik murni; relevan untuk proyeksi iklim."),
]

STATUS_PI_KOMPONEN = {"belum dikonfirmasi", "belum", "sebagian", "paham"}


def validasi():
    ids = {d["id"] for d in KEPUTUSAN}
    for d in KEPUTUSAN:
        assert d["status"] in STATUS_SAH, d["id"]
        assert all(a in ASAL for a in d["asal"]), d["id"]
    for c in KOMPONEN:
        assert c["paham_pi"] in STATUS_PI_KOMPONEN, c["id"]
        assert all(x in ids for x in c["keputusan"]), c["id"]


def link(s):
    if not s:
        return "—"
    return "; ".join(f"[{p.split('|')[0]}]({p.split('|')[1]})" for p in s.split(";"))


def md_register():
    L = ["# METHODOLOGICAL_DECISION_REGISTER", "",
         f"Dihasilkan dari `audit/register.py`. Kode yang dirujuk: tag `{TAG}` repo ksatriadipo/hybrid-wave.", "",
         "**Human approval gate.** Kolom *Status* hanya diubah oleh Principal Investigator (PI). Semua keputusan dimulai dari "
         "**PENDING REVIEW**, termasuk yang berasal dari PI, sampai PI mengonfirmasi secara formal. Kolom *Usulan AI* tidak mengikat. "
         "Keputusan AI **tidak** dianggap metode yang disetujui.", "",
         "Kategori asal: " + " · ".join(f"**{k}** = {v}" for k, v in ASAL.items()) + ".", ""]
    cnt = {}
    for d in KEPUTUSAN:
        for a in d["asal"]:
            cnt[a] = cnt.get(a, 0) + 1
    L += ["## Ringkasan", "", f"{len(KEPUTUSAN)} keputusan. " + ", ".join(f"{ASAL[k]}: {v}" for k, v in cnt.items()) + ".",
          "Status: " + ", ".join(f"{s} {n}" for s in sorted(STATUS_SAH) if (n := sum(d['status'] == s for d in KEPUTUSAN))) + ".", ""]
    q = sorted((d for d in KEPUTUSAN if d["antrian"]), key=lambda d: (d["antrian"], d["id"]))
    if q:
        L += ["## Antrian tinjauan PI", "", "| Antrian | ID | Keputusan | Status | Catatan PI |", "|---|---|---|---|---|"]
        L += [f"| {d['antrian']} | {d['id']} | {d['judul']} | **{d['status']}** | {d['catatan_pi']} |" for d in q] + [""]
    for c in KOMPONEN:
        L += [f"## {c['id']} · {c['nama']}", "", "| ID | Keputusan | Nilai | Asal | Bukti klasifikasi | Kode | Status | Catatan PI | Usulan AI | Eksperimen |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for d in KEPUTUSAN:
            if d["komp"] == c["id"]:
                L.append(f"| {d['id']} | {d['judul']} | {d['nilai']} | {', '.join(d['asal'])} | {d['bukti']} | {link(d['kode'])} | "
                         f"**{d['status']}** | {d['catatan_pi'] or '—'} | {d['usulan_ai']} | {d['eksperimen'] or '—'} |")
        L.append("")
    return "\n".join(L) + "\n"


def md_lit():
    L = ["# LITERATURE_MATRIX", "", "Tingkat verifikasi: **penuh** = naskah lengkap dibaca dalam audit ini; **abstrak** = abstrak/metadata OpenAlex; "
         "**dikutip** = hanya lewat uraian di naskah lain; **metadata** = keberadaan dicek di Crossref, isi belum dibaca.", "",
         "Klaim yang bersandar pada rujukan bertingkat *dikutip* atau *metadata* belum boleh dianggap terverifikasi.", "",
         "| Rujukan | DOI | Tingkat | Mendukung keputusan | Tidak mendukung / berbeda | Catatan |", "|---|---|---|---|---|---|"]
    for r in LIT:
        doi = f"[{r['doi']}](https://doi.org/{r['doi']})" if r["doi"] else "—"
        L.append(f"| {r['ref']} | {doi} | {r['tingkat']} | {r['mendukung']} | {r['tidak']} | {r['catatan']} |")
    return "\n".join(L) + "\n"


def dash():
    out = {"tag": TAG, "komponen": [], "keputusan": KEPUTUSAN, "asal": ASAL}
    for c in KOMPONEN:
        ds = [d for d in KEPUTUSAN if d["komp"] == c["id"]]
        out["komponen"].append({**c, "n_keputusan": len(ds), "pending": sum(d["status"] == "PENDING REVIEW" for d in ds),
                                "approved": sum(d["status"] == "APPROVED" for d in ds), "eksperimen": sum(bool(d["eksperimen"]) for d in ds),
                                "unj": sum("UNJ" in d["asal"] for d in ds), "ai": sum("AI" in d["asal"] for d in ds)})
    return out


def md_dash(o):
    L = ["# RESEARCH_PROGRESS_DASHBOARD", "", "Versi teks dashboard; versi interaktif ada di tab **Dashboard Riset** halaman. Dihasilkan dari `audit/register.py`.", "",
         "| Komponen | Pemahaman PI | Verifikasi | Keputusan | PENDING | Asal AI | Tanpa justifikasi | Butuh eksperimen |", "|---|---|---|---|---|---|---|---|"]
    for c in o["komponen"]:
        L.append(f"| {c['id']} {c['nama']} | {c['paham_pi']} | {c['verifikasi']} | {c['n_keputusan']} | {c['pending']} | {c['ai']} | {c['unj']} | {c['eksperimen']} |")
    L += ["", "Pemahaman PI diisi oleh PI di `audit/register.py` (KOMPONEN → paham_pi).", ""]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    validasi()
    (ROOT / "METHODOLOGICAL_DECISION_REGISTER.md").write_text(md_register(), encoding="utf-8", newline="\n")
    (ROOT / "LITERATURE_MATRIX.md").write_text(md_lit(), encoding="utf-8", newline="\n")
    o = dash()
    (ROOT / "audit" / "dashboard.json").write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "RESEARCH_PROGRESS_DASHBOARD.md").write_text(md_dash(o), encoding="utf-8", newline="\n")
    print(len(KEPUTUSAN), "keputusan,", len(KOMPONEN), "komponen,", len(LIT), "rujukan")
