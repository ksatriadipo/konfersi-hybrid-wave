"""F1b-08 — uji data angin terhadap buoy KMA domain A, mengikuti pra-registrasi UJI_ANGIN.md (commit 10845ff).

Jalankan dari akar repo:  python riset/angin.py
Pembanding: ERA5 asli, ERA5 + koreksi angin v0.1 (QM global dari angin altimeter IMOS di titik ERA5), CMEMS L4 012_006 (0,125°).
Buoy: WSPD QC 1–2; tinggi anemometer tidak tercatat → utama z = 4 m (asumsi AI), sensitivitas 3 m, 5 m, dan tanpa penyesuaian.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import peta  # noqa: E402
import uji_kalibrasi as uk  # noqa: E402
from swan_hybrid import calib  # noqa: E402
from swan_hybrid.data import imos  # noqa: E402
from swan_hybrid.data.common import BBox  # noqa: E402

R = peta.R
BUOY_A = ["2200101", "2200303", "2200185", "2200307"]
Z0 = 0.0002
Z_UTAMA, Z_SENS = 4.0, (3.0, 5.0, None)
L4 = "cmems_obs-wind_glo_phy_my_l4_0.125deg_PT1H"


def faktor(z):
    """Profil log netral: U10 / Uz."""
    return 1.0 if z is None else np.log(10 / Z0) / np.log(z / Z0)


def buoy_angin(kode):
    with xr.open_dataset(R / "cache" / "buoy" / f"GL_TS_MO_{kode}.nc") as d:
        w, q = d.WSPD.values, d.WSPD_QC.values
        w = np.where(np.isin(q, [1, 2]), w, np.nan)
        with np.errstate(all="ignore"):
            s = pd.Series(np.nanmean(w, axis=1), index=pd.to_datetime(d.TIME.values).round("h"))
        nama = str(d.attrs.get("platform_name", "")).strip()
    s = s.dropna()
    return s[~s.index.duplicated()], nama


def era5_uv(lon, lat):
    import cdsapi
    out = R / "cache" / "era5" / f"era5_u10v10_{lon:.3f}_{lat:.3f}_1995-01-01_2026-11-30.nc"
    if not out.exists():
        cdsapi.Client(quiet=True).retrieve("reanalysis-era5-single-levels-timeseries", {
            "variable": ["10m_u_component_of_wind", "10m_v_component_of_wind"], "location": {"longitude": lon, "latitude": lat},
            "date": ["1995-01-01/2026-11-30"], "data_format": "netcdf"}).download(str(out))
    import zipfile
    if zipfile.is_zipfile(out):
        dd = out.with_suffix("")
        if not dd.exists():
            zipfile.ZipFile(out).extractall(dd)
        ds = xr.merge([xr.open_dataset(p).load() for p in sorted(dd.glob("*.nc"))], compat="override")
    else:
        ds = xr.open_dataset(out).load()
    tn = "valid_time" if "valid_time" in ds else "time"
    u = np.hypot(ds["u10"].values.ravel(), ds["v10"].values.ravel())
    return pd.Series(u, index=pd.to_datetime(ds[tn].values)).dropna(), (float(ds.longitude), float(ds.latitude))


def koreksi_v01(u, lon, lat):
    alt = imos.load(BBox(lon - 1, lat - 1, lon + 1, lat + 1), *uk.KAL, log=lambda s: None)
    col = calib.collocate_point(alt, u[uk.KAL[0]:uk.KAL[1]], lon, lat, "wspd", 25, 5, 0.5, 20)
    if len(col) < 60:
        return None, dict(n=len(col), catatan="< 60 pasangan: koreksi tidak tersedia (perilaku v0.1)")
    a, b = calib.qm_fit(col.model.values, col.obs.values)
    return {"global": (a, b)}, dict(n=len(col), a=round(a, 3), b=round(b, 3))


def l4(lon, lat):
    import copernicusmarine as cm
    out = R / "cache" / "angin_l4" / f"l4_{lon:.3f}_{lat:.3f}.nc"
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        cm.subset(dataset_id=L4, variables=["eastward_wind", "northward_wind"], minimum_longitude=lon - 0.2, maximum_longitude=lon + 0.2,
                  minimum_latitude=lat - 0.2, maximum_latitude=lat + 0.2, start_datetime="2023-01-01", end_datetime="2026-07-21T23:00:00",
                  output_directory=str(out.parent), output_filename=out.name, disable_progress_bar=True)
    with xr.open_dataset(out) as d:
        sp = np.hypot(d.eastward_wind, d.northward_wind).load()
    ok = (np.isfinite(sp).mean("time") > 0.5).values
    la, lo = np.meshgrid(sp.latitude.values, sp.longitude.values, indexing="ij")
    dist = np.where(ok, np.hypot((lo - lon) * np.cos(np.radians(lat)), la - lat), np.inf)
    i, j = np.unravel_index(np.argmin(dist), dist.shape)
    s = sp.isel(latitude=i, longitude=j).to_series().dropna()
    s.index = pd.to_datetime(s.index).round("h")
    return s[~s.index.duplicated()], (float(lo[i, j]), float(la[i, j])), round(float(dist[i, j]) * 111.32, 1)


def m(o, x):
    e = x - o
    k, kk = o >= 10, o >= 15
    return dict(n=int(o.size), bias=round(float(e.mean()), 3), rmse=round(float(np.sqrt((e ** 2).mean())), 3), r=round(float(np.corrcoef(o, x)[0, 1]), 3),
                p99_rasio=round(float(np.percentile(x, 99) / np.percentile(o, 99)), 3), n_kuat=int(k.sum()),
                bias_kuat=round(float(e[k].mean()), 3) if k.sum() >= 30 else None, n_sangat_kuat=int(kk.sum()),
                bias_sangat_kuat=round(float(e[kk].mean()), 3) if kk.sum() >= 30 else None)


def gambar(path, res, seri):
    plt = peta.plt
    warna = {"ERA5 asli": "#9ca3af", "ERA5 + koreksi v0.1": "#c2410c", "L4 012_006": "#6b4fbb"}
    fig, axs = plt.subplots(1, len(seri) + 1, figsize=(4.2 * (len(seri) + 1), 4.4))
    p = np.linspace(1, 99.9, 60)
    for ax, (kode, (o, prods)) in zip(axs, seri.items()):
        for k, x in prods.items():
            ax.plot(np.percentile(o, p), np.percentile(x, p), "o", ms=3, color=warna[k], label=k)
        q = max(ax.get_xlim()[1], ax.get_ylim()[1])
        ax.plot([0, q], [0, q], color="#111", lw=0.8); ax.set(xlim=(0, q), ylim=(0, q), aspect="equal")
        nm = next(r["nama"] for r in res if r["kode"] == kode)
        ax.set_title(f"{kode} {nm}", fontsize=9.5); ax.set_xlabel("U10 buoy, z = 4 m → 10 m (m/s)", fontsize=8); ax.tick_params(labelsize=7.5)
    axs[0].set_ylabel("U10 produk (m/s)", fontsize=8); axs[0].legend(fontsize=7)
    ax = axs[-1]
    lab, y = [], 0
    for r in res:
        for zk, ls in (("z3", 0.25), ("z4", 0), ("z5", -0.25)):
            for k, c in warna.items():
                v = r["hasil"][zk]["produk"].get(k, {}).get("bias_kuat")
                if v is not None:
                    ax.plot(v, y + ls, "o" if zk == "z4" else "|", color=c, ms=6 if zk == "z4" else 9)
        lab.append(r["nama"]); y += 1
    ax.axvline(0, color="#111", lw=0.8); ax.set_yticks(range(len(lab))); ax.set_yticklabels(lab, fontsize=8); ax.invert_yaxis()
    ax.set_xlabel("Bias pada U10 buoy ≥ 10 m/s (m/s)", fontsize=8); ax.grid(alpha=0.3); ax.tick_params(labelsize=7.5)
    ax.set_title("Bias angin kuat (titik = z 4 m; garis = z 3 & 5 m)", fontsize=9.5)
    fig.suptitle("Uji data angin terhadap buoy KMA domain A: ERA5 asli, ERA5 + koreksi v0.1, CMEMS L4 012_006", fontsize=11.5, fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, 0.01, "Buoy WSPD QC 1–2; tinggi anemometer tidak tercatat, diasumsikan 4 m (profil log, z0 = 0,0002 m), sensitivitas 3–5 m. "
             f"L4 = stress-equivalent wind. Pra-registrasi UJI_ANGIN.md (10845ff). Dibuat {peta.HARI_INI} oleh riset/angin.py.", fontsize=6.5, color="#444", wrap=True)
    fig.tight_layout(rect=(0, 0.05, 1, 0.93)); fig.savefig(path, dpi=150); plt.close(fig)


def main():
    inv = {b["kode"]: b for b in json.loads((R / "buoy_inventaris.json").read_text(encoding="utf-8"))}
    res, seri = [], {}
    for kode in BUOY_A:
        b = inv[kode]
        ob, nama = buoy_angin(kode)
        e5, titik = era5_uv(b["lon"], b["lat"])
        prm, kinfo = koreksi_v01(e5, *titik)
        e5c = pd.Series(calib.apply(e5.values, prm), index=e5.index) if prm else None
        w4, sel4, j4 = l4(b["lon"], b["lat"])
        j = ob.index.intersection(e5.index).intersection(w4.index)
        r = dict(kode=kode, nama=nama, titik_era5=titik, sel_l4=sel4, jarak_l4_km=j4, koreksi_v01=kinfo, n_jam=int(len(j)),
                 periode=f"{str(j.min())[:10]} – {str(j.max())[:10]}", hasil={})
        for z in (Z_UTAMA,) + Z_SENS:
            o = ob[j].values * faktor(z)
            prods = {"ERA5 asli": e5[j].values, "L4 012_006": w4[j].values}
            if e5c is not None:
                prods["ERA5 + koreksi v0.1"] = e5c[j].values
            key = "tanpa" if z is None else f"z{int(z)}"
            r["hasil"][key] = dict(faktor=round(float(faktor(z)), 4), produk={k: m(o, x) for k, x in prods.items()})
            if z == Z_UTAMA:
                seri[kode] = (o, prods)
        res.append(r)
        print(kode, nama, "n", len(j), {k: (v["bias"], v["rmse"], v["r"], v["bias_kuat"]) for k, v in r["hasil"]["z4"]["produk"].items()}, flush=True)
    (R / "angin_A.json").write_text(json.dumps(dict(pra_registrasi="10845ff", z0=Z0, buoy=res), ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    gambar(peta.OUT / "f1b_08_angin.png", res, seri)
    mf = peta.OUT / "manifest.json"
    man = {g["id"]: g for g in json.loads(mf.read_text(encoding="utf-8"))}
    man["F1b-08"] = dict(id="F1b-08", tahap="F1b · Validasi dengan buoy KMA", judul="Uji data angin terhadap buoy domain A",
                         keterangan="ERA5 asli, ERA5 + koreksi angin v0.1, dan CMEMS L4 012_006 dibandingkan dengan angin buoy KMA domain A "
                                    "(tinggi anemometer diasumsikan 4 m, sensitivitas 3–5 m). Pra-registrasi UJI_ANGIN.md.",
                         file="riset/gambar/f1b_08_angin.png", dibuat=peta.HARI_INI,
                         ringkasan={r["nama"]: {k: f"RMSE {v['rmse']}, bias kuat {v['bias_kuat']}" for k, v in r["hasil"]["z4"]["produk"].items()} for r in res})
    mf.write_text(json.dumps(sorted(man.values(), key=lambda g: g["id"]), ensure_ascii=False, indent=1), encoding="utf-8")
    peta.main(pilih={"-"})


if __name__ == "__main__":
    main()
