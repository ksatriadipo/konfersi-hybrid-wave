# CALCULATION — metode hitung riset dengan contoh dari data asli

Versi teks dari tab **Calculation** (dihasilkan `riset/hitungan.py`). Tabel contoh dan rumus lengkap tampil di halaman.

## Data & Quality Control

*English: data preparation & quality control*

**Kenapa dipakai.** Sebelum menghitung apa pun, pastikan angka yang masuk layak dipakai dan dipasangkan dengan benar. Kesalahan di tahap ini tidak bisa diperbaiki oleh metode secanggih apa pun (*garbage in, garbage out*).

### Quality flag (QC)

*English: quality flag, quality control*

**Kenapa dipakai.** Setiap angka dari buoy membawa label mutu dari penyedia data (CMEMS). Tanpa saringan ini, angka rusak (sensor macet, transmisi gagal) ikut masuk ke validasi. Kita memakai flag 1 (*good*) dan 2 (*probably good*), sama dengan saringan data altimeter IMOS yang dipakai Lodise dkk. (2024).

$$\text{dipakai} \iff \text{QC} \in \{1, 2\}$$

### Kelengkapan data

*English: data completeness, data gap*

**Kenapa dipakai.** Validasi hanya adil bila data cukup tersebar sepanjang waktu. Kelengkapan menunjukkan berapa porsi jam yang benar-benar terukur, dan celah terpanjang menunjukkan periode yang hilang (misalnya satu musim badai).

$$K = \frac{N_\text{jam valid}}{N_\text{jam kalender}}$$

### Deteksi spike & cek kewajaran

*English: despiking, plausibility checks*

**Kenapa dipakai.** QC penyedia data tidak menangkap semua kesalahan (Hs 15,0 m dan 17,8 m lolos flag *good*). Ada dua jenis cek: statistik (membandingkan dengan tetangga: S1, S2, S5) dan fisik (memakai variabel buoy lain: S3, S4). Saringan dipilih dari kewajaran data, **bukan** dari efeknya pada skor validasi, dan ERA5 tidak dipakai untuk menyaring buoy (agar tidak melingkar). **Dipakai (DR-49, disetujui PI 2026-12-09): S1 + S4.** S1 termasuk keluarga *spike test* berbasis tetangga (median bergerak), S4 termasuk *plausibility/range test* fisik. Kedua kategori ini ada di manual QC gelombang U.S. IOOS QARTOD (2015), tetapi ambang 3 m, ±3 jam, dan 20 s adalah usulan AI untuk Laut Kuning, bukan dari manual itu (isinya belum dibaca).

#### S1 · Median-absolut > 3 m

*English: median filter, absolute threshold*

**Kenapa dipakai.** Gelombang tidak bisa melonjak dari 0,2 m ke 15 m lalu kembali dalam satu jam. Lonjakan satu titik seperti itu hampir pasti galat sensor/transmisi. Bila ikut dihitung, satu spike bisa merusak P99 dan bias kelas Hs besar.

$$\text{spike}_i \iff \left| H_i - \operatorname{median}(H_{i-3},\dots,H_{i+3}) \right| > 3\ \text{m}$$

#### S2 · Hampel (median ± 3 MAD)

*English: Hampel filter, median absolute deviation*

**Kenapa dipakai.** Versi yang menyesuaikan diri dengan variasi lokal: ambang bukan angka tetap, tetapi kelipatan sebaran tetangga (MAD). Populer untuk deret waktu karena tidak terpengaruh nilai ekstrem.

$$\text{MAD} = \operatorname{median}\big|H_j - \operatorname{median}(H)\big|,\quad j \in \pm 6\ \text{jam}$$

$$\text{spike}_i \iff |H_i - \operatorname{median}| > \max\big(3 \times 1{,}4826 \times \text{MAD},\ 0{,}5\ \text{m}\big)$$

#### S3 · Konsistensi Hmax dan Hs

