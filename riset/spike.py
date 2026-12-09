"""DR-49 — kandidat saringan data buoy di luar QC CMEMS, dievaluasi TANPA melihat skor validasi.

Jalankan dari akar repo:  python riset/spike.py    (memakai cache riset/buoy.py)

Prinsip (disepakati PI 2026-12-09, "apa adanya, jangan cherry-picking"):
- saringan dipilih dari kewajaran data buoy itu sendiri, BUKAN dari efeknya pada bias/RMSE terhadap ERA5;
- ERA5 tidak dipakai untuk menyaring buoy (buoy adalah penilai ERA5; memakai ERA5 di sini = melingkar);
- keputusan diambil dari buoy domain A, lalu aturan yang sama dipakai untuk semua buoy.

Kandidat (semua parameter = usulan AI, menunggu keputusan PI):
  S1 median-absolut : |H − median(H tetangga ±3 jam)| > 3 m (≥ 2 tetangga)
  S2 Hampel         : |H − median(±6 jam)| > 3 × 1,4826 × MAD(±6 jam) dan > 0,5 m (≥ 4 tetangga)
  S3 Hmax < Hs      : tinggi maksimum lebih kecil dari Hs — mustahil secara fisik
  S4 Tp kelas terendah : Tp ≥ 20 s (= frekuensi puncak ≤ 0,05 Hz) — puncak spektrum di kelas frekuensi terendah buoy
  S5 terisolasi     : tidak ada Hs valid lain dalam ±3 jam (tidak bisa diverifikasi; hanya dihitung)
Cek badai asli yang TIDAK boleh terbuang: Incheon 2023-11-06, KOB163 2026-01-10 (naik-turun mulus, Hmax/Hs 1,4–1,7).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import peta  # noqa: E402

R = peta.R
BUOY_A = ["2200101", "2200303", "2200185", "2200307"]
BADAI_ASLI = {"2200185": ("2023-11-05", "2023-11-08"), "2200307": ("2026-01-09", "2026-01-12")}
NAMA = {"S1": "median-absolut > 3 m", "S2": "Hampel 3·MAD", "S3": "Hmax < Hs", "S4": "Tp ≥ 20 s", "S5": "terisolasi ±3 jam"}


def baca(kode):
    d = xr.open_dataset(R / "cache" / "buoy" / f"GL_TS_MO_{kode}.nc")
    j = int(np.argmax(np.isfinite(d.VGHS.values).sum(0)))
    df = pd.DataFrame({"hs": d.VGHS.values[:, j], "qc": d.VGHS_QC.values[:, j], "hmax": d.VZMX.values[:, j], "tp": d.VTPK.values[:, j]},
                      index=pd.to_datetime(d.TIME.values).round("h"))
    nama = str(d.attrs.get("platform_name", "")).strip()
    d.close()
    df = df[np.isfinite(df.hs) & df.qc.isin([1, 2])]
    return df[~df.index.duplicated()], nama


def tetangga(s, jam):
    """Matriks nilai tetangga ±jam (NaN bila tidak ada), tanpa titik itu sendiri."""
    full = s.reindex(pd.date_range(s.index.min(), s.index.max(), freq="h"))
    cols = [full.shift(-k).reindex(s.index).values for k in range(-jam, jam + 1) if k]
    return np.column_stack(cols)


def tandai(df):
    h = df.hs.values
    n3, n6 = tetangga(df.hs, 3), tetangga(df.hs, 6)
    c3, c6 = np.isfinite(n3).sum(1), np.isfinite(n6).sum(1)
    with np.errstate(all="ignore"):
        med3 = np.nanmedian(n3, axis=1)
        med6 = np.nanmedian(n6, axis=1)
        mad6 = np.nanmedian(np.abs(n6 - med6[:, None]), axis=1)
    f = {
        "S1": (c3 >= 2) & (np.abs(h - med3) > 3.0),
        "S2": (c6 >= 4) & (np.abs(h - med6) > np.maximum(3 * 1.4826 * mad6, 0.5)),
        "S3": np.isfinite(df.hmax.values) & (df.hmax.values < h),
        "S4": np.isfinite(df.tp.values) & (df.tp.values >= 20),
        "S5": c3 == 0,
    }
    return f, dict(med3=med3, med6=med6, mad6=mad6, c3=c3, c6=c6)


def saring(kode):
    """Jam (bulat) yang dibuang saringan terpilih DR-49 (disetujui PI 2026-12-09): S1 median-absolut ∪ S4 Tp ≥ 20 s."""
    df, _ = baca(kode)
    f, _ = tandai(df)
    return df.index[f["S1"] | f["S4"]]


def gambar(path, data):
    plt = peta.plt
    fig, axs = plt.subplots(3, 1, figsize=(11.5, 8.6))
    warna = {"S1": "#c2410c", "S2": "#6b4fbb", "S3": "#b42318", "S4": "#0e7c86", "S5": "#64748b"}
    contoh = [("2200185", "2023-11-04", "2023-11-09", "Incheon: badai asli 6 Nov 2023 (tidak boleh terbuang)"),
              ("2200307", "2026-01-08", "2026-01-13", "KOB163: badai asli 10 Jan 2026 (tidak boleh terbuang)"),
              ("2200307", "2026-10-03", "2026-10-22", "KOB163: Okt 2026, Tp 20–28,6 s dan Hs 17,8 m terisolasi")]
    for ax, (k, a, b, judul) in zip(axs, contoh):
        df, f = data[k]["df"], data[k]["flag"]
        s = (df.index >= a) & (df.index <= b)
        jam = pd.date_range(a, b, freq="h")  # garis putus di celah data
        ax.plot(jam, df.hs.reindex(jam), ".-", color="#111", lw=0.8, ms=3, label="Hs buoy (QC 1–2)")
        ax.plot(df.index[s], df.hmax[s], ".", color="#9ca3af", ms=2.5, label="Hmax buoy")
        for i, (kk, m) in enumerate(f.items()):
            mm = m & s
            if mm.any():
                ax.plot(df.index[mm], df.hs[mm] + 0.35 * (i + 1), "v", color=warna[kk], ms=6, label=f"{kk} {NAMA[kk]} ({mm.sum()})")
        ax.set_title(judul, fontsize=9.5, loc="left"); ax.set_ylabel("m", fontsize=8); ax.grid(alpha=0.3)
        ax.legend(fontsize=6.8, ncol=3, loc="upper left"); ax.tick_params(labelsize=7.5)
    fig.suptitle("DR-49: kandidat saringan data buoy (domain A) — dinilai dari kewajaran data, bukan skor validasi",
                 fontsize=11.5, fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, 0.005, "Segitiga = titik yang ditandai tiap kandidat (digeser ke atas agar terlihat). ERA5 tidak dipakai. Parameter kandidat = usulan AI, "
             f"menunggu keputusan PI. Dibuat {peta.HARI_INI} oleh riset/spike.py.", fontsize=6.5, color="#444", wrap=True)
    fig.tight_layout(rect=(0, 0.02, 1, 0.95)); fig.savefig(path, dpi=150); plt.close(fig)


def main():
    data, ring = {}, []
    for k in BUOY_A:
        df, nama = baca(k)
        f, aux = tandai(df)
        data[k] = dict(df=df, flag=f, aux=aux)
        semua = np.any(np.column_stack(list(f.values())), axis=1)
        r = dict(kode=k, nama=nama, n=int(len(df)), **{kk: int(v.sum()) for kk, v in f.items()},
                 gabungan_S3_S4=int((f["S3"] | f["S4"]).sum()), gabungan_semua=int(semua.sum()))
        if k in BADAI_ASLI:
            a, b = BADAI_ASLI[k]
            s = (df.index >= a) & (df.index <= b)
            r["badai_asli"] = {kk: int((v & s).sum()) for kk, v in f.items()}
            r["badai_asli_jam"] = int(s.sum())
        ring.append(r)
        print(r, flush=True)
    (R / "spike_A.json").write_text(json.dumps(dict(kandidat=NAMA, hasil=ring), ensure_ascii=False, indent=1), encoding="utf-8")
    gambar(peta.OUT / "f1b_05_kandidat_saringan.png", data)
    mf = peta.OUT / "manifest.json"
    man = {g["id"]: g for g in json.loads(mf.read_text(encoding="utf-8"))}
    man["F1b-05"] = dict(id="F1b-05", tahap="F1b · Validasi dengan buoy KMA", judul="Kandidat saringan data buoy (DR-49)",
                         keterangan="Lima kandidat saringan diterapkan ke buoy domain A, dinilai dari kewajaran data buoy sendiri (bukan skor validasi). "
                                    "Dua badai asli dipakai sebagai cek: saringan yang baik tidak membuangnya.",
                         file="riset/gambar/f1b_05_kandidat_saringan.png", dibuat=peta.HARI_INI,
                         ringkasan={r["kode"]: {kk: r[kk] for kk in NAMA} for r in ring})
    mf.write_text(json.dumps(sorted(man.values(), key=lambda g: g["id"]), ensure_ascii=False, indent=1), encoding="utf-8")
    peta.main(pilih={"-"})


if __name__ == "__main__":
    main()
