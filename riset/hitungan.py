"""Tab "Calculation" — setiap metode hitung yang dipakai riset, dengan alasan, rumus, dan contoh hitungan NYATA dari data kita.

Jalankan dari akar repo:  python riset/hitungan.py   → src/calc_section.html + CALCULATION.md
Butuh cache dari riset/buoy.py, riset/representatif.py, riset/uji_kalibrasi.py (ERA5, buoy, IMOS) dan paket swan_hybrid v0.1.

Struktur: BAB → metode → turunan (pohon ENTRI). Setiap entri: kenapa dipakai, rumus, variabel, contoh langkah demi langkah dari data
asli, hasil untuk seluruh data, batasan, dan tempat dipakai. Angka "seluruh data" dihitung ulang di sini lalu DICOCOKKAN dengan
riset/uji_kalibrasi_A.json (assert), sehingga halaman tidak bisa berbeda dari laporan uji.
Tambah metode baru: tambahkan entri di fungsi bangun() — sebelum metode dipakai di analisis, bukan sesudahnya.
"""
import json
import sys
from html import escape as e
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buoy  # noqa: E402
import peta  # noqa: E402
import uji_kalibrasi as uk  # noqa: E402
from swan_hybrid import calib  # noqa: E402  (path diatur uji_kalibrasi)

R, ROOT = peta.R, peta.ROOT
PKG = "https://github.com/ksatriadipo/hybrid-wave/blob/v0.1-exploratory-prototype/swan_hybrid/"
REPO = "https://github.com/ksatriadipo/konfersi-hybrid-wave/blob/main/"


# ---------------------------------------------------------------- format angka (koma desimal Indonesia)
def f(x, nd=3):
    s = f"{x:,.{nd}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return s.replace("-", "−")


def fl(x, nd=3):  # untuk LaTeX
    return f(x, nd).replace(",", "{,}").replace("−", "-")


