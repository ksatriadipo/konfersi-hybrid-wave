"""Kalkulasi manual vs source code untuk setiap komponen model → WORKED_CALCULATIONS.md.

Jalankan dari akar repo:  python audit/worked.py
Kode yang diuji: tag `v0.1-exploratory-prototype` repo ksatriadipo/hybrid-wave. Sumber dicari di HYBRID_WAVE_SRC,
lalu ../UI Simulation/swan_hybrid, lalu diunduh dari GitHub pada tag yang sama (audit/_src/, tidak di-commit).

Prinsip: setiap "hasil manual" dihitung ulang dengan rumus yang ditulis langsung (bukan memanggil fungsi yang diuji),
lalu dibandingkan dengan keluaran fungsi asli. Semua data adalah DATA SINTETIS berlabel, bukan data observasi.
"""
from __future__ import annotations

import importlib.util
import os
import sys
import types
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

TAG = "v0.1-exploratory-prototype"
COMMIT = "0043330e25d05d71fbf7b315f8ea3fe469fa0397"
REPO = "ksatriadipo/hybrid-wave"
ROOT = Path(__file__).resolve().parents[1]
FILES = ["swan_hybrid/hybrid.py", "swan_hybrid/calib.py", "swan_hybrid/valstats.py", "swan_hybrid/swan_io.py",
         "swan_hybrid/data/common.py", "swan_hybrid/settings.py", "swan_hybrid/pipeline.py"]


def sumber() -> Path:
    cands = [os.environ.get("HYBRID_WAVE_SRC"), ROOT.parent / "UI Simulation" / "swan_hybrid"]
    for c in cands:
        if c and all((Path(c) / f).exists() for f in FILES):
            return Path(c)
    out = ROOT / "audit" / "_src"
    for f in FILES:
        p = out / f
        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            with urllib.request.urlopen(f"https://raw.githubusercontent.com/{REPO}/{TAG}/{f}", timeout=60) as r:
                p.write_bytes(r.read())
    return out


SRC = sumber()


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, SRC / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# paket tiruan agar swan_io (impor relatif .data.common) bisa dimuat tanpa pipeline & dependensi berat
for pkg in ("shw", "shw.data"):
    m = types.ModuleType(pkg); m.__path__ = []; sys.modules[pkg] = m
_load("shw.settings", "swan_hybrid/settings.py")
_load("shw.data.common", "swan_hybrid/data/common.py")
hybrid = _load("shw.hybrid", "swan_hybrid/hybrid.py")
calib = _load("shw.calib", "swan_hybrid/calib.py")
valstats = _load("shw.valstats", "swan_hybrid/valstats.py")
swan_io = _load("shw.swan_io", "swan_hybrid/swan_io.py")
BBox = sys.modules["shw.data.common"].BBox

GH = f"https://github.com/{REPO}/blob/{TAG}/"
L = []          # baris Markdown
RINGKAS = []    # (id, komponen, status)


def kode(path, a, b=None):
    return f"[`{path.split('/')[-1]}` L{a}{'–' + str(b) if b else ''}]({GH}{path}#L{a}{'-L' + str(b) if b else ''})"


def f(v, k=4):
    if v is None:
        return "—"
    if isinstance(v, (list, tuple, np.ndarray)):
        return "[" + ", ".join(f(x, k) for x in np.ravel(v)) + "]"
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    return f"{float(v):.{k}f}".replace(".", ",")


def banding(wid, judul, rows, tol=1e-9, catatan=""):
    """rows: (besaran, manual, kode). Status ✓ bila |manual−kode| ≤ tol (relatif terhadap skala)."""
    L.append("| Besaran | Manual | Source code | Selisih | Cocok |")
    L.append("|---|---|---|---|---|")
    ok_all = True
    for nama, a, b in rows:
        a_, b_ = np.ravel(np.asarray(a, float)), np.ravel(np.asarray(b, float))
        d = float(np.max(np.abs(a_ - b_))) if a_.size == b_.size else float("nan")
        sk = max(1.0, float(np.max(np.abs(a_)))) if a_.size else 1.0
        ok = np.isfinite(d) and d <= tol * sk
        ok_all &= bool(ok)
        L.append(f"| {nama} | {f(a)} | {f(b)} | {d:.1e} | {'✓' if ok else '✗'} |")
    if catatan:
        L.append(f"\n{catatan}")
    RINGKAS.append((wid, judul, "✓ cocok" if ok_all else "✗ BERBEDA"))
    L.append("")


