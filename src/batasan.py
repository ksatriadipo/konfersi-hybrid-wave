"""Register asumsi & batasan Konfersi Wave → BATASAN.md (repo) dan batasan_table.html (tab Metode).

Satu sumber untuk keduanya. Tambah/ubah butir di B lalu jalankan:  python src/batasan.py src <root repo>
Kolom: kategori, judul, keterangan (apa yang diasumsikan & dampaknya), arah perbaikan, asal (awal = daftar 2 Des 2026, tambahan = hasil telaah kode).
"""
import html
import sys
from pathlib import Path

B = [
    ("Forcing & kalibrasi", "Batas dari reanalisis kasar",
     "ERA5 gelombang beresolusi ±0,5° (±55 km), sehingga selat, teluk, dan bayangan pulau di luar domain tidak terlihat. Di titik dekat pantai korelasi ERA5–satelit bisa rendah (Selat Singapura sisi W: koefisien a = 2,17).",
     "Uji WAVERYS atau hindcast regional; batas bersarang dari model regional resolusi lebih tinggi.", "awal"),
    ("Forcing & kalibrasi", "Satu titik ERA5 per sisi, seragam sepanjang sisi",
     "Spektrum batas sama di sepanjang satu sisi; gradien gelombang sepanjang tepi hilang. Bila ERA5 kosong, titik digeser keluar 0,25° hingga 5 kali (±140 km), sehingga bisa jauh dari tepi domain.",
     "Beberapa titik per sisi dengan interpolasi sepanjang tepi; peringatan bila titik tergeser lebih dari 0,5°.", "tambahan"),
    ("Forcing & kalibrasi", "Kalibrasi tidak tersedia bila lintasan altimeter kurang",
     "Titik dengan kurang dari 60 pasangan kolokasi dilewati, sehingga bias ERA5 terbawa ke hasil di sisi itu.",
     "Perluas radius atau periode kolokasi; pakai buoy atau titik ERA5 tetangga sebagai cadangan.", "awal"),
    ("Forcing & kalibrasi", "Hanya Hs dan U10 yang dikalibrasi",
     "Periode Tm−1,0, arah gelombang, dan arah angin dari ERA5 dipakai apa adanya. Bias periode langsung memengaruhi Tp batas, refraksi, dan shoaling.",
     "Validasi periode terhadap buoy; kalibrasi periode bila data memadai.", "tambahan"),
    ("Forcing & kalibrasi", "Kalibrasi angin di titik batas, diterapkan di titik angin",
     "Koefisien angin dihitung dari kolokasi di titik-titik batas, lalu diterapkan ke angin di titik dekat pusat domain yang bisa punya bias berbeda.",
     "Kolokasi angin langsung di titik angin, atau medan angin terkalibrasi per titik.", "tambahan"),
    ("Forcing & kalibrasi", "Koreksi linear, bias diasumsikan tetap sepanjang periode",
     "Pemetaan kuantil linear (a·x + b) per 4 sektor arah bertangga. Tidak menangkap bias nonlinear, perubahan sistem asimilasi ERA5 atau pergantian misi satelit, dan lompatan antar sektor.",
     "Koreksi kontinu terhadap arah (spline, Mínguez dkk. 2011); uji kestabilan koefisien per dekade.", "tambahan"),
    ("Forcing & kalibrasi", "Validasi satelit tidak independen dari kalibrasi",
     "Data IMOS dipakai untuk kalibrasi sekaligus validasi. Uji genap/ganjil hanya memisahkan tahun, bukan sumber data.",
     "Validasi dengan buoy, ADCP, atau data proyek yang tidak dipakai untuk kalibrasi.", "tambahan"),
    ("Forcing & kalibrasi", "Hasil bergantung versi data",
     "Data ERA5 ±3 bulan terakhir (ERA5T) masih sementara dan bisa direvisi; arsip IMOS terus bertambah. Kalibrasi ulang dengan konfigurasi sama bisa memberi hasil sedikit berbeda.",
     "Catat versi ERA5/IMOS dan tanggal unduh di summary.json; bekukan cache data untuk run acuan.", "tambahan"),
    ("Angin & muka air", "Angin dan muka air seragam",
     "Satu angin dan satu muka air untuk seluruh domain per kasus. Variasi angin akibat daratan dan beda fase pasut di dalam domain hilang.",
     "Beberapa titik angin atau EOF medan angin sebagai prediktor; muka air dari D-Flow FM per kasus.", "awal"),
    ("Angin & muka air", "Muka air hanya pasut astronomis",
     "Tanpa storm surge, variasi musiman dan antar-tahunan muka laut, kenaikan muka laut, atau setup gelombang. Saat badai kedalaman bisa diremehkan.",
     "Tambahkan residu non-pasut (reanalisis muka air atau model D-Flow FM) ke muka air per kasus.", "tambahan"),
    ("Fisika & spektrum", "Stasioneritas",
     "Tiap kasus dihitung sebagai keadaan setimbang. Sah bila waktu tempuh gelombang melintasi domain jauh lebih pendek dari perubahan forcing (domain puluhan km).",
     "Opsi non-stasioner untuk domain besar atau badai bergerak; benchmark per jenis domain.", "awal"),
    ("Fisika & spektrum", "Tanpa arus, tanpa difraksi dan refleksi",
     "Interaksi gelombang–arus (refraksi oleh arus, blocking) tidak dihitung. SWAN tidak menghitung difraksi secara penuh dan tidak menghitung refleksi struktur, sehingga hasil di belakang pemecah gelombang dan di dalam pelabuhan tidak andal.",
     "Arus dari D-Flow FM sebagai masukan SWAN; model Boussinesq/SWASH untuk pelabuhan.", "awal"),
    ("Fisika & spektrum", "Tp diturunkan dari Tm−1,0 dengan rasio tetap",
     "Tp = Tm−1,0 / 0,90 hanya tepat untuk JONSWAP γ ≈ 3,3. Untuk swell atau laut campuran rasionya berbeda (γ = 1 memberi ±0,86).",
     "Validasi rasio terhadap buoy; spektrum batas langsung dari partisi ERA5.", "awal"),
    ("Fisika & spektrum", "Bentuk spektrum batas tetap",
     "Satu puncak JONSWAP dengan γ 3,3 dan sebaran arah 25° untuk semua kasus. Laut bimodal (swell + wind sea dari arah berbeda) dipaksa menjadi satu puncak.",
     "Batas spektral terpartisi (HyWaves, BinWaves, Teluk Panama 2026).", "tambahan"),
    ("Fisika & spektrum", "Parameter fisika SWAN tidak dikalibrasi lokal",
     "Gesekan dasar 0,038 m²/s³, indeks pecah 0,73, dan whitecapping Westhuysen bawaan. Dasar berlumpur, karang, atau vegetasi bisa meredam lebih kuat.",
     "Sensitivitas terhadap gesekan dan γ pecah; kalibrasi bila ada pengukuran nearshore.", "tambahan"),
    ("Fisika & spektrum", "Rentang frekuensi 0,03–1 Hz",
     "Gelombang infragravity dan periode di atas ±33 s tidak dimodelkan; penting untuk run-up dan resonansi pelabuhan.",
     "Model phase-resolving (SWASH/XBeach) untuk kebutuhan tersebut.", "tambahan"),
    ("Fisika & spektrum", "Konvergensi SWAN per kasus tidak diperiksa",
     "Kasus dianggap selesai bila berkas keluaran ada. Kasus yang berhenti sebelum kriteria konvergensi tercapai tetap dipakai.",
     "Baca status konvergensi di PRINT; tandai atau ulang kasus yang tidak konvergen.", "tambahan"),
    ("Grid & domain", "Mutu batimetri",
     "GEBCO/BATNAS dengan koreksi garis pantai otomatis; kualitasnya bervariasi antar lokasi.",
     "Data survei proyek bila tersedia (sudah didukung lewat batimetri user).", "awal · diterima pada tahap ini"),
    ("Grid & domain", "Resolusi 1 km seragam tanpa nesting",
     "Fitur lebih kecil dari ±2–3 km (dermaga, pemecah gelombang, pulau kecil, alur) tidak terwakili.",
     "Grid bersarang atau grid tak terstruktur di area minat.", "tambahan"),
    ("Grid & domain", "Perairan sangat dangkal tanpa hasil",
     "Titik tujuan dipindah ke sel ≥ 3 m; peta hanya memuat sel > 0,5 m yang basah di ≥ 95% kasus. Zona pasang surut dan perairan sangat dangkal kosong.",
     "Tandai area tanpa hasil di peta; model profil pantai untuk zona tersebut.", "tambahan"),
    ("Grid & domain", "Ukuran domain tidak dicek terhadap asumsi stasioner",
     "Tidak ada peringatan bila domain terlalu besar untuk asumsi stasioner.",
     "Peringatan berdasarkan waktu tempuh grup gelombang melintasi domain.", "tambahan"),
    ("Seleksi & interpolasi", "Ekstrapolasi RBF di luar kasus",
     "Kondisi di luar awan kasus MDA ditebak dengan ekstrapolasi (terutama suku linear), sehingga galat bisa besar.",
     "Peringatan jarak ke kasus terdekat; tambahan kasus adaptif di daerah jarang.", "awal"),
    ("Seleksi & interpolasi", "Semua komponen PCA berbobot setara",
     "Normalisasi min–max per PC menyamakan bobot PC kecil dengan PC1. Arah (cos, sin) juga berbobot sama saat laut tenang maupun badai.",
     "Bobot per variabel atau skala berdasarkan varians; uji sensitivitas pilihan kasus.", "tambahan"),
    ("Seleksi & interpolasi", "Jumlah kasus tetap tanpa uji konvergensi",
     "M = 200 dipakai tanpa kurva galat terhadap M untuk domain baru.",
     "Kurva galat vs M per jenis domain; pemilihan M otomatis.", "tambahan"),
    ("Seleksi & interpolasi", "Satu parameter bentuk untuk seluruh peta",
     "Peta 2D memakai satu c (median 120 sel, dioptimalkan untuk Hs) untuk semua sel dan juga untuk Tp dan arah.",
     "c per kelompok sel atau per variabel bila waktu komputasi memungkinkan.", "tambahan"),
    ("Seleksi & interpolasi", "Tp dan arah bimodal dihaluskan",
     "Tp puncak bisa melompat antara swell dan wind sea; RBF menghaluskan lompatan itu. Arah dari (cos, sin) bisa tak bermakna bila dua arah berlawanan sama kuat.",
     "Interpolasi per partisi spektral; laporkan Tm01/Tm−1,0 di samping Tp.", "tambahan"),
    ("Seleksi & interpolasi", "Kasus uji sedikit",
     "50 kasus uji (10 dari 1% terganas) memberi taksiran galat ekstrem yang kasar.",
     "Tambah kasus uji ekstrem atau validasi silang k-lipat.", "tambahan"),
    ("Produk & validasi", "Ekstrem dan siklon tropis",
     "ERA5 meremehkan siklon kecil; 30 tahun data belum cukup untuk periode ulang panjang. Belum ada analisis nilai ekstrem.",
     "Modul siklon (HyTCWaves/SHyTCWaves) dan kejadian sintetik ala Gouldby 2014.", "awal"),
    ("Produk & validasi", "Persentil peta dari histogram 0,02 m × 250 kelas",
     "Hs ≥ 4,98 m masuk kelas terakhir, sehingga persentil atas terpotong di domain berombak besar.",
     "Jumlah kelas mengikuti Hs maksimum; catat versinya karena mengubah hasil.", "awal"),
    ("Produk & validasi", "Tidak ada validasi nearshore",
     "Validasi satelit hanya ≥ 5 km dari pantai; tanpa buoy atau pengukuran in situ, hasil dekat pantai belum teruji.",
     "Kampanye atau data buoy (BMKG, klien, proyek lama).", "tambahan"),
    ("Produk & validasi", "Tanpa ketidakpastian pada hasil",
     "Hasil berupa nilai tunggal tanpa selang kepercayaan, padahal ada galat forcing, fisika, dan interpolasi.",
     "Pita ketidakpastian dari galat LOO, kalibrasi, dan validasi; atau metamodel GP.", "tambahan"),
    ("Produk & validasi", "Produk statistik terbatas",
     "Belum ada distribusi gabungan Hs–Tp–arah, persistensi, atau jendela kerja (downtime) yang biasa diminta proyek offshore dan pelabuhan.",
     "Tabel gabungan dan analisis persistensi dari deret hasil RBF.", "tambahan"),
    ("Produk & validasi", "Iklim diasumsikan stasioner",
     "Statistik 30 tahun dianggap mewakili masa depan; tanpa proyeksi perubahan iklim.",
     "Proyeksi CMIP6 lewat weather type atau koefisien transfer yang sudah ada.", "tambahan"),
    ("Infrastruktur", "Tanpa pemulihan otomatis saat memori habis",
     "Kasus yang mati karena RAM Docker habis (exit 137) dianggap gagal biasa; semua run di satu mesin.",
     "Deteksi OOMKilled, kurangi proses paralel, lanjutkan otomatis.", "tambahan"),
    ("Infrastruktur", "Run acuan tidak tersedia lagi",
     "Folder run acuan (Selat Singapura, benchmark) tidak ada lagi di runs/, sehingga angka acuan dan uji kesetaraan tidak bisa diulang.",
     "Jalankan ulang dan arsipkan run acuan di luar folder kerja.", "tambahan"),
    ("Infrastruktur", "Cakupan data regional",
     "Cache FES regional dan garis pantai BIG hanya untuk Indonesia; di luar itu cache harus dibangun ulang dan garis pantai memakai klasifikasi citra.",
     "Bangun cache untuk wilayah baru sebelum run.", "tambahan"),
]


