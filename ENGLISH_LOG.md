# ENGLISH_LOG — latihan bahasa Inggris akademik sambil riset

Target: IELTS 6 → **7**. Latihan diambil dari pekerjaan riset sendiri: pertanyaan cek pemahaman dijawab dalam bahasa Inggris,
lalu dinilai dua kali secara terpisah:
1. **Sains:** benar atau tidak.
2. **Bahasa:** memakai empat kriteria IELTS Writing, yaitu *Task Response (TR)*, *Coherence & Cohesion (CC)*, *Lexical Resource (LR)*, dan *Grammatical Range & Accuracy (GRA)*.

Perkiraan band hanya indikasi dari teks pendek, bukan skor resmi.

## Pola yang perlu diperhatikan (diperbarui tiap latihan)

| Pola | Contoh salah → benar | Muncul di |
|---|---|---|
| Subject–verb agreement (orang ketiga tunggal) | the method *tell* → the method **tells** · it *give* → it **gives** · computation *duplicate* → **duplicates** · ERA5 *overestimate* → **overestimates** · this *cause* → this **causes** | E-01, E-02, E-04, E-05 |
| Kata kerja "to be" hilang | something wrong with → something **is** wrong with · *there is some spikes that still included* → **there are** some spikes that **are** still included | E-01, E-06 |
| Pasif tidak lengkap | processes that applied → processes that **were** applied · what already calculated → what **was** already calculated | E-01, E-02 |
| Ejaan | missleading → **misleading** | E-01 |
| Klaim terlalu pasti (kurang *hedging*) | the method tells us that something is wrong → this **may indicate** that … | E-01 (✓ sudah dipakai di E-02) |
| Gaya lisan di teks akademik | `..`, *And of course* → titik tunggal; **Moreover,** / **Clearly,** | E-01 |
| Kata benda majemuk dengan angka | *30 years data* → **30 years of data** / **a 30-year record** · *30 years wave climate* → **the 30-year wave climate** | E-03, E-04 |
| Kolokasi data vs wahana | *altimetry satellites* (wahananya) → **satellite altimetry** (datanya/metodenya) | E-03 |
| Pasif negatif / kalimat negatif tanpa *do* | *events dont recorded* → events **were not** recorded · *still not reflect* → still **do not** reflect | E-04, E-06 |
| Kalimat tanpa subjek setelah *Based on…* | *Based on …, shows that* → **A comparison of … shows that** | E-04 |
| **Modal + bentuk dasar** (kebalikan pola +s) | it may *covers* → it may **cover** · this may *caused* → this may **cause** / may **have caused** | E-05 (✓ benar di E-06: *may cause*) |
| *depend* tanpa kata kerja bantu | *is very depend on* → **depends heavily on** | E-05 |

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

---

## E-05 · 2026-12-09 · Mengapa ERA5 meremehkan Hs di laut semi-tertutup?

**Pertanyaan:** *Describe what the bias-per-class panel (right) shows, and explain why ERA5 might underestimate Hs in this semi-enclosed sea.*

**Jawaban PI:**
> Basically, ERA5 has approximately 55 km resolution for any sea region, and it may not covers the semi-enclosed sea such as Singapore strait, Malacca strait, Sunda strait, and region near coastal. And also the bathymetry used for ERA5 not as detailed like in the reality, and this may caused deviation for the result. Physically, semi-enclosed sea has limited fetch distance, this cause the wind has not enough time and distance to build high energy wave. Therefore the hindcasting wave is very depend on that calculation, its different with the observation that catch all wave type that may be travels and cross the region that has unique bathymetry and resulting in shoaling

### Sains
- ✗ **Bagian pertama tidak dijawab:** panel kanan belum dideskripsikan. Isinya: bias hampir 0 pada Hs < 0,5 m, lalu makin negatif seiring Hs naik, sampai ±−1,6 m pada Hs 3,5–4 m. Artinya ERA5 paling meleset justru pada gelombang besar, kondisi yang paling penting untuk desain teknik.
- ✓ **Resolusi kasar** benar. Grid gelombang ERA5 0,5° ≈ 55 km arah utara–selatan (≈ 44 km arah timur–barat di 37°LU). Selat sempit, pulau, dan garis pantai tidak terwakili dengan baik.
- ✓ **Batimetri kasar** benar sebagai salah satu penyebab.
- ↻ **Argumen fetch perlu diluruskan.** Fetch yang terbatas juga membatasi gelombang **nyata**; buoy pun merasakannya. Jadi fetch pendek sendiri tidak membuat ERA5 lebih rendah dari buoy. Yang membuat ERA5 lebih rendah:
  1. Di grid kasar, bentuk fetch dan medan angin dekat pantai tidak terwakili. Sel yang bercampur daratan "memotong" fetch lebih pendek dari kenyataan.
  2. Angin ERA5 cenderung terlalu lemah saat angin kuat. Ini sejalan dengan alasan Campos dkk. (2022) mengoreksi angin ERA5 dengan quantile mapping; klaim ini perlu dicek ulang di naskahnya sebelum dikutip.
  3. Gelombang tinggi berasal dari angin kencang, sehingga kesalahan angin paling terasa pada Hs tinggi. Itu cocok dengan pola di panel kanan.
- ↻ **Shoaling bukan penjelasan utama.** Incheon berada di perairan ±30–50 m; untuk gelombang 1–4 m dengan periode 5–8 s, shoaling di kedalaman itu kecil. Selisih 30 % jauh lebih besar dari efek shoaling.