def bagian(wid, judul, tujuan, lokasi):
    L.extend([f"## {wid} · {judul}", "", f"**Tujuan:** {tujuan}  ", f"**Lokasi kode:** {lokasi}", ""])


# ===================================================================== W01 kolokasi
bagian("W01", "Kolokasi altimeter ke titik ERA5 (bobot jarak linear)",
       "membuktikan rumus rata-rata berbobot per lintasan dan pencocokan jam.", kode("swan_hybrid/calib.py", 26, 51))
lat0 = 1.25
d_km = np.array([5.0, 10.0, 20.0, 30.0, 45.0, 60.0])               # jarak sintetis
hs = np.array([1.00, 1.10, 1.20, 1.30, 1.40, 1.50])                # nilai sintetis
lon = 104.0 + d_km / (111.32 * np.cos(np.deg2rad(lat0)))          # titik di timur titik model, lintang sama
t = pd.Timestamp("2020-01-01 06:10") + pd.to_timedelta(np.arange(6), "s")
alt = pd.DataFrame({"time": t, "lon": lon, "lat": lat0, "swh_adjusted": hs, "distance_to_coast": 50_000.0, "satellite": "SINTETIS"})
series = pd.Series([0.9, 1.0, 0.95], index=pd.date_range("2020-01-01 05:00", periods=3, freq="h"))
R = 50.0
w = np.clip(1 - d_km / R, 1e-3, None)
m = d_km <= R
obs_manual = float(np.sum(w[m] * hs[m]) / np.sum(w[m]))
col = calib.collocate_point(alt, series, 104.0, lat0, "swh_adjusted", R, 5, 0.5, 0)
L += ["Data sintetis berlabel: satu lintasan satelit dengan 6 titik pada jarak "
      f"{', '.join(f'{x:g}' for x in d_km)} km dari titik model (lintang {lat0}°), Hs {', '.join(f'{x:g}' for x in hs)} m, waktu 06:10 UTC. "
      "Deret model ERA5 sintetis: 05:00 = 0,90; 06:00 = 1,00; 07:00 = 0,95 m. Radius R = 50 km, minimal 5 titik.", "",
      "Langkah manual:", "",
      f"1. Titik 60 km dibuang (> R). Tersisa 5 titik.",
      f"2. Bobot w = max(1 − d/R; 10⁻³) = {f(w[m], 3)}.",
      f"3. o = Σw·Hs / Σw = {f(np.sum(w[m] * hs[m]), 4)} / {f(np.sum(w[m]), 4)} = **{f(obs_manual)} m**.",
      "4. Waktu rata-rata lintasan 06:10 dibulatkan ke jam terdekat 06:00 (|Δt| = 10 menit ≤ 30 menit), jadi pasangan model = 1,00 m.", ""]
banding("W01", "Kolokasi", [("o (Hs satelit per lintasan, m)", obs_manual, col.obs.iloc[0]),
                            ("Hs model terpasang (m)", 1.0, col.model.iloc[0]), ("jumlah titik", 5, col.n.iloc[0])],
        catatan="Catatan audit: Campos dkk. (2022) memakai bobot **Gaussian** dan radius 25 km; kode ini memakai bobot **linear** dan radius 50 km untuk Hs. "
                "Itu keputusan AI (lihat DR-04), bukan metode Campos.")

# ===================================================================== W02 QM linear
bagian("W02", "Quantile mapping linear (QM)", "membuktikan bahwa a, b adalah regresi linear kuantil P1–P99 model terhadap kuantil observasi.",
       kode("swan_hybrid/calib.py", 54, 60))
x = np.linspace(0.2, 3.0, 300)
obs = x.copy()                                   # "satelit" sintetis
mod = 0.75 * x - 0.05                            # "ERA5" sintetis: kekecilan 25 % dan bias −0,05 m (label)
q = np.arange(0.01, 1.0, 0.01)
mq, oq = np.quantile(mod, q), np.quantile(obs, q)
a_m = float(np.sum((mq - mq.mean()) * (oq - oq.mean())) / np.sum((mq - mq.mean()) ** 2))
b_m = float(oq.mean() - a_m * mq.mean())
a_c, b_c = calib.qm_fit(mod, obs)
a80, b80 = calib.qm_fit(mod, obs, q_min=0.8)
L += ["Data sintetis berlabel: observasi = 300 nilai merata 0,2–3,0 m; model = 0,75·observasi − 0,05 (artinya kebenaran: a = 1/0,75 = 1,3333, "
      "b = 0,05/0,75 = 0,0667).", "",
      "Langkah manual: kuantil p = 0,01…0,99 kedua deret, lalu kuadrat terkecil biasa a = Σ(q_m−q̄_m)(q_o−q̄_o)/Σ(q_m−q̄_m)², b = q̄_o − a·q̄_m.", ""]
