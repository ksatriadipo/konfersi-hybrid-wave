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

# Peta solusi dari literatur, per nomor butir B (infrastruktur 34–36 tidak dipetakan).
# (penelitian, apa yang mereka lakukan, implikasi untuk Konfersi, prioritas)
# Isi "apa yang mereka lakukan" diambil dari abstrak yang dibaca saat kurasi (tab Bibliografi) atau naskah yang dicek;
# "tidak ada rujukan spesifik" ditulis apa adanya bila tidak ditemukan.
SOL = {
    1: ("Reguero dkk. (2012); Bellotti dkk. (2021); Beyá dkk. (2017)",
        "GOW: hindcast WAVEWATCH III global yang dikalibrasi altimeter dan buoy. Bellotti: downscaling dinamis penuh ERA5 dengan SWAN elemen hingga untuk layanan pesisir. Beyá: atlas gelombang Chile hasil model bersarang.",
        "Ganti atau bandingkan batas ERA5 dengan hindcast regional (bersarang) sebelum masuk rantai hibrida. Biayanya satu run regional sekali per wilayah, lalu dipakai ulang untuk banyak proyek.", "Tinggi"),
    2: ("Bellotti dkk. (2021); Cagigal dkk. (2024, BinWaves)",
        "Downscaling dinamis regional memberi kondisi batas yang bervariasi sepanjang tepi; BinWaves memakai spektrum berarah offshore sebagai masukan.",
        "Tidak ada rujukan hibrida yang khusus menguji jumlah titik per sisi. Pilihan praktis: 2–3 titik per sisi dari model regional, diinterpolasi sepanjang tepi; menambah dimensi PCA sedikit.", "Sedang"),
    3: ("Mínguez dkk. (2011); Ribal & Young (2019); Lin dkk. (2026)",
        "Mínguez memakai buoy dan satelit sekaligus; arsip Ribal & Young menggabungkan banyak misi sehingga jumlah lintasan bertambah; Lin menambah koreksi residual dari observasi pada surrogate.",
        "Tambah sumber kalibrasi (buoy BMKG/klien) dan radius/periode kolokasi adaptif bila pasangan kurang dari 60.", "Sedang"),
    4: ("Silva dkk. (2015); Juan dkk. (2023)",
        "Validasi DOW di Brasil: kondisi rata-rata baik, tetapi Tp di bawah observasi. Juan: ANN memprediksi Tp lebih baik daripada SWAN (r 0,96 vs 0,72).",
        "Bukti bahwa periode perlu diperiksa, bukan hanya Hs. Belum ada rujukan baku kalibrasi periode di kelompok ini; mulai dengan validasi Tm/Tp terhadap buoy, lalu kalibrasi bila biasnya konsisten.", "Tinggi"),
    5: ("Campos dkk. (2022)",
        "Kalibrasi kuantil angin ERA5 terhadap satelit, termasuk angin kencang.",
        "Perbaikan teknis murah: kolokasi angin langsung di titik angin (atau medan angin terkalibrasi), bukan meminjam koefisien titik batas.", "Rendah"),
    6: ("Mínguez dkk. (2011)",
        "Koreksi nonlinear yang parameternya berubah kontinu terhadap arah (spline), dikalibrasi dengan buoy dan satelit.",
        "Ganti 4 sektor bertangga dengan koreksi kontinu terhadap arah; tambahkan uji kestabilan koefisien per dekade untuk melihat apakah bias berubah.", "Sedang"),
    7: ("Silva dkk. (2015); Camus dkk. (2013, DOW); García-Nava dkk. (2026)",
        "Validasi hasil hibrida dengan buoy pesisir (DOW Spanyol, Santa Catarina) dan 23 titik dekat pantai (Manzanillo).",
        "Standar yang dipakai kelompok ini adalah validasi in situ. Untuk laporan klien, validasi satelit perlu didampingi minimal satu buoy/ADCP independen.", "Tinggi"),
    8: ("Hersbach dkk. (2020)",
        "Dokumentasi ERA5: data terbaru (ERA5T) bersifat sementara dan dapat diganti.",
        "Bukan masalah riset, tetapi tata kelola data: catat versi dan tanggal unduh, bekukan cache untuk run acuan.", "Rendah"),
    9: ("Camus dkk. (2014); Zhong dkk. (2025); Crosby dkk. (2023)",
        "Weather type memakai medan tekanan atmosfer (spasial) sebagai prediktor; Crosby memodelkan pembangkitan oleh angin lokal di estuari semi-tertutup terpisah dari swell (lookup table fetch-limited).",
        "Masukkan medan angin (beberapa titik atau EOF) sebagai prediktor di PCA/MDA, atau pisahkan gelombang lokal (angin domain) dari swell yang masuk batas. Cocok untuk selat dan teluk.", "Tinggi"),
    10: ("Rueda dkk. (2016); Lucio dkk. (2024); Anderson dkk. (2019); Wang dkk. (2024); Ortiz-Angulo dkk. (2026)",
         "Emulator gabungan gelombang + storm surge/muka air; kejadian gabungan gelombang–muka air di lokasi struktur; kerangka hibrida banjir pesisir gabungan.",
         "Tambahkan residu non-pasut sebagai variabel MDA (tambah satu dimensi). Konfersi sudah punya D-Flow FM untuk menghasilkan residu tersebut.", "Tinggi"),
    11: ("Carvalho dkk. (2025, MIKE Metocean Simulator); van Vloten dkk. (2024, SHyTCWaves)",
         "DHI memperluas hibrida dengan propagasi non-stasioner dan membandingkan mode stasioner, non-stasioner, dinamis penuh, dan pengukuran. SHyTCWaves memakai pendekatan stop-motion untuk siklon.",
         "Ada preseden komersial bahwa batas stasioner bisa diatasi tanpa meninggalkan hibrida. Untuk domain besar, uji mode non-stasioner per segmen waktu.", "Sedang"),
    12: ("Dietrich dkk. (2011); Zhang dkk. (2026); Díaz-Hernández dkk. (2021); Romano-Moreno dkk. (2022)",
         "SWAN+ADCIRC terkopel untuk gelombang, arus, dan surge badai; hibrida dengan model mild-slope (refraksi–difraksi, mesh tak terstruktur) untuk agitasi pelabuhan, divalidasi in situ.",
         "Arus: kopling D-Flow FM → SWAN per kasus (arus pasut sebagai masukan). Pelabuhan: hasil Konfersi Wave menjadi batas model mild-slope/Boussinesq, seperti Díaz-Hernández.", "Sedang"),
    13: ("Ricondo dkk. (2023, HyWaves); Cagigal dkk. (2024, BinWaves); Vallarino dkk. (2026)",
         "Batas spektral (per partisi atau per bin) sehingga Tp tidak perlu diturunkan dari rasio. Vallarino memakai ERA5 dengan metamodel terpisah untuk swell dan wind sea lokal.",
         "Menghapus asumsi rasio 0,90 sepenuhnya. ERA5 sudah menyediakan partisi swell/wind sea, jadi data tidak perlu diganti.", "Tinggi"),
    14: ("Ricondo dkk. (2023, 2024); Cagigal dkk. (2024); Hegermiller dkk. (2016, 2017); Gao dkk. (2024)",
         "HyWaves: MDA per partisi + RBF, lalu diagregasi. BinWaves: superposisi propagasi monokromatik per bin. Ricondo 2024: keadaan laut bimodal di model hibrida. Hegermiller: kondisi multimodal di pantai kompleks berpulau. Gao: spektrum berarah dengan deep learning.",
         "Jalur peningkatan terbesar. BinWaves paling cocok bila ingin spektrum penuh; HyWaves paling dekat dengan arsitektur sekarang (tetap MDA + SWAN + RBF, per partisi).", "Tinggi"),
    15: ("Zijlema dkk. (2012); Salmon dkk. (2015)",
         "Zijlema: koefisien gesekan JONSWAP 0,038 m²/s³ untuk swell maupun wind sea (dasar nilai bawaan kita). Salmon: indeks pecah yang diskalakan dengan kemiringan dasar dan kh, lebih baik daripada γ tetap.",
         "Gesekan bawaan kita sudah sesuai rujukan. Yang bisa ditingkatkan adalah indeks pecah: uji formulasi Salmon (tersedia di SWAN) pada domain berdangkalan luas.", "Sedang"),
    16: ("Aguado dkk. (2024); Ricondo dkk. (2023, HySwash); Pérez-Díaz dkk. (2025, HyBeat); Gainza dkk. (2018); Echevarría dkk. (2025)",
         "Metamodel berbasis model phase-resolving (SWASH, XBeach) untuk set-up, gelombang infragravity, run-up, dan muka air total.",
         "Bukan untuk mesin inti, tetapi produk lanjutan: keluaran Konfersi Wave di kaki pantai menjadi masukan metamodel run-up/muka air total.", "Rendah"),
    17: ("Zijlema & van der Westhuysen (2005)",
         "Perilaku konvergensi dan akurasi numerik SWAN stasioner di perairan dekat pantai; kriteria berhenti yang terlalu longgar memberi hasil belum konvergen.",
         "Perbaikan murah: baca status iterasi di PRINT, perketat kriteria berhenti bila perlu, tandai kasus yang tidak konvergen.", "Sedang"),
    18: ("Aguado dkk. (2025, HyWaThy)",
         "Model hibrida gelombang dekat pantai untuk beberapa keadaan batimetri.",
         "Diterima untuk tahap ini. Bila nanti batimetri berubah (alur dikeruk, pantai bergeser), pendekatan HyWaThy memungkinkan satu metamodel untuk beberapa batimetri.", "Diterima"),
    19: ("Díaz-Hernández dkk. (2021); Bellotti dkk. (2021); García-Nava dkk. (2026)",
         "Mesh tak terstruktur dan SWAN elemen hingga untuk pantai dan pelabuhan berbentuk rumit; studi hibrida di pantai kompleks (tanjung, teluk, pelabuhan).",
         "SWAN mendukung grid tak terstruktur; rantai hibrida tidak berubah, hanya grid. Peta per kasus dan koefisien transfer perlu disesuaikan dengan sel tak terstruktur.", "Sedang"),
    20: ("Ricondo dkk. (2023, HySwash); Echevarría dkk. (2025); Aguado dkk. (2024)",
         "Downscaling hibrida zona selancar dengan XBeach/SWASH; membandingkan RBF, regresi linear, dan DNN.",
         "Isi zona sangat dangkal dengan metamodel profil pantai yang dipaksa keluaran Konfersi Wave; tandai area kosong di peta.", "Rendah"),
    21: ("Carvalho dkk. (2025)",
         "Membandingkan hasil stasioner, non-stasioner, dan dinamis penuh terhadap pengukuran.",
         "Perbaikan murah: peringatan otomatis bila waktu tempuh grup melintasi domain melebihi ±1–2 jam. Benchmark kita (RMSE 0,072 m) bisa jadi titik kalibrasi ambang.", "Sedang"),
    22: ("Malde (2016, 2018); Camus dkk. (2011a); Castro dkk. (2025)",
         "Gaussian Process emulator memberi rata-rata dan varians prediksi sehingga daerah ekstrapolasi terlihat; MDA menutup tepi ruang data; MDA juga dipakai memilih data latih ANN.",
         "Tambahkan indikator jarak ke kasus terdekat (murah), atau GP sebagai pengganti RBF bila butuh pita ketidakpastian.", "Sedang"),
    23: ("Camus dkk. (2011a); Camus dkk. (2014)",
         "Membandingkan K-means, SOM, dan MDA pada data ternormalisasi; PCA medan atmosfer sebelum klasifikasi.",
         "Tidak ada rujukan yang menetapkan bobot terbaik. Lakukan uji sensitivitas (bobot sama vs bobot varians) dan laporkan dampaknya ke galat validasi silang.", "Rendah"),
    24: ("Camus dkk. (2011b); Engelstad dkk. (2024)",
         "Camus: galat hampir dapat diabaikan pada M ≈ 100, diuji M = 25–1000 terhadap SWAN penuh 8.784 jam. USGS Alaska memakai 2.500 keadaan laut untuk pantai yang sangat panjang.",
         "M = 200 sudah dua kali angka Camus, tetapi domain kita berbeda. Buat kurva galat vs M untuk tiap jenis domain (selat, teluk, pantai terbuka).", "Sedang"),
    25: ("Castro dkk. (2026); Malde (2018)",
         "Autoencoder + MLP memprediksi seluruh medan gelombang spasial sekaligus; GP emulator sebagai metamodel SWAN.",
         "Alternatif bila satu c bersama terbukti membatasi: emulator medan penuh. Untuk sekarang cukup cek galat per sel (P95 sel sudah dihitung).", "Rendah"),
    26: ("Ricondo dkk. (2023, HyWaves); Ricondo dkk. (2024); Santos dkk. (2025)",
         "Interpolasi per partisi spektral; keadaan laut bimodal; metode pemasangan (cross-assignment) sistem gelombang berarah.",
         "Terselesaikan bersamaan dengan batas spektral (butir 13–14). Sementara itu, laporkan Tm01/Tm−1,0 di samping Tp karena lebih stabil.", "Sedang"),
    27: ("Camus dkk. (2011b); Echevarría dkk. (2025)",
         "Validasi terhadap propagasi SWAN penuh 8.784 jam; perbandingan sistematis beberapa metamodel.",
         "Tambah kasus uji di ekor atas atau satu bulan SWAN penuh saat badai sebagai benchmark tetap.", "Rendah"),
    28: ("Gouldby dkk. (2014); van Vloten dkk. (2022, 2024); Zhang dkk. (2026); Lucio dkk. (2020)",
         "Ribuan tahun kejadian ekstrem sintetik (Heffernan–Tawn) lewat MDA + SWAN + RBF; metamodel gelombang siklon tropis dari lintasan sintetik; bahaya topan angin–gelombang–arus untuk desain offshore.",
         "RBF yang sudah ada bisa langsung dipakai untuk kejadian sintetik (pendekatan Gouldby). Untuk Indonesia timur dan selatan, modul siklon perlu bila proyeknya struktur.", "Tinggi"),
    29: ("Jain & Chlamtac (1985)",
         "Algoritma P² menghitung kuantil secara dinamis tanpa menyimpan data dan tanpa batas atas histogram.",
         "Perbaikan murah: ganti histogram berbatas dengan P² atau histogram dengan rentang dinamis. Hasil kuantil berubah sedikit, jadi catat versinya.", "Rendah"),
    30: ("Silva dkk. (2015); García-Nava dkk. (2026); Lin dkk. (2026)",
         "Validasi buoy pesisir; validasi di 23 titik dekat pantai; koreksi residual dari observasi buoy pada surrogate (R² > 0,90).",
         "Prioritas kredibilitas: satu kampanye atau data buoy per wilayah utama. Bila ada, koreksi residual ala Lin bisa memperbaiki hasil di titik itu.", "Tinggi"),
    31: ("Malde (2016, 2018); Lin dkk. (2026)",
         "GP emulator memberi varians prediksi; koreksi residual memakai statistik galat terhadap observasi.",
         "Gabungkan galat LOO (sudah dihitung), galat kalibrasi, dan galat validasi menjadi pita ketidakpastian di laporan.", "Sedang"),
    32: ("Camus dkk. (2019); Romano-Moreno dkk. (2023); Martini dkk. (2016); Guanche dkk. (2012); Martinez-Perurena dkk. (2026)",
         "Downtime operasi pelabuhan probabilistik; operabilitas berbasis respons kapal tambat; aksesibilitas O&M ladang angin lepas pantai; beban desain turbin angin; reduksi design load case.",
         "Deret per jam Konfersi Wave sudah cukup untuk produk ini; yang perlu dibangun adalah lapisan analisis (tabel gabungan, persistensi, jendela kerja). Nilai jual langsung ke klien pelabuhan dan offshore.", "Tinggi"),
    33: ("Camus dkk. (2014); Prieto dkk. (2026); Lucio dkk. (2024); Camus dkk. (2019); Antolínez dkk. (2018)",
         "Weather type untuk rekonstruksi dan proyeksi iklim gelombang; proyeksi spektrum resolusi tinggi dari CMIP6 dengan BinWaves; proyeksi kejadian gabungan di lokasi struktur.",
         "Koefisien transfer yang sudah ada bisa dipakai ulang untuk forcing proyeksi tanpa SWAN tambahan, asalkan kondisi masa depan masih di dalam awan kasus.", "Sedang"),
}