*English: Hmax/Hs ratio, Rayleigh distribution*

**Kenapa dipakai.** Buoy juga mencatat gelombang tunggal tertinggi (Hmax). Menurut teori Rayleigh (Longuet-Higgins 1952), dalam rekaman ±200 gelombang Hmax ≈ 1,6 × Hs. Jadi Hmax lebih kecil dari Hs mustahil, dan rasio yang terlalu besar mencurigakan. Ini cek fisik yang memakai data buoy sendiri.

$$\frac{H_\text{max}}{H_s} \approx \sqrt{\frac{\ln N}{2}},\qquad N = 200 \Rightarrow \sqrt{\frac{5{,}30}{2}} = 1{,}63$$

$$\text{ditandai} \iff H_\text{max} < H_s$$

#### S4 · Tp di kelas frekuensi terendah

*English: low-frequency noise, spectral peak period*

**Kenapa dipakai.** Tp buoy dihitung dari frekuensi puncak spektrum, yang terbagi dalam kelas-kelas (0,035; 0,040; 0,045 Hz; …). Bila puncak jatuh di kelas paling rendah (Tp 20–28,6 s), yang terukur biasanya derau sensor frekuensi rendah, bukan gelombang, karena Laut Kuning yang dangkal dan semi-tertutup tidak menghasilkan periode setinggi itu. Energi derau itu juga ikut menaikkan Hs.

$$T_p = \frac{1}{f_p},\qquad f_p \le 0{,}05\ \text{Hz} \iff T_p \ge 20\ \text{s}$$

$$H_s = 4\sqrt{m_0} = 4\sqrt{\int E(f)\,df}\quad(\text{derau di } f \text{ rendah ikut menambah } m_0)$$

#### S5 · Titik terisolasi

*English: isolated record, unverifiable data point*

**Kenapa dipakai.** Titik tanpa data lain dalam ±3 jam tidak bisa dicek dengan cara S1 atau S2. Menghitungnya menunjukkan seberapa besar bagian data yang tidak terverifikasi.

$$\text{terisolasi}_i \iff \#\{j \ne i : |t_j - t_i| \le 3\ \text{jam}\} = 0$$

### Penyetaraan tinggi angin (profil log)

*English: wind height adjustment, logarithmic wind profile*

**Kenapa dipakai.** Angin melemah mendekati permukaan laut karena gesekan. ERA5 dan produk satelit memberi angin di 10 m, sedangkan anemometer buoy terpasang lebih rendah. Tanpa penyetaraan, produk akan tampak terlalu tinggi padahal yang beda hanya ketinggiannya.

$$U(z) = \frac{u_*}{\kappa}\ln\frac{z}{z_0}\quad\Rightarrow\quad U_{10} = U_z\,\frac{\ln(10/z_0)}{\ln(z/z_0)}$$

### Kolokasi (pemasangan data)

*English: collocation*

**Kenapa dipakai.** Model dan pengamatan tidak pernah berada di titik dan waktu yang persis sama. Kolokasi adalah aturan memasangkan keduanya. Aturan ini menentukan apa yang sebenarnya dibandingkan, jadi harus dicatat dan dipakai konsisten.

#### Pasangan per jam (buoy–ERA5)

*English: hourly matching, collocation in time*

**Kenapa dipakai.** ERA5 memberi nilai tepat pada jam bulat (00:00, 01:00, …). Buoy bisa mencatat pada menit lain. Agar yang dibandingkan adalah kondisi yang sama, setiap catatan buoy dibulatkan ke jam terdekat, lalu dipasangkan dengan ERA5 pada jam itu.

$$t^* = \operatorname{round}_{\text{jam}}(t_\text{buoy}),\qquad (o, m) = \big(H_\text{buoy}(t^*),\ H_\text{ERA5}(t^*)\big)$$

#### Kolokasi satelit–ERA5

*English: altimeter collocation, inverse-distance weighting*

