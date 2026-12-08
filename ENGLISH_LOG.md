# ENGLISH_LOG — latihan bahasa Inggris akademik sambil riset

Target: IELTS 6 → **7**. Latihan diambil dari pekerjaan riset sendiri: pertanyaan cek pemahaman dijawab dalam bahasa Inggris,
lalu dinilai dua kali secara terpisah:
1. **Sains:** benar atau tidak.
2. **Bahasa:** memakai empat kriteria IELTS Writing, yaitu *Task Response (TR)*, *Coherence & Cohesion (CC)*, *Lexical Resource (LR)*, dan *Grammatical Range & Accuracy (GRA)*.

Perkiraan band hanya indikasi dari teks pendek, bukan skor resmi.

## Pola yang perlu diperhatikan (diperbarui tiap latihan)

| Pola | Contoh salah → benar | Muncul di |
|---|---|---|
| Subject–verb agreement (orang ketiga tunggal) | the method *tell* → the method **tells** · it *give* → it **gives** · computation *duplicate* → **duplicates** · ERA5 *overestimate* → **overestimates** | E-01, E-02, E-04 |
| Kata kerja "to be" hilang | something wrong with → something **is** wrong with | E-01 |
| Pasif tidak lengkap | processes that applied → processes that **were** applied · what already calculated → what **was** already calculated | E-01, E-02 |
| Ejaan | missleading → **misleading** | E-01 |
| Klaim terlalu pasti (kurang *hedging*) | the method tells us that something is wrong → this **may indicate** that … | E-01 (✓ sudah dipakai di E-02) |
| Gaya lisan di teks akademik | `..`, *And of course* → titik tunggal; **Moreover,** / **Clearly,** | E-01 |
| Kata benda majemuk dengan angka | *30 years data* → **30 years of data** / **a 30-year record** · *30 years wave climate* → **the 30-year wave climate** | E-03, E-04 |
| Kolokasi data vs wahana | *altimetry satellites* (wahananya) → **satellite altimetry** (datanya/metodenya) | E-03 |
| Pasif negatif | *events dont recorded* → events **were not** recorded | E-04 |
| Kalimat tanpa subjek setelah *Based on…* | *Based on …, shows that* → **A comparison of … shows that** | E-04 |

---

## E-01 · 2026-12-09 · Domain A vs C

**Pertanyaan:** *If the Hs error in domain C turns out to be twice as large as in domain A, what does that tell us about the method? And what must we not do after seeing that number?*

**Jawaban PI (asli):**
> Based on that case, the domain C result is overestimated, so the method tell us that something wrong with the physical processes in the domain C. So we need to recheck the physical processes that applied in that model run.. And of course we cannot use that model for the engineering or research, because it potentially give missleading information regarding wave characteristics in the other region..

### Sains

- ✓ **Benar:** model yang galatnya dua kali lipat di lokasi baru belum bisa dipercaya untuk lokasi tanpa data. Itu inti uji independensi.
- ✗ **Kurang tepat:** "galat dua kali lipat" belum tentu *overestimated*.
  - *Overestimate* artinya model memberi nilai terlalu **tinggi**, yaitu bias positif.
  - Galat besar (RMSE) bisa berasal dari bias positif, bias negatif, atau sebaran acak (*scatter*).
  - Langkah pertama adalah memecah galat menjadi **bias** dan **scatter**.
- ↻ **Belum lengkap:** proses fisik hanya satu kemungkinan. Penyebab lain yang sama mungkinnya:
  - model "hafal" A (*overfitting*), karena kalibrasi dan penyetelan dilakukan di A;
  - grid 1 km terlalu kasar untuk kepulauan rapat di C;
  - satu titik ERA5 per sisi kurang mewakili batas C;
  - C hanya punya 1 buoy di dalam domain, sehingga angka galatnya sendiri tidak pasti. Perlu dicek dulu apakah bedanya signifikan (selang kepercayaan).
- ✗ **Jawaban kunci yang terlewat ("what must we NOT do"):** **jangan menyetel ulang model di C sampai angkanya bagus.**
  - Begitu kita menyetel di C, C bukan lagi domain uji independen. Ia berubah menjadi domain latihan kedua, dan kita kehilangan satu-satunya bukti transferabilitas.
  - Hasil buruk itu juga **tidak boleh dihapus atau disembunyikan**. Hasil dicatat di flowchart (dicoret bila gagal), lalu penyebabnya didiagnosis.
  - Bila ada perbaikan, perbaikan itu diterapkan dan dinilai di A. C hanya diuji ulang sekali, dan uji ulang itu dilaporkan apa adanya.
- ↻ **Catatan:** "dua kali lipat" belum tentu berarti tidak layak pakai; nilai absolutnya juga menentukan. 0,10 → 0,20 m berbeda dengan 0,30 → 0,60 m.