# Rujukan untuk tabel solusi (DOI diperiksa di Crossref atau berasal dari kurasi OpenAlex).
REFS = [
    ("Aguado dkk. (2024)", "10.1016/j.ecss.2024.108705"), ("Aguado dkk. (2025, HyWaThy)", "10.1016/j.coastaleng.2025.104837"),
    ("Anderson dkk. (2019)", "10.1029/2019jc015312"), ("Antolínez dkk. (2018)", "10.1002/2017jf004367"),
    ("Bellotti dkk. (2021)", "10.3390/w13060859"), ("Beyá dkk. (2017)", "10.1016/j.ocemod.2017.06.004"),
    ("Cagigal dkk. (2024, BinWaves)", "10.1016/j.ocemod.2024.102346"), ("Camus dkk. (2011a)", "10.1016/j.coastaleng.2011.02.003"),
    ("Camus dkk. (2011b)", "10.1016/j.coastaleng.2011.05.007"), ("Camus dkk. (2013, DOW)", "10.1016/j.coastaleng.2012.09.002"),
    ("Camus dkk. (2014)", "10.1002/2014jc010141"), ("Camus dkk. (2019)", "10.1016/j.coastaleng.2019.01.007"),
    ("Campos dkk. (2022)", "10.3390/rs14194918"), ("Carvalho dkk. (2025)", "10.9753/icce.v38.papers.61"),
    ("Castro dkk. (2025)", "10.1007/s40722-025-00426-5"), ("Castro dkk. (2026)", "10.1016/j.oceaneng.2026.126118"),
    ("Crosby dkk. (2023)", "10.1016/j.ocemod.2023.102231"), ("Díaz-Hernández dkk. (2021)", "10.1016/j.coastaleng.2021.104011"),
    ("Dietrich dkk. (2011)", "10.1016/j.coastaleng.2010.08.001"), ("Echevarría dkk. (2025)", "10.1029/2024jh000523"),
    ("Engelstad dkk. (2024)", "10.3133/ofr20231094"), ("Gainza dkk. (2018)", "10.2112/jcoastres-d-16-00198.1"),
    ("Gao dkk. (2024)", "10.1016/j.coastaleng.2024.104557"), ("García-Nava dkk. (2026)", "10.3390/jmse14060544"),
    ("Gouldby dkk. (2014)", "10.1016/j.coastaleng.2014.01.012"), ("Guanche dkk. (2012)", "10.1002/we.1542"),
    ("Hegermiller dkk. (2016)", "10.1175/jpo-d-16-0191.1"), ("Hegermiller dkk. (2017)", "10.1002/2017gl075272"),
    ("Hersbach dkk. (2020)", "10.1002/qj.3803"), ("Jain & Chlamtac (1985)", "10.1145/4372.4378"),
    ("Juan dkk. (2023)", "10.1016/j.oceaneng.2023.115380"), ("Lin dkk. (2026)", "10.1038/s43247-026-04004-x"),
    ("Lucio dkk. (2020)", "10.1016/j.coastaleng.2020.103771"), ("Lucio dkk. (2024)", "10.1016/j.coastaleng.2024.104490"),
    ("Malde (2016)", "10.1051/e3sconf/20160704002"), ("Malde (2018)", ""), ("Martini dkk. (2016)", "10.1002/we.2028"),
    ("Martinez-Perurena dkk. (2026)", "10.1016/j.apor.2026.105010"), ("Mínguez dkk. (2011)", "10.1175/JTECH-D-11-00008.1"),
    ("Ortiz-Angulo dkk. (2026)", "10.1016/j.ecss.2026.110271"), ("Pérez-Díaz dkk. (2025, HyBeat)", "10.9753/icce.v38.currents.26"),
    ("Prieto dkk. (2026)", "10.1007/978-3-032-15473-6_72"), ("Reguero dkk. (2012)", "10.1016/j.coastaleng.2012.03.003"),
    ("Ribal & Young (2019)", "10.1038/s41597-019-0083-9"), ("Ricondo dkk. (2023, HySwash)", "10.1016/j.oceaneng.2023.116419"),
    ("Ricondo dkk. (2023, HyWaves)", "10.1016/j.ocemod.2023.102210"), ("Ricondo dkk. (2024)", "10.1016/j.coastaleng.2024.104556"),
    ("Romano-Moreno dkk. (2022)", "10.1016/j.coastaleng.2022.104140"), ("Romano-Moreno dkk. (2023)", "10.1016/j.oceaneng.2023.115053"),
    ("Rueda dkk. (2016)", "10.1016/j.ocemod.2016.06.008"), ("Salmon dkk. (2015)", "10.1016/j.ocemod.2014.12.011"),
    ("Santos dkk. (2025)", "10.1016/j.ocemod.2025.102584"), ("Silva dkk. (2015)", "10.1590/0001-3765201520140329"),
    ("Vallarino dkk. (2026)", "10.1029/2026jc024543"), ("van Vloten dkk. (2022, HyTCWaves)", "10.1016/j.ocemod.2022.102100"),
    ("van Vloten dkk. (2024, SHyTCWaves)", "10.1016/j.ocemod.2024.102341"), ("Wang dkk. (2024)", "10.1088/1748-9326/ad96ce"),
    ("Zhang dkk. (2026)", "10.1016/j.wace.2026.100899"), ("Zhong dkk. (2025)", "10.1007/s10236-025-01682-7"),
    ("Zijlema & van der Westhuysen (2005)", "10.1016/j.coastaleng.2004.12.006"), ("Zijlema dkk. (2012)", "10.1016/j.coastaleng.2012.03.002"),
]