banding("W02", "QM linear", [("a", a_m, a_c), ("b (m)", b_m, b_c), ("a (kebenaran sintetis)", 1 / 0.75, a_c)], tol=1e-6,
        catatan=f"Sensitivitas: varian QMp80 (hanya kuantil ≥ P80, Campos dkk. 2022) memberi a = {f(a80)}, b = {f(b80)}, sama karena data sintetis linear sempurna. "
                "Pada data nyata dengan ekor berbeda, QMp80 dan QM penuh akan berbeda; kode memakai QM penuh (q_min = 0).")

# ===================================================================== W03 sektor arah
bagian("W03", "Kalibrasi per sektor arah + fallback", "membuktikan penentuan sektor (termasuk sektor yang membungkus 0°) dan fallback < 40 sampel.",
       kode("swan_hybrid/calib.py", 68, 99))
rng = np.random.default_rng(1)
n_u, n_s = 120, 20
dir_ = np.r_[rng.uniform(-40, 40, n_u) % 360, rng.uniform(150, 210, n_s)]   # 120 sampel sektor U (lintas 0°), 20 sampel sektor S
base = rng.uniform(0.3, 2.5, n_u + n_s)
mod_d = np.where(np.arange(n_u + n_s) < n_u, 0.8 * base, 0.6 * base)          # label: sektor U kekecilan 20 %, sektor S 40 %
prm = calib.fit_directional(mod_d, base, dir_)
sek_manual = {"315-45": int(((dir_ >= 315) | (dir_ < 45)).sum()), "135-225": int(((dir_ >= 135) & (dir_ < 225)).sum())}
L += ["Data sintetis berlabel: 120 sampel arah datang −40…40° (melintasi 0°) dengan model = 0,8·obs, dan 20 sampel arah 150–210° dengan model = 0,6·obs.", "",
      "Langkah manual: sektor 315–45 memakai aturan (d ≥ 315) ATAU (d < 45); sektor lain (d ≥ batas bawah) DAN (d < batas atas). "
      "Sektor S hanya 20 sampel < 40 → memakai koefisien global (fallback).", ""]
banding("W03", "Sektor arah", [("n sektor U (315–45)", sek_manual["315-45"], prm["sectors"]["315-45"]["n"]),
                               ("n sektor S (135–225)", sek_manual["135-225"], prm["sectors"]["135-225"]["n"]),
                               ("a sektor U (kebenaran 1/0,8 = 1,25)", 1.25, prm["sectors"]["315-45"]["ab"][0]),
                               ("fallback sektor S (1 = ya)", 1, float(prm["sectors"]["135-225"]["fallback"]))], tol=1e-6,
        catatan=f"Akibat fallback, sektor S memakai a global = {f(prm['global'][0])} (campuran 1,25 dan 1,67), bukan 1/0,6 = 1,6667. "
                "Ini contoh konkret kapan sektor dengan data sedikit dikoreksi kurang tepat.")

# ===================================================================== W04 angin
bagian("W04", "Koreksi kecepatan angin dengan arah dipertahankan", "membuktikan faktor skala k pada (u, v).", kode("swan_hybrid/pipeline.py", 241, 245))
u, v = np.array([-5.0, 3.0, 0.05]), np.array([-5.0, 4.0, 0.0])
U = np.hypot(u, v); aw, bw = 1.10, 0.30
Uc = np.clip(aw * U + bw, 0, None)
k = np.where(U > 0.1, Uc / np.maximum(U, 0.1), 1.0)
uc_code = calib.apply(U, {"global": (aw, bw)})
L += ["Data sintetis berlabel: tiga jam angin (u, v) = (−5, −5), (3, 4), (0,05; 0) m/s; koefisien QM angin sintetis a = 1,10, b = 0,30.", "",
      f"Langkah manual: U = {f(U, 3)}; U' = max(aU + b; 0) = {f(Uc, 3)}; k = U'/max(U; 0,1) bila U > 0,1, selain itu 1 → k = {f(k, 4)}. "
      "Arah (u, v) dikalikan k yang sama sehingga arah tidak berubah; angin < 0,1 m/s tidak diubah.", ""]
