"""F1b langkah 1 — mengenali data buoy KMA di domain A dan C (tanpa mengubah model).

Jalankan dari akar repo:  python riset/buoy.py
- Unduh berkas riwayat CMEMS in situ (GL_TS_MO_<kode>.nc) ke riset/cache/buoy/ (tidak di-commit).
- Hitung per buoy: rentang rekaman, interval sampling, kelengkapan, celah terpanjang, sebaran quality flag, statistik Hs.
- Tulis riset/buoy_inventaris.json + .csv, gambar F1b-01 (kelengkapan bulanan), lalu perbarui manifest dan PENELITIAN.md.

Data valid = VGHS dengan VGHS_QC 1 (good) atau 2 (probably good), sama dengan saringan IMOS di Lodise dkk. (2024).
Kelengkapan = jumlah jam yang punya Hs valid / jumlah jam kalender (interval nominal 1 jam).
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import peta  # noqa: E402  (konfigurasi, unduh IPv4, manifest, PENELITIAN.md)

R, ROOT, CFG = peta.R, peta.ROOT, peta.CFG
CACHE = R / "cache" / "buoy"
URL = ("https://s3.waw3-1.cloudferro.com/mdl-native-01/native/INSITU_GLO_PHYBGCWAV_DISCRETE_MYNRT_013_030/"
       "cmems_obs-ins_glo_phybgcwav_mynrt_na_irr_202311/history/MO/GL_TS_MO_{}.nc")
# peran buoy dalam desain uji (disetujui PI 2026-12-08: A pengembangan, C uji independen)
BUOY = [
    ("2200101", "A", "di dalam domain"), ("2200303", "A", "di dalam domain"),
    ("2200185", "A", "lepas pantai (uji forcing ERA5)"), ("2200307", "A", "lepas pantai (uji forcing ERA5)"),
    ("2200102", "C", "di dalam domain"), ("2200298", "C", "tepi barat"), ("2200297", "C", "tepi barat daya"),
]
QC_NAMA = {0: "tanpa QC", 1: "good", 2: "probably good", 3: "probably bad", 4: "bad", 7: "nominal", 8: "interpolated", 9: "missing"}


def baca(kode):
    f = peta.unduh(URL.format(kode), CACHE / f"GL_TS_MO_{kode}.nc")
    d = xr.open_dataset(f)
    hs, qc = d["VGHS"].values, d["VGHS_QC"].values
    j = int(np.argmax(np.isfinite(hs).sum(axis=0)))  # level kedalaman yang berisi data gelombang
    t = d["TIME"].values
    out = dict(t=t, hs=hs[:, j], qc=qc[:, j], nama=str(d.attrs.get("platform_name", "")).strip(),
               lat=float(d["LATITUDE"].values), lon=float(d["LONGITUDE"].values),
               tp=d["VTPK"].values[:, j] if "VTPK" in d else None, dir=d["VDIR"].values[:, j] if "VDIR" in d else None)
    d.close()
    return out


def ringkas(kode, dom, peran):
    b = baca(kode)
    t, hs, qc = b["t"], b["hs"], b["qc"]
    ada = np.isfinite(hs)
    ok = ada & np.isin(qc, [1, 2])
    tv = t[ok]
    dtj = np.diff(tv).astype("timedelta64[m]").astype(float) / 60 if ok.sum() > 1 else np.array([np.nan])
    jam = (tv[-1] - tv[0]).astype("timedelta64[h]").astype(float) + 1 if ok.any() else 0
    celah = float(np.nanmax(dtj)) if dtj.size else np.nan
    i_celah = int(np.nanargmax(dtj)) if dtj.size and np.isfinite(celah) else None
    flag = {QC_NAMA.get(int(k), str(int(k))): int(v) for k, v in zip(*np.unique(qc[ada], return_counts=True))}
    h = hs[ok]
    tp_ok = int(np.isfinite(b["tp"][ok]).sum()) if b["tp"] is not None else 0
    dir_ok = int(np.isfinite(b["dir"][ok]).sum()) if b["dir"] is not None else 0
    # kelengkapan per bulan (jam valid unik / jam kalender)
    jam_valid = np.unique(tv.astype("datetime64[h]"))
    bulan = jam_valid.astype("datetime64[M]")
    bln, n = np.unique(bulan, return_counts=True)
    hari = ((bln + 1).astype("datetime64[h]") - bln.astype("datetime64[h]")).astype(float)
    bulanan = {str(m): round(float(c / hh), 3) for m, c, hh in zip(bln, n, hari)}
    return dict(
        kode=kode, nama=b["nama"], domain=dom, peran=peran, lat=round(b["lat"], 4), lon=round(b["lon"], 4),
        mulai=str(tv[0])[:10] if ok.any() else None, selesai=str(tv[-1])[:10] if ok.any() else None,
        n_rekaman=int(t.size), n_hs=int(ada.sum()), n_hs_valid=int(ok.sum()),
        interval_median_jam=round(float(np.nanmedian(dtj)), 2),
        kelengkapan=round(len(jam_valid) / jam, 3) if jam else 0.0,
        celah_terpanjang_hari=round(celah / 24, 1) if np.isfinite(celah) else None,
        celah_mulai=str(tv[i_celah])[:10] if i_celah is not None else None,
        flag=flag, tp_valid=tp_ok, arah_valid=dir_ok,
        hs_rata=round(float(h.mean()), 2) if h.size else None, hs_p99=round(float(np.percentile(h, 99)), 2) if h.size else None,
        hs_maks=round(float(h.max()), 2) if h.size else None, bulanan=bulanan)


def gambar(path, inv):
    plt = peta.plt
    from matplotlib.colors import LinearSegmentedColormap
    t0, t1 = np.datetime64("2007-01"), np.datetime64("2026-12")
    bulan = np.arange(t0, t1 + 1, dtype="datetime64[M]")
    M = np.full((len(inv), len(bulan)), np.nan)
    for i, b in enumerate(inv):
        for m, v in b["bulanan"].items():
            k = int((np.datetime64(m[:7]) - t0).astype(int))
            if 0 <= k < len(bulan):
                M[i, k] = v
    cmap = LinearSegmentedColormap.from_list("teal", ["#d9f2f0", "#0e7c86", "#073b40"]); cmap.set_bad("#f3f4f6")
    fig, ax = plt.subplots(figsize=(11, 0.55 * len(inv) + 2.2))
    im = ax.imshow(M, aspect="auto", cmap=cmap, vmin=0, vmax=1, interpolation="nearest",
                   extent=(2007, 2027, len(inv) - 0.5, -0.5))
    ax.set_yticks(range(len(inv)))
    ax.set_yticklabels([f"{b['kode']} {b['nama']} · {b['domain']} {b['peran'].split(' (')[0]}" for b in inv], fontsize=8)
    for i, b in enumerate(inv):
        ax.text(27.3 + 2000, i, f"{100 * b['kelengkapan']:.0f}% · {b['n_hs_valid']:,} jam valid".replace(",", "."), va="center", fontsize=7.5)
        if i and inv[i - 1]["domain"] != b["domain"]:
            ax.axhline(i - 0.5, color="#111", lw=0.8)
    ax.set_xlim(2007, 2027); ax.set_xticks(range(2007, 2028, 2)); ax.tick_params(axis="x", labelsize=8)
    ax.set_xlabel("Tahun", fontsize=8)
    ax.set_title("Kelengkapan bulanan Hs buoy KMA (QC 1–2) di domain A dan C", fontsize=12, fontweight="bold", loc="left")
    cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.21); cb.set_label("Kelengkapan bulanan (jam valid / jam kalender)", fontsize=7.5)
    cb.ax.tick_params(labelsize=7)
    fig.text(0.01, 0.01, "Abu-abu = tidak ada data. Angka di kanan = kelengkapan selama periode rekaman dan jumlah jam Hs valid. "
             f"Sumber: {peta.SUMBER['cmems']} (berkas riwayat GL_TS_MO). Dibuat {peta.HARI_INI} oleh riset/buoy.py.",
             fontsize=6.5, color="#444", wrap=True)
    fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(path, dpi=150); plt.close(fig)


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    inv = [ringkas(*b) for b in BUOY]
    (R / "buoy_inventaris.json").write_text(json.dumps(inv, ensure_ascii=False, indent=1), encoding="utf-8")
    kol = ["kode", "nama", "domain", "peran", "lat", "lon", "mulai", "selesai", "interval_median_jam", "kelengkapan",
           "n_hs_valid", "celah_terpanjang_hari", "celah_mulai", "tp_valid", "arah_valid", "hs_rata", "hs_p99", "hs_maks"]
    with open(R / "buoy_inventaris.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(kol); [w.writerow([b[k] for k in kol]) for b in inv]
    for b in inv:
        print({k: b[k] for k in kol + ["flag"]})
    path = peta.OUT / "f1b_01_kelengkapan_buoy.png"
    gambar(path, inv)
    mf = peta.OUT / "manifest.json"
    man = {g["id"]: g for g in json.loads(mf.read_text(encoding="utf-8"))}
    man["F1b-01"] = dict(id="F1b-01", tahap="F1b · Validasi dengan buoy KMA", judul="Kelengkapan data buoy di domain A dan C",
                         keterangan="Kelengkapan bulanan Hs (QC 1–2) dari berkas riwayat CMEMS untuk tujuh buoy yang dipakai menguji domain A "
                                    "(pengembangan) dan C (uji independen). Menentukan periode validasi yang mungkin.",
                         file="riset/gambar/f1b_01_kelengkapan_buoy.png", dibuat=peta.HARI_INI,
                         ringkasan={b["kode"]: f"{b['mulai']}–{b['selesai']}, {100 * b['kelengkapan']:.0f}%" for b in inv})
    mf.write_text(json.dumps(sorted(man.values(), key=lambda g: g["id"]), ensure_ascii=False, indent=1), encoding="utf-8")
    peta.main(pilih={"-"})  # tidak membuat ulang gambar S1; hanya menulis ulang manifest terurut dan PENELITIAN.md


if __name__ == "__main__":
    main()