# ---------------------------------------------------------------- tinjauan status (diperbarui tiap tinjauan; tanggal di judul)
TANGGAL_TINJAU = "2026-12-09"
# status: bukti = ada bukti baru dari data Laut Kuning · jalan = sedang dikerjakan · antrian = masuk antrian PI · belum = belum disentuh
# lk: relevansi untuk Laut Kuning (naik / sama / turun) · prarun: perlu dicek sebelum run acuan domain A
TINJAU = {
    1: ("bukti", "naik", True, "DR-02, T-14, F1b-03", "Terbukti: grid gelombang ERA5 0,5° (bukan 0,25°); ERA5 meremehkan Hs lepas pantai ±30 %, makin besar pada Hs tinggi."),
    2: ("belum", "sama", False, "DR-03", "Domain A ±75 km per sisi; satu titik per sisi masih wajar, tetapi belum diuji."),
    3: ("bukti", "turun", False, "DR-17, F1b-04", "Di titik Incheon ada 1.233 lintasan dari 11 misi, jauh di atas ambang 60."),
    4: ("bukti", "sama", False, "F1c, F1b-01", "Tp buoy KMA baru ada sejak 20 Nov 2025 (±1 tahun); validasi Tp terbatas."),
    5: ("belum", "sama", False, "T-11, DR-15, F0f", "—"),
    6: ("bukti", "naik", True, "DR-13, DR-14, antrian 3, F1b-04", "Terbukti: koreksi linear lulus bias rata-rata tetapi gagal di ekor (rasio P99 0,946; bias Hs ≥ 3 m −0,54 m)."),
    7: ("jalan", "sama", False, "DR-11, DR-41, T-12, antrian 1, F1b/F1d", "Buoy sudah dipakai sebagai penilai independen (F1b-04); F1d (antar misi) belum diputuskan."),
    8: ("belum", "sama", True, "F0b", "Perlu dicatat sebelum run acuan agar hasilnya bisa diulang."),
    9: ("belum", "naik", False, "DR-04, DR-05, F3b", "Teluk Gyeonggi berpulau banyak; angin seragam bisa kurang mewakili."),
    10: ("belum", "naik", False, "F3a", "Laut Kuning makrotidal dan kena surge topan/musim dingin; muka air pasut saja lebih berisiko dibanding Selat Singapura. PI 2026-12-09: surge di luar cakupan untuk sekarang, fokus gelombang dulu; L4 tidak memuat surge."),
    11: ("belum", "sama", True, "T-19, DR-26, F0d", "Domain A ±75 × 78 km: waktu tempuh grup perlu dihitung sebelum run."),
    12: ("belum", "naik", False, "—", "Arus pasut Teluk Gyeonggi kuat; interaksi gelombang–arus diabaikan."),
    13: ("belum", "sama", False, "DR-28, W08", "Rasio 0,90 hanya tepat untuk γ 3,3 (W08). Tp buoy 1 tahun bisa dipakai untuk menguji."),
    14: ("antrian", "sama", False, "DR-27, DR-29, antrian 4, F2a", "—"),
    15: ("belum", "naik", False, "DR-31", "Dataran lumpur pasang surut Gyeonggi: gesekan dasar bawaan bisa tidak cocok."),
    16: ("belum", "turun", False, "—", "Relevan untuk pelabuhan, bukan untuk iklim gelombang domain ini."),
    17: ("antrian", "sama", True, "DR-33, T-05, antrian 2, F0c", "Kasus gagal bisa masuk RBF sebagai Hs = 0; perlu dicek sebelum hasil run dipercaya."),
    18: ("belum", "naik", True, "DR-06", "Di Korea tidak ada BATNAS: hanya GEBCO. Perlu dicek mutunya di dataran pasang surut."),
    19: ("belum", "naik", False, "DR-08", "Banyak pulau kecil dan alur di Teluk Gyeonggi."),
    20: ("belum", "naik", True, "—", "Dataran pasang surut luas: banyak sel kering-basah; buoy Pungdo/Deokjeokdo harus jatuh di sel basah."),
    21: ("belum", "sama", True, "T-19, F0d", "Sama dengan no. 11."),
    22: ("belum", "naik", False, "—", "Topan besar (ERA5 maks 9,5–11,3 m di tepi domain C) bisa berada di luar awan kasus."),
    23: ("belum", "sama", False, "T-07, DR-22", "—"),
    24: ("antrian", "sama", False, "DR-24, T-09, antrian 5, F0g", "—"),
    25: ("belum", "sama", False, "DR-38, T-04", "—"),
    26: ("belum", "sama", False, "—", "—"),
    27: ("belum", "sama", False, "DR-25, F0g", "—"),
    28: ("bukti", "naik", False, "F1b-02, F4b", "Periode buoy domain A lebih tenang dari iklim (badai/tahun 8,9 → 6,7); ekstrem belum teruji."),
    29: ("belum", "naik", True, "T-08, F0e", "Buoy Incheon mencatat Hs 5,8 m: batas histogram 4,98 m bisa terlampaui di domain ini."),
    30: ("jalan", "turun", False, "F1b", "Laut Kuning punya buoy di dalam domain (Deokjeokdo, Pungdo): validasi pantai bisa dilakukan setelah run."),
    31: ("belum", "sama", False, "—", "—"),
    32: ("belum", "sama", False, "F4a", "—"),
    33: ("belum", "sama", False, "—", "—"),
    34: ("belum", "sama", True, "—", "Run berat ±70 menit; jangan paralel dengan run lain."),
    35: ("belum", "sama", True, "F0a", "Run acuan domain A akan menjadi acuan baru."),
    36: ("belum", "naik", True, "DR-06, DR-07", "Korea di luar cakupan cache FES regional dan garis pantai BIG: cache dan garis pantai harus dibangun dulu."),
}
STATUS_LABEL = {"bukti": "ada bukti baru", "jalan": "sedang dikerjakan", "antrian": "antrian PI", "belum": "belum disentuh"}
LK_LABEL = {"naik": "lebih relevan", "sama": "sama", "turun": "kurang relevan"}