### Bahasa

| Kriteria | Catatan | Perkiraan |
|---|---|---|
| TR | Menjawab kedua bagian pertanyaan, tetapi bagian kedua menjawab "apa akibatnya", bukan "apa yang tidak boleh kita lakukan". | 6 |
| CC | Alur logis (hasil → sebab → tindakan → akibat). Penghubung masih terbatas pada *so* dan *and of course*. | 6 |
| LR | Kosakata topik baik (*physical processes, wave characteristics, misleading*); ada salah ejaan dan *overestimated* dipakai kurang tepat. | 6 |
| GRA | Kalimat kompleks sudah dicoba (*because*, *that*-clause), tetapi ada 4 kesalahan dasar: *tell/tells*, *give/gives*, *is* yang hilang, dan pasif *were applied*. | 5.5–6 |

**Versi band 7+ (bandingkan kalimat per kalimat):**
> If the error in domain C were twice as large as in domain A, this would suggest that the method does not transfer well to sites that were not used during development. The cause is not necessarily the physics: the model may have been implicitly tuned to domain A, or the 1 km grid and the single boundary point may not represent the complex archipelago in domain C. Before drawing conclusions, we should split the error into bias and scatter and check whether the difference is statistically significant, given that domain C has only one buoy. Crucially, we must not recalibrate the model in domain C to improve its score, because C would then no longer be an independent test. The result should be reported as it is, and any correction should be developed in domain A and tested in domain C only once.

**Yang ditiru dari versi itu:**
- *would suggest / may have been / not necessarily*: hedging, ciri penting band 7.
- *Before drawing conclusions*, *Crucially*, *given that*: penghubung yang lebih bervariasi.
- *transfer well to*, *implicitly tuned*, *independent test*: kolokasi akademik.

---

## E-02 · 2026-12-09 · Tulis ulang satu kalimat dengan *hedging*

**Tugas:** tulis ulang kalimat pertama E-01; perbaiki *tell* dan *overestimated*; pakai satu *hedging*.

**Jawaban PI:**
> This may indicate that the physical computation in domain C duplicate what already calculated in domain A

### Sains
- ↻ Gagasannya mengarah ke hal yang benar: masalahnya bisa berasal dari apa yang **dibawa dari A**.
- Namun memakai ulang rantai dari A di C **memang disengaja**; itulah ujiannya, dan perhitungan SWAN di C tetap dihitung baru untuk batimetri C.
- Yang mungkin bermasalah adalah **pengaturan yang disetel di A** (kalibrasi, jumlah kasus, parameter) yang ternyata tidak cocok untuk C.
- Istilah ilmiahnya: model tidak *generalise* (tidak bisa digeneralisasi), atau *overfitting* terhadap A.

### Bahasa
- ✓ *This may indicate that*: hedging dipakai dengan tepat. Ini kemajuan dari E-01.
- ✗ *computation … duplicate* → **duplicates** (pola yang sama dengan E-01: subjek tunggal, kata kerja +s).
- ✗ *what already calculated* → *what **was** already calculated* (pola yang sama dengan E-01: pasif butuh *was/were*).
- ✗ Kalimat tanpa titik di akhir.

**Versi band 7+:**
> This may indicate that the settings tuned in domain A do not generalise to domain C, rather than that the physics itself is wrong.

**Catatan pola:** dua kesalahan di E-02 sama persis dengan dua kesalahan di E-01. Itulah dua target utama minggu ini:
(1) subjek tunggal → kata kerja **+s**; (2) pasif → **was/were + V3**.

---

## E-03 · 2026-12-09 · Data buoy domain A hanya ±3 tahun

**Pertanyaan:** *Why is it a problem that domain A has only about three years of buoy data, while the model is meant to represent a 30-year wave climate?*

**Jawaban PI:**
> The data is actually not sufficient to validate all 30 years data. And it may not capture extreme value in the past. So we need to see the alternative, such as altimetry satellites.

### Sains
- ✓ Dua inti sudah benar: 3 tahun tidak mewakili 30 tahun, dan kejadian ekstrem dari tahun-tahun lain bisa terlewat.
- ↻ **Nuansa penting:** validasi tidak harus mencakup 30 tahun.
  - Yang penting: apakah periode validasi **mencakup rentang kondisi** yang dihadapi model, yaitu musim dingin, topan, dan arah-arah datang utama.
  - Bila 2023–2026 berisi beberapa badai besar, 3 tahun bisa cukup untuk menguji *metode*. Yang tidak teruji adalah **variasi antartahun** (*inter-annual variability*).
  - Ini bisa diukur: bandingkan sebaran Hs ERA5 2023–2026 dengan sebaran 30 tahunnya di titik buoy (*representativeness check*).