def tabel(head, rows, cls="ct"):
    h = "".join(f"<th>{x}</th>" for x in head)
    b = "".join("<tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in rows)
    return f'<div class="ctw"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def link(label, href):
    ext = href.startswith("http")
    return f'<a href="{e(href)}"{" target=_blank rel=noopener" if ext else ""}>{e(label)}</a>'


# ---------------------------------------------------------------- data
def muat():
    df = uk.era5()
    prm, info = uk.kalibrasi(df)
    bb = buoy.baca("2200185")
    ok = np.isfinite(bb["hs"]) & np.isin(bb["qc"], [1, 2])
    sb = pd.Series(bb["hs"][ok], index=pd.to_datetime(bb["t"][ok]).round("h")).groupby(level=0).first()
    j = sb.index.intersection(df.index)
    o, m, d = sb[j].values, df.loc[j, "hs"].values, df.loc[j, "dir"].values
    mc = calib.apply(m, prm, d)
    rep = json.loads((R / "uji_kalibrasi_A.json").read_text(encoding="utf-8"))
    h0 = next(h for h in rep["hasil"] if h["kode"] == "2200185")
    # pagar konsistensi: angka halaman = angka laporan uji
    assert len(o) == h0["asli"]["n"] and abs((m - o).mean() - h0["asli"]["bias"]) < 5e-4 and abs((mc - o).mean() - h0["terkalibrasi"]["bias"]) < 5e-4
    col = pd.read_csv(R / "kolokasi_titik_incheon.csv", parse_dates=["time"])
    lint = pd.read_csv(R / "contoh_lintasan_incheon.csv", parse_dates=["time"])
    inv = {b["kode"]: b for b in json.loads((R / "buoy_inventaris.json").read_text(encoding="utf-8"))}
    repr_ = {r["kode"]: r for r in json.loads((R / "representatif.json").read_text(encoding="utf-8"))}
    return dict(df=df, prm=prm, info=info, j=j, o=o, m=m, d=d, mc=mc, rep=rep, col=col, lint=lint, inv=inv, repr=repr_, bb=bb)


# ---------------------------------------------------------------- entri
def bangun(D):
    o, m, mc, j, df = D["o"], D["m"], D["mc"], D["j"], D["df"]
    # sampel badai: 6 jam di sekitar Hs buoy tertinggi 26–28 Nov 2024
    w = (j >= "2024-11-26") & (j < "2024-11-29")
    k0 = np.where(w)[0][np.argmax(o[w])]
    S = slice(k0 - 3, k0 + 3)
    so, sm, sc, st = o[S], m[S], mc[S], j[S]
    E = []

    def ent(**kw):
        kw.setdefault("anak", [])
        return kw

    # ============================================================ BAB 1 — data & kontrol mutu
    inv = D["inv"]["2200185"]
    fl_ = inv["flag"]
    tot = sum(fl_.values())
    qc = ent(id="qc", judul="Quality flag (QC)", en="quality flag, quality control",
             kenapa="Setiap angka dari buoy membawa label mutu dari penyedia data (CMEMS). Tanpa saringan ini, angka rusak (sensor macet, transmisi "
                    "gagal) ikut masuk ke validasi. Kita memakai flag 1 (<i>good</i>) dan 2 (<i>probably good</i>), sama dengan saringan data altimeter IMOS "
                    "yang dipakai Lodise dkk. (2024).",
             rumus=[r"\text{dipakai} \iff \text{QC} \in \{1, 2\}"],
             var=[("QC", "kode mutu: 1 good, 2 probably good, 3 probably bad, 4 bad, 9 missing", "—")],
             contoh="Buoy Incheon (2200185), seluruh rekaman:" + tabel(["Flag", "Jumlah jam", "Porsi"],
                    [[e(k), f(v, 0), f(100 * v / tot, 2) + " %"] for k, v in fl_.items()]) +
                    f"<p>Yang dipakai: {f(fl_.get('good', 0) + fl_.get('probably good', 0), 0)} jam; dibuang {f(fl_.get('bad', 0), 0)} jam.</p>",
             batas="QC penyedia data <b>bukan jaminan</b>: di buoy lain ada Hs 15,0 m dan 17,8 m yang lolos flag <i>good</i> (lihat Deteksi spike).",
             dipakai=[("F1b-01 kelengkapan", "#penelitian"), ("riset/buoy.py", REPO + "riset/buoy.py")])

    jam_kal = (pd.Timestamp(inv["selesai"]) - pd.Timestamp(inv["mulai"])) / pd.Timedelta(hours=1) + 24
    leng = ent(id="kelengkapan", judul="Kelengkapan data", en="data completeness, data gap",
               kenapa="Validasi hanya adil bila data cukup tersebar sepanjang waktu. Kelengkapan menunjukkan berapa porsi jam yang benar-benar terukur, "
                      "dan celah terpanjang menunjukkan periode yang hilang (misalnya satu musim badai).",
               rumus=[r"K = \frac{N_\text{jam valid}}{N_\text{jam kalender}}"],
               var=[("N_jam valid", "jumlah jam unik dengan Hs valid (QC 1–2)", "jam"), ("N_jam kalender", "jumlah jam dari rekaman pertama sampai terakhir", "jam")],
               contoh=f"<p>Incheon: rekaman {inv['mulai']} s.d. {inv['selesai']} ≈ {f(jam_kal, 0)} jam kalender; jam valid = {f(inv['n_hs_valid'], 0)}.</p>"
                      rf"$$K = \frac{{{fl(inv['n_hs_valid'], 0)}}}{{{fl(jam_kal, 0)}}} = {fl(inv['n_hs_valid'] / jam_kal)}$$"
                      f"<p>Celah terpanjang: {f(inv['celah_terpanjang_hari'], 1)} hari, mulai {inv['celah_mulai']}.</p>",
               penuh=f"Kode menghitung K = {f(inv['kelengkapan'])} (jam kalender dihitung dari jam valid pertama sampai terakhir).",
               batas="K tinggi belum berarti representatif: periode yang lengkap bisa saja periode yang tenang (lihat Representativitas).",
               dipakai=[("F1b-01", "#penelitian"), ("riset/buoy.py", REPO + "riset/buoy.py")])

    # spike nyata di 2200102
    b2 = buoy.baca("2200102")
    t2 = pd.to_datetime(b2["t"]); i2 = int(np.where(t2 == pd.Timestamp("2011-12-20 23:00"))[0][0])
    win = [(t2[i], b2["hs"][i], b2["qc"][i]) for i in range(i2 - 3, i2 + 4)]
    tet = [h for k, (_, h, _q) in enumerate(win) if k != 3 and np.isfinite(h)]
    med = float(np.median(tet))
    s1 = ent(id="spike-median", judul="S1 · Median-absolut > 3 m", en="median filter, absolute threshold",
              kenapa="Gelombang tidak bisa melonjak dari 0,2 m ke 15 m lalu kembali dalam satu jam. Lonjakan satu titik seperti itu hampir pasti galat "
                     "sensor/transmisi. Bila ikut dihitung, satu spike bisa merusak P99 dan bias kelas Hs besar.",
              rumus=[r"\text{spike}_i \iff \left| H_i - \operatorname{median}(H_{i-3},\dots,H_{i+3}) \right| > 3\ \text{m}"],
              var=[("H_i", "Hs buoy pada jam i", "m"), ("median", "nilai tengah tetangga ±3 jam (tanpa jam i)", "m")],
              contoh="Buoy Chilbaldo (2200102), 20–21 Des 2011:" + tabel(["Waktu", "Hs (m)", "QC"],
                     [[str(t)[:16], f(h, 1) if np.isfinite(h) else "—", int(q) if np.isfinite(q) else "—"] for t, h, q in win]) +
                     rf"$$\operatorname{{median}} = {fl(med, 2)}\ \text{{m}},\quad |{fl(win[3][1], 1)} - {fl(med, 2)}| = {fl(abs(win[3][1] - med), 2)} > 3\ \text{{m}} \Rightarrow \text{{spike}}$$"
                     f"<p>Titik ini ber-QC {int(win[3][2])} (<i>good</i>) di CMEMS, jadi QC saja tidak menangkapnya.</p>",
              batas="Aturan ini hanya bisa menilai titik yang punya tetangga. Spike yang terisolasi (mis. 17,8 m di KOB163, tetangganya kosong) lolos. "
                    "Ambang 3 m adalah usulan AI dan <b>belum diputuskan PI</b> (DR-49), jadi saat ini spike hanya dihitung, tidak dibuang.",
              dipakai=[("F1b-03", "#penelitian"), ("riset/validasi_era5.py", REPO + "riset/validasi_era5.py"), ("DR-49", "#dr=DR-49")])

    # kandidat saringan lain (DR-49), contoh nyata dari riset/spike.py
    import spike as SP
    dA, fA, xA = {}, {}, {}
    for kode in ("2200101", "2200303", "2200307"):
        dA[kode], _ = SP.baca(kode)
        fA[kode], xA[kode] = SP.tandai(dA[kode])
    sj = json.loads((R / "spike_A.json").read_text(encoding="utf-8"))["hasil"]
    hit = lambda key: ", ".join(f"{r['nama']} {r[key]}" for r in sj)  # noqa: E731

    d1, x1 = dA["2200101"], xA["2200101"]
    i = int(np.where(d1.index == pd.Timestamp("2023-10-21 07:00"))[0][0])
    thr = max(3 * 1.4826 * x1["mad6"][i], 0.5)
    s2 = ent(id="spike-hampel", judul="S2 · Hampel (median ± 3 MAD)", en="Hampel filter, median absolute deviation",
             kenapa="Versi yang menyesuaikan diri dengan variasi lokal: ambang bukan angka tetap, tetapi kelipatan sebaran tetangga (MAD). "
                    "Populer untuk deret waktu karena tidak terpengaruh nilai ekstrem.",
             rumus=[r"\text{MAD} = \operatorname{median}\big|H_j - \operatorname{median}(H)\big|,\quad j \in \pm 6\ \text{jam}",
                    r"\text{spike}_i \iff |H_i - \operatorname{median}| > \max\big(3 \times 1{,}4826 \times \text{MAD},\ 0{,}5\ \text{m}\big)"],
             var=[("MAD", "simpangan absolut median tetangga", "m"), ("1,4826", "pengali agar MAD setara simpangan baku untuk data normal", "—")],
             contoh=f"<p>Deokjeokdo, {str(d1.index[i])[:16]}: Hs ±3 jam = {', '.join(f(v, 1) for v in d1.hs.iloc[i - 3:i + 4])} m; Hmax = {f(d1.hmax.iloc[i], 1)} m.</p>"
                    rf"$$\text{{median}}_{{\pm 6}} = {fl(x1['med6'][i], 2)},\ \text{{MAD}} = {fl(x1['mad6'][i], 2)},\ \text{{ambang}} = {fl(thr, 2)}\ \text{{m}},\quad "
                    rf"|{fl(d1.hs.iloc[i], 1)} - {fl(x1['med6'][i], 2)}| = {fl(abs(d1.hs.iloc[i] - x1['med6'][i]), 2)} > {fl(thr, 2)} \Rightarrow \text{{ditandai}}$$"
                    f"<p>Padahal naik-turunnya mulus dan Hmax/Hs = {f(d1.hmax.iloc[i] / d1.hs.iloc[i], 2)} wajar: ini <b>puncak asli</b>, bukan spike.</p>",
             penuh=f"Jumlah ditandai di domain A: {hit('S2')}.",
             batas="Hs buoy dibulatkan ke 0,1 m, sehingga MAD sering 0–0,1 m dan perubahan wajar pun dianggap menyimpang. Saringan ini cenderung "
                   "<b>membuang puncak asli</b>, sehingga ekstrem tampak lebih kecil. Tidak disarankan.",
             dipakai=[("riset/spike.py", REPO + "riset/spike.py"), ("DR-49", "#dr=DR-49")])

    d3 = dA["2200303"]
    i3 = int(np.where(fA["2200303"]["S3"])[0][0])
    s3 = ent(id="spike-hmax", judul="S3 · Konsistensi Hmax dan Hs", en="Hmax/Hs ratio, Rayleigh distribution",
             kenapa="Buoy juga mencatat gelombang tunggal tertinggi (Hmax). Menurut teori Rayleigh (Longuet-Higgins 1952), dalam rekaman ±200 gelombang "
                    "Hmax ≈ 1,6 × Hs. Jadi Hmax lebih kecil dari Hs mustahil, dan rasio yang terlalu besar mencurigakan. Ini cek fisik yang memakai data buoy sendiri.",
             rumus=[r"\frac{H_\text{max}}{H_s} \approx \sqrt{\frac{\ln N}{2}},\qquad N = 200 \Rightarrow \sqrt{\frac{5{,}30}{2}} = 1{,}63",
                    r"\text{ditandai} \iff H_\text{max} < H_s"],
             var=[("N", "jumlah gelombang dalam satu rekaman (±20 menit / ±6 s)", "—"), ("Hmax", "gelombang tunggal tertinggi (VZMX)", "m")],
             contoh=f"<p>Median rasio Hmax/Hs di domain A = 1,50–1,54, dekat teori 1,63. Titik yang ditandai, Pungdo {str(d3.index[i3])[:16]}: "
                    f"Hs = {f(d3.hs.iloc[i3], 1)} m, Hmax = {f(d3.hmax.iloc[i3], 1)} m.</p>",
             penuh=f"Jumlah ditandai: {hit('S3')}. Semuanya di laut tenang (Hs 0,2–0,4 m).",
             batas="Pada gelombang kecil, pembulatan 0,1 m bisa membuat Hmax < Hs tanpa ada kerusakan. Cek ini benar secara fisika, tetapi dampaknya kecil.",
             dipakai=[("riset/spike.py", REPO + "riset/spike.py")])

    d7 = dA["2200307"]
    i7 = int(np.where(d7.index == pd.Timestamp("2026-10-18 16:00"))[0][0])
    s7 = fA["2200307"]["S4"]
    s4 = ent(id="spike-tp", judul="S4 · Tp di kelas frekuensi terendah", en="low-frequency noise, spectral peak period",
             kenapa="Tp buoy dihitung dari frekuensi puncak spektrum, yang terbagi dalam kelas-kelas (0,035; 0,040; 0,045 Hz; …). Bila puncak jatuh di kelas "
                    "paling rendah (Tp 20–28,6 s), yang terukur biasanya derau sensor frekuensi rendah, bukan gelombang, karena Laut Kuning yang dangkal dan "
                    "semi-tertutup tidak menghasilkan periode setinggi itu. Energi derau itu juga ikut menaikkan Hs.",
             rumus=[r"T_p = \frac{1}{f_p},\qquad f_p \le 0{,}05\ \text{Hz} \iff T_p \ge 20\ \text{s}",
                    r"H_s = 4\sqrt{m_0} = 4\sqrt{\int E(f)\,df}\quad(\text{derau di } f \text{ rendah ikut menambah } m_0)"],
             var=[("f_p", "frekuensi puncak spektrum", "Hz"), ("m_0", "momen ke-0 spektrum (luas di bawah kurva energi)", "m²")],
             contoh=f"<p>KOB163, {str(d7.index[i7])[:16]}: Hs = {f(d7.hs.iloc[i7], 1)} m, Tp = {f(d7.tp.iloc[i7], 1)} s → f_p = 1/{f(d7.tp.iloc[i7], 1)} = "
                    f"{f(1 / d7.tp.iloc[i7], 3)} Hz (kelas terendah). Di KOB163 ada {int(s7.sum())} jam seperti ini, seluruhnya Juli–Oktober 2026; "
                    f"pada jam ber-Tp normal, Hs tertinggi KOB163 hanya {f(d7.hs[np.isfinite(d7.tp) & ~s7].max(), 1)} m.</p>",
             penuh=f"Jumlah ditandai: {hit('S4')}. Di Pungdo semuanya pada laut sangat tenang (Hs 0,1–0,2 m): di situ yang rusak Tp-nya, bukan Hs-nya.",
             batas="Tp baru tersedia sejak 20 Nov 2025, jadi cek ini tidak bisa dipakai untuk data sebelumnya. Ambang 20 s adalah usulan AI untuk Laut Kuning; "
                   "perairan yang menerima swell samudra butuh ambang lain.",
             dipakai=[("riset/spike.py", REPO + "riset/spike.py"), ("F1b-05", "#penelitian"), ("DR-49", "#dr=DR-49")])

    s5 = ent(id="spike-isolasi", judul="S5 · Titik terisolasi", en="isolated record, unverifiable data point",
             kenapa="Titik tanpa data lain dalam ±3 jam tidak bisa dicek dengan cara S1 atau S2. Menghitungnya menunjukkan seberapa besar bagian data yang tidak terverifikasi.",
             rumus=[r"\text{terisolasi}_i \iff \#\{j \ne i : |t_j - t_i| \le 3\ \text{jam}\} = 0"],
             var=[("t_i", "waktu catatan i", "jam")],
             contoh="<p>KOB163 2026-08-08 16:00: Hs 7,2 m tanpa satu pun data dalam ±3 jam (dan Tp 22,2 s). KOB163 2026-10-18 16:00: Hs 17,8 m, juga terisolasi.</p>",
             penuh=f"Jumlah: {hit('S5')}.",
             batas="Terisolasi bukan bukti salah. Membuang semua titik terisolasi juga membuang data sah yang kebetulan sendirian.",
             dipakai=[("riset/spike.py", REPO + "riset/spike.py")])
    spk = ent(id="spike", judul="Deteksi spike & cek kewajaran", en="despiking, plausibility checks",
              kenapa="QC penyedia data tidak menangkap semua kesalahan (Hs 15,0 m dan 17,8 m lolos flag <i>good</i>). Ada dua jenis cek: statistik "
                     "(membandingkan dengan tetangga: S1, S2, S5) dan fisik (memakai variabel buoy lain: S3, S4). Saringan dipilih dari kewajaran data, "
                     "<b>bukan</b> dari efeknya pada skor validasi, dan ERA5 tidak dipakai untuk menyaring buoy (agar tidak melingkar). "
                     "<b>Dipakai (DR-49, disetujui PI 2026-12-09): S1 + S4.</b> S1 termasuk keluarga <i>spike test</i> berbasis tetangga (median "
                     "bergerak), S4 termasuk <i>plausibility/range test</i> fisik. Kedua kategori ini ada di manual QC gelombang U.S. IOOS QARTOD (2015), "
                     "tetapi ambang 3 m, ±3 jam, dan 20 s adalah usulan AI untuk Laut Kuning, bukan dari manual itu (isinya belum dibaca).",
              batas="Saringan yang terlalu agresif membuang puncak asli, sehingga ekstrem tampak lebih kecil. Saringan yang terlalu longgar membiarkan "
                    "spike merusak P99. Dua badai asli (Incheon Nov 2023, KOB163 Jan 2026) dipakai sebagai cek: tidak ada kandidat yang membuangnya.",
              dipakai=[("F1b-05", "#penelitian"), ("DR-49", "#dr=DR-49")],
              anak=[s1, s2, s3, s4, s5])

    # kolokasi jam
    raw_t = pd.to_datetime(D["bb"]["t"])
    near = raw_t[(raw_t >= st[0] - pd.Timedelta(hours=1)) & (raw_t <= st[2])][:4]
    kol_jam = ent(id="kolokasi-jam", judul="Pasangan per jam (buoy–ERA5)", en="hourly matching, collocation in time",
                  kenapa="ERA5 memberi nilai tepat pada jam bulat (00:00, 01:00, …). Buoy bisa mencatat pada menit lain. Agar yang dibandingkan adalah "
                         "kondisi yang sama, setiap catatan buoy dibulatkan ke jam terdekat, lalu dipasangkan dengan ERA5 pada jam itu.",
                  rumus=[r"t^* = \operatorname{round}_{\text{jam}}(t_\text{buoy}),\qquad (o, m) = \big(H_\text{buoy}(t^*),\ H_\text{ERA5}(t^*)\big)"],
                  var=[("t*", "jam bulat terdekat (toleransi ±30 menit)", "—"), ("o, m", "pengamatan (buoy) dan model (ERA5)", "m")],
                  contoh="Waktu catatan buoy Incheon dan jam pasangannya:" + tabel(["Catatan buoy", "Dibulatkan ke"],
                         [[str(t)[:19], str(t.round("h"))[:16]] for t in near]),
                  penuh=f"Seluruh periode: {f(len(o), 0)} pasangan jam di Incheon.",
                  batas="Titik ERA5 berjarak ±12 km dari buoy dan mewakili rata-rata sel ±50 km. Jadi selisih bukan hanya galat model, tetapi juga "
                        "<i>representativeness error</i> (satu titik vs satu sel).",
                  dipakai=[("F1b-03, F1b-04", "#penelitian"), ("riset/validasi_era5.py", REPO + "riset/validasi_era5.py")])

    L = D["lint"]
    ws = float((L.w * L.swh_adjusted).sum() / L.w.sum())
    tl = L.time.mean().round("h")
    era_t = float(df.hs.get(tl, np.nan))
    buoy_t = float(pd.Series(D["o"], index=j).get(tl, np.nan))
    tampil = pd.concat([L.head(3), L.tail(3)])
    kol_sat = ent(id="kolokasi-satelit", judul="Kolokasi satelit–ERA5", en="altimeter collocation, inverse-distance weighting",
                  kenapa="Satelit altimeter melintas sekali-sekali dan mengukur sepanjang garis lintasan, bukan di titik ERA5. Agar bisa dibandingkan, "
                         "titik-titik satelit dalam radius R dari titik ERA5 pada satu lintasan dirata-ratakan menjadi satu nilai, dengan bobot lebih besar "
                         "untuk titik yang lebih dekat. Ini sumber data kalibrasi.",
                  rumus=[r"d_i = 111{,}32\sqrt{\big((\lambda_i-\lambda_0)\cos\varphi_0\big)^2 + (\varphi_i-\varphi_0)^2}",
                         r"w_i = \max\!\Big(1 - \frac{d_i}{R},\ 10^{-3}\Big),\qquad \bar H_\text{sat} = \frac{\sum_i w_i H_i}{\sum_i w_i}"],
                  var=[("d_i", "jarak titik satelit ke titik ERA5", "km"), ("R", "radius kolokasi (50 km untuk Hs)", "km"),
                       ("w_i", "bobot linear jarak", "—"), ("H_i", "Hs satelit terkalibrasi (SWH_KU_CAL) titik i", "m")],
                  contoh=f"<p>Lintasan {L.satellite.iloc[0]} {str(L.time.iloc[0])[:16]} UTC (saat badai), {len(L)} titik 1 Hz dalam 50 km dari titik ERA5 (125,5°BT; 37,0°LU). "
                         "Tiga titik pertama dan tiga terakhir:</p>" +
                         tabel(["Waktu", "d (km)", "w", "Hs satelit (m)"], [[str(r.time)[11:19], f(r.d_km, 1), f(r.w), f(r.swh_adjusted)] for r in tampil.itertuples()]) +
                         rf"$$\bar H_\text{{sat}} = \frac{{\sum w_i H_i}}{{\sum w_i}} = \frac{{{fl((L.w * L.swh_adjusted).sum())}}}{{{fl(L.w.sum())}}} = {fl(ws)}\ \text{{m}}$$"
                         f"<p>Pada jam yang sama ({str(tl)[:16]}): ERA5 = {f(era_t)} m, buoy Incheon = {f(buoy_t) if np.isfinite(buoy_t) else '—'} m. "
                         "Satelit dan buoy sama-sama jauh di atas ERA5. Itulah alasan kalibrasi.</p>",
                  penuh=f"Kalibrasi titik Incheon: {f(D['info']['n_lintasan'], 0)} lintasan dari {len(D['info']['misi'])} misi (1995–2024), syarat ≥ {D['info']['syarat_pantai_km']} km dari pantai.",
                  batas="Bobot linear dan R = 50 km adalah pilihan AI (DR-12). Campos dkk. (2022) memakai 25 km dan bobot Gaussian. Satelit mengukur garis, ERA5 "
                        "mewakili sel, buoy mengukur titik: ketiganya tidak identik.",
                  dipakai=[("calib.collocate_point", PKG + "calib.py#L26-L51"), ("MF-5", "#doc=MATHEMATICAL_FOUNDATION&mf-5"), ("DR-12", "#dr=DR-12")])

    # interpolasi waktu WAVERYS (3-jam → per jam), contoh nyata dari cache riset/waverys.py
    with xr.open_dataset(R / "cache" / "waverys" / "waverys_125.500_37.000.nc") as wd:
        wv = wd.VHM0.sel(longitude=125.4, latitude=37.0, method="nearest").to_series()
    wv.index = pd.to_datetime(wv.index)
    t3 = wv["2024-11-27 06:00":"2024-11-27 12:00"]
    jam = pd.date_range(t3.index[0], t3.index[-1], freq="h")
    wi = t3.reindex(t3.index.union(jam)).interpolate("time").reindex(jam)
    a3, b3 = float(t3.iloc[1]), float(t3.iloc[2])
    kol_int = ent(id="interpolasi-waktu", judul="Interpolasi waktu (3-jam → per jam)", en="linear temporal interpolation",
                  kenapa="WAVERYS tersedia tiap 3 jam, sedangkan buoy dan ERA5 per jam. Agar ketiga produk dibandingkan pada jam yang sama "
                         "(dan pasangan satelit ±0,5 jam tidak terbuang dua pertiganya), nilai di antara dua waktu WAVERYS diisi dengan garis lurus.",
                  rumus=[r"H(t) = H(t_0) + \frac{t - t_0}{t_1 - t_0}\,\big(H(t_1) - H(t_0)\big),\qquad t_0 \le t \le t_1"],
                  var=[("t_0, t_1", "dua waktu WAVERYS berurutan (selisih 3 jam)", "jam"), ("H(t)", "Hs hasil interpolasi pada jam t", "m")],
                  contoh=f"<p>WAVERYS sel 125,4°BT 37,0°LU, badai 27 Nov 2024. Nilai asli tiap 3 jam dan hasil per jam:</p>" +
                         tabel(["Jam (UTC)", "WAVERYS asli (m)", "Per jam (m)"],
                               [[str(x)[11:16], f(t3[x], 3) if x in t3.index else "—", f(wi[x], 3)] for x in jam]) +
                         rf"$$H(10{{:}}00) = {fl(a3)} + \tfrac{{1}}{{3}}\,({fl(b3)} - {fl(a3)}) = {fl(a3 + (b3 - a3) / 3)}\ \text{{m}}$$",
                  batas="Garis lurus menghaluskan puncak yang jatuh di antara dua waktu model: P99 WAVERYS bisa sedikit lebih rendah dari aslinya. "
                        "Efek ini kecil dibanding selisih WAVERYS–buoy (±30 %), tetapi tetap dicatat.",
                  dipakai=[("riset/waverys.py", REPO + "riset/waverys.py"), ("F1b-06", "#penelitian")])

    # penyetaraan tinggi angin (profil log), contoh nyata buoy Incheon saat badai
    import angin as AG
    wb, _ = AG.buoy_angin("2200185")
    t_ang = pd.Timestamp("2024-11-27 10:00")
    uz = float(wb.get(t_ang, np.nan))
    aj = json.loads((R / "angin_A.json").read_text(encoding="utf-8"))
    hb = next(x for x in aj["buoy"] if x["kode"] == "2200185")["hasil"]
    ang = ent(id="angin-tinggi", judul="Penyetaraan tinggi angin (profil log)", en="wind height adjustment, logarithmic wind profile",
              kenapa="Angin melemah mendekati permukaan laut karena gesekan. ERA5 dan produk satelit memberi angin di 10 m, sedangkan anemometer buoy "
                     "terpasang lebih rendah. Tanpa penyetaraan, produk akan tampak terlalu tinggi padahal yang beda hanya ketinggiannya.",
              rumus=[r"U(z) = \frac{u_*}{\kappa}\ln\frac{z}{z_0}\quad\Rightarrow\quad U_{10} = U_z\,\frac{\ln(10/z_0)}{\ln(z/z_0)}"],
              var=[("z", "tinggi anemometer (tidak tercatat di berkas CMEMS; diasumsikan 4 m)", "m"), ("z_0", "kekasaran permukaan laut, 0,0002", "m"),
                   ("u_*, κ", "kecepatan gesek dan konstanta von Kármán (saling meniadakan dalam rasio)", "m/s, —")],
              contoh=rf"$$\frac{{\ln(10/0{{,}}0002)}}{{\ln(4/0{{,}}0002)}} = \frac{{{fl(np.log(10 / 0.0002))}}}{{{fl(np.log(4 / 0.0002))}}} = {fl(AG.faktor(4.0), 4)}$$"
                     f"<p>Buoy Incheon, {str(t_ang)[:16]} UTC (badai): U pada 4 m = {f(uz, 1)} m/s → U10 = {f(uz, 1)} × {f(AG.faktor(4.0), 4)} = "
                     f"{f(uz * AG.faktor(4.0), 2)} m/s. Untuk z = 3 m faktornya {f(AG.faktor(3.0), 4)}, untuk z = 5 m {f(AG.faktor(5.0), 4)}.</p>",
              penuh=f"Pengaruhnya pada bias angin kuat ERA5 asli di Incheon: z 3 m {f(hb['z3']['produk']['ERA5 asli']['bias_kuat'], 2)}, z 4 m "
                    f"{f(hb['z4']['produk']['ERA5 asli']['bias_kuat'], 2)}, z 5 m {f(hb['z5']['produk']['ERA5 asli']['bias_kuat'], 2)}, tanpa penyetaraan "
                    f"{f(hb['tanpa']['produk']['ERA5 asli']['bias_kuat'], 2)} m/s. Ketidakpastian tinggi anemometer sebesar ini setara dengan selisih antarproduk.",
              batas="Profil log netral mengabaikan stabilitas atmosfer (udara dingin di atas laut hangat atau sebaliknya) dan pengaruh gelombang. "
                    "Tinggi anemometer sebenarnya perlu didapat dari spesifikasi buoy KMA.",
              dipakai=[("riset/angin.py", REPO + "riset/angin.py"), ("UJI_ANGIN.md", "#doc=UJI_ANGIN"), ("F1b-08", "#penelitian")])

    kol = ent(id="kolokasi", judul="Kolokasi (pemasangan data)", en="collocation",
              kenapa="Model dan pengamatan tidak pernah berada di titik dan waktu yang persis sama. Kolokasi adalah aturan memasangkan keduanya. "
                     "Aturan ini menentukan apa yang sebenarnya dibandingkan, jadi harus dicatat dan dipakai konsisten.",
              anak=[kol_jam, kol_sat, kol_int])
    E.append(ent(id="data", judul="Data & Quality Control", en="data preparation & quality control", bab=True,
                 kenapa="Sebelum menghitung apa pun, pastikan angka yang masuk layak dipakai dan dipasangkan dengan benar. Kesalahan di tahap ini "
                        "tidak bisa diperbaiki oleh metode secanggih apa pun (<i>garbage in, garbage out</i>).",
                 anak=[qc, leng, spk, ang, kol]))

    # ============================================================ BAB 2 — statistik sebaran
    n10 = so.size
    srt = np.sort(so)
    pos = (n10 - 1) * 0.9
    lo_, frac = int(np.floor(pos)), pos - np.floor(pos)
    p90 = srt[lo_] + frac * (srt[lo_ + 1] - srt[lo_])
    assert abs(p90 - np.percentile(so, 90)) < 1e-9
    pers = ent(id="persentil", judul="Persentil / kuantil", en="percentile, quantile (P50, P90, P99)",
               kenapa="Rata-rata menyembunyikan ekstrem. P99 = nilai yang hanya dilampaui 1 % waktu, ukuran baku untuk gelombang besar. Seluruh "
                      "kalibrasi QM dan rasio P99 dibangun di atas kuantil.",
               rumus=[r"\text{urutkan } x_{(0)} \le \dots \le x_{(n-1)},\quad h = (n-1)\,p,\quad Q_p = x_{(\lfloor h \rfloor)} + (h - \lfloor h \rfloor)\big(x_{(\lfloor h \rfloor + 1)} - x_{(\lfloor h \rfloor)}\big)"],
               var=[("p", "peluang (0,9 untuk P90)", "—"), ("h", "posisi pecahan dalam data terurut", "—"), ("Q_p", "kuantil ke-p", "m")],
               contoh=f"<p>Hs buoy Incheon, {n10} jam badai {str(st[0])[:16]}–{str(st[-1])[11:16]}, diurutkan:</p>" +
                      tabel(["Urutan"] + [str(i) for i in range(n10)], [["Hs (m)"] + [f(x, 2) for x in srt]]) +
                      rf"$$h = ({n10}-1)\times 0{{,}}9 = {fl(pos, 1)},\quad P_{{90}} = {fl(srt[lo_], 2)} + {fl(frac, 1)}\,({fl(srt[lo_ + 1], 2)} - {fl(srt[lo_], 2)}) = {fl(p90)}\ \text{{m}}$$",
               penuh=f"Seluruh data Incheon (n = {f(len(o), 0)}): P50 = {f(np.percentile(o, 50), 2)} m, P90 = {f(np.percentile(o, 90), 2)} m, "
                     f"P99 = {f(np.percentile(o, 99), 2)} m.",
               batas="Kuantil ekor (P99, P99,9) dari data pendek sangat tidak pasti: P99 dari 1 tahun data hanya ditentukan ±88 jam teratas.",
               dipakai=[("numpy.percentile (interpolasi linear)", "https://numpy.org/doc/stable/reference/generated/numpy.percentile.html"), ("F1b-02, F1b-04", "#penelitian")])

    e_hs = D["df"].hs["1995":"2024"].values
    pe = float((e_hs > 2.0).mean())
    exc = ent(id="exceedance", judul="Peluang terlampaui", en="exceedance probability",
              kenapa="Menjawab pertanyaan teknik langsung: berapa persen waktu Hs melebihi nilai tertentu? Sumbu-y gambar F1b-02 adalah peluang ini, "
                     "bukan tinggi gelombang.",
              rumus=[r"P(H_s > x) = \frac{\#\{i : H_i > x\}}{n}"],
              var=[("x", "ambang tinggi gelombang", "m"), ("n", "jumlah jam", "—")],
              contoh=f"<p>ERA5 titik Incheon 1995–2024 (n = {f(e_hs.size, 0)} jam), ambang x = 2 m:</p>"
                     rf"$$P(H_s > 2) = \frac{{{fl((e_hs > 2).sum(), 0)}}}{{{fl(e_hs.size, 0)}}} = {fl(pe, 4)} \approx {fl(100 * pe, 2)}\ \%\ \text{{waktu}}$$",
              batas="Peluang per jam, bukan per kejadian: satu badai 20 jam dihitung 20 kali. Untuk menghitung kejadian, pakai declustering.",
              dipakai=[("F1b-02", "#penelitian")])

    ik = D["df"].hs["1995":"2024"]
    p99 = float(np.percentile(ik.values, 99))
    nov = ik["2015-01-01":"2015-03-31"]
    ex = nov[nov > p99]
    grp, prev = [], None
    for t, h in ex.items():
        if prev is None or (t - prev) >= pd.Timedelta(hours=48):
            grp.append([t, t, h])
        else:
            grp[-1][1] = t; grp[-1][2] = max(grp[-1][2], h)
        prev = t
    rr = D["repr"]["2200185"]
    dec = ent(id="declustering", judul="Kejadian badai & declustering", en="storm event, declustering, peaks over threshold",
              kenapa="Satu badai menghasilkan puluhan jam di atas ambang. Agar yang dihitung adalah jumlah <b>badai</b>, jam-jam yang berdekatan "
                     "digabung menjadi satu kejadian. Ini dipakai untuk membandingkan seberapa sering badai terjadi di periode buoy vs iklim 30 tahun.",
              rumus=[r"\text{kejadian baru} \iff t_k - t_{k-1} \ge 48\ \text{jam},\qquad \text{badai/tahun} = \frac{N_\text{kejadian}}{T_\text{tahun}}"],
              var=[("t_k", "jam ke-k yang Hs-nya > ambang (P99 iklim)", "—"), ("48 jam", "jeda minimum antar kejadian", "jam")],
              contoh=f"<p>ERA5 titik Incheon, Jan–Mar 2015, ambang P99 iklim = {f(p99, 2)} m: {len(ex)} jam di atas ambang → {len(grp)} kejadian:</p>" +
                     tabel(["Kejadian", "Mulai", "Selesai", "Hs puncak (m)"], [[str(i + 1), str(a)[:16], str(b)[:16], f(h, 2)] for i, (a, b, h) in enumerate(grp)]),
              penuh=f"Incheon: {f(rr['iklim']['badai_per_tahun'], 1)} badai/tahun pada iklim 1995–2024 vs {f(rr['jendela_buoy']['badai_per_tahun'], 1)} pada jam berdata buoy.",
              batas="Jeda 48 jam adalah pilihan AI yang umum dipakai, belum diuji sensitivitasnya.",
              dipakai=[("representatif.badai", REPO + "riset/representatif.py#L50-L56"), ("F1b-02", "#penelitian")])

    rep_ = ent(id="representativitas", judul="Representativitas periode", en="representativeness check",
               kenapa="Data buoy hanya ±3 tahun, iklim yang dimodelkan 30 tahun. Kita cek apakah tahun-tahun buoy termasuk biasa, tenang, atau berbadai, "
                      "dengan membandingkan sebaran ERA5 pada <b>jam berdata buoy</b> terhadap sebaran ERA5 seluruh 1995–2024. Kedua kurva adalah ERA5.",
               rumus=[r"\Delta P_{99} = P_{99}^\text{jam buoy} - P_{99}^\text{iklim},\qquad \text{rasio badai} = \frac{\text{badai/tahun}_\text{jam buoy}}{\text{badai/tahun}_\text{iklim}}"],
               var=[("P99^jam buoy", "P99 ERA5 hanya pada jam ketika buoy punya data", "m")],
               contoh=f"<p>Incheon: P99 iklim {f(rr['iklim']['p99'], 2)} m vs jam buoy {f(rr['jendela_buoy']['p99'], 2)} m; badai/tahun "
                      f"{f(rr['iklim']['badai_per_tahun'], 1)} → {f(rr['jendela_buoy']['badai_per_tahun'], 1)}; Hs tertinggi selama jam buoy: {rr['maks_jendela_peringkat']}.</p>"
                      "<p>Kesimpulan: periode buoy lebih tenang dari iklim; badai besar belum teruji.</p>",
               batas="Menilai ERA5, bukan buoy. ERA5 yang meremehkan badai membuat perbandingan ini sendiri juga meremehkan.",
               dipakai=[("F1b-02", "#penelitian"), ("riset/representatif.py", REPO + "riset/representatif.py")])

    p = np.array([10, 50, 90, 99, 99.9])
    qq = ent(id="qq", judul="Plot Q–Q", en="quantile–quantile plot",
             kenapa="Membandingkan <b>sebaran</b> dua deret tanpa mempedulikan waktu: kuantil model diplot terhadap kuantil pengamatan. Titik di garis 1:1 = "
                    "sebaran sama. Titik di bawah garis pada ujung kanan = model meremehkan ekstrem.",
             rumus=[r"\big(Q_p^\text{obs},\ Q_p^\text{model}\big),\quad p = 1, \dots, 99{,}9\ \%"],
             var=[("Q_p", "kuantil ke-p", "m")],
             contoh="Incheon, sebelum dan sesudah kalibrasi:" + tabel(["p (%)", "Buoy (m)", "ERA5 asli (m)", "ERA5 terkalibrasi (m)"],
                    [[f(x, 1), f(np.percentile(o, x), 2), f(np.percentile(m, x), 2), f(np.percentile(mc, x), 2)] for x in p]),
             batas="Q–Q bisa sempurna walau tiap jamnya meleset (urutan waktu diabaikan). Selalu dibaca bersama bias dan r.",
             dipakai=[("F1b-03, F1b-04", "#penelitian")])
    hj = json.loads((R / "homogenitas_L4.json").read_text(encoding="utf-8"))
    hd = next(x for x in hj["titik"] if x["kode"] == "2200101")
    n_bul = 312
    pt = ent(id="pettitt", judul="Uji titik patah Pettitt", en="Pettitt change-point test, homogeneity",
             kenapa="Deret panjang yang dirangkai dari dua sumber (misalnya dua versi produk angin) bisa punya lompatan buatan di titik sambung. "
                    "Uji Pettitt mencari satu titik waktu di mana data sebelum dan sesudahnya paling berbeda, tanpa mengasumsikan sebaran normal. "
                    "Diuji pada selisih terhadap pembanding yang konsisten (ERA5), supaya variasi cuaca alami saling meniadakan.",
             rumus=[r"U_t = \sum_{i=1}^{t}\sum_{j=t+1}^{n}\operatorname{sgn}(x_j - x_i),\qquad K = \max_t |U_t|",
                    r"p \approx 2\exp\!\left(\frac{-6K^2}{n^3 + n^2}\right)"],
             var=[("x", "anomali bulanan (L4 − ERA5) dikurangi rata-rata bulan kalendernya", "m/s"), ("t", "kandidat titik patah", "bulan"),
                  ("K", "statistik uji; makin besar makin kuat bukti patahan", "—"), ("n", "jumlah bulan", "—")],
             contoh=f"<p>Titik Deokjeokdo, 1995–2020 (n = {n_bul} bulan): patahan paling kuat di {hd['uji2']['pettitt']['patahan']}, "
                    f"K = {f(hd['uji2']['pettitt']['K'], 0)}.</p>"
                    rf"$$p \approx 2\exp\!\left(\frac{{-6 \times {fl(hd['uji2']['pettitt']['K'], 0)}^2}}{{{n_bul}^3 + {n_bul}^2}}\right) = "
                    rf"2\exp({fl(-6 * hd['uji2']['pettitt']['K'] ** 2 / (n_bul ** 3 + n_bul ** 2), 1)}) \approx {fl(hd['uji2']['pettitt']['p'], 4)}$$"
                    f"<p>Patahan ini {hd['uji2']['pettitt']['jarak_dari_sambung_bulan']} bulan dari sambungan 2008-01, padahal lompatan rata-ratanya "
                    f"(Δ) hanya {f(hd['uji2']['delta'], 2)} m/s.</p>",
             batas="Dengan ratusan bulan data, Pettitt bisa menyatakan lompatan yang sangat kecil sebagai signifikan. <b>Signifikan secara statistik "
                   "belum tentu penting secara praktis</b>: selalu dibaca bersama besar lompatannya (Δ). Pettitt juga hanya mencari satu patahan, dan "
                   "patahan bisa berasal dari pembandingnya (ERA5), bukan dari data yang diuji.",
             dipakai=[("riset/homogenitas.py", REPO + "riset/homogenitas.py"), ("UJI_HOMOGENITAS.md", "#doc=UJI_HOMOGENITAS"), ("F1b-09", "#penelitian")])

    E.append(ent(id="sebaran", judul="Distribution Statistics", en="distribution statistics", bab=True,
                 kenapa="Untuk iklim gelombang dan desain teknik yang penting bukan hanya rata-rata, tetapi seluruh sebaran, terutama ekornya.",
                 anak=[pers, exc, dec, rep_, qq, pt]))

    # ============================================================ BAB 3 — kalibrasi
    col = D["col"]
    qs = np.arange(0.01, 1.0, 0.01)
    mq, oq = np.quantile(col.model, qs), np.quantile(col.obs, qs)
    ag, bg = calib.qm_fit(col.model.values, col.obs.values)
    pick = [9, 24, 49, 74, 89, 98]
    qm_fit = ent(id="qm-fit", judul="Menaksir a dan b dari kuantil", en="least-squares fit on quantile pairs",
                 kenapa="Garis koreksi dicari bukan dari pasangan per jam, tetapi dari pasangan kuantil (P1 dengan P1, …, P99 dengan P99). Dengan begitu "
                        "setiap bagian sebaran, termasuk ekor, mendapat bobot sama.",
                 rumus=[r"\min_{a,b} \sum_{p=1}^{99} \big(Q_p^\text{sat} - (a\,Q_p^\text{ERA5} + b)\big)^2"],
                 var=[("Q_p^sat, Q_p^ERA5", "kuantil ke-p Hs satelit dan Hs ERA5 pada pasangan kolokasi", "m")],
                 contoh=f"<p>{f(len(col), 0)} pasangan kolokasi titik Incheon (1995–2024). Enam dari 99 pasangan kuantil:</p>" +
                        tabel(["p (%)", "ERA5 Q_p (m)", "Satelit Q_p (m)", "Rasio"], [[str(i + 1), f(mq[i]), f(oq[i]), f(oq[i] / mq[i], 2)] for i in pick]) +
                        rf"$$\text{{regresi 99 pasangan}} \Rightarrow a = {fl(ag)},\quad b = {fl(bg)}$$"
                        f"<p>Artinya satelit sekitar {f((ag - 1) * 100, 0)} % lebih tinggi dari ERA5 di titik ini (tanpa memisah arah).</p>",
                 batas="Bentuknya garis lurus. Bila ERA5 \"mentok\" (saturasi) di Hs tinggi, garis tidak bisa sekaligus pas di bawah dan di atas (terbukti di F1b-04).",
                 dipakai=[("calib.qm_fit", PKG + "calib.py#L54-L60"), ("MF-6", "#doc=MATHEMATICAL_FOUNDATION&mf-6")])
    sek = D["prm"]["sectors"]
    contoh_dir, contoh_h = 270.0, 2.0
    kk = next(k for k in sek if calib._sector(np.array([contoh_dir]), tuple(map(int, k.split("-"))))[0])
    a_s, b_s = sek[kk]["ab"]
    qm_sek = ent(id="qm-sektor", judul="Per sektor arah datang", en="directional quantile mapping",
                 kenapa="Bias ERA5 bisa berbeda menurut arah datang gelombang (fetch dan daratan berbeda tiap arah). Kalibrasi dipisah menjadi 4 sektor 90°. "
                        "Sektor dengan kurang dari 40 pasangan memakai garis global.",
                 rumus=[r"H_\text{kal} = a_s\,H_\text{ERA5} + b_s,\quad s = \text{sektor}(\theta_\text{ERA5}) \in \{U, T, S, B\}"],
                 var=[("θ_ERA5", "arah datang gelombang ERA5 (mwd)", "°"), ("a_s, b_s", "koefisien sektor s", "—, m")],
                 contoh="Koefisien final titik Incheon:" + tabel(["Sektor (°)", "n pasangan", "a", "b (m)", "Fallback global?"],
                        [[k, f(v["n"], 0), f(v["ab"][0]), f(v["ab"][1]), "ya" if v["fallback"] else "tidak"] for k, v in sek.items()]) +
                        f"<p>Contoh: ERA5 Hs = {f(contoh_h, 1)} m dari arah {f(contoh_dir, 0)}° (sektor {kk}):</p>"
                        rf"$$H_\text{{kal}} = {fl(a_s)} \times {fl(contoh_h, 1)} {'+' if b_s >= 0 else '-'} {fl(abs(b_s))} = {fl(a_s * contoh_h + b_s)}\ \text{{m}}$$",
                 batas="Batas sektor tetap (0°, 90°, …) dan melompat: arah 44° dan 46° bisa mendapat koreksi sangat berbeda. Camus dkk. (2013) memakai "
                       "koefisien yang berubah halus terhadap arah (DR-14, antrian 3).",
                 dipakai=[("calib.fit_directional / apply", PKG + "calib.py#L76-L99"), ("MF-7", "#doc=MATHEMATICAL_FOUNDATION&mf-7"), ("DR-14", "#dr=DR-14")])
    al, bl = calib.lr_fit(col.model.values, col.obs.values)
    era = D["df"].hs["1995":"2024"].values
    q_raw, q_qm, q_lr, q_sat = np.percentile(era, 99), np.percentile(ag * era + bg, 99), np.percentile(al * era + bl, 99), np.percentile(col.obs, 99)
    reg = ent(id="regresi-vs-qm", judul="Regresi biasa vs quantile mapping", en="regression to the mean",
              kenapa="Regresi biasa (pasangan per waktu) memberi tebakan terbaik untuk tiap jam, tetapi selalu menyusutkan ekstrem karena memprediksi "
                     "rata-rata bersyarat. QM menyamakan sebaran, sehingga P99 hasil koreksi mendekati P99 pengamatan. Untuk statistik iklim, QM yang dipilih.",
              rumus=[r"\text{regresi: } \min_{a,b} \sum_i \big(o_i - (a\,m_i + b)\big)^2 \qquad \text{QM: } \min_{a,b} \sum_p \big(Q_p^o - (a\,Q_p^m + b)\big)^2"],
              var=[("o_i, m_i", "pasangan pengamatan–model pada waktu yang sama", "m")],
              contoh="Dua garis dari 1.233 pasangan kolokasi yang sama, lalu diterapkan ke ERA5 Incheon 1995–2024:" +
                     tabel(["", "a", "b (m)", "P99 hasil (m)"], [["ERA5 asli", "—", "—", f(q_raw, 2)], ["Regresi biasa", f(al), f(bl), f(q_lr, 2)],
                                                                 ["QM (global)", f(ag), f(bg), f(q_qm, 2)], ["Satelit, pasangan kolokasi*", "—", "—", f(q_sat, 2)]]) +
                     "<p class=\"cnote\">* P99 dari 1.233 nilai satelit pada pasangan kolokasi, sampel yang berbeda dari deret ERA5 per jam; hanya acuan kasar, bukan target.</p>" +
                     f"<p>Regresi menghasilkan kemiringan lebih kecil ({f(al, 2)} vs {f(ag, 2)}), jadi P99-nya lebih rendah: inilah <i>regression to the mean</i>.</p>",
              batas="Pilihan bergantung tujuan: regresi untuk prakiraan per jam, QM untuk statistik dan ekstrem.",
              dipakai=[("calib.lr_fit", PKG + "calib.py#L63-L65")])
    qm = ent(id="qm", judul="Quantile mapping linear (QM)", en="linear quantile mapping",
             kenapa="ERA5 terbukti meremehkan Hs di laut semi-tertutup (F1b-03). QM mengoreksi ERA5 dengan garis H_kal = a·H + b yang dicocokkan "
                    "pada sebaran pengamatan satelit, bukan buoy, agar metode tetap bisa dipakai di perairan tanpa buoy (Indonesia).",
             rumus=[r"H_\text{kal} = a\,H_\text{ERA5} + b"],
             var=[("a", "kemiringan (skala)", "—"), ("b", "pergeseran", "m")],
             batas="Linear: hasil uji independen F1b-04 menunjukkan rata-rata terkoreksi tetapi ekor belum (rasio P99 0,946 di Incheon).",
             dipakai=[("Campos dkk. (2022)", "#doc=LITERATURE_MATRIX"), ("DR-13", "#dr=DR-13")],
             anak=[qm_fit, qm_sek, reg])
    ev = col.time.dt.year % 2 == 0
    a_e, b_e = calib.qm_fit(col.model[ev].values, col.obs[ev].values)
    te = col[~ev]
    b_raw, b_cal = float((te.model - te.obs).mean()), float(((a_e * te.model + b_e) - te.obs).mean())
    cv = ent(id="uji-silang", judul="Uji silang tahun genap → ganjil", en="cross-validation, train/test split",
             kenapa="Koreksi yang dinilai dengan data yang sama dengan data pembuatnya selalu terlihat bagus. Maka koefisien dihitung dari tahun genap "
                    "dan dinilai pada tahun ganjil yang tidak pernah dilihatnya.",
             rumus=[r"(a, b) = \operatorname{fit}\big(\text{tahun genap}\big),\qquad \text{bias}_\text{uji} = \overline{(a\,m + b) - o}\ \big|_\text{tahun ganjil}"],
             var=[("o, m", "satelit dan ERA5 pada pasangan kolokasi", "m")],
             contoh=f"<p>Titik Incheon: {f(ev.sum(), 0)} pasangan tahun genap (latih), {f((~ev).sum(), 0)} tahun ganjil (uji). Fit global tahun genap: "
                    f"a = {f(a_e)}, b = {f(b_e)}.</p>"
                    rf"$$\text{{bias uji: }} {fl(b_raw)}\ \text{{m (asli)}} \ \rightarrow\ {fl(b_cal)}\ \text{{m (terkoreksi)}}$$",
             batas="Tahun genap dan ganjil saling berdekatan, jadi tidak sepenuhnya independen (cuaca berkorelasi). Penilai satelitnya juga sama dengan "
                   "pembuat koreksi (T-12). Karena itu dilakukan uji buoy (F1b-04) dan rencana uji antar misi (F1d).",
             dipakai=[("pipeline.calibrate_auto", PKG + "pipeline.py#L176-L248"), ("T-12", "#doc=METHODOLOGY_AUDIT")])
    E.append(ent(id="kalibrasi", judul="Calibration", en="bias correction of ERA5 wave height", bab=True,
                 kenapa="ERA5 adalah forcing batas model. Bila ERA5 terlalu rendah, seluruh hasil downscaling ikut terlalu rendah. Kalibrasi mengoreksi "
                        "ERA5 dengan data satelit sebelum kasus dipilih (urutan sama dengan Camus dkk. 2013).",
                 anak=[qm, cv]))

    # ============================================================ BAB 4 — metrik validasi
    eS, eSc = sm - so, sc - so
    rowsS = [[str(t)[5:16], f(a, 2), f(b, 2), f(c, 2), f(c * c, 3)] for t, a, b, c in zip(st, so, sm, eS)]
    bias_s = eS.mean()
    full = lambda x, y: dict(bias=(y - x).mean(), rmse=np.sqrt(((y - x) ** 2).mean()), r=np.corrcoef(x, y)[0, 1])  # noqa: E731
    Fr, Fc = full(o, m), full(o, mc)
    tb = tabel(["Waktu (UTC)", "Buoy o (m)", "ERA5 m (m)", "e = m − o (m)", "e² (m²)"], rowsS)
    bias = ent(id="bias", judul="Bias", en="bias, mean error",
               kenapa="Menjawab: apakah model secara rata-rata terlalu tinggi atau terlalu rendah? Tanda menunjukkan arah (negatif = meremehkan). "
                      "Metrik pertama yang dicek karena kalibrasi bertujuan menghilangkannya.",
               rumus=[r"\text{bias} = \frac{1}{n}\sum_{i=1}^{n} (m_i - o_i)"],
               var=[("m_i", "nilai model (ERA5) jam i", "m"), ("o_i", "nilai pengamatan (buoy) jam i", "m"), ("n", "jumlah pasangan", "—")],
               contoh=f"<p>Enam jam badai di Incheon (ERA5 tanpa kalibrasi):</p>{tb}"
                      rf"$$\text{{bias}} = \frac{{{fl(eS.sum())}}}{{{n10}}} = {fl(bias_s)}\ \text{{m}}$$",
               penuh=f"Seluruh {f(len(o), 0)} jam: bias ERA5 asli {f(Fr['bias'])} m → terkalibrasi {f(Fc['bias'])} m (target |bias| ≤ 0,05 m: lulus).",
               batas="Galat positif dan negatif saling meniadakan: bias 0 bisa terjadi walau model meleset besar di dua arah. Karena itu selalu dibaca bersama RMSE.",
               dipakai=[("F1b-03, F1b-04", "#penelitian"), ("valstats.metrics", PKG + "valstats.py#L18-L36"), ("MF-22", "#doc=MATHEMATICAL_FOUNDATION&mf-22")])
    rmse_s = np.sqrt((eS ** 2).mean())
    rmse = ent(id="rmse", judul="RMSE", en="root-mean-square error",
               kenapa="Ukuran besar galat tanpa melihat tandanya. Galat dikuadratkan sehingga tidak saling meniadakan, dan galat besar mendapat bobot lebih "
                      "(meleset 1 m dihitung 4× meleset 0,5 m). Cocok untuk gelombang karena kesalahan besar saat badai paling berbahaya.",
               rumus=[r"\text{RMSE} = \sqrt{\frac{1}{n}\sum_{i=1}^{n} (m_i - o_i)^2}"],
               var=[("m_i − o_i", "galat jam i", "m")],
               contoh=f"<p>Enam jam badai yang sama dengan contoh Bias:</p>{tb}"
                      rf"$$\text{{RMSE}} = \sqrt{{\frac{{{fl((eS ** 2).sum())}}}{{{n10}}}}} = \sqrt{{{fl((eS ** 2).mean())}}} = {fl(rmse_s)}\ \text{{m}}$$"
                      f"<p>Pada jam badai ini RMSE ({f(rmse_s, 2)} m) ≈ |bias| ({f(abs(bias_s), 2)} m): galatnya hampir seluruhnya sistematis.</p>",
               penuh=f"Seluruh data: RMSE {f(Fr['rmse'])} m → {f(Fc['rmse'])} m setelah kalibrasi.",
               batas="Satuannya meter, jadi tidak bisa dibandingkan langsung antar lokasi dengan gelombang rata-rata berbeda. Untuk itu dipakai SI.",
               dipakai=[("valstats.metrics", PKG + "valstats.py#L18-L36"), ("MF-22", "#doc=MATHEMATICAL_FOUNDATION&mf-22")])
    si1, si2 = Fr["rmse"] / o.mean(), (m - o).std() / o.mean()
    si = ent(id="si", judul="Scatter index (SI)", en="scatter index, normalised error",
             kenapa="RMSE dibagi rata-rata pengamatan, sehingga tanpa satuan dan bisa dibandingkan antar lokasi. SI 0,2 = galat tipikal 20 % dari "
                    "gelombang rata-rata.",
             rumus=[r"\text{SI}_1 = \frac{\text{RMSE}}{\bar o}\qquad\text{atau}\qquad \text{SI}_2 = \frac{\operatorname{sd}(m - o)}{\bar o}"],
             var=[("ō", "rata-rata pengamatan", "m"), ("sd(m − o)", "simpangan baku galat (bias dikeluarkan)", "m")],
             contoh=f"<p>Seluruh data Incheon, ERA5 asli: ō = {f(o.mean())} m, RMSE = {f(Fr['rmse'])} m, sd(e) = {f((m - o).std())} m.</p>"
                    rf"$$\text{{SI}}_1 = \frac{{{fl(Fr['rmse'])}}}{{{fl(o.mean())}}} = {fl(si1)},\qquad \text{{SI}}_2 = \frac{{{fl((m - o).std())}}}{{{fl(o.mean())}}} = {fl(si2)}$$",
             batas="Ada dua definisi di literatur, dan kode v0.1 memakai keduanya di tempat berbeda (temuan T-03). Selisihnya besar bila bias besar. "
                   "Tab ini memakai SI₁ dan selalu menyebut definisinya.",
             dipakai=[("T-03", "#doc=METHODOLOGY_AUDIT"), ("MF-22", "#doc=MATHEMATICAL_FOUNDATION&mf-22")])
    om, mm = so.mean(), sm.mean()
    do, dm = so - om, sm - mm
    r_s = (do * dm).sum() / np.sqrt((do ** 2).sum() * (dm ** 2).sum())
    rr_ = ent(id="r", judul="Korelasi Pearson r", en="Pearson correlation coefficient",
              kenapa="Mengukur apakah model mengikuti <b>naik-turun</b> gelombang, terlepas dari besarnya. r tinggi + bias besar = pola benar tetapi skala "
                     "salah, persis kasus ERA5 di Incheon, dan justru kasus yang bisa diperbaiki kalibrasi.",
              rumus=[r"r = \frac{\sum (o_i - \bar o)(m_i - \bar m)}{\sqrt{\sum (o_i - \bar o)^2 \,\sum (m_i - \bar m)^2}}"],
              var=[("ō, m̄", "rata-rata pengamatan dan model", "m")],
              contoh=tabel(["o − ō", "m − m̄", "(o − ō)(m − m̄)", "(o − ō)²", "(m − m̄)²"],
                           [[f(a, 3), f(b, 3), f(a * b, 4), f(a * a, 4), f(b * b, 4)] for a, b in zip(do, dm)]) +
                     rf"$$\bar o = {fl(om)}\ \text{{m}},\qquad \bar m = {fl(mm)}\ \text{{m}}$$"
                     rf"$$r = \frac{{{fl((do * dm).sum(), 4)}}}{{\sqrt{{{fl((do ** 2).sum(), 4)} \times {fl((dm ** 2).sum(), 4)}}}}} = {fl(r_s)}$$"
                     f"<p>Pada 6 jam ini r hanya {f(r_s, 2)}: saat puncak badai Hs buoy hampir datar (variasinya kecil), sehingga naik-turun kecil ERA5 "
                     "tidak sejalan. Pelajarannya: <b>r dari sampel pendek tidak stabil</b>, dan r rendah di satu badai tidak membatalkan r tinggi di seluruh data.</p>",
              penuh=f"Seluruh data: r = {f(Fr['r'])} (asli) dan {f(Fc['r'])} (terkalibrasi). Kalibrasi linear hampir tidak mengubah r: menggeser dan "
                    "menskalakan tidak mengubah pola naik-turun.",
              batas="r tidak peka terhadap bias dan skala. r = 0,94 tidak berarti model akurat.",
              dipakai=[("valstats.metrics", PKG + "valstats.py#L18-L36")])
    rp = ent(id="rasio-p99", judul="Rasio P99", en="upper-quantile ratio",
             kenapa="Bias dan RMSE didominasi gelombang kecil yang paling sering terjadi. Rasio P99 menilai langsung apakah gelombang besar (1 % teratas) "
                    "terwakili. Rasio 1 = sama, < 1 = model meremehkan ekstrem.",
             rumus=[r"\rho_{99} = \frac{P_{99}(m)}{P_{99}(o)}"],
             var=[("P99(m), P99(o)", "persentil 99 model dan pengamatan (dihitung terpisah, tidak berpasangan)", "m")],
             contoh=rf"$$\text{{asli: }} \frac{{{fl(np.percentile(m, 99))}}}{{{fl(np.percentile(o, 99))}}} = {fl(np.percentile(m, 99) / np.percentile(o, 99))},\qquad "
                    rf"\text{{terkalibrasi: }} \frac{{{fl(np.percentile(mc, 99))}}}{{{fl(np.percentile(o, 99))}}} = {fl(np.percentile(mc, 99) / np.percentile(o, 99))}$$"
                    "<p>Target 0,95–1,05 (dikunci sebelum uji): terkalibrasi <b>gagal</b>, kurang 0,004. Tidak dibulatkan.</p>",
             batas=f"P99 dari ±3 tahun data hanya bertumpu pada ±{f(0.01 * len(o), 0)} jam teratas; satu badai bisa menggesernya.",
             dipakai=[("F1b-04", "#penelitian"), ("target F1b (commit 6866d3d)", "https://github.com/ksatriadipo/konfersi-hybrid-wave/commit/6866d3d")])
    kel = np.arange(0, 4.51, 0.5)
    rows = []
    for a_, b_ in zip(kel[:-1], kel[1:]):
        s_ = (o >= a_) & (o < b_)
        if s_.sum() >= 30:
            rows.append([f"{f(a_, 1)}–{f(b_, 1)}", f(s_.sum(), 0), f((m[s_] - o[s_]).mean(), 2), f((mc[s_] - o[s_]).mean(), 2)])
    big = o >= 3
    bk = ent(id="bias-kelas", judul="Bias per kelas Hs", en="conditional bias, binned bias",
             kenapa="Bias total bisa nol karena galat gelombang kecil dan besar saling menutupi. Memecah bias menurut kelas Hs pengamatan memperlihatkan "
                    "di rentang mana model meleset. Target Hs ≥ 3 m langsung menilai kondisi badai.",
             rumus=[r"\text{bias}_k = \frac{1}{n_k}\sum_{i:\ o_i \in k} (m_i - o_i),\qquad \text{bias}_{\ge 3} = \text{bias pada } o_i \ge 3\ \text{m}"],
             var=[("k", "kelas Hs pengamatan (lebar 0,5 m)", "m"), ("n_k", "jumlah jam di kelas k (≥ 30 agar ditampilkan)", "—")],
             contoh="Incheon:" + tabel(["Kelas Hs buoy (m)", "n jam", "Bias asli (m)", "Bias terkalibrasi (m)"], rows) +
                    f"<p>Hs ≥ 3 m (n = {f(big.sum(), 0)}): {f((m[big] - o[big]).mean(), 2)} → {f((mc[big] - o[big]).mean(), 2)} m. Target ±0,3 m: <b>gagal</b>.</p>",
             batas="Dikelaskan menurut <i>pengamatan</i>, sehingga cenderung menampilkan model terlalu rendah di kelas atas (efek regresi). Analisis "
                   "lanjutan sebaiknya juga mengelaskan menurut model.",
             dipakai=[("F1b-03, F1b-04", "#penelitian")])
    E.append(ent(id="validasi", judul="Validation Metrics", en="validation metrics", bab=True,
                 kenapa="Setiap metrik menjawab pertanyaan berbeda: arah galat (bias), besar galat (RMSE, SI), pola (r), dan ekstrem (rasio P99, bias per kelas). "
                        "Tidak ada satu metrik yang cukup. Target tiap metrik dikunci sebelum hasil dilihat.",
                 anak=[bias, rmse, si, rr_, rp, bk]))
    return E


# ---------------------------------------------------------------- render
def flat(E, lvl=0, par=()):
    for x in E:
        yield x, lvl, par
        yield from flat(x["anak"], lvl + 1, par + (x,))


def html(E):
    items = list(flat(E))
    nav, sel, art = [], [], []
    for x, lvl, par in items:
        nav.append(f'<button class="cn l{lvl}{" bab" if x.get("bab") else ""}" data-c="{x["id"]}">{e(x["judul"])}</button>')
        sel.append(f'<option value="{x["id"]}">{"  " * lvl}{"– " if lvl else ""}{e(x["judul"])}</option>')
        crumb = " › ".join(['<a href="#calc=">Calculation</a>'] + [f'<a href="#calc={p["id"]}">{e(p["judul"])}</a>' for p in par])
        body = [f'<div class="ccrumb">{crumb}</div><h3>{e(x["judul"])}</h3><div class="cen">English: <i>{e(x["en"])}</i></div>']
        body.append(f'<section class="cs"><h4>Kenapa dipakai</h4><p>{x["kenapa"]}</p></section>')
        if x.get("rumus"):
            body.append('<section class="cs"><h4>Rumus</h4>' + "".join(f"<div class=\"ceq\">$${r}$$</div>" for r in x["rumus"]) + "</section>")
        if x.get("var"):
            body.append('<section class="cs"><h4>Variabel</h4>' + tabel(["Simbol", "Arti", "Satuan"], [[e(a), e(b), e(c)] for a, b, c in x["var"]], "ct cv") + "</section>")
        if x.get("contoh"):
            body.append(f'<section class="cs cex"><h4>Contoh hitungan nyata</h4>{x["contoh"]}</section>')
        if x.get("penuh"):
            body.append(f'<section class="cs"><h4>Hasil untuk seluruh data</h4><p>{x["penuh"]}</p></section>')
        if x.get("batas"):
            body.append(f'<section class="cs cwarn"><h4>Batasan</h4><p>{x["batas"]}</p></section>')
        if x["anak"]:
            body.append('<section class="cs"><h4>Di dalam bagian ini</h4><div class="cchild">' + "".join(
                f'<a class="cc" href="#calc={c["id"]}"><b>{e(c["judul"])}</b><span>{e(c["en"])}</span></a>' for c in x["anak"]) + "</div></section>")
        if x.get("dipakai"):
            body.append('<section class="cs"><h4>Dipakai di</h4><p class="cuse">' + " · ".join(link(a, b) for a, b in x["dipakai"]) + "</p></section>")
        art.append(f'<article class="card carticle" id="calc-{x["id"]}" hidden>{"".join(body)}</article>')
    bab = "".join(f'<a class="card cc cbab" href="#calc={x["id"]}"><b>{e(x["judul"])}</b><span>{e(x["en"])}</span>'
                  f'<small>{len(list(flat(x["anak"])))} metode</small></a>' for x in E)
    return f"""<div class="mhero"><div class="eyebrow">Metode hitung · contoh dari data asli</div><h2>Calculation</h2>
<p class="lead">Setiap metode hitung yang dipakai dalam riset: kenapa dipakai, rumus, arti setiap variabel, dan contoh hitungan langkah demi langkah dari
data kita sendiri (buoy Incheon, ERA5, altimeter). Angka "seluruh data" dicocokkan otomatis dengan laporan uji, jadi tidak bisa berbeda. Tautan langsung: <code>#calc=rmse</code>.</p></div>
<div class="cwrap">
<aside class="card cnav" aria-label="Daftar metode">{"".join(nav)}</aside>
<div class="cmain">
<label class="csel"><span>Metode</span><select id="csel"><option value="">Calculation — ringkasan bab</option>{"".join(sel)}</select></label>
<div id="calc-home"><div class="cbabs">{bab}</div></div>
{"".join(art)}
</div></div>
<style>
.cwrap{{display:grid;grid-template-columns:240px minmax(0,1fr);gap:20px;align-items:start}}
.cnav{{position:sticky;top:calc(var(--appbar) + 16px);max-height:calc(100vh - var(--appbar) - 32px);overflow-y:auto;padding:10px}}
.cn{{display:block;width:100%;text-align:left;border:0;background:none;border-radius:7px;padding:6px 8px;cursor:pointer;color:var(--ink);font:inherit;font-size:13.5px;line-height:1.3}}
.cn.l1{{padding-left:22px;color:var(--muted)}} .cn.l2{{padding-left:36px;color:var(--muted);font-size:13px}}
.cn.bab{{font-weight:650;margin-top:8px;font-size:12px;text-transform:uppercase;letter-spacing:.05em;color:var(--faint)}} .cn.bab:first-child{{margin-top:0}}
.cn:hover{{background:var(--soft);color:var(--ink)}} .cn[aria-current="true"]{{background:var(--soft);color:var(--ink);box-shadow:inset 3px 0 0 var(--accent)}}
.csel{{display:none}}
.cbabs{{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px}}
.cc{{display:flex;flex-direction:column;gap:3px;padding:12px 14px;border:1px solid var(--rule);border-radius:10px;color:var(--ink);text-decoration:none;background:var(--panel)}}
.cc:hover{{border-color:var(--accent);text-decoration:none}} .cc span{{font-size:12.5px;color:var(--muted);font-style:italic}} .cc small{{font-size:12px;color:var(--faint)}}
.cbab{{padding:18px}} .cbab b{{font-size:16px}}
.cchild{{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px}}
.carticle{{padding:22px 26px;scroll-margin-top:calc(var(--appbar) + 12px)}}
.carticle h3{{font-size:22px;margin:6px 0 2px}} .cen{{font-size:13px;color:var(--muted);margin-bottom:6px}}
.ccrumb{{font-size:12.5px;color:var(--faint)}}
.cs{{margin-top:18px}} .cs h4{{margin:0 0 6px;font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--faint)}}
.cs p{{margin:6px 0;line-height:1.6}}
.ceq,.carticle .katex-display{{overflow-x:auto;overflow-y:hidden;padding:2px 0}}
.cex{{background:var(--soft);border-radius:10px;padding:12px 16px}}
.cwarn{{border-left:3px solid var(--st-rev);padding-left:12px}}
.ctw{{overflow-x:auto;margin:8px 0}} table.ct{{border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums;background:var(--panel)}}
.ct th,.ct td{{border:1px solid var(--rule);padding:4px 9px;text-align:right;white-space:nowrap}} .ct th{{background:var(--soft);font-weight:600}}
.ct td:first-child,.ct th:first-child{{text-align:left}} .cv td,.cv th{{white-space:normal;text-align:left}}
.cuse a{{white-space:nowrap}} .cnote{{font-size:12.5px;color:var(--muted)}}
@media (max-width:1100px){{.cwrap{{grid-template-columns:minmax(0,1fr)}}.cnav{{display:none}}
  .csel{{display:flex;flex-direction:column;gap:4px;margin-bottom:12px;font-size:12.5px;color:var(--muted)}}.csel select{{width:100%;font-size:15px}}}}
@media (max-width:600px){{.carticle{{padding:16px}}}}
</style>
<script>
(function () {{
  const $ = id => document.getElementById(id), arts = document.querySelectorAll('.carticle'), btn = document.querySelectorAll('.cn');
  function open(id, scroll) {{
    $('calc-home').hidden = !!id;
    arts.forEach(a => a.hidden = a.id !== 'calc-' + id);
    btn.forEach(b => b.setAttribute('aria-current', b.dataset.c === id));
    $('csel').value = id || '';
    if (scroll) requestAnimationFrame(() => ($('calc-' + id) || $('calc-home')).scrollIntoView({{ block: 'start' }}));
  }}
  btn.forEach(b => b.onclick = () => {{ location.hash = 'calc=' + b.dataset.c; }});
  $('csel').onchange = () => {{ location.hash = 'calc=' + $('csel').value; }};
  function fromHash() {{
    const h = decodeURIComponent(location.hash.slice(1));
    if (!h.startsWith('calc=')) return;
    showTab('calculation'); open(h.slice(5), true);
  }}
  window.addEventListener('hashchange', fromHash);
  document.addEventListener('DOMContentLoaded', () => {{ fromHash(); }});
  open('', false);
}})();
</script>"""


def md(E):
    L = ["# CALCULATION — metode hitung riset dengan contoh dari data asli", "",
         "Versi teks dari tab **Calculation** (dihasilkan `riset/hitungan.py`). Tabel contoh dan rumus lengkap tampil di halaman.", ""]
    for x, lvl, _ in flat(E):
        L += [f"{'#' * (lvl + 2)} {x['judul']}", "", f"*English: {x['en']}*", "",
              "**Kenapa dipakai.** " + x["kenapa"].replace("<b>", "**").replace("</b>", "**").replace("<i>", "*").replace("</i>", "*"), ""]
        for r in x.get("rumus", []):
            L += [f"$${r}$$", ""]
    return "\n".join(L) + "\n"


def main():
    D = muat()
    E = bangun(D)
    (ROOT / "src" / "calc_section.html").write_text(html(E), encoding="utf-8", newline="\n")
    (ROOT / "CALCULATION.md").write_text(md(E), encoding="utf-8", newline="\n")
    print("calc_section.html:", sum(1 for _ in flat(E)), "entri")


if __name__ == "__main__":
    main()