def md_tinjau() -> str:
    from collections import Counter
    c = Counter(v[0] for v in TINJAU.values())
    pre = [k for k, v in TINJAU.items() if v[2]]
    out = [f"# Tinjauan status {TANGGAL_TINJAU}", "",
           "Status tiap batasan setelah pindah ke Laut Kuning dan setelah uji F1b. Kolom *Laut Kuning* = apakah batasan ini lebih/kurang penting "
           "di domain baru dibanding Selat Singapura. Kolom *Sebelum run* = perlu dicek sebelum run acuan domain A.", "",
           "Ringkasan: " + ", ".join(f"{STATUS_LABEL[k]} {c[k]}" for k in STATUS_LABEL if c[k]) + f"; perlu dicek sebelum run acuan: {len(pre)} "
           f"(no. {', '.join(map(str, pre))}).", "",
           "| No | Batasan | Status | Laut Kuning | Sebelum run | Kaitan | Catatan |", "|---|---|---|---|---|---|---|"]
    for i, (s, lk, pr, kt, cat) in TINJAU.items():
        out.append(f"| {i} | {B[i - 1][1]} | {STATUS_LABEL[s]} | {LK_LABEL[lk]} | {'✓' if pr else '—'} | {kt} | {cat} |")
    return "\n".join(out) + "\n\n"