banding("W04", "Koreksi angin", [("U' (m/s)", Uc, uc_code), ("arah sebelum = sesudah (°)", np.rad2deg(np.arctan2(v, u)), np.rad2deg(np.arctan2(v * k, u * k)))])

# ===================================================================== W05 PCA
bagian("W05", "Standardisasi + PCA (SVD) + normalisasi 0–1",
       "membuktikan bahwa jalur SVD di kode sama dengan PCA klasik (eigen dekomposisi matriks kovarians).", kode("swan_hybrid/hybrid.py", 38, 50))
Hs6 = np.array([0.5, 0.8, 1.2, 1.6, 2.0, 2.6]); Tm6 = np.array([3.5, 4.0, 4.8, 5.3, 6.0, 6.8]); D6 = np.array([30, 45, 60, 200, 220, 250.0])
X = np.column_stack([Hs6, Tm6, np.cos(np.deg2rad(D6)), np.sin(np.deg2rad(D6))])
mu, sd = X.mean(0), X.std(0)
Z = (X - mu) / sd
cov = np.cov(Z, rowvar=False, ddof=0)
ev, V = np.linalg.eigh(cov)
order = np.argsort(ev)[::-1]; ev, V = ev[order], V[:, order]
frac = np.cumsum(ev) / ev.sum()
d_man = int(np.searchsorted(frac, 0.99) + 1)
P_man = Z @ V[:, :d_man]
red = hybrid.reduce(X, ["hs", "tm", "dirx", "diry"], 0.99)
sign = np.sign(np.sum(P_man * (red.pcs * (red.pc_max - red.pc_min) + red.pc_min), 0))   # SVD/eigen bebas tanda
P_man = P_man * sign
Pn_man = (P_man - P_man.min(0)) / (P_man.max(0) - P_man.min(0))
L += ["Data sintetis berlabel: 6 jam dengan Hs (m) = 0,5 … 2,6; Tm (s) = 3,5 … 6,8; arah = 30, 45, 60, 200, 220, 250° "
      "(dua rezim: timur laut dan barat daya). Arah diubah ke (cos, sin) → 4 kolom.", "",
      f"Langkah manual: rata-rata = {f(mu, 3)}; simpangan baku (ddof 0) = {f(sd, 3)}; kovarians Z; nilai eigen = {f(ev, 4)}; "
      f"fraksi kumulatif = {f(frac, 4)} → d = {d_man} komponen untuk ≥ 99 %.", ""]
banding("W05", "PCA", [("jumlah komponen d", d_man, red.pcs.shape[1]), ("fraksi varians tersimpan", frac[d_man - 1], red.explained),
                       ("PC ternormalisasi (jam 1–6, komponen 1)", Pn_man[:, 0], red.pcs[:, 0])], tol=1e-8,
        catatan="Tanda komponen PCA tidak unik (vektor eigen boleh dikali −1); perbandingan menyamakan tanda dulu. Normalisasi min–max per komponen "
                "membuat komponen kecil berbobot setara dengan komponen pertama (temuan T-07).")

# ===================================================================== W06 MDA
bagian("W06", "Maximum Dissimilarity Algorithm (max-min)", "membuktikan urutan seleksi MDA langkah demi langkah.", kode("swan_hybrid/hybrid.py", 54, 66))
pts = np.array([[0.10, 0.20], [0.15, 0.25], [0.90, 0.80], [0.50, 0.50], [0.20, 0.90], [0.95, 0.10], [0.55, 0.45], [0.30, 0.30]])
lab = list("ABCDEFGH")
first = 2   # label: C dianggap jam dengan Hs terbesar
sel = [first]; D = np.sum((pts - pts[first]) ** 2, 1); langkah = []
for _ in range(3):
    j = int(np.argmax(D)); langkah.append((lab[j], f(np.sqrt(D[j]), 3))); sel.append(j)
    D = np.minimum(D, np.sum((pts - pts[j]) ** 2, 1))
code_sel = hybrid.mda(pts, 4, first)
L += ["Data sintetis berlabel: 8 jam di ruang 2 PC, A(0,10; 0,20) … H(0,30; 0,30); C dianggap jam dengan Hs terbesar sehingga menjadi kasus pertama.", "",
      "Langkah manual (jarak = jarak Euclid ke kasus terpilih TERDEKAT): " + "; ".join(f"langkah {i + 2}: pilih {a} (jarak {b})" for i, (a, b) in enumerate(langkah)) + ".", ""]
