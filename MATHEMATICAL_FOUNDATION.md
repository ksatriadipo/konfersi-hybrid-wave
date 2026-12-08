# MATHEMATICAL_FOUNDATION — fondasi matematis Hybrid Wave Model

Dokumen Research Phase 0. Kode yang dijelaskan: tag `v0.1-exploratory-prototype`
([ksatriadipo/hybrid-wave](https://github.com/ksatriadipo/hybrid-wave/tree/v0.1-exploratory-prototype/swan_hybrid)).
Setiap bagian: **teori** (bahasa sederhana) → **persamaan** → **variabel & satuan** → **derivasi** (bila relevan) →
**sensitivitas** → **alternatif** → **rujukan** → **kode** → **kalkulasi manual** (W-xx di [WORKED_CALCULATIONS.md](WORKED_CALCULATIONS.md)).

Label status rujukan: **[naskah]** dibaca penuh dalam audit; **[abstrak]**; **[dikutip]** hanya lewat naskah lain; **[AI]** turunan/pilihan AI
tanpa rujukan langsung. Lihat [LITERATURE_MATRIX.md](LITERATURE_MATRIX.md).

---

<a id="mf-1"></a>
## MF-1 · Parameter spektral gelombang (input ERA5)

**Teori.** Permukaan laut acak dijumlahkan dari banyak gelombang sinus. Spektrum E(f, θ) menyatakan energi per frekuensi dan arah.
Parameter ringkas diperoleh dari "momen" spektrum.

$$m_n=\int_0^{2\pi}\!\!\int_0^{\infty} f^{\,n}E(f,\theta)\,df\,d\theta,\qquad H_s=4\sqrt{m_0},\qquad T_{m-1,0}=\frac{m_{-1}}{m_0}$$

| Simbol | Arti | Satuan |
|---|---|---|
| E(f, θ) | densitas energi spektral | m²/(Hz·rad) |
| m_n | momen ke-n | m²·Hzⁿ |
| H_s | tinggi gelombang signifikan (berbasis spektrum, H_m0) | m |
| T_{m−1,0} | periode energi | s |

**Catatan audit.** Kode mengasumsikan variabel ERA5 `mean_wave_period` (mwp) = T_{m−1,0}. Ini perlu dicek di dokumentasi parameter ECMWF (T-15).
**Rujukan:** Holthuijsen 2007 [dikutip]. **Kode:** [P L38–39](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L38-L39).

<a id="mf-2"></a>
## MF-2 · Prediksi pasut harmonik (FES2022)

**Teori.** Pasut adalah jumlah gelombang cosinus dengan frekuensi astronomis yang diketahui; amplitudo dan fase tiap konstituen berbeda per lokasi.

$$\eta(t)=\sum_k f_k(t)\,H_k\cos\!\big(\omega_k t+V_k(t)+u_k(t)-G_k\big)$$

| Simbol | Arti | Satuan |
|---|---|---|
| H_k, G_k | amplitudo, fase konstituen k di lokasi | m, ° |
| ω_k | frekuensi sudut konstituen | rad/jam |
| f_k, u_k | koreksi nodal (siklus 18,6 tahun) | −, ° |
| V_k | argumen astronomis | ° |

**Derivasi singkat (interpolasi).** Agar fase tidak melompat di 0/360°, kode menginterpolasi bilinear bentuk kompleks $Z_k=H_k e^{-iG_k}$, lalu
mengambil $H_k=|Z_k|$ dan $G_k=-\arg Z_k$.
**Alternatif.** TPXO; model hidrodinamika lokal (D-Flow FM), yang bisa sekaligus memberi residu non-pasut.
**Kode:** [fes.py L58–92](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/data/fes.py#L58-L92) (pyTMD, `corrections="FES"`).

<a id="mf-3"></a>
## MF-3 · Penggabungan batimetri

$$w=\operatorname{clip}\!\Big(\frac{\mathrm{EDT}(\text{ada data baru})\cdot\Delta x_{px}}{L_{blend}},0,1\Big),\qquad z=w\,z_{baru}+(1-w)\,z_{lama}$$

EDT = jarak (piksel) ke tepi cakupan data baru; Δx_px = (1/600)° × 111 320 m; L_blend = 1000 m.
**Sensitivitas.** L_blend kecil memunculkan tebing palsu di batas dataset; L_blend besar mengencerkan data resolusi tinggi. **[AI]**
**Kode:** [bathy.py L230–290](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/data/bathy.py#L230-L290).

<a id="mf-4"></a>
## MF-4 · Grid SWAN sferis

$$\Delta y=\frac{\Delta x_m}{111\,320},\quad \Delta x=\frac{\Delta x_m}{111\,320\cos\varphi_0},\quad n_x=\max\!\Big(3,\operatorname{round}\frac{E-W}{\Delta x}+1\Big),\quad n_y=\max\!\Big(3,\operatorname{round}\frac{N-S}{\Delta y}+1\Big)$$

φ₀ = lintang tengah; jarak grid akhir disesuaikan agar grid tepat menutup bbox. Sisi terbuka: rata-rata (kedalaman tepi > 5 m) ≥ 0,3.
**Kode:** [S L55–76](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/swan_io.py#L55-L76). **Kalkulasi:** W16 ✓.

---

<a id="mf-5"></a>
## MF-5 · Kolokasi altimeter–model

**Teori.** Satelit mengukur Hs setiap ±7 km sepanjang lintasan, pada waktu sembarang. Model memberi nilai per jam di titik grid.
Kolokasi memasangkan keduanya dalam jendela ruang dan waktu, lalu merata-ratakan titik satelit per lintasan untuk meredam derau 1 Hz.

$$d_i=111{,}32\sqrt{(\Delta\lambda_i\cos\varphi)^2+\Delta\varphi_i^2},\qquad w_i=\max\!\Big(1-\frac{d_i}{R},10^{-3}\Big),\qquad o=\frac{\sum_i w_i v_i}{\sum_i w_i}$$

| Simbol | Arti | Satuan | Nilai di kode |
|---|---|---|---|
| d_i | jarak titik satelit ke titik model | km | — |
| R | radius kolokasi | km | 50 (Hs), 25 (U10) |
| w_i | bobot jarak | − | linear |
| v_i, o | nilai satelit, rata-rata berbobot per lintasan | m atau m/s | ≥ 5 titik |
| Δt | selisih waktu ke jam model | jam | ≤ 0,5 |

**Alternatif.** Bobot Gaussian $w=\exp(-d^2/2\sigma^2)$ seperti Campos 2022 **[naskah]**; radius 25 km untuk Hs; atau radius 1,5° seperti Camus 2013 **[naskah]**.
**Sensitivitas.** R besar menambah pasangan tetapi mencampur gradien spasial (penting di selat); R kecil mengurangi pasangan (fallback, DR-17).
**Kode:** [C L26–51](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/calib.py#L26-L51). **Kalkulasi:** W01 ✓.

<a id="mf-6"></a>
## MF-6 · Quantile mapping linear

**Teori.** Urutkan semua nilai model dan semua nilai observasi secara terpisah. Pasangkan kuantil yang sama (P1 dengan P1, …, P99 dengan P99).
Garis lurus terbaik melalui pasangan kuantil itu menjadi rumus koreksi. Setiap kuantil berbobot sama, sehingga ekor distribusi ikut terkoreksi.

$$(a,b)=\arg\min_{a,b}\sum_{p=0{,}01}^{0{,}99}\big[Q_o(p)-(a\,Q_m(p)+b)\big]^2\ \Rightarrow\ a=\frac{\sum(Q_m-\bar Q_m)(Q_o-\bar Q_o)}{\sum(Q_m-\bar Q_m)^2},\ \ b=\bar Q_o-a\bar Q_m$$

$$H_s'=\max(a\,H_s+b,\,0)$$

**Derivasi.** Turunkan jumlah kuadrat terhadap a dan b, samakan dengan nol → persamaan normal regresi linear orde 1 (W02 menghitung ulang secara manual).
**Sifat penting.** Karena transformasi linear dengan a > 0, urutan nilai tidak berubah → korelasi r model–observasi **tidak berubah** oleh QM.
QM hanya membetulkan distribusi, bukan waktu kejadian.
**Alternatif.**

| Metode | Kelebihan | Keterbatasan |
|---|---|---|
| Regresi linear pasangan (LR) | sederhana | ekor (badai) kurang berbobot (Campos 2022 [naskah]) |
| QM linear (kode) | ekor berbobot sama | linear; tidak menangkap bentuk nonlinear |
| QMp80 (kuantil ≥ P80) | fokus ekstrem | buruk untuk kondisi rata-rata |
| Bentuk pangkat a(θ)·Hs^b(θ) | metode Camus 2013/Mínguez 2011a [naskah/dikutip] | lebih banyak parameter |
| QM empiris non-parametrik | fleksibel | ekstrapolasi di luar rentang data |

**Rujukan:** Campos dkk. 2022 [naskah] (untuk angin). Penerapan ke Hs: **[AI]**.
**Kode:** [C L54–60](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/calib.py#L54-L60). **Kalkulasi:** W02 ✓.

<a id="mf-7"></a>
## MF-7 · Sektor arah dan penerapan

$$s(\theta)=\begin{cases}U & \theta\ge315^\circ\ \lor\ \theta<45^\circ\\ T & 45^\circ\le\theta<135^\circ\\ S & 135^\circ\le\theta<225^\circ\\ B & 225^\circ\le\theta<315^\circ\end{cases},\qquad H_s'=\max\big(a_{s(\theta)}H_s+b_{s(\theta)},0\big)$$

Sektor dengan < 40 sampel memakai (a, b) global; bila < 3 sektor valid pada fit latih, hanya koreksi global yang dipakai.
**Sensitivitas.** Batas sektor tetap menimbulkan lompatan koreksi di 45°, 135°, … (dua jam dengan arah 44° dan 46° bisa dikoreksi berbeda).
Fallback mencampur koreksi sektor lain (W03: sektor S memakai a = 1,27, bukan 1,67).
**Alternatif.** Parameter kontinu terhadap arah (Mínguez 2011a [dikutip], dipakai Camus 2013 [naskah]); jumlah sektor 8.
**Kode:** [C L68–99](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/calib.py#L68-L99). **Kalkulasi:** W03 ✓.

<a id="mf-8"></a>
## MF-8 · Koreksi kecepatan angin (arah dipertahankan)

$$U=\sqrt{u^2+v^2},\quad U'=\max(a_wU+b_w,0),\quad k=\begin{cases}U'/\max(U,0{,}1) & U>0{,}1\\1 & \text{lainnya}\end{cases},\quad (u',v')=k\,(u,v)$$

**Kode:** [P L241–245](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L241-L245). **Kalkulasi:** W04 ✓.

---

<a id="mf-9"></a>
## MF-9 · Vektor fitur per jam

$$\mathbf x(t)=\big[H_{s,n},T_{m,n},\cos\theta_n,\sin\theta_n\ (n=1..N_{sisi}),\ u_{10},\ v_{10},\ \eta\big]$$

Arah diubah ke komponen agar 359° dan 1° berdekatan. Camus 2013 [naskah] memakai Hs, Tm, θx, θy per node + W10x, W10y; η ditambahkan **[AI]**.
**Kode:** [P L262–273](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L262-L273).

<a id="mf-10"></a>
## MF-10 · Standardisasi dan PCA

$$Z_{tj}=\frac{X_{tj}-\mu_j}{\sigma_j},\qquad Z=U S V^\top,\qquad \rho_d=\frac{\sum_{i\le d}s_i^2}{\sum_i s_i^2},\qquad d=\min\{d:\rho_d\ge0{,}99\},\qquad P=Z\,V_{[:,1:d]}$$

**Derivasi (mengapa SVD = PCA).** Kovarians $\Sigma=\tfrac1N Z^\top Z=V\,\tfrac{S^2}{N}V^\top$. Jadi kolom V adalah vektor eigen kovarians
(EOF) dan $s_i^2/N$ adalah varians sepanjang PC ke-i. W05 membuktikan kesetaraan ini secara numerik.
**Sensitivitas.** Ambang 99 % dipilih Camus 2013 dari kurva galat rekonstruksi per variabel; kode memakai ambang varians langsung tanpa memeriksa
galat rekonstruksi tiap variabel (DR-21).
**Alternatif.** PCA tanpa standardisasi (didominasi variabel bersatuan besar); *kernel PCA*; *autoencoder* (Castro 2026 [abstrak]).
**Kode:** [H L38–50](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/hybrid.py#L38-L50). **Kalkulasi:** W05 ✓.

<a id="mf-11"></a>
## MF-11 · Normalisasi PC ke 0–1

$$\hat P_{tk}=\frac{P_{tk}-\min_t P_{tk}}{\max_t P_{tk}-\min_t P_{tk}}$$

**Konsekuensi.** Setiap PC direntang ke [0, 1] tanpa memandang variansnya, sehingga PC ke-14 (varians kecil) berbobot sama dengan PC1 dalam jarak
MDA dan RBF (T-07). Camus 2013 [naskah] menormalisasi 0–1 untuk RBF; untuk MDA tidak dinyatakan.
**Alternatif.** Jarak di ruang PC asli (berbobot varians); pembobotan per variabel (Camus 2011a [abstrak] membahas skala variabel).

<a id="mf-12"></a>
## MF-12 · Maximum dissimilarity (max-min)

$$i_1=\arg\max_t\max_n H_{s,n}(t),\qquad D_t\leftarrow\|\hat{\mathbf p}_t-\hat{\mathbf p}_{i_1}\|^2$$
$$i_{k+1}=\arg\max_t D_t,\qquad D_t\leftarrow\min\!\big(D_t,\|\hat{\mathbf p}_t-\hat{\mathbf p}_{i_{k+1}}\|^2\big)$$

**Teori.** Setiap langkah mengambil jam yang paling jauh dari semua kasus yang sudah dipilih (titik "paling gelap"), sehingga tepi dan ekstrem
ruang kondisi pasti terwakili. Biaya O(N·M·d) karena D_t diperbarui inkremental (Polinsky dkk. 1996 [dikutip]).
**Alternatif.** K-means (mewakili pusat distribusi, kurang ekstrem), SOM, *Latin hypercube*, pemilihan adaptif berbasis galat (Camus 2011a [abstrak]).
**Kode:** [H L54–66](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/hybrid.py#L54-L66). **Kalkulasi:** W06 ✓.

<a id="mf-13"></a>
## MF-13 · Kasus uji

$$\mathcal T=\{t\notin\mathrm{MDA}: H_s^{max}(t)\ge Q_{0{,}99}\},\qquad n_{top}=\min(|\mathcal T|,\lfloor K/5\rfloor)$$

K = 50 kasus uji acak (biji 42), n_top dari 𝒯 dan sisanya dari jam non-MDA lain. **[AI]**
**Kode:** [P L282–286](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L282-L286).

---

<a id="mf-14"></a>
## MF-14 · Syarat batas dan angin per kasus

$$H_{s,b}=\max(H_s,0{,}05),\quad T_{p,b}=\max\!\Big(\frac{T_{m-1,0}}{0{,}90},1{,}5\Big),\quad \sigma_\theta=25^\circ,\quad \theta_w=(270^\circ-\operatorname{atan2}(v,u))\bmod 360^\circ$$

θ_w adalah arah **datang** angin (konvensi nautika). **Kode:** [P L369–372](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L369-L372). **Kalkulasi:** W07 ✓.

<a id="mf-15"></a>
## MF-15 · Spektrum JONSWAP dan rasio T_{m−1,0}/T_p

$$E(f)=\alpha g^2(2\pi)^{-4}f^{-5}\exp\!\Big[-\tfrac54\big(\tfrac{f}{f_p}\big)^{-4}\Big]\gamma^{\exp\left[-\frac{(f-f_p)^2}{2\sigma^2f_p^2}\right]},\quad\sigma=\begin{cases}0{,}07&f\le f_p\\0{,}09&f>f_p\end{cases}$$

**Derivasi rasio.** Rasio T_{m−1,0}/T_p hanya bergantung pada bentuk spektrum (γ), bukan pada Hs atau Tp, karena E(f) bisa ditulis sebagai fungsi
f/f_p. Integrasi numerik (W08): γ = 1 → 0,857; **γ = 3,3 → 0,903**; γ = 7 → 0,931. Angka 0,90 di kode adalah turunan **[AI]** untuk γ = 3,3.
**Sensitivitas.** Untuk swell tua (γ ≈ 1) Tp batas diremehkan ±5 %; untuk laut bimodal satu angka Tp tidak bermakna.
**Alternatif.** Spektrum batas langsung dari reanalisis (Camus 2013 [naskah]); partisi swell/wind sea (HyWaves, BinWaves [abstrak]).

<a id="mf-16"></a>
## MF-16 · Keseimbangan aksi gelombang (SWAN, stasioner)

$$\frac{\partial(c_xN)}{\partial x}+\frac{\partial(c_yN)}{\partial y}+\frac{\partial(c_\sigma N)}{\partial\sigma}+\frac{\partial(c_\theta N)}{\partial\theta}=\frac{S_{in}+S_{wc}+S_{nl4}+S_{nl3}+S_{bfr}+S_{brk}}{\sigma},\qquad N=\frac{E(\sigma,\theta)}{\sigma}$$

| Suku | Formulasi di kode | Rujukan |
|---|---|---|
| S_in, S_wc | `GEN3 WESTHUYSEN` | van der Westhuysen dkk. 2007 [metadata] |
| S_nl4 | kuadruplet DIA (aktif karena ada angin) | SWAN |
| S_nl3 | `TRIAD` (LTA) | SWAN |
| S_bfr | `FRICTION JONSWAP 0.038` m²/s³ | Zijlema dkk. 2012 [metadata] |
| S_brk | `BREAKING CONSTANT 1.0 0.73` | Battjes & Janssen 1978 [metadata] |

**Asumsi stasioner.** Tidak ada ∂N/∂t; sah bila waktu tempuh grup melintasi domain jauh lebih kecil dari skala perubahan forcing (Camus 2013 [naskah]: ±50 km).
**Kode:** [S L136–189](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/swan_io.py#L136-L189).

---

<a id="mf-17"></a>
## MF-17 · Interpolasi RBF Gaussian dengan suku linear

$$\hat f(\mathbf x)=b_0+\sum_{l=1}^{d}b_lx_l+\sum_{j=1}^{M}a_j\exp\!\Big(-\frac{\|\mathbf x-\mathbf C_j\|^2}{2c^2}\Big)$$
$$\begin{bmatrix}\Phi&P\\P^\top&0\end{bmatrix}\begin{bmatrix}\mathbf a\\\mathbf b\end{bmatrix}=\begin{bmatrix}\mathbf F\\\mathbf 0\end{bmatrix},\qquad\Phi_{ij}=\exp\!\Big(-\frac{\|\mathbf C_i-\mathbf C_j\|^2}{2c^2}\Big),\quad P=[\mathbf 1,\ C]$$

**Teori.** Jawaban di kondisi baru = bidang miring (tren) + jumlah gundukan Gaussian berpusat di setiap kasus. Syarat $P^\top\mathbf a=0$ membuat sistem
(M + d + 1)² persegi dan solusinya unik (bila tidak singular).
**Sensitivitas c.** c kecil: gundukan sempit, kurva bergerigi dan kembali ke bidang miring di antara kasus. c besar: Φ hampir singular → koefisien meledak
(kode menolak bila max|A⁻¹| > 10¹²).
**Alternatif.** *Gaussian process* (memberi varians prediksi, Malde 2016/2018 [abstrak]); jaringan saraf (Echevarría 2025 [abstrak] membandingkan RBF vs DNN);
*inverse distance weighting* (lebih sederhana, kurang halus).
**Rujukan:** Camus 2013 pers. (4)–(6) [naskah]. **Kode:** [H L93–100](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/hybrid.py#L93-L100). **Kalkulasi:** W09 ✓.

<a id="mf-18"></a>
## MF-18 · Pemilihan parameter bentuk dengan galat leave-one-out (Rippa)

$$e_k=\frac{\big(A^{-1}[\mathbf F;\mathbf 0]\big)_k}{(A^{-1})_{kk}},\qquad E(c)=\sqrt{\tfrac1M\sum_k e_k^2},\qquad c^*=\arg\min_{c\in\mathcal C}E(c),\quad \mathcal C=c_0\cdot10^{\{-0{,}5,\dots,1{,}3\}}$$

c₀ = median jarak tetangga terdekat antar kasus; 28 kandidat log-spasi; dipilih terpisah untuk tiap keluaran (Hs, Tp, cos, sin).
**Verifikasi.** W10 membuktikan secara numerik bahwa rumus ini memberi galat yang **sama persis** dengan membangun ulang RBF tanpa kasus k, juga untuk sistem yang
diperbesar dengan suku linear. Grid kandidat dan ambang singular: **[AI]**.
**Kode:** [H L103–134](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/hybrid.py#L103-L134). **Kalkulasi:** W10 ✓.

<a id="mf-19"></a>
## MF-19 · Pasca-proses

$$H_s=\max(\hat f_H,0),\quad T_p=\max(\hat f_T,1),\quad \theta=\big(\operatorname{atan2}(\hat f_{\sin},\hat f_{\cos})+360^\circ\big)\bmod360^\circ$$

Kasus dengan Hs < 0,01 m atau Tp kosong diisi median Tp/arah kasus lain sebelum fitting **[AI]**.
**Kode:** [P L444–463](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L444-L463). **Kalkulasi:** W11 ✓.

<a id="mf-20"></a>
## MF-20 · Peta 2D: c bersama dan koefisien transfer

$$\bar c=\operatorname{median}\{c^*_{H_s}(\text{sel}_i)\}_{i\in120\ \text{sel acak}},\qquad H_s(\text{sel},t)=\sum_j a_{\text{sel},j}\,\phi(\|\hat{\mathbf p}_t-\mathbf C_j\|)+b_{\text{sel},0}+\sum_l b_{\text{sel},l}\hat p_{tl}$$

Satu faktorisasi A(c̄) untuk semua sel × 4 variabel **[AI]**. **Konsekuensi:** di lokasi yang sama, deret dari RBF titik (c per variabel) dan dari koefisien
transfer peta (c̄) bisa berbeda (T-04).
**Kode:** [P L537–553](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L537-L553).

<a id="mf-21"></a>
## MF-21 · Statistik streaming

$$\overline{H_s}=\tfrac1N\sum_tH_s,\qquad P(H_s>h)=\tfrac{\#\{H_s>h\}}{N},\qquad Q(p)=\big(k^*+\tfrac12\big)\Delta,\ k^*=\min\{k:\mathrm{CDF}_k\ge p\},\ \Delta=0{,}02\ \text{m},\ 250\ \text{kelas}$$
$$\bar\theta=\operatorname{atan2}\Big(\sum_tH_s\hat s_t,\ \sum_tH_s\hat c_t\Big)$$

**Batasan.** Hs ≥ 4,98 m masuk kelas terakhir → kuantil atas terpotong (W12). **Alternatif:** algoritma P² (Jain & Chlamtac 1985 [metadata]) atau histogram rentang dinamis.
**Kode:** [P L556–603](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L556-L603). **Kalkulasi:** W12.

---

<a id="mf-22"></a>
## MF-22 · Metrik validasi

$$\text{bias}=\overline{m-o},\quad \text{RMSE}=\sqrt{\overline{(m-o)^2}},\quad r=\frac{\operatorname{cov}(m,o)}{\sigma_m\sigma_o},\quad d_W=1-\frac{\sum(m-o)^2}{\sum(|m-\bar o|+|o-\bar o|)^2},\quad \text{slope}_0=\frac{\sum om}{\sum o^2}$$

**Dua definisi scatter index di kode (T-03):** validasi silang memakai $SI=\text{RMSE}/\bar o$
([P L479](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/pipeline.py#L479)); valstats memakai
$SI=\operatorname{sd}(m-o)/\bar o$ ([V L31](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/valstats.py#L31)).
Keduanya dipakai di literatur, tetapi angkanya tidak bisa dibandingkan (W14).
**Rujukan:** Willmott 1981 [metadata]. **Kalkulasi:** W13 ✓, W14.

<a id="mf-23"></a>
## MF-23 · Ukuran sampel efektif dan uji

$$n_{eff}=n\frac{1-\rho_1}{1+\rho_1},\qquad t=\frac{\overline{m-o}}{\operatorname{sd}(m-o)/\sqrt{n_{eff}}}$$

ρ₁ = autokorelasi lag-1 galat (dipotong 0–0,99). Ditambah uji KS dua sampel dan bootstrap 1000 kali. Bootstrap dipanggil dengan panjang blok 1 (iid),
walau docstring menyebut bootstrap blok (T-10).
**Kode:** [V L39–93](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/valstats.py#L39-L93). **Kalkulasi:** W15 ✓.

<a id="mf-24"></a>
## MF-24 · Segmen validasi satelit

Titik altimeter ≥ 5 km dari pantai dipasangkan ke sel basah terdekat (≤ 1,5 km) dan jam terdekat; Hs model dihitung dari koefisien transfer; per lintasan,
setiap 5 titik berurutan dirata-ratakan menjadi satu segmen (±35 km).
**Status rujukan:** docstring menyebut "standar Campos/Lodise", tetapi kedua naskah [naskah] **tidak** memuat segmen 5 titik → **[AI]** (T-02, DR-41).
**Kode:** [A L73–92](https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/altval.py#L73-L92).