def html_tinjau() -> str:
    e = html.escape
    sc = {"bukti": "pr-hi", "jalan": "pr-md", "antrian": "pr-md", "belum": ""}
    rows = "".join(
        f'<tr><td class="n">{i}</td><td><b>{e(B[i - 1][1])}</b></td><td><span class="badge {sc[s]}">{e(STATUS_LABEL[s])}</span></td>'
        f'<td>{e(LK_LABEL[lk])}</td><td>{"✓" if pr else "—"}</td><td>{e(kt)}</td><td>{e(cat)}</td></tr>'
        for i, (s, lk, pr, kt, cat) in TINJAU.items())
    return (f'<h4 id="m-tinjau" style="scroll-margin-top:130px">Tinjauan status {TANGGAL_TINJAU}</h4>'
            '<p class="count">Status tiap batasan setelah pindah ke Laut Kuning dan uji F1b. "Sebelum run" = perlu dicek sebelum run acuan domain A.</p>'
            '<div class="tscroll"><table class="t bt"><tr><th>No</th><th>Batasan</th><th>Status</th><th>Laut Kuning</th><th>Sebelum run</th><th>Kaitan</th><th>Catatan</th></tr>'
            + rows + "</table></div>")


def md() -> str:
    out = ["# Register asumsi & batasan Konfersi Wave", "",
           "Dihasilkan dari `src/batasan.py`; ubah butir di sana, bukan di berkas ini.", "",
           f"{len(B)} butir: {sum(b[4].startswith('awal') for b in B)} dari daftar awal (2 Des 2026), "
           f"{sum(b[4] == 'tambahan' for b in B)} tambahan hasil telaah kode.", "", md_tinjau()]
    cat = None
    for i, (k, t, d, f, a) in enumerate(B, 1):
        if k != cat:
            out += [f"## {k}", "", "| No | Batasan | Keterangan & dampak | Arah perbaikan | Asal |", "|---|---|---|---|---|"]
            cat = k
        out.append(f"| {i} | {t} | {d} | {f} | {a} |")
        nxt = B[i][0] if i < len(B) else None
        if nxt != k:
            out.append("")
    out += ["# Peta solusi dari literatur", "",
            "Untuk tiap batasan (kecuali infrastruktur): penelitian yang sudah mengatasinya, apa yang mereka lakukan, dan implikasinya untuk Konfersi.", "",
            "| No | Batasan | Penelitian | Apa yang dilakukan | Implikasi untuk Konfersi | Prioritas |", "|---|---|---|---|---|---|"]
    for i, (r, w, im, pr) in SOL.items():
        out.append(f"| {i} | {B[i - 1][1]} | {r} | {w} | {im} | {pr} |")
    out += ["", "## Rujukan tabel solusi", ""]
    out += [f"- {n}{' — https://doi.org/' + d if d else ' — tesis, tanpa DOI'}" for n, d in REFS]
    return "\n".join(out) + "\n"