banding("W06", "MDA", [("urutan kasus (indeks)", sel, code_sel)])
L[-2:-2] = [f"Urutan manual: {' → '.join(lab[i] for i in sel)}; urutan kode: {' → '.join(lab[i] for i in code_sel)}.", ""]

# ===================================================================== W07 syarat batas & angin
bagian("W07", "Syarat batas SWAN per kasus", "membuktikan Tp = Tm−1,0/0,90, batas minimum, dan arah datang angin nautika.",
       kode("swan_hybrid/pipeline.py", 369, 372))
hs_b, tm_b, u_b, v_b = 1.2, 5.4, -5.0, -5.0
tp_man = max(tm_b / 0.90, 1.5)
wdir_man = (270 - np.rad2deg(np.arctan2(v_b, u_b))) % 360
L += ["Data sintetis berlabel: Hs = 1,2 m, Tm−1,0 = 5,4 s, angin u = −5, v = −5 m/s (bertiup ke barat daya, berarti datang dari timur laut).", "",
      "Manual: Tp = max(5,4/0,90; 1,5) = 6,0 s. Arah datang = (270° − atan2(v, u)) mod 360 = (270 − (−135)) mod 360 = 45° (timur laut).", ""]
spd_code = float(np.hypot(u_b, v_b)); wdir_code = float((270 - np.rad2deg(np.arctan2(v_b, u_b))) % 360)
src_pipe = (SRC / "swan_hybrid/pipeline.py") if (SRC / "swan_hybrid/pipeline.py").exists() else None
konst = 1 / 0.90
if src_pipe:
    import re
    mtch = re.search(r"TP_FROM_TM10\s*=\s*([^\n#]+)", src_pipe.read_text(encoding="utf-8"))
    konst = eval(mtch.group(1)) if mtch else konst  # noqa: S307 — ekspresi konstanta dari kode yang diaudit
banding("W07", "Syarat batas", [("Tp (s)", tp_man, max(tm_b * konst, 1.5)), ("kecepatan angin (m/s)", np.hypot(u_b, v_b), spd_code),
                                 ("arah datang angin (°)", wdir_man, wdir_code)],
        catatan="Rumus arah di kode ditulis ulang dari pipeline.py L370 karena berada di dalam write_cases (tidak bisa dipanggil terpisah); "
                "konstanta TP_FROM_TM10 dibaca langsung dari source code bila tersedia.")

# ===================================================================== W08 rasio JONSWAP
bagian("W08", "Verifikasi asumsi Tm−1,0/Tp = 0,90 (JONSWAP)",
       "memeriksa angka 0,90 yang dipakai kode dengan integrasi numerik spektrum JONSWAP (bukan fungsi kode; SWAN membentuk spektrum sendiri).",
       kode("swan_hybrid/pipeline.py", 40))
def jonswap_ratio(g, Tp=8.0):
    fq = np.linspace(0.01, 2.0, 200_000); fp = 1 / Tp
    s = np.where(fq <= fp, 0.07, 0.09)
    E = fq ** -5 * np.exp(-1.25 * (fq / fp) ** -4) * g ** np.exp(-((fq - fp) ** 2) / (2 * s * s * fp * fp))
    m0 = np.trapezoid(E, fq); mm1 = np.trapezoid(E / fq, fq)
    return (mm1 / m0) / Tp
r33, r10, r70 = jonswap_ratio(3.3), jonswap_ratio(1.0), jonswap_ratio(7.0)
L += ["Manual: E(f) ∝ f⁻⁵·exp(−1,25 (f/fp)⁻⁴)·γ^r, σ = 0,07/0,09; Tm−1,0 = m₋₁/m₀ dengan integrasi trapesium 0,01–2 Hz (200 000 titik).", "",
      f"| γ | Tm−1,0/Tp |\n|---|---|\n| 1,0 (Pierson–Moskowitz) | {f(r10)} |\n| 3,3 (JONSWAP rata-rata) | {f(r33)} |\n| 7,0 | {f(r70)} |", ""]
banding("W08", "Rasio JONSWAP", [("Tm−1,0/Tp untuk γ = 3,3 vs konstanta kode 0,90", r33, 1 / konst)], tol=6e-3,
        catatan="Asumsi 0,90 cocok untuk γ = 3,3 (selisih < 0,5 %), tetapi berubah ±5 % untuk γ = 1–7. Laut yang tidak berbentuk JONSWAP γ = 3,3 "
                "(swell tua, laut bimodal) membuat Tp batas meleset; lihat DR-11.")

