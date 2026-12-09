# Sumber data buoy gelombang Korea (dicek 2026-12-09)

Pertanyaan PI: apakah data buoy Korea tersedia terbuka di sumber Korea sendiri, karena di CMEMS sebagian besar buoy baru punya data sejak Sep 2023 (lihat gambar F1b-01)?

## Ringkasan

| Sumber | Isi | Periode | Akses | Status untuk kita |
|---|---|---|---|---|
| **KMA Open MET Data Portal** — [data.kma.go.kr](https://data.kma.go.kr/data/sea/selectBuoyRltmList.do?pgmNo=52) (해양기상부이) | 21 buoy meteorologi laut: suhu udara, angin, tekanan, kelembapan, **tinggi, periode, dan arah gelombang**; data menit, jam, harian; CSV/Excel | **1996–kini**, berbeda per stasiun; data menit sejak Mar 2016 (interval 30 menit) | Gratis, tetapi **wajib login** (akun portal). Unduhan jam dibatasi **1 tahun per permintaan**, harian 10 tahun | Paling menjanjikan untuk mengisi 2007–2023 |
| **Portal Data Publik Korea** — [data.go.kr, dataset 15139440](https://data.go.kr/catalog/15139440/openapi.json) (해양기상부이·파고부이) | Open API buoy meteorologi laut + **buoy gelombang (파고부이)** | buoy meteorologi sejak Jul 1996, buoy gelombang sejak Jan 2009 (berbeda per stasiun) | Gratis, butuh **kunci API** (daftar akun) | Alternatif otomatis lewat API |
| **CMEMS in situ** (yang sudah kita pakai) | Salinan sebagian data KMA, QC CMEMS | sebagian besar sejak Sep 2023; 2200102 sejak 2007 | Terbuka tanpa login | Sudah diunduh (riset/buoy.py) |

Catatan dari halaman KMA:
- Tinggi dan periode gelombang dihitung dari **percepatan gerak badan buoy** di permukaan laut. Jenisnya buoy kapal (선박형) dan buoy cakram (원반형).
- Nomor stasiun Gageodo dan Hongdo **berganti pada 24 Feb 2020**. Data sebelum tanggal itu tersimpan dengan nomor lama, jadi saat menggabungkan data harus dicek dua nomor.
- Metode hitung Hs (spektral atau zero-crossing) dijelaskan di 해양기상관측지침 (pedoman observasi meteorologi laut KMA). Dokumen ini belum dibaca.

## Pemetaan kode CMEMS → nomor stasiun KMA

Diambil dari atribut `coriolis_platform_code` di berkas CMEMS.

| CMEMS | Nama | Nomor KMA | Domain |
|---|---|---|---|
| 2200101 | Deokjeokdo (덕적도) | 22101 | A, di dalam |
| 2200303 | Pungdo (풍도) | stasiun baru (2025) | A, di dalam |
| 2200185 | Incheon (인천) | 22185 | A, lepas pantai |
| 2200307 | KOB163 | stasiun baru (2025) | A, lepas pantai |
| 2200102 | Chilbaldo (칠발도) | 22102 | C, di dalam |
| 2200298 | Hongdo (홍도) | 22298 (nomor sejak 24 Feb 2020) | C, tepi barat |
| 2200297 | Gageodo (가거도) | 22297 (nomor sejak 24 Feb 2020) | C, tepi barat daya |

## Pembaruan 2026-12-09: akses tidak semudah dugaan

PI mengecek langsung: pendaftaran data.kma.go.kr **tidak terbuka begitu saja**. Sifatnya keanggotaan dan kemungkinan butuh
afiliasi institusi. Kesimpulan "gratis, cukup login" di atas berasal dari teks halaman portal yang dibaca AI dan **tidak cukup**:
syarat keanggotaan belum diverifikasi.

Pilihan yang tersedia. Belum diputuskan; ini keputusan PI.

| Pilihan | Untung | Rugi |
|---|---|---|
| a. Kolaborasi/afiliasi dengan institusi Korea (mis. peneliti KMA, KIOST, universitas) | Data 1996–kini, plus pengetahuan lokal tentang mutu data | Butuh waktu dan kontak |
| b. Coba kunci API data.go.kr | Bisa otomatis | Pendaftarannya mungkin juga butuh verifikasi identitas Korea (belum dicek) |
| c. Lanjut dengan CMEMS saja (2023–2026) + 2200102 (17 tahun) + altimeter terpisah per misi untuk ekstrem | Bisa dimulai sekarang | Domain A tidak teruji pada badai besar (lihat F1b-02); harus ditulis sebagai keterbatasan |
| d. Cari data buoy Korea yang sudah dipublikasikan (lampiran paper, arsip NOAA NCEI) | Tanpa akun | Cakupan belum diketahui; perlu penelusuran |

## Yang perlu dilakukan PI (bila pilihan a/b)

Langkah ini butuh akun atas nama PI. AI tidak membuat akun dan tidak menyimpan kredensial di repo.

1. Daftar akun di data.kma.go.kr. Opsional: data.go.kr, untuk kunci API.
2. Unduh data jam 해양기상부이 untuk stasiun 22101, 22185, 22102, 22298, 22297, per tahun (batas 1 tahun per permintaan), atau beri AI kunci API data.go.kr lewat berkas lokal yang tidak di-commit.
3. Simpan CSV di `riset/cache/kma/`. Folder ini tidak di-commit.

## Pertanyaan terbuka

- Apakah data KMA sebelum 2023 sudah melewati QC yang setara dengan QC CMEMS? Perlu dibandingkan pada periode yang tumpang-tindih (2023–2026).
- Hs KMA itu Hm0 (spektral) atau H1/3 (zero-crossing)? Jawabannya menentukan cara membandingkan dengan Hs ERA5 dan SWAN, yang keduanya spektral (Hm0).

## Pembaruan 2026-12-09: spesifikasi buoy dari Kang dkk. (2015)

Sumber: Kang dkk. (2015), J. Environ. Sci. Int. 24(3):291–302, doi:10.5322/JESI.2015.24.3.291, Tabel 1 dan bagian metode.

- **Tinggi sensor angin buoy KMA**: 4,3/3,6 m (Deokjeokdo, Oeyeondo, Chilbaldo, Geomundo, Geojedo) dan 4,4/3,9 m (Pohang, Donghae, Ulleungdo, Marado). Ada dua sensor; yang disalurkan CMEMS belum diketahui.
- **Angin**: rata-rata vektor 10 menit sebelum jam tepat, dari sampel 1 detik.
- **Hs KMA = H1/3**, yaitu rata-rata sepertiga gelombang tertinggi (zero-crossing), merujuk KMA 2014b. Ini menjawab pertanyaan terbuka di atas, setidaknya untuk buoy generasi itu. Model memakai Hm0 → keputusan **DR-50**.
- Buoy yang dipasang 2015 ke atas (Incheon 22185, Pungdo, KOB163) tidak ada di tabel; spesifikasinya belum diketahui.

## Pembaruan 2026-12-09: Choi dkk. (2022), pendahuluan (teks dari PI)

Choi dkk. (2022), Int. J. Offshore Polar Eng. 32(1):97–106, doi:10.17736/ijope.2022.hc26, tentang buoy gelombang KMA di ladang gas Donghae (Laut Timur):
- Hs dihitung untuk **17 menit**: 1.024 sampel pada 1 Hz dianalisis dengan transformasi Fourier → **Hs dan Tp spektral**.
- Angin: rata-rata **10 menit** pada **±5 m** dari draft buoy; interval pencatatan 30 menit atau 1 jam.

**Bertentangan dengan Kang dkk. (2015)** yang menyebut Hs KMA = H1/3 zero-crossing. Kemungkinan berbeda per jenis/generasi buoy, atau KMA
menghitung keduanya. Status: belum terselesaikan (DR-50). Tinggi anemometer kini didukung dua sumber: 3,6–4,4 m (Kang 2015) dan ±5 m (Choi 2022).