**Kenapa dipakai.** Satelit altimeter melintas sekali-sekali dan mengukur sepanjang garis lintasan, bukan di titik ERA5. Agar bisa dibandingkan, titik-titik satelit dalam radius R dari titik ERA5 pada satu lintasan dirata-ratakan menjadi satu nilai, dengan bobot lebih besar untuk titik yang lebih dekat. Ini sumber data kalibrasi.

$$d_i = 111{,}32\sqrt{\big((\lambda_i-\lambda_0)\cos\varphi_0\big)^2 + (\varphi_i-\varphi_0)^2}$$

$$w_i = \max\!\Big(1 - \frac{d_i}{R},\ 10^{-3}\Big),\qquad \bar H_\text{sat} = \frac{\sum_i w_i H_i}{\sum_i w_i}$$

#### Interpolasi waktu (3-jam → per jam)

*English: linear temporal interpolation*

**Kenapa dipakai.** WAVERYS tersedia tiap 3 jam, sedangkan buoy dan ERA5 per jam. Agar ketiga produk dibandingkan pada jam yang sama (dan pasangan satelit ±0,5 jam tidak terbuang dua pertiganya), nilai di antara dua waktu WAVERYS diisi dengan garis lurus.

$$H(t) = H(t_0) + \frac{t - t_0}{t_1 - t_0}\,\big(H(t_1) - H(t_0)\big),\qquad t_0 \le t \le t_1$$

## Distribution Statistics

*English: distribution statistics*

**Kenapa dipakai.** Untuk iklim gelombang dan desain teknik yang penting bukan hanya rata-rata, tetapi seluruh sebaran, terutama ekornya.

### Persentil / kuantil

*English: percentile, quantile (P50, P90, P99)*

**Kenapa dipakai.** Rata-rata menyembunyikan ekstrem. P99 = nilai yang hanya dilampaui 1 % waktu, ukuran baku untuk gelombang besar. Seluruh kalibrasi QM dan rasio P99 dibangun di atas kuantil.

$$\text{urutkan } x_{(0)} \le \dots \le x_{(n-1)},\quad h = (n-1)\,p,\quad Q_p = x_{(\lfloor h \rfloor)} + (h - \lfloor h \rfloor)\big(x_{(\lfloor h \rfloor + 1)} - x_{(\lfloor h \rfloor)}\big)$$

### Peluang terlampaui

*English: exceedance probability*

**Kenapa dipakai.** Menjawab pertanyaan teknik langsung: berapa persen waktu Hs melebihi nilai tertentu? Sumbu-y gambar F1b-02 adalah peluang ini, bukan tinggi gelombang.