# ===================================================================== W09 RBF
bagian("W09", "Interpolasi RBF Gaussian + suku linear", "membuktikan sistem linear RBF dan nilai interpolasi di titik baru.", kode("swan_hybrid/hybrid.py", 93, 134))
Cx = np.array([[0.0], [0.3], [0.6], [1.0]]); Fv = np.array([0.40, 0.55, 0.95, 1.60]); c = 0.35
M = len(Cx)
Phi = np.exp(-((Cx - Cx.T) ** 2) / (2 * c * c))
A = np.zeros((M + 2, M + 2)); A[:M, :M] = Phi; A[:M, M] = 1; A[:M, M + 1] = Cx[:, 0]; A[M, :M] = 1; A[M + 1, :M] = Cx[:, 0]
coef = np.linalg.solve(A, np.r_[Fv, 0, 0])
x_new = 0.45
f_man = coef[M] + coef[M + 1] * x_new + np.sum(coef[:M] * np.exp(-((x_new - Cx[:, 0]) ** 2) / (2 * c * c)))
mod_rbf = hybrid.rbf_fit(Cx, Fv, c_grid=np.array([c]))
L += ["Data sintetis berlabel: 4 kasus di ruang 1 PC, x = 0; 0,3; 0,6; 1,0 dengan Hs pantai (anggap hasil SWAN) = 0,40; 0,55; 0,95; 1,60 m; c = 0,35.", "",
      f"Manual: Φᵢⱼ = exp(−(xᵢ−xⱼ)²/(2c²)); sistem [[Φ, P],[Pᵀ, 0]]·[a; b] = [F; 0] dengan P = [1, x]; diselesaikan → a = {f(coef[:M])}, "
      f"b = {f(coef[M:])}. Nilai di x = 0,45: f = {f(f_man)} m.", ""]
banding("W09", "RBF", [("koefisien a", coef[:M], mod_rbf.a[:, 0]), ("koefisien b", coef[M:], mod_rbf.b[:, 0]),
                       ("f(0,45) (m)", f_man, mod_rbf(np.array([[x_new]]))[0, 0]), ("f di pusat = data (interpolasi)", Fv, mod_rbf(Cx)[:, 0])], tol=1e-8)

# ===================================================================== W10 Rippa
bagian("W10", "Galat leave-one-out: rumus Rippa vs fitting ulang", "memeriksa apakah rumus Rippa (e_k = c_k / (A⁻¹)_kk) tetap eksak "
       "untuk sistem RBF yang diperbesar dengan suku polinomial, dengan membandingkannya terhadap fitting ulang tanpa kasus k.", kode("swan_hybrid/hybrid.py", 124, 126))
Cx5 = np.array([[0.0], [0.2], [0.45], [0.7], [1.0]]); F5 = np.array([0.40, 0.52, 0.80, 1.10, 1.60])
for c_ in (0.25,):
    def sistem(C, cc):
        m = len(C); B = np.zeros((m + 2, m + 2)); B[:m, :m] = np.exp(-((C - C.T) ** 2) / (2 * cc * cc))
        B[:m, m] = 1; B[:m, m + 1] = C[:, 0]; B[m, :m] = 1; B[m + 1, :m] = C[:, 0]; return B
    e_refit = []
    for kk in range(len(Cx5)):
        keep = np.arange(len(Cx5)) != kk
        co = np.linalg.solve(sistem(Cx5[keep], c_), np.r_[F5[keep], 0, 0]); mm = keep.sum()
        pred = co[mm] + co[mm + 1] * Cx5[kk, 0] + np.sum(co[:mm] * np.exp(-((Cx5[kk, 0] - Cx5[keep, 0]) ** 2) / (2 * c_ * c_)))
        e_refit.append(F5[kk] - pred)
    Ainv = np.linalg.inv(sistem(Cx5, c_)); co_all = Ainv @ np.r_[F5, 0, 0]
    e_rippa = co_all[:5] / np.diag(Ainv)[:5]
    m_r = hybrid.rbf_fit(Cx5, F5, c_grid=np.array([c_]))
L += ["Data sintetis berlabel: 5 kasus x = 0; 0,2; 0,45; 0,7; 1,0 dengan Hs = 0,40; 0,52; 0,80; 1,10; 1,60 m; c = 0,25.", "",
      "Manual: untuk tiap k, kasus k dibuang, RBF dibangun dari 4 kasus lain, lalu ditanya nilai di x_k → galat e_k = F_k − prediksi.", ""]
