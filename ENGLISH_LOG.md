# ENGLISH_LOG — latihan bahasa Inggris akademik sambil riset

Target: IELTS 6 → **7**. Latihan diambil dari pekerjaan riset sendiri: pertanyaan cek pemahaman dijawab dalam bahasa Inggris,
lalu dinilai dua kali secara terpisah:
1. **Sains:** benar atau tidak.
2. **Bahasa:** memakai empat kriteria IELTS Writing, yaitu *Task Response (TR)*, *Coherence & Cohesion (CC)*, *Lexical Resource (LR)*, dan *Grammatical Range & Accuracy (GRA)*.

Perkiraan band hanya indikasi dari teks pendek, bukan skor resmi.

## Pola yang perlu diperhatikan (diperbarui tiap latihan)

| Pola | Contoh salah → benar | Muncul di |
|---|---|---|
| Subject–verb agreement (orang ketiga tunggal) | the method *tell* → the method **tells** · it *give* → it **gives** | E-01 |
| Kata kerja "to be" hilang | something wrong with → something **is** wrong with | E-01 |
| Pasif tidak lengkap | processes that applied → processes that **were** applied | E-01 |
| Ejaan | missleading → **misleading** | E-01 |
| Klaim terlalu pasti (kurang *hedging*) | the method tells us that something is wrong → this **may indicate** that … | E-01 |
| Gaya lisan di teks akademik | `..`, *And of course* → titik tunggal; **Moreover,** / **Clearly,** | E-01 |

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