def md() -> str:
    out = ["# Register asumsi & batasan Konfersi Wave", "",
           "Dihasilkan dari `src/batasan.py`; ubah butir di sana, bukan di berkas ini.", "",
           f"{len(B)} butir: {sum(b[4].startswith('awal') for b in B)} dari daftar awal (2 Des 2026), "
           f"{sum(b[4] == 'tambahan' for b in B)} tambahan hasil telaah kode.", ""]
    cat = None
    for i, (k, t, d, f, a) in enumerate(B, 1):
        if k != cat:
            out += [f"## {k}", "", "| No | Batasan | Keterangan & dampak | Arah perbaikan | Asal |", "|---|---|---|---|---|"]
            cat = k
        out.append(f"| {i} | {t} | {d} | {f} | {a} |")
        nxt = B[i][0] if i < len(B) else None
        if nxt != k:
            out.append("")
    return "\n".join(out) + "\n"


def table() -> str:
    e = html.escape
    rows, cat = [], None
    for i, (k, t, d, f, a) in enumerate(B, 1):
        if k != cat:
            rows.append(f'<tr class="bt-cat"><td colspan="4">{e(k)}</td></tr>')
            cat = k
        badge = '<span class="badge v1">awal</span>' if a.startswith("awal") else '<span class="badge">tambahan</span>'
        note = ' <span class="badge">diterima pada tahap ini</span>' if "diterima" in a else ""
        rows.append(f'<tr><td class="n">{i}</td><td><b>{e(t)}</b><br>{badge}{note}</td><td>{e(d)}</td><td>{e(f)}</td></tr>')
    return ('<div class="tscroll"><table class="t bt"><tr><th>No</th><th>Batasan</th><th>Keterangan &amp; dampak</th><th>Arah perbaikan</th></tr>'
            + "".join(rows) + "</table></div>")


if __name__ == "__main__":
    src = Path(sys.argv[1])
    (src / "batasan_table.html").write_text(table(), encoding="utf-8", newline="\n")
    if len(sys.argv) > 2:
        (Path(sys.argv[2]) / "BATASAN.md").write_text(md(), encoding="utf-8", newline="\n")
    print(len(B), "butir")