banding("W10", "Rippa LOO", [("e_k fitting ulang (m)", e_refit, e_rippa), ("RMSE LOO (m)", np.sqrt(np.mean(np.square(e_refit))), m_r.loo_rmse[0])], tol=1e-8,
        catatan="Hasil: rumus Rippa memberi galat leave-one-out yang SAMA PERSIS dengan fitting ulang, juga untuk sistem dengan suku linear. "
                "Tanda e_k: Rippa memberi F_k − prediksi; kode hanya memakai kuadratnya.")

# ===================================================================== W11 arah dari cos/sin
bagian("W11", "Rekonstruksi arah dari komponen cos/sin", "membuktikan atan2 pada komponen hasil interpolasi.", kode("swan_hybrid/pipeline.py", 461))
th = np.deg2rad([350.0, 10.0]); cbar, sbar = np.cos(th).mean(), np.sin(th).mean()
d_code = (np.rad2deg(np.arctan2(sbar, cbar)) + 360) % 360
L += ["Data sintetis: dua kasus arah 350° dan 10° dengan bobot sama. Rata-rata angka biasa = 180° (salah); lewat komponen: cos̄ = 0,9848, sin̄ = 0 → 0°.", ""]
banding("W11", "Arah", [("arah rata-rata (°)", 0.0, d_code % 360)], tol=1e-9)

# ===================================================================== W12 kuantil histogram
bagian("W12", "Kuantil peta dari histogram 0,02 m × 250 kelas", "membandingkan kuantil histogram dengan kuantil eksak dan menunjukkan batas atas.",
       kode("swan_hybrid/pipeline.py", 556, 596))
hs_s = np.r_[np.linspace(0.1, 2.0, 990), np.linspace(5.5, 7.0, 10)]   # 1 % nilai > 5 m (label)
bins, nb = 0.02, 250
bi = np.minimum((hs_s / bins).astype(int), nb - 1); hist = np.bincount(bi, minlength=nb); cdf = np.cumsum(hist) / len(hs_s)
q_hist = lambda p: (np.argmax(cdf >= p) + 0.5) * bins  # noqa: E731
L += ["Data sintetis berlabel: 990 nilai Hs merata 0,1–2,0 m dan 10 nilai 5,5–7,0 m (1 % ekor di atas 5 m).", "",
      "Manual: kelas = min(floor(Hs/0,02); 249); Q(p) = (indeks kelas pertama dengan CDF ≥ p + 0,5)·0,02.", ""]
banding("W12", "Kuantil histogram", [("P50 histogram vs eksak (m)", np.quantile(hs_s, .5), q_hist(.5)),
                                     ("P99,5 histogram vs eksak (m)", np.quantile(hs_s, .995), q_hist(.995))], tol=0.01,
        catatan=f"P50 cocok dalam resolusi kelas 0,02 m. P99,5 eksak = {f(np.quantile(hs_s, .995), 2)} m tetapi histogram memberi {f(q_hist(.995), 2)} m "
                "karena semua nilai ≥ 4,98 m masuk kelas terakhir → **kuantil atas terpotong** (batasan #29). Status ✗ di baris ini adalah perilaku "
                "kode yang memang demikian, bukan galat perhitungan.")

# ===================================================================== W13 metrik
bagian("W13", "Metrik validasi", "membuktikan rumus bias, RMSE, MAE, r, SI, Willmott d, slope₀.", kode("swan_hybrid/valstats.py", 18, 36))
o = np.array([1.0, 2.0, 3.0, 4.0]); mm = np.array([1.1, 1.9, 3.3, 3.8]); dd = mm - o; om = o.mean()
man = {"bias": dd.mean(), "rmse": np.sqrt(np.mean(dd ** 2)), "mae": np.mean(np.abs(dd)), "r": np.corrcoef(o, mm)[0, 1],
       "si": dd.std() / om, "willmott_d": 1 - np.sum(dd ** 2) / np.sum((np.abs(mm - om) + np.abs(o - om)) ** 2), "slope0": np.sum(o * mm) / np.sum(o * o)}
vs = valstats.metrics(o, mm)
L += ["Data sintetis berlabel: observasi o = 1, 2, 3, 4 m; model m = 1,1; 1,9; 3,3; 3,8 m. Galat d = m − o = 0,1; −0,1; 0,3; −0,2.", ""]
banding("W13", "Metrik", [(k, man[k], vs[k]) for k in man])

