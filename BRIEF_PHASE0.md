# Research Phase 0 — Methodological Audit and Knowledge Transfer

## Objective

Melakukan audit menyeluruh terhadap Hybrid Wave Model yang telah dikembangkan, dengan tujuan memastikan Principal Investigator memahami seluruh fondasi ilmiah, matematis, dan numerik sebelum pengembangan metode lebih lanjut.

Tahap ini bukan tahap optimasi atau penambahan fitur.

## 1. Existing Model Preservation

- Pertahankan seluruh implementasi model saat ini sebagai exploratory prototype.
- Buat snapshot atau Git tag sebelum melakukan perubahan.
- Jangan mengubah metode, parameter, maupun hasil eksperimen yang sudah tersedia.

## 2. Methodological Decomposition

Identifikasi seluruh tahapan model dari input hingga output.

Untuk setiap tahapan, dokumentasikan:

- Tujuan ilmiah.
- Dasar teori dan fenomena fisik.
- Input dan output beserta satuannya.
- Persamaan matematis.
- Definisi setiap variabel.
- Algoritma numerik.
- Implementasi dalam source code.
- Asumsi dan keterbatasan.
- Potensi sumber kesalahan.
- Referensi ilmiah yang mendasari metode.

## 3. Methodological Decision Audit

Identifikasi seluruh keputusan metodologis dan klasifikasikan berdasarkan:

- Metode asli Camus et al. (2013).
- Metode yang diadopsi dari literatur lain.
- Keputusan eksplisit Principal Investigator.
- Keputusan independen AI.
- Keputusan yang belum memiliki justifikasi ilmiah memadai.

Jangan menganggap keputusan AI sebagai metode yang telah disetujui.

## 4. Mathematical Knowledge Transfer

Untuk setiap komponen metode:

- Jelaskan teori menggunakan bahasa yang mudah dipahami.
- Sajikan persamaan matematis lengkap.
- Berikan derivasi apabila relevan.
- Buat contoh kalkulasi manual menggunakan dataset sintetis sederhana yang diberi label secara eksplisit.
- Bandingkan hasil kalkulasi manual dengan hasil source code.
- Jelaskan sensitivitas terhadap perubahan parameter.
- Sajikan alternatif metode beserta kelebihan dan keterbatasannya.

## 5. Literature Verification

Pastikan seluruh referensi benar-benar tersedia dan mendukung klaim yang diberikan.

Jangan membuat referensi fiktif atau mengatribusikan metode kepada suatu publikasi tanpa bukti.

Bedakan secara eksplisit antara established methodology, AI-generated hypothesis, dan proposed methodological improvement.

## 6. Human Approval Gate

Setiap keputusan metodologis harus memiliki salah satu status:

- PENDING REVIEW
- APPROVED
- REVISE
- REJECTED
- REQUIRES EXPERIMENT

Keputusan metodologis hanya dapat memperoleh status APPROVED melalui persetujuan Principal Investigator.

## 7. Deliverables

- MODEL_ARCHITECTURE.md
- METHODOLOGY_AUDIT.md
- MATHEMATICAL_FOUNDATION.md
- WORKED_CALCULATIONS.md
- METHODOLOGICAL_DECISION_REGISTER.md
- LITERATURE_MATRIX.md
- RESEARCH_GAP_CANDIDATES.md
- AI_CONTRIBUTION_LOG.md
- RESEARCH_PROGRESS_DASHBOARD

Dokumentasi harus mencantumkan hubungan antara persamaan matematis, referensi ilmiah, dan lokasi implementasi source code.

Dashboard harus memperlihatkan seluruh komponen metode, status pemahaman Principal Investigator, status verifikasi, keputusan yang belum disetujui, serta kebutuhan eksperimen lanjutan.

Seluruh dokumentasi penjelasan menggunakan Bahasa Indonesia dengan terminologi ilmiah dalam Bahasa Inggris.

Lakukan audit secara menyeluruh dan jangan membatasi temuan hanya pada komponen yang disebutkan dalam instruksi ini. Jangan memulai pengembangan metode baru sebelum keputusan metodologis terkait ditinjau oleh Principal Investigator.
