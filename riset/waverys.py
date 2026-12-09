"""Pembanding: WAVERYS vs ERA5 (asli & terkalibrasi v0.1) terhadap altimeter IMOS dan buoy KMA domain A. Diagnostik, bukan uji lulus/gagal.

Jalankan dari akar repo:  python riset/waverys.py   (butuh kredensial Copernicus Marine bawaan toolbox, ~/.cdsapirc, cache riset/)

WAVERYS = CMEMS GLOBAL_MULTIYEAR_WAV_001_032, dataset cmems_mod_glo_wav_my_0.2deg_PT3H-i (0,2°, tiap 3 jam, 1980–Sep 2026), variabel VHM0.
Catatan independensi: WAVERYS dan ERA5 sama-sama mengasimilasi Hs altimeter, jadi perbandingan terhadap IMOS bukan uji independen;
ERA5 terkalibrasi bahkan dibuat dari pasangan IMOS yang sama (in-sample). Hakim independen = buoy.
Langkah:
- deret WAVERYS di sel laut terdekat tiap titik (0,2°), diinterpolasi linear dari 3-jam ke per jam agar bisa dipasangkan per jam;
- vs IMOS: pasangan kolokasi titik Incheon 1995–2024 (calib.collocate_point, parameter sama dengan kalibrasi v0.1);
- vs buoy: buoy QC 1–2 + saringan DR-49 (S1 + S4), domain A saja; jam yang sama untuk ketiga produk.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buoy  # noqa: E402
import peta  # noqa: E402
import spike  # noqa: E402
import uji_kalibrasi as uk  # noqa: E402
from swan_hybrid import calib  # noqa: E402
from swan_hybrid.data import imos  # noqa: E402
from swan_hybrid.data.common import BBox  # noqa: E402

R = peta.R
CACHE = R / "cache" / "waverys"
DS = "cmems_mod_glo_wav_my_0.2deg_PT3H-i"
BUOY_A = ["2200101", "2200303", "2200185", "2200307"]


def waverys(lon, lat, t0="1995-01-01", t1="2026-10-01"):
    import copernicusmarine as cm
    out = CACHE / f"waverys_{lon:.3f}_{lat:.3f}.nc"
    if not out.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        cm.subset(dataset_id=DS, variables=["VHM0"], minimum_longitude=lon - 0.3, maximum_longitude=lon + 0.3,
                  minimum_latitude=lat - 0.3, maximum_latitude=lat + 0.3, start_datetime=t0, end_datetime=t1,
                  output_directory=str(CACHE), output_filename=out.name, disable_progress_bar=True)
    with xr.open_dataset(out) as d:
        v = d.VHM0.load()
    ok = np.isfinite(v).mean("time") > 0.9  # sel laut
    la, lo = np.meshgrid(v.latitude.values, v.longitude.values, indexing="ij")
    dist = np.hypot((lo - lon) * np.cos(np.radians(lat)), la - lat)
    dist = np.where(ok.values, dist, np.inf)
    i, j = np.unravel_index(np.argmin(dist), dist.shape)
    s = v.isel(latitude=i, longitude=j).to_series().dropna()
    s.index = pd.to_datetime(s.index)
    jam = pd.date_range(s.index[0], s.index[-1], freq="h")
    return s.reindex(s.index.union(jam)).interpolate("time").reindex(jam), (float(lo[i, j]), float(la[i, j])), round(float(dist[i, j]) * 111.32, 1)


def m(o, x):
    o, x = np.asarray(o, float), np.asarray(x, float)
    e = x - o
    big = o >= 3
    return dict(n=int(o.size), bias=round(float(e.mean()), 3), rmse=round(float(np.sqrt((e ** 2).mean())), 3), r=round(float(np.corrcoef(o, x)[0, 1]), 3),
                si=round(float(np.sqrt((e ** 2).mean()) / o.mean()), 3), p99_rasio=round(float(np.percentile(x, 99) / np.percentile(o, 99)), 3),
                bias_besar=round(float(e[big].mean()), 3) if big.sum() >= 10 else None)


def gambar(path, res_sat, res_buoy, qq):
    plt = peta.plt
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.6), gridspec_kw=dict(width_ratios=[1, 1.25, 1.25]))
    warna = {"ERA5 asli": "#9ca3af", "ERA5 terkalibrasi": "#c2410c", "WAVERYS": "#0e7c86"}
    o, prods = qq
    p = np.linspace(1, 99.9, 60)
    for k, x in prods.items():
        axs[0].plot(np.percentile(o, p), np.percentile(x, p), "o", ms=3.5, color=warna[k], label=k)
    q = max(axs[0].get_xlim()[1], axs[0].get_ylim()[1])
    axs[0].plot([0, q], [0, q], color="#111", lw=0.8); axs[0].set(xlim=(0, q), ylim=(0, q), aspect="equal", xlabel="Kuantil Hs buoy Incheon (m)",
                                                                  ylabel="Kuantil Hs produk (m)")
    axs[0].set_title("Q–Q di Incheon (buoy, saringan S1+S4)", fontsize=9.5); axs[0].legend(fontsize=7.5)
    for ax, key, judul in ((axs[1], "rmse", "RMSE terhadap buoy (m)"), (axs[2], "r", "Korelasi r terhadap buoy")):
        lab = [f"{r['nama']}" for r in res_buoy]
        y = np.arange(len(lab))
        for k, dy in zip(warna, (-0.22, 0, 0.22)):
            vals = [r["produk"][k][key] if k in r["produk"] else np.nan for r in res_buoy]
            ax.barh(y + dy, vals, height=0.2, color=warna[k], label=k)
            for yy, v in zip(y + dy, vals):
                if np.isfinite(v):
                    ax.text(v, yy, f" {v:.2f}", va="center", fontsize=6.8)
        rs = res_sat["produk"]
        ax.barh(len(lab) + 0.4, rs["WAVERYS"][key], height=0.2, color=warna["WAVERYS"])
        ax.barh(len(lab) + 0.4 - 0.22, rs["ERA5 asli"][key], height=0.2, color=warna["ERA5 asli"])
        ax.barh(len(lab) + 0.4 + 0.22, rs["ERA5 terkalibrasi"][key], height=0.2, color=warna["ERA5 terkalibrasi"], hatch="//", edgecolor="white")
        ax.set_yticks(list(y) + [len(lab) + 0.4]); ax.set_yticklabels(lab + ["IMOS (satelit)*"], fontsize=8)
        ax.set_title(judul.replace("buoy", "buoy & IMOS"), fontsize=9.5); ax.grid(axis="x", alpha=0.3); ax.tick_params(labelsize=7.5)
        if key == "r":
            ax.set_xlim(0.5, 1.0)
    axs[1].legend(fontsize=7, loc="lower right")
    fig.suptitle("WAVERYS vs ERA5 terhadap buoy KMA (domain A) dan altimeter IMOS", fontsize=11.5, fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, 0.01, "Buoy QC 1–2 + saringan S1+S4; WAVERYS 0,2° diinterpolasi ke per jam; ERA5 terkalibrasi = v0.1 titik Incheon (hanya untuk buoy lepas pantai). "
             "*Baris IMOS tidak independen: WAVERYS/ERA5 mengasimilasi altimeter dan kalibrasi ERA5 dibuat dari pasangan yang sama (batang bergaris). "
             f"Dibuat {peta.HARI_INI} oleh riset/waverys.py.", fontsize=6.5, color="#444", wrap=True)
    fig.tight_layout(rect=(0, 0.06, 1, 0.94)); fig.savefig(path, dpi=150); plt.close(fig)


def main():
    df = uk.era5()
    prm, _ = uk.kalibrasi(df)
    era_cal = pd.Series(calib.apply(df.hs.values, prm, df.dir.values), index=df.index)
    lon, lat = uk.TITIK
    wv, sel_wv, jarak_wv = waverys(lon, lat)
    # --- vs IMOS (titik Incheon, 1995–2024)
    alt = imos.load(BBox(lon - 1, lat - 1, lon + 1, lat + 1), *uk.KAL, log=lambda s: None)
    col = calib.collocate_point(alt, df.hs[uk.KAL[0]:uk.KAL[1]], lon, lat, "swh_adjusted", 50, 5, 0.5, 20)
    tj = col.time.dt.round("h")
    col["wav"] = wv.reindex(tj).values
    col["cal"] = era_cal.reindex(tj).values
    col = col.dropna()
    res_sat = dict(n=len(col), sel_waverys=sel_wv, produk={"ERA5 asli": m(col.obs, col.model), "ERA5 terkalibrasi": m(col.obs, col["cal"]),
                                                           "WAVERYS": m(col.obs, col["wav"])})
    print("IMOS:", res_sat, flush=True)
    # --- vs buoy domain A
    res_buoy, qq = [], None
    for kode in BUOY_A:
        bdf, nama = spike.baca(kode)
        bdf = bdf.drop(spike.saring(kode), errors="ignore")
        info = next(b for b in json.loads((R / "buoy_inventaris.json").read_text(encoding="utf-8")) if b["kode"] == kode)
        w, sel, jw = waverys(info["lon"], info["lat"])
        te, he, _ = __import__("representatif").era5_hs(info["lon"], info["lat"])
        e5 = pd.Series(he, index=pd.to_datetime(te))
        j = bdf.index.intersection(w.dropna().index).intersection(e5.dropna().index)
        o = bdf.hs[j].values
        prod = {"ERA5 asli": m(o, e5[j].values), "WAVERYS": m(o, w[j].values)}
        if kode in ("2200185", "2200307"):  # titik kalibrasi = titik ERA5 kedua buoy lepas pantai
            prod["ERA5 terkalibrasi"] = m(o, era_cal.reindex(j).values)
        r = dict(kode=kode, nama=nama, jarak_sel_waverys_km=jw, sel_waverys=sel, periode=f"{str(j.min())[:10]} – {str(j.max())[:10]}", produk=prod)
        res_buoy.append(r)
        print(r, flush=True)
        if kode == "2200185":
            qq = (o, {"ERA5 asli": e5[j].values, "ERA5 terkalibrasi": era_cal.reindex(j).values, "WAVERYS": w[j].values})
    (R / "waverys_A.json").write_text(json.dumps(dict(imos=res_sat, buoy=res_buoy), ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    gambar(peta.OUT / "f1b_06_waverys.png", res_sat, res_buoy, qq)
    mf = peta.OUT / "manifest.json"
    man = {g["id"]: g for g in json.loads(mf.read_text(encoding="utf-8"))}
    man["F1b-06"] = dict(id="F1b-06", tahap="F1b · Validasi dengan buoy KMA", judul="WAVERYS vs ERA5 terhadap buoy dan IMOS",
                         keterangan="Pembanding diagnostik: WAVERYS (0,2°) dan ERA5 (asli & terkalibrasi) terhadap buoy domain A (saringan S1+S4) dan "
                                    "altimeter IMOS di titik Incheon. Perbandingan IMOS tidak independen (asimilasi altimeter).",
                         file="riset/gambar/f1b_06_waverys.png", dibuat=peta.HARI_INI,
                         ringkasan={r["nama"]: {k: f"RMSE {v['rmse']}, r {v['r']}" for k, v in r["produk"].items()} for r in res_buoy})
    mf.write_text(json.dumps(sorted(man.values(), key=lambda g: g["id"]), ensure_ascii=False, indent=1), encoding="utf-8")
    peta.main(pilih={"-"})


if __name__ == "__main__":
    main()