def link(d: str) -> str:
    if not d:
        return " — tesis, tanpa DOI"
    u = "https://doi.org/" + html.escape(d)
    return f' — <a href="{u}" target="_blank" rel="noopener">{u}</a>'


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
    reg = ('<div class="tscroll"><table class="t bt"><tr><th>No</th><th>Batasan</th><th>Keterangan &amp; dampak</th><th>Arah perbaikan</th></tr>'
           + "".join(rows) + "</table></div>")
    pc = {"Tinggi": "pr-hi", "Sedang": "pr-md", "Rendah": "pr-lo", "Diterima": "pr-ok"}
    srows = [f'<tr><td class="n">{i}</td><td><b>{e(B[i - 1][1])}</b><br><span class="badge {pc[pr]}">{e(pr)}</span></td><td>{e(r)}</td><td>{e(w)}</td><td>{e(im)}</td></tr>'
             for i, (r, w, im, pr) in SOL.items()]
    sol = ('<h4 id="m-solusi" style="scroll-margin-top:130px">Peta solusi dari literatur</h4>'
           '<p class="count">Untuk tiap batasan non-infrastruktur: penelitian yang sudah mengatasinya, apa yang mereka lakukan, dan implikasinya untuk Konfersi. '
           'Ringkasan "apa yang dilakukan" diambil dari abstrak yang dibaca saat kurasi; detail metode tetap perlu dicek di naskah sebelum diadopsi.</p>'
           '<div class="tscroll"><table class="t bt sol"><tr><th>No</th><th>Batasan · prioritas</th><th>Penelitian</th><th>Apa yang dilakukan</th><th>Implikasi untuk Konfersi</th></tr>'
           + "".join(srows) + "</table></div>"
           '<details class="deep"><summary>Rujukan tabel solusi (DOI)</summary>'
           + "".join(f'<p class="apa">{e(n)}{link(d)}</p>' for n, d in REFS)
           + "</details>")
    return html_tinjau() + reg + sol


if __name__ == "__main__":
    src = Path(sys.argv[1])
    (src / "batasan_table.html").write_text(table(), encoding="utf-8", newline="\n")
    if len(sys.argv) > 2:
        (Path(sys.argv[2]) / "BATASAN.md").write_text(md(), encoding="utf-8", newline="\n")
    print(len(B), "butir")