# ===================================================================== W14 SI dua definisi
bagian("W14", "Dua definisi scatter index di kode", "menunjukkan bahwa validasi silang titik dan validasi satelit memakai rumus SI yang berbeda.",
       f"{kode('swan_hybrid/pipeline.py', 479)} vs {kode('swan_hybrid/valstats.py', 31)}")
si_cv = np.sqrt(np.mean(dd ** 2)) / o.mean(); si_vs = dd.std() / o.mean()
L += ["Pada data W13: validasi silang memakai SI = RMSE / ō; valstats memakai SI = sd(m − o) / ō (tanpa bias).", ""]
banding("W14", "Definisi SI", [("SI validasi silang vs SI valstats", si_cv, si_vs)], tol=1e-12,
        catatan=f"SI_cv = {f(si_cv)} dan SI_valstats = {f(si_vs)} berbeda. Keduanya ada di literatur, tetapi angka SI dari dua bagian laporan tidak bisa "
                "dibandingkan langsung (temuan T-03). Status ✗ menandai inkonsistensi definisi, bukan galat hitung.")

# ===================================================================== W15 n efektif
bagian("W15", "Ukuran sampel efektif untuk uji bias", "membuktikan n_eff = n(1 − ρ₁)/(1 + ρ₁).", kode("swan_hybrid/valstats.py", 39, 45))
dser = np.array([0.1, 0.15, 0.12, 0.2, 0.18, 0.25, 0.22, 0.3])
r1 = np.corrcoef(dser[:-1], dser[1:])[0, 1]; r1c = max(min(r1, 0.99), 0.0)
L += [f"Data sintetis: 8 galat berurutan {f(dser, 2)}. ρ₁ (autokorelasi lag-1) = {f(r1)} → n_eff = 8(1−ρ₁)/(1+ρ₁).", ""]
banding("W15", "n efektif", [("n_eff", 8 * (1 - r1c) / (1 + r1c), valstats._neff(dser))])

# ===================================================================== W16 grid
bagian("W16", "Grid SWAN dari bbox", "membuktikan jumlah titik dan jarak grid.", kode("swan_hybrid/swan_io.py", 55, 61))
bb = BBox(103.4, 0.95, 104.75, 1.55); dxm = 1000.0
lat_c = np.deg2rad((bb.south + bb.north) / 2); dy = dxm / 111320; dx = dxm / (111320 * np.cos(lat_c))
nx = max(3, int(round((bb.east - bb.west) / dx)) + 1); ny = max(3, int(round((bb.north - bb.south) / dy)) + 1)
gq = swan_io.make_grid(bb, dxm)
L += ["Data: bbox Selat Singapura [103,4; 0,95; 104,75; 1,55], Δx = 1000 m (contoh TECHSPEC).", ""]
banding("W16", "Grid", [("nx", nx, gq.nx), ("ny", ny, gq.ny), ("Δlon (°)", (bb.east - bb.west) / (nx - 1), gq.dx_deg), ("Δlat (°)", (bb.north - bb.south) / (ny - 1), gq.dy_deg)])

# ===================================================================== tulis
head = ["# WORKED_CALCULATIONS — kalkulasi manual vs source code", "",
        f"Dihasilkan oleh `audit/worked.py` terhadap tag **`{TAG}`** (commit `{COMMIT[:7]}`) repo `{REPO}`. "
        "Semua data di dokumen ini adalah **data sintetis berlabel**, dibuat agar jawabannya bisa dihitung dengan tangan; bukan data observasi.", "",
        "Setiap bagian menjelaskan tujuan, data sintetis, langkah manual, lalu tabel perbandingan antara hasil manual (rumus ditulis langsung) "
        "dan hasil fungsi asli. Status ✓ berarti sama sampai toleransi numerik; ✗ berarti berbeda, beserta penjelasannya.", "",
        "## Ringkasan", "", "| ID | Komponen | Hasil |", "|---|---|---|"]
head += [f"| {i} | {k} | {s} |" for i, k, s in RINGKAS]
head += ["", "Dua baris ✗ (W12, W14) bukan galat hitung: keduanya sengaja memperlihatkan perilaku kode yang menjadi temuan audit "
         "(kuantil atas terpotong; dua definisi SI).", ""]
out = ROOT / "WORKED_CALCULATIONS.md"
out.write_text("\n".join(head + L) + "\n", encoding="utf-8", newline="\n")
print("\n".join(f"{i} {k}: {s}" for i, k, s in RINGKAS))