- ↻ **Altimeter sebagai alternatif: ide bagus, dengan tiga syarat.**
  1. Altimeter sudah dipakai untuk **kalibrasi**. Supaya tetap independen, wajib dipisah per misi (F1d, *leave-one-mission-out*); ini temuan T-12.
  2. Altimeter hanya mengukur Hs (dan angin), tidak mengukur Tp atau arah.
  3. Altimeter jarang lewat di satu titik (±10 hari sekali) dan lemah di dekat pantai (< 5–10 km).
- ➕ Alternatif lain yang terlewat: **2200102 di domain C punya 19 tahun data**. Desain kita boleh memanfaatkan rekaman panjang itu.

### Bahasa
- ✓ **Tidak ada kesalahan +s atau was/were kali ini.** Dua target minggu ini terjaga. Kalimat pasif memang tidak dipakai, jadi belum teruji.
- ✓ *may not capture*: hedging dipakai lagi.
- ✗ *all 30 years data* → **the full 30-year record** / **all 30 years of data**.
- ✗ *extreme value* → **extreme values** / **extreme events** (bisa dihitung, jadi jamak).
- ✗ *see the alternative* → **consider alternatives** (*see* terlalu lisan; ada lebih dari satu alternatif).
- ✗ *altimetry satellites* → **satellite altimetry** (yang dipakai adalah datanya, bukan satelitnya).
- ↻ Kalimat diawali *And* / *So* terasa lisan → **Moreover,** / **Therefore,**.

**Perkiraan:** TR 6 · CC 6 · LR 6 · GRA 6.5 (kalimat pendek dan benar, tetapi variasinya masih sedikit).

**Versi band 7+:**
> Three years of buoy data are not sufficient to validate the full 30-year record, and this period may not include the extreme events that occurred earlier. Therefore, we should first check whether 2023–2026 is representative of the long-term wave climate, and consider alternatives such as satellite altimetry or the 19-year record at buoy 2200102. If altimetry is used, however, it must be separated from the missions used for calibration; otherwise the validation would no longer be independent.

---

## E-04 · 2026-12-09 · Membaca gambar F1b-02 (Pungdo)

**Pertanyaan:** *What does it mean that the teal curve lies below the grey curve at high Hs values?*

**Jawaban PI:**
> Based on 30 years wave climate model from ERA5 and compared to buoy data at Pungdo shows that the ERA5 model overestimate the actual conditions in Pungdo water. the timeseries wave data was recorded in that location, however the extreme events dont recorded at that height. the maximum exceedence probability is around 1.2 m.

### Sains
- ✗ **Salah baca gambar.** Ini kesalahan wajar karena label gambarnya kurang jelas; label sudah diperbaiki.
  - **Kedua kurva adalah ERA5**, bukan buoy. Abu-abu = ERA5 seluruh 1995–2024. Hijau = ERA5 hanya pada jam-jam ketika buoy punya data.
  - Jadi gambar ini **tidak** membandingkan ERA5 dengan buoy, dan tidak bisa menyimpulkan ERA5 *overestimate*. Perbandingan ERA5 dengan buoy adalah langkah berikutnya (validasi).
- ✓ **Bagian yang benar:** "extreme events were not recorded". Selama periode buoy di Pungdo **tidak terjadi** kejadian setinggi yang ada di iklim 30 tahun. Kurva hijau di bawah abu-abu = periode itu **lebih tenang**.
- ✗ *Exceedance probability* adalah **peluang** (sumbu-y, tanpa satuan), bukan tinggi.
  - Cara membacanya: "pada peluang terlampaui 1 % (P99), Hs = 1,23 m untuk iklim, tetapi 1,08 m untuk periode buoy".

### Bahasa
- ✓ **Pasif pertama dipakai dengan benar:** *was recorded*. ✓ *however* untuk kontras.
- ✗ *Based on …, … shows that* → kalimat tanpa subjek. Ganti: **A comparison of … shows that …**.
- ✗ *30 years wave climate* → **the 30-year wave climate** (pola E-03 muncul lagi).
- ✗ *the ERA5 model overestimate* → **overestimates** (pola +s muncul lagi).
- ✗ *the extreme events dont recorded* → **extreme events were not recorded** (pasif negatif = *were not* + V3).
- ✗ Kalimat diawali huruf kecil (*the timeseries…*); *in that location* → **at that location**; *exceedence* → **exceedance**.

**Perkiraan:** TR 5.5 (salah tafsir gambar) · CC 6 · LR 6 · GRA 6.

**Versi band 7+:**
> Both curves are derived from ERA5, so the figure does not compare the model with the buoy. Instead, it shows that the hours for which buoy data are available were calmer than the 30-year climate: at the 1% exceedance level, Hs was 1.08 m during the buoy period, compared with 1.23 m over 1995–2024. In other words, no extreme events comparable to those in the long-term record were captured by the buoy, so its data cannot be used to assess the model under storm conditions.
