"""F1b-09 — uji homogenitas sambungan CMEMS L4 012_006 (0,25° 1994–2009 + 0,125° 2007–2026), mengikuti UJI_HOMOGENITAS.md (commit c867155).

Jalankan dari akar repo:  python riset/homogenitas.py   (kredensial Copernicus Marine bawaan toolbox; ERA5 u10/v10 dari cache riset/angin.py)
Uji 1: selisih per jam pada tumpang tindih 2007-01-11 … 2009-10-31. Uji 2: Δ(L4 − ERA5) 2008–2020 vs 1995–2007 dan uji titik patah Pettitt.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import angin  # noqa: E402
import peta  # noqa: E402

R = peta.R
CACHE = R / "cache" / "angin_l4"
BUOY_A = ["2200101", "2200303", "2200185", "2200307"]
DS = {"025": ("cmems_obs-wind_glo_phy_my_l4_0.25deg_PT1H", "1995-01-01", "2009-10-31T23:00:00", 0.3),
      "0125": ("cmems_obs-wind_glo_phy_my_l4_0.125deg_PT1H", "2007-01-11", "2020-12-31T23:00:00", 0.2)}
SAMBUNG = pd.Timestamp("2008-01-01")
TARGET = dict(bias=0.2, p99=(0.97, 1.03), bias_kuat=0.3, delta=0.2, delta_kuat=0.3, pettitt_bulan=12, alpha=0.05)


def seri(kode_ds, lon, lat):
    import copernicusmarine as cm
    ds_id, t0, t1, pad = DS[kode_ds]
    out = CACHE / f"l4_{kode_ds}_{lon:.3f}_{lat:.3f}_{t0[:4]}_{t1[:4]}.nc"
    if not out.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        cm.subset(dataset_id=ds_id, variables=["eastward_wind", "northward_wind"], minimum_longitude=lon - pad, maximum_longitude=lon + pad,
                  minimum_latitude=lat - pad, maximum_latitude=lat + pad, start_datetime=t0, end_datetime=t1,
                  output_directory=str(CACHE), output_filename=out.name, disable_progress_bar=True)
    with xr.open_dataset(out) as d:
        sp = np.hypot(d.eastward_wind, d.northward_wind).load()
    ok = (np.isfinite(sp).mean("time") > 0.5).values
    la, lo = np.meshgrid(sp.latitude.values, sp.longitude.values, indexing="ij")
    dist = np.where(ok, np.hypot((lo - lon) * np.cos(np.radians(lat)), la - lat), np.inf)
    i, j = np.unravel_index(np.argmin(dist), dist.shape)
    s = sp.isel(latitude=i, longitude=j).to_series().dropna()
    s.index = pd.to_datetime(s.index).round("h")
    return s[~s.index.duplicated()], (float(lo[i, j]), float(la[i, j]))


def pettitt(x):
    """Uji titik patah Pettitt (1979): K = max |U_t|, p ≈ 2 exp(−6K² / (n³ + n²))."""
    x = np.asarray(x, float)
    n = x.size
    s = np.sign(x[None, :] - x[:, None])  # s[i, j] = sign(x_j − x_i)
    u = np.array([s[:t + 1, t + 1:].sum() for t in range(n - 1)])
    t = int(np.argmax(np.abs(u)))
    k = float(np.abs(u[t]))
    return t, k, float(min(1.0, 2 * np.exp(-6 * k ** 2 / (n ** 3 + n ** 2))))


def satu(kode, b):
    s25, c25 = seri("025", b["lon"], b["lat"])
    s125, c125 = seri("0125", b["lon"], b["lat"])
    e5, titik = angin.era5_uv(b["lon"], b["lat"])
    # Uji 1
    j = s25.index.intersection(s125.index)
    a, c = s25[j].values, s125[j].values
    d = c - a
    kuat = (a + c) / 2 >= 10
    u1 = dict(n=int(j.size), bias=round(float(d.mean()), 3), sd=round(float(d.std()), 3),
              p99_rasio=round(float(np.percentile(c, 99) / np.percentile(a, 99)), 4), n_kuat=int(kuat.sum()),
              bias_kuat=round(float(d[kuat].mean()), 3) if kuat.sum() >= 30 else None)
    u1["lulus"] = dict(bias=abs(u1["bias"]) <= TARGET["bias"], p99=TARGET["p99"][0] <= u1["p99_rasio"] <= TARGET["p99"][1],
                       bias_kuat=None if u1["bias_kuat"] is None else abs(u1["bias_kuat"]) <= TARGET["bias_kuat"])
    # Uji 2
    gab = pd.concat([s25[(s25.index >= "1995-01-01") & (s25.index < SAMBUNG)], s125[s125.index >= SAMBUNG]])
    k = gab.index.intersection(e5.index)
    D = pd.Series(gab[k].values - e5[k].values, index=k)
    ek = pd.Series(e5[k].values, index=k)
    sebelum, sesudah = (k >= "1995-01-01") & (k < SAMBUNG), (k >= SAMBUNG) & (k < "2021-01-01")
    delta = float(D[sesudah].mean() - D[sebelum].mean())
    kk = ek >= 10
    delta_kuat = float(D[sesudah & kk.values].mean() - D[sebelum & kk.values].mean())
    bul = D[(D.index < "2021-01-01")].resample("MS").mean().dropna()
    anom = bul - bul.groupby(bul.index.month).transform("mean")
    t, kstat, p = pettitt(anom.values)
    tgl = anom.index[t + 1]  # bulan pertama sesudah patahan
    jarak_bulan = abs((tgl.year - SAMBUNG.year) * 12 + tgl.month - SAMBUNG.month)
    u2 = dict(delta=round(delta, 3), delta_kuat=round(delta_kuat, 3), n_sebelum=int(sebelum.sum()), n_sesudah=int(sesudah.sum()),
              pettitt=dict(patahan=str(tgl)[:7], K=kstat, p=round(p, 4), jarak_dari_sambung_bulan=int(jarak_bulan)))
    u2["lulus"] = dict(delta=abs(delta) <= TARGET["delta"], delta_kuat=abs(delta_kuat) <= TARGET["delta_kuat"],
                       pettitt=not (p < TARGET["alpha"] and jarak_bulan <= TARGET["pettitt_bulan"]))
    r = dict(kode=kode, nama=b["nama"], sel_025=c25, sel_0125=c125, titik_era5=titik, uji1=u1, uji2=u2)
    return r, dict(a=a, c=c, anom=anom)


def gambar(path, res, plot):
    plt = peta.plt
    fig, axs = plt.subplots(2, len(res), figsize=(4.3 * len(res), 7.6))
    for col, r in enumerate(res):
        pl = plot[r["kode"]]
        ax = axs[0, col]
        p = np.linspace(1, 99.9, 60)
        ax.plot(np.percentile(pl["a"], p), np.percentile(pl["c"], p), "o", ms=3, color="#6b4fbb")
        q = max(ax.get_xlim()[1], ax.get_ylim()[1]); ax.plot([0, q], [0, q], color="#111", lw=0.8); ax.set(xlim=(0, q), ylim=(0, q), aspect="equal")
        u1 = r["uji1"]
        ax.set_title(f"{r['kode']} {r['nama']}\nUji 1: bias {u1['bias']:+.2f}, P99 {u1['p99_rasio']:.3f}, kuat {u1['bias_kuat']}", fontsize=8.5)
        ax.set_xlabel("L4 0,25° (m/s)", fontsize=8); ax.set_ylabel("L4 0,125° (m/s)", fontsize=8); ax.tick_params(labelsize=7.5)
        ax = axs[1, col]
        an = pl["anom"]
        ax.plot(an.index, an.values, color="#64748b", lw=0.8)
        ax.axvline(SAMBUNG, color="#c2410c", lw=1.2, label="sambungan 2008-01")
        pt = r["uji2"]["pettitt"]
        ax.axvline(pd.Timestamp(pt["patahan"]), color="#111", ls="--", lw=1, label=f"Pettitt {pt['patahan']} (p {pt['p']:.3f})")
        for (a0, a1) in (("1995", "2007-12-31"), ("2008", "2020-12-31")):
            ax.hlines(an[a0:a1].mean(), pd.Timestamp(a0), pd.Timestamp(a1), color="#0e7c86", lw=2)
        ax.axhline(0, color="#999", lw=0.5)
        ax.set_title(f"Uji 2: Δ {r['uji2']['delta']:+.2f} m/s, Δ kuat {r['uji2']['delta_kuat']:+.2f}", fontsize=8.5)
        ax.set_ylabel("Anomali bulanan L4 − ERA5 (m/s)", fontsize=8); ax.tick_params(labelsize=7.5); ax.legend(fontsize=6.5, loc="lower left")
    fig.suptitle("Uji homogenitas sambungan CMEMS L4 012_006 (0,25° → 0,125°) di titik buoy domain A", fontsize=11.5, fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, 0.005, "Atas: Q–Q pada tumpang tindih 2007-01-11 … 2009-10-31. Bawah: anomali bulanan (L4 gabungan − ERA5), garis tebal = rata-rata 1995–2007 "
             f"dan 2008–2020. Pra-registrasi UJI_HOMOGENITAS.md (c867155). Dibuat {peta.HARI_INI} oleh riset/homogenitas.py.", fontsize=6.5, color="#444", wrap=True)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95)); fig.savefig(path, dpi=150); plt.close(fig)


def main():
    inv = {b["kode"]: b for b in json.loads((R / "buoy_inventaris.json").read_text(encoding="utf-8"))}
    res, plot = [], {}
    for kode in BUOY_A:
        r, pl = satu(kode, inv[kode])
        res.append(r); plot[kode] = pl
        print(kode, r["nama"], "uji1", r["uji1"], "\n      uji2", r["uji2"], flush=True)
    homogen = [all(v is not False for v in {**r["uji1"]["lulus"], **r["uji2"]["lulus"]}.values()) for r in res]
    ring = dict(titik_homogen=int(sum(homogen)), titik_total=len(res), kesimpulan="homogen" if sum(homogen) >= 3 else "tidak homogen (diserahkan ke PI)")
    print(ring, flush=True)
    (R / "homogenitas_L4.json").write_text(json.dumps(dict(pra_registrasi="c867155", target=TARGET, ringkasan=ring, titik=res),
                                                     ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    gambar(peta.OUT / "f1b_09_homogenitas_l4.png", res, plot)
    mf = peta.OUT / "manifest.json"
    man = {g["id"]: g for g in json.loads(mf.read_text(encoding="utf-8"))}
    man["F1b-09"] = dict(id="F1b-09", tahap="F1b · Validasi dengan buoy KMA", judul="Homogenitas sambungan angin CMEMS L4 012_006",
                         keterangan="Tumpang tindih 0,25° vs 0,125° (2007–2009) dan lompatan L4 − ERA5 di sambungan 2008 (Δ dan uji Pettitt) di titik buoy domain A. "
                                    "Syarat DR-15; pra-registrasi UJI_HOMOGENITAS.md.",
                         file="riset/gambar/f1b_09_homogenitas_l4.png", dibuat=peta.HARI_INI, ringkasan=ring)
    mf.write_text(json.dumps(sorted(man.values(), key=lambda g: g["id"]), ensure_ascii=False, indent=1), encoding="utf-8")
    peta.main(pilih={"-"})


if __name__ == "__main__":
    main()
