# LITERATURE_MATRIX

Tingkat verifikasi: **penuh** = naskah lengkap dibaca dalam audit ini; **abstrak** = abstrak/metadata OpenAlex; **dikutip** = hanya lewat uraian di naskah lain; **metadata** = keberadaan dicek di Crossref, isi belum dibaca.

Klaim yang bersandar pada rujukan bertingkat *dikutip* atau *metadata* belum boleh dianggap terverifikasi.

| Rujukan | DOI | Tingkat | Mendukung keputusan | Tidak mendukung / berbeda | Catatan |
|---|---|---|---|---|---|
| U.S. IOOS (2015) Manual for Real-Time Quality Control of In-Situ Surface Wave Data, v2.0 (QARTOD) | — | penuh | DR-49: S1 sejalan dengan Test 20 Rate of Change (wajib; |Hs(n) − Hs(n−1)| > MAXHSDIFF, contoh 2 m, 'can also be considered a spike test'); S4 sejalan dengan Test 18 Low-Frequency Energy (wajib) dan Test 19 rentang periode (contoh MAXWP 16 s) | DR-49 S4: QARTOD hanya memberi flag 'suspect' pada parameter periode bila Tp di luar rentang, dan menolak seluruh rekaman hanya bila Hs di luar rentang; kita membuang seluruh jam (lebih ketat). Uji wajib yang BELUM kita pakai: Test 16 Flat Line, Test 19 rentang Hs (contoh MAXWH 8 m), Test 20 antar-jam berurutan | PDF dari PI, dibaca 2026-12-09 (bagian 3.3.3, Test 14–21). Semua ambang di manual 'operator-defined, location dependent'; angka contoh bukan standar. Test 1–13 untuk data mentah (tidak berlaku untuk produk CMEMS per jam). Test 21 Neighbor Check (disarankan) relevan untuk Incheon–KOB163. |
| Camus, Mendez, Medina, Tomas & Izaguirre (2013) Coastal Eng. 72:56–68 | [10.1016/j.coastaleng.2012.09.002](https://doi.org/10.1016/j.coastaleng.2012.09.002) | penuh | DR-01, DR-10, DR-19–DR-23, DR-26, DR-34–DR-36 | DR-02–DR-05, DR-13, DR-14, DR-24 (C13 memakai M = 500), DR-27 | Kalibrasi pangkat a(θ)·Hs^b(θ); spektrum batas per node; 4 node angin; validasi buoy. |
| Camus, Mendez & Medina (2011b) Coastal Eng. 58:851–862 | [10.1016/j.coastaleng.2011.05.007](https://doi.org/10.1016/j.coastaleng.2011.05.007) | abstrak | DR-01, DR-24 (galat kecil di M ≈ 100), DR-40 (banding SWAN penuh) | — | Naskah lengkap belum dibaca. |
| Camus, Mendez, Medina & Cofiño (2011a) Coastal Eng. 58:453–462 | [10.1016/j.coastaleng.2011.02.003](https://doi.org/10.1016/j.coastaleng.2011.02.003) | abstrak | DR-23 (MDA menangkap tepi/ekstrem) | — | Naskah lengkap belum dibaca. |
| Mínguez dkk. (2011a) J. Atmos. Oceanic Technol. 28:1466–1485 | [10.1175/JTECH-D-11-00008.1](https://doi.org/10.1175/JTECH-D-11-00008.1) | dikutip | DR-10 (kalibrasi berarah) | DR-13, DR-14 (bentuk & diskretisasi berbeda) | Dibaca lewat uraian Camus 2013; naskah lengkap belum dibaca. |
| Campos dkk. (2022) Remote Sensing 14:4918 | [10.3390/rs14194918](https://doi.org/10.3390/rs14194918) | penuh | DR-13 (QM linear, untuk angin), DR-12 sebagian (25 km, 0,5 jam) | DR-12 (bobot linear, 50 km), DR-41 (segmen 5 titik) | Bobot Gaussian; kalibrasi titik demi titik; varian QMp80. |
| Lodise dkk. (2024) Coastal Eng. J. 66:89–114 | [10.1080/21664250.2023.2301181](https://doi.org/10.1080/21664250.2023.2301181) | penuh | DR-11 (IMOS QC 1–2), DR-43 sebagian (buang Hs < 1 m) | DR-18, DR-41 (segmen 5 titik) | Konteks siklon ekstratropis, radius 500 km dari pusat badai. |
| Ribal & Young (2019) Scientific Data 6:77 | [10.1038/s41597-019-0083-9](https://doi.org/10.1038/s41597-019-0083-9) | metadata | DR-11 (sumber data) | — | Nama variabel diverifikasi dari berkas data; naskah belum dibaca. |
| Rippa (1999) Adv. Comput. Math. 11:193–210 | — | dikutip | DR-35 | — | Naskah belum dibaca; rumus diverifikasi numerik (W10), termasuk untuk sistem diperbesar. |
| Kennard & Stone (1969) Technometrics 11:137–148; Polinsky dkk. (1996) | — | dikutip | DR-23 | — | Dikutip Camus 2013 sebagai asal MDA dan versi efisiennya. |
| Breivik dkk. (2009) J. Marine Systems 78:S235–S243 | — | dikutip | DR-14 sebagian (4 sektor arah, tetapi untuk regresi downscaling) | — | Dikutip Camus 2013. |
| Booij, Ris & Holthuijsen (1999) JGR 104:7649–7666 | [10.1029/98JC02622](https://doi.org/10.1029/98JC02622) | metadata | DR-26, DR-31 | — | Deskripsi SWAN; naskah belum dibaca dalam audit ini. |
| Zijlema, van Vledder & Holthuijsen (2012) Coastal Eng. 65:19–26 | [10.1016/j.coastaleng.2012.03.002](https://doi.org/10.1016/j.coastaleng.2012.03.002) | metadata | DR-31 (gesekan 0,038) | — | Klaim nilai 0,038 dari pengetahuan umum SWAN; perlu dicek di naskah. |
| Battjes & Janssen (1978) ICCE 16:569–587 | [10.9753/icce.v16.32](https://doi.org/10.9753/icce.v16.32) | metadata | DR-31 | — | — |
| Willmott (1981) Physical Geography 2:184–194 | — | metadata | DR-42 | — | — |
| Hasselmann dkk. (1973) JONSWAP | — | metadata | DR-27, DR-28 (bentuk spektrum) | — | Rasio 0,90 adalah turunan AI, diverifikasi numerik W08. |
| Hersbach dkk. (2020) QJRMS 146:1999–2049 | [10.1002/qj.3803](https://doi.org/10.1002/qj.3803) | metadata | DR-02 | — | Perlu cek definisi mwp (Tm−1,0) di dokumentasi parameter ECMWF (T-15). |
| Camus dkk. (2014) JGR Oceans (weather type) | [10.1002/2014jc010141](https://doi.org/10.1002/2014jc010141) | penuh | — (tidak dipakai) | — | Alternatif statistik murni; relevan untuk proyeksi iklim. |