$$P(H_s > x) = \frac{\#\{i : H_i > x\}}{n}$$

### Kejadian badai & declustering

*English: storm event, declustering, peaks over threshold*

**Kenapa dipakai.** Satu badai menghasilkan puluhan jam di atas ambang. Agar yang dihitung adalah jumlah **badai**, jam-jam yang berdekatan digabung menjadi satu kejadian. Ini dipakai untuk membandingkan seberapa sering badai terjadi di periode buoy vs iklim 30 tahun.

$$\text{kejadian baru} \iff t_k - t_{k-1} \ge 48\ \text{jam},\qquad \text{badai/tahun} = \frac{N_\text{kejadian}}{T_\text{tahun}}$$

### Representativitas periode

*English: representativeness check*

**Kenapa dipakai.** Data buoy hanya ±3 tahun, iklim yang dimodelkan 30 tahun. Kita cek apakah tahun-tahun buoy termasuk biasa, tenang, atau berbadai, dengan membandingkan sebaran ERA5 pada **jam berdata buoy** terhadap sebaran ERA5 seluruh 1995–2024. Kedua kurva adalah ERA5.

$$\Delta P_{99} = P_{99}^\text{jam buoy} - P_{99}^\text{iklim},\qquad \text{rasio badai} = \frac{\text{badai/tahun}_\text{jam buoy}}{\text{badai/tahun}_\text{iklim}}$$

### Plot Q–Q

*English: quantile–quantile plot*

**Kenapa dipakai.** Membandingkan **sebaran** dua deret tanpa mempedulikan waktu: kuantil model diplot terhadap kuantil pengamatan. Titik di garis 1:1 = sebaran sama. Titik di bawah garis pada ujung kanan = model meremehkan ekstrem.

$$\big(Q_p^\text{obs},\ Q_p^\text{model}\big),\quad p = 1, \dots, 99{,}9\ \%$$

### Uji titik patah Pettitt

*English: Pettitt change-point test, homogeneity*

**Kenapa dipakai.** Deret panjang yang dirangkai dari dua sumber (misalnya dua versi produk angin) bisa punya lompatan buatan di titik sambung. Uji Pettitt mencari satu titik waktu di mana data sebelum dan sesudahnya paling berbeda, tanpa mengasumsikan sebaran normal. Diuji pada selisih terhadap pembanding yang konsisten (ERA5), supaya variasi cuaca alami saling meniadakan.

$$U_t = \sum_{i=1}^{t}\sum_{j=t+1}^{n}\operatorname{sgn}(x_j - x_i),\qquad K = \max_t |U_t|$$

$$p \approx 2\exp\!\left(\frac{-6K^2}{n^3 + n^2}\right)$$

## Calibration

*English: bias correction of ERA5 wave height*

**Kenapa dipakai.** ERA5 adalah forcing batas model. Bila ERA5 terlalu rendah, seluruh hasil downscaling ikut terlalu rendah. Kalibrasi mengoreksi ERA5 dengan data satelit sebelum kasus dipilih (urutan sama dengan Camus dkk. 2013).

### Quantile mapping linear (QM)

*English: linear quantile mapping*

**Kenapa dipakai.** ERA5 terbukti meremehkan Hs di laut semi-tertutup (F1b-03). QM mengoreksi ERA5 dengan garis H_kal = a·H + b yang dicocokkan pada sebaran pengamatan satelit, bukan buoy, agar metode tetap bisa dipakai di perairan tanpa buoy (Indonesia).

$$H_\text{kal} = a\,H_\text{ERA5} + b$$

#### Menaksir a dan b dari kuantil

*English: least-squares fit on quantile pairs*

**Kenapa dipakai.** Garis koreksi dicari bukan dari pasangan per jam, tetapi dari pasangan kuantil (P1 dengan P1, …, P99 dengan P99). Dengan begitu setiap bagian sebaran, termasuk ekor, mendapat bobot sama.

$$\min_{a,b} \sum_{p=1}^{99} \big(Q_p^\text{sat} - (a\,Q_p^\text{ERA5} + b)\big)^2$$

#### Per sektor arah datang

*English: directional quantile mapping*

**Kenapa dipakai.** Bias ERA5 bisa berbeda menurut arah datang gelombang (fetch dan daratan berbeda tiap arah). Kalibrasi dipisah menjadi 4 sektor 90°. Sektor dengan kurang dari 40 pasangan memakai garis global.

$$H_\text{kal} = a_s\,H_\text{ERA5} + b_s,\quad s = \text{sektor}(\theta_\text{ERA5}) \in \{U, T, S, B\}$$

#### Regresi biasa vs quantile mapping

*English: regression to the mean*

**Kenapa dipakai.** Regresi biasa (pasangan per waktu) memberi tebakan terbaik untuk tiap jam, tetapi selalu menyusutkan ekstrem karena memprediksi rata-rata bersyarat. QM menyamakan sebaran, sehingga P99 hasil koreksi mendekati P99 pengamatan. Untuk statistik iklim, QM yang dipilih.

$$\text{regresi: } \min_{a,b} \sum_i \big(o_i - (a\,m_i + b)\big)^2 \qquad \text{QM: } \min_{a,b} \sum_p \big(Q_p^o - (a\,Q_p^m + b)\big)^2$$

### Uji silang tahun genap → ganjil

*English: cross-validation, train/test split*

**Kenapa dipakai.** Koreksi yang dinilai dengan data yang sama dengan data pembuatnya selalu terlihat bagus. Maka koefisien dihitung dari tahun genap dan dinilai pada tahun ganjil yang tidak pernah dilihatnya.

$$(a, b) = \operatorname{fit}\big(\text{tahun genap}\big),\qquad \text{bias}_\text{uji} = \overline{(a\,m + b) - o}\ \big|_\text{tahun ganjil}$$

## Validation Metrics

*English: validation metrics*

**Kenapa dipakai.** Setiap metrik menjawab pertanyaan berbeda: arah galat (bias), besar galat (RMSE, SI), pola (r), dan ekstrem (rasio P99, bias per kelas). Tidak ada satu metrik yang cukup. Target tiap metrik dikunci sebelum hasil dilihat.

### Bias

*English: bias, mean error*

**Kenapa dipakai.** Menjawab: apakah model secara rata-rata terlalu tinggi atau terlalu rendah? Tanda menunjukkan arah (negatif = meremehkan). Metrik pertama yang dicek karena kalibrasi bertujuan menghilangkannya.

$$\text{bias} = \frac{1}{n}\sum_{i=1}^{n} (m_i - o_i)$$

### RMSE

*English: root-mean-square error*

**Kenapa dipakai.** Ukuran besar galat tanpa melihat tandanya. Galat dikuadratkan sehingga tidak saling meniadakan, dan galat besar mendapat bobot lebih (meleset 1 m dihitung 4× meleset 0,5 m). Cocok untuk gelombang karena kesalahan besar saat badai paling berbahaya.

$$\text{RMSE} = \sqrt{\frac{1}{n}\sum_{i=1}^{n} (m_i - o_i)^2}$$

### Scatter index (SI)

*English: scatter index, normalised error*

**Kenapa dipakai.** RMSE dibagi rata-rata pengamatan, sehingga tanpa satuan dan bisa dibandingkan antar lokasi. SI 0,2 = galat tipikal 20 % dari gelombang rata-rata.

$$\text{SI}_1 = \frac{\text{RMSE}}{\bar o}\qquad\text{atau}\qquad \text{SI}_2 = \frac{\operatorname{sd}(m - o)}{\bar o}$$

### Korelasi Pearson r

*English: Pearson correlation coefficient*

**Kenapa dipakai.** Mengukur apakah model mengikuti **naik-turun** gelombang, terlepas dari besarnya. r tinggi + bias besar = pola benar tetapi skala salah, persis kasus ERA5 di Incheon, dan justru kasus yang bisa diperbaiki kalibrasi.

$$r = \frac{\sum (o_i - \bar o)(m_i - \bar m)}{\sqrt{\sum (o_i - \bar o)^2 \,\sum (m_i - \bar m)^2}}$$

### Rasio P99

*English: upper-quantile ratio*

**Kenapa dipakai.** Bias dan RMSE didominasi gelombang kecil yang paling sering terjadi. Rasio P99 menilai langsung apakah gelombang besar (1 % teratas) terwakili. Rasio 1 = sama, < 1 = model meremehkan ekstrem.

$$\rho_{99} = \frac{P_{99}(m)}{P_{99}(o)}$$

### Bias per kelas Hs

*English: conditional bias, binned bias*

**Kenapa dipakai.** Bias total bisa nol karena galat gelombang kecil dan besar saling menutupi. Memecah bias menurut kelas Hs pengamatan memperlihatkan di rentang mana model meleset. Target Hs ≥ 3 m langsung menilai kondisi badai.

$$\text{bias}_k = \frac{1}{n_k}\sum_{i:\ o_i \in k} (m_i - o_i),\qquad \text{bias}_{\ge 3} = \text{bias pada } o_i \ge 3\ \text{m}$$