### Bahasa
- ✓ Jawaban terpanjang sejauh ini, dengan gagasan yang lebih kaya. Kosakata topik bagus: *semi-enclosed sea, limited fetch, hindcasting, shoaling*. ✓ *Therefore*, *Physically* sebagai penanda wacana.
- ✗ **Pola baru: modal + bentuk dasar.** *it may **covers*** → *may **cover***; *this may **caused*** → *may **cause*** atau *may **have caused***. Setelah *may/can/will/should*, kata kerja **tidak** diberi -s atau -ed. Ini kebalikan dari pola +s; tandanya lu mulai sadar soal +s, tapi menerapkannya di tempat yang salah (*overcorrection*).
- ✗ *this **cause** the wind* → *this **causes*** (pola +s masih muncul).
- ✗ *the bathymetry used for ERA5 not as detailed like in the reality* → *the bathymetry used in ERA5 **is not as detailed as** in reality* (to be hilang; *as … as*, bukan *as … like*).
- ✗ *has not enough time* → ***does not have** enough time*; *is very depend on* → ***depends heavily on***; *its different with* → ***it differs from***.
- ✗ *catch all wave type that may be travels* → ***captures** all wave **types** that may **travel***.
- ✗ **Kalimat terakhir terlalu panjang** (*run-on sentence*). Pecah jadi 2–3 kalimat.
- ✗ Nama tempat: **the Singapore Strait, the Strait of Malacca, the Sunda Strait** (pakai *the*, huruf besar).

**Perkiraan:** TR 5.5 (bagian pertama terlewat) · CC 6 · LR 6.5 · GRA 5.5–6.

**Versi band 7+:**
> The right-hand panel shows that the bias becomes increasingly negative as wave height increases: it is close to zero for waves below 0.5 m but reaches about −1.6 m for waves of 3.5–4 m. In other words, the larger the waves, the more ERA5 underestimates them. One likely reason is the coarse resolution of the ERA5 wave model (about 0.5°, or roughly 50 km), which cannot resolve the coastline, islands and narrow straits of a semi-enclosed sea, so the effective fetch and the near-coast wind field are misrepresented. In addition, ERA5 winds tend to be too weak during strong-wind events, and since high waves are generated by strong winds, the error is greatest for the largest waves.

---

## E-06 · 2026-12-09 · Merangkum hasil uji kalibrasi (gaya IELTS Writing Task 1)

**Tugas:** *Summarise the calibration test result for a reader who has not seen the figure.*

**Jawaban PI:**
> Based on the callibration result, the average bias for both buoy pass the assessment. However Ratio P99 and Bias for Hs greater than 3 m still not reflect a good fit between ERA5 and observation buoy. If we refer to KOB163 note, there is some spikes that still included in the calculation. This may cause the data not fit between ERA5 and Buoy. But we need to investigate more regarding this issue

### Sains
- ✓ Inti hasil benar: bias rata-rata lulus, rasio P99 dan bias Hs ≥ 3 m gagal.
- ✗ **Tanpa angka.** Rangkuman untuk pembaca yang tidak melihat gambar wajib memuat angka kunci: −0,26 → 0,00 m; rasio P99 0,65 → 0,95; bias Hs ≥ 3 m −1,52 → −0,54 m. Di IELTS Task 1 ini disebut *key features with supporting figures*.
- ✗ **Perbaikan oleh kalibrasi tidak disebut.** Pembaca perlu tahu bahwa kalibrasi *membantu* (RMSE 0,40 → 0,22 m), bukan hanya bahwa ada yang gagal.
- ↻ **Spike bukan penjelasan utama.** Spike hanya relevan untuk KOB163. Incheon juga gagal di ekor, padahal aturan spike tidak menemukan satu pun spike di sana. Penjelasan utamanya tetap koreksi **linear** yang tidak bisa memperbaiki ERA5 yang *saturate*.
- ✓ "we need to investigate more": sikap ilmiah yang tepat, tidak menyimpulkan terlalu cepat.

### Bahasa
- ✓ **Kemajuan:** *Based on the …, the average bias …* sekarang punya subjek (masalah E-04 sudah teratasi). *This **may cause*** benar (pola modal E-05 sudah teratasi). Alur jelas: hasil → *However* → kemungkinan sebab → langkah lanjut.
- ✗ *callibration* → **calibration**; *both buoy* → **both buoys**.
- ✗ *the average bias … **pass*** → ***passed*** (lampau) atau ***meets the criterion***. Subjeknya *the average bias* (tunggal).
- ✗ *However Ratio P99 and Bias … **still not reflect*** → *However, **the P99 ratio and the bias** … still **do not** reflect* (kalimat negatif butuh *do/does*; huruf kecil di tengah kalimat).
- ✗ *there **is** some spikes that still included* → *there **are** some spikes that **are** still included*.
- ✗ *may cause the data not fit* → *may cause **a poor fit** between …*.
- ✗ *But we need to investigate more regarding this issue* → ***Further investigation is needed.*** (pasif, lebih akademik; jangan buka kalimat dengan *But*).
- ↻ *while/whereas* yang diminta belum dipakai.

**Perkiraan:** TR 5.5 (tanpa angka kunci) · CC 6.5 · LR 6 · GRA 6.

**Versi band 7+:**
> After calibration, the mean bias of ERA5 fell from about −0.26 m to almost zero at both offshore buoys, and the RMSE at Incheon almost halved (0.40 to 0.22 m). However, the correction was much less successful for large waves: the P99 ratio rose from 0.65 to 0.95 at Incheon but only to 0.88 at KOB163, while the bias for waves above 3 m remained between −0.5 and −1.3 m. In other words, the calibration corrects typical conditions well, whereas storm waves are still underestimated. Spikes may partly explain the poorer result at KOB163, but they cannot explain the failure at Incheon, so further investigation is needed.
