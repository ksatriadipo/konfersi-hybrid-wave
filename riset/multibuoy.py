"""F1b-07 — uji kalibrasi v0.1 di banyak buoy, mengikuti pra-registrasi UJI_MULTIBUOY.md (commit c3ab48a). Diagnostik, tanpa penyetelan.

Jalankan dari akar repo:  python riset/multibuoy.py         (bisa diulang; hasil per buoy disimpan di riset/cache/multibuoy/)
Butuh: ~/.cdsapirc, kredensial Copernicus Marine bawaan toolbox, paket swan_hybrid v0.1.
"""
import json
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import peta  # noqa: E402
import spike  # noqa: E402
import uji_kalibrasi as uk  # noqa: E402
import waverys as W  # noqa: E402
from swan_hybrid import calib  # noqa: E402
from swan_hybrid.data import imos  # noqa: E402
from swan_hybrid.data.common import BBox  # noqa: E402

R = peta.R
OUT = R / "cache" / "multibuoy"
URL = ("https://s3.waw3-1.cloudferro.com/mdl-native-01/native/INSITU_GLO_PHYBGCWAV_DISCRETE_MYNRT_013_030/"
       "cmems_obs-ins_glo_phybgcwav_mynrt_na_irr_202311/history/MO/GL_TS_MO_{}.nc")
DOM_C = (125.55, 34.3, 126.45, 35.05)
DOM_A_BUOY = {"2200101", "2200303", "2200185", "2200307"}
T_END = "2026-09-30 23:00"
TARGET = uk.TARGET


def kandidat():
    d = pd.read_csv(R / "buoy_cmems_asia.csv", comment="#", dtype={"code": str})
    d = d[d.jenis == "tetap"].copy()
    d["lat"], d["lon"] = (d.lat_min + d.lat_max) / 2, (d.lon_min + d.lon_max) / 2
    lo = d.lon.clip(DOM_C[0], DOM_C[2]); la = d.lat.clip(DOM_C[1], DOM_C[3])
    d["km_C"] = 111.32 * np.hypot((d.lon - lo) * np.cos(np.radians(d.lat)), d.lat - la)
    keluar = d[(d.km_C < 100) | d.code.isin(DOM_A_BUOY)]
    return d[(d.km_C >= 100) & ~d.code.isin(DOM_A_BUOY)].reset_index(drop=True), keluar


def laut_kuning(lon, lat):
    return lon <= 127.0 and lat >= 33.0


def baca_buoy(kode, lon, lat):
    f = peta.unduh(URL.format(kode), R / "cache" / "buoy" / f"GL_TS_MO_{kode}.nc")
    with xr.open_dataset(f) as d:
        var = next(v for v in ("VHM0", "VAVH", "VGHS") if v in d and np.isfinite(d[v].values).any())
        hs = d[var].values
        j = int(np.argmax(np.isfinite(hs).sum(0))) if hs.ndim == 2 else None
        g = (lambda v: d[v].values[:, j] if j is not None else d[v].values)
        df = pd.DataFrame({"hs": g(var), "qc": g(var + "_QC"), "tp": g("VTPK") if "VTPK" in d else np.nan},
                          index=pd.to_datetime(d.TIME.values).round("h"))
        nama = str(d.attrs.get("platform_name", "")).strip()
    df = df[np.isfinite(df.hs) & df.qc.isin([1, 2]) & (df.index <= pd.Timestamp(T_END))]
    df = df[~df.index.duplicated()]
    if len(df) < 2:  # tidak ada data valid: dikeluarkan oleh aturan 3, tanpa saringan
        return df, dict(var=var, nama=nama, s1=0, s4=0, s4_dipakai=laut_kuning(lon, lat))
    # DR-49: S1 di semua buoy; S4 hanya Laut Kuning
    n3 = spike.tetangga(df.hs, 3)
    with np.errstate(all="ignore"):
        med3 = np.nanmedian(n3, axis=1)
    s1 = (np.isfinite(n3).sum(1) >= 2) & (np.abs(df.hs.values - med3) > 3.0)
    s4 = (np.isfinite(df.tp.values) & (df.tp.values >= 20)) if laut_kuning(lon, lat) else np.zeros(len(df), bool)
    return df[~(s1 | s4)], dict(var=var, nama=nama, s1=int(s1.sum()), s4=int(s4.sum()), s4_dipakai=laut_kuning(lon, lat))


def era5(lon, lat):
    import cdsapi
    out = R / "cache" / "era5" / f"era5_swh_mwd_{lon:.3f}_{lat:.3f}_1995-01-01_2026-11-30.nc"
    if not out.exists():
        cdsapi.Client(quiet=True).retrieve("reanalysis-era5-single-levels-timeseries", {
            "variable": ["significant_height_of_combined_wind_waves_and_swell", "mean_wave_direction"],
            "location": {"longitude": lon, "latitude": lat}, "date": ["1995-01-01/2026-11-30"], "data_format": "netcdf"}).download(str(out))
    import zipfile
    if zipfile.is_zipfile(out):
        dd = out.with_suffix("")
        if not dd.exists():
            zipfile.ZipFile(out).extractall(dd)
        ds = xr.merge([xr.open_dataset(p).load() for p in sorted(dd.glob("*.nc"))], compat="override")
    else:
        ds = xr.open_dataset(out).load()
    tn = "valid_time" if "valid_time" in ds else "time"
    df = pd.DataFrame({"hs": ds["swh"].values.ravel(), "dir": ds["mwd"].values.ravel()}, index=pd.to_datetime(ds[tn].values)).dropna()
    return df, (float(ds.longitude), float(ds.latitude))


def era5_laut(lon, lat):
    """Sel ERA5 terdekat; bila daratan (Hs kosong), sel laut terdekat dalam ≤ 1° (langkah grid gelombang 0,5°).
    Penyimpangan pra-registrasi (dicatat di UJI_MULTIBUOY.md), setara aturan v0.1 yang menggeser titik batas ke laut (batasan #2)."""
    e5, titik = era5(lon, lat)
    if len(e5):
        return e5, titik, 0.0
    cand = sorted(((dx, dy) for dx in (-1, -0.5, 0, 0.5, 1) for dy in (-1, -0.5, 0, 0.5, 1) if (dx, dy) != (0, 0)),
                  key=lambda v: np.hypot(v[0] * np.cos(np.radians(lat)), v[1]))
    coba = set()
    for dx, dy in cand:
        tx, ty = round((titik[0] + dx) * 2) / 2, round((titik[1] + dy) * 2) / 2
        if (tx, ty) in coba:
            continue
        coba.add((tx, ty))
        e5, t2 = era5(tx, ty)
        if len(e5):
            return e5, t2, round(float(111.32 * np.hypot((t2[0] - lon) * np.cos(np.radians(lat)), t2[1] - lat)), 1)
    return e5, titik, None


def kalibrasi(df, lon, lat):
    """Alur calibrate_auto v0.1 untuk satu titik (sama dengan uji_kalibrasi.kalibrasi, titik sebagai argumen)."""
    alt = imos.load(BBox(lon - 1, lat - 1, lon + 1, lat + 1), *uk.KAL, log=lambda s: None)
    s = df["hs"][uk.KAL[0]:uk.KAL[1]]
    col = calib.collocate_point(alt, s, lon, lat, "swh_adjusted", 50, 5, 0.5, 20)
    pantai = 20
    if len(col) < 100:
        col = calib.collocate_point(alt, s, lon, lat, "swh_adjusted", 50, 5, 0.5, 0); pantai = 0
    if len(col) < 60:
        return None, dict(n_lintasan=len(col), catatan="kalibrasi tidak tersedia (< 60 lintasan)")
    col["dir"] = df["dir"].reindex(col.time.dt.round("h")).values
    col = col.dropna()
    ev = col.time.dt.year % 2 == 0
    pdir = calib.fit_directional(col[ev].model.values, col[ev].obs.values, col[ev].dir.values)
    n_ok = sum(not v["fallback"] for v in pdir["sectors"].values())
    final = calib.fit_directional(col.model.values, col.obs.values, col.dir.values) if n_ok >= 3 else \
        {"global": calib.qm_fit(col.model.values, col.obs.values)}
    return final, dict(n_lintasan=len(col), syarat_pantai_km=pantai, bentuk="per sektor" if "sectors" in final else "global")


def lulus(mm):
    if mm is None:
        return None
    return dict(bias=abs(mm["bias"]) <= TARGET["bias"], p99=TARGET["p99"][0] <= mm["p99_rasio"] <= TARGET["p99"][1],
                bias_besar=None if mm["bias_besar"] is None else abs(mm["bias_besar"]) <= TARGET["bias_besar"])


def satu(row):
    f = OUT / f"{row.code}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    r = dict(kode=row.code, wilayah=row.wilayah, lon=round(row.lon, 3), lat=round(row.lat, 3), institusi=row.institusi)
    try:
        bdf, info = baca_buoy(row.code, row.lon, row.lat)
        r.update(info, n_valid=int(len(bdf)))
        if len(bdf) < 8766:
            r["status"] = "dikeluarkan: < 1 tahun data valid"
        else:
            e5, titik, jarak_e5 = era5_laut(row.lon, row.lat)
            if not len(e5):
                raise_status = "dikeluarkan: ERA5 kosong dalam 1° (daratan)"
                r["status"] = raise_status
                OUT.mkdir(parents=True, exist_ok=True)
                f.write_text(json.dumps(r, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
                return r
            r["jarak_era5_km"] = jarak_e5
            prm, kinfo = kalibrasi(e5, *titik)
            wv, sel_wv, jw = W.waverys(row.lon, row.lat)
            j = bdf.index.intersection(e5.index).intersection(wv.dropna().index)
            if len(j) < 8766:
                r["status"] = f"dikeluarkan: < 1 tahun jam bersama buoy–ERA5–WAVERYS ({len(j)})"
                OUT.mkdir(parents=True, exist_ok=True)
                f.write_text(json.dumps(r, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
                return r
            o = bdf.hs[j].values
            prod = {"ERA5 asli": W.m(o, e5.hs[j].values), "WAVERYS": W.m(o, wv[j].values)}
            if prm is not None:
                prod["ERA5 terkalibrasi"] = W.m(o, calib.apply(e5.hs[j].values, prm, e5.dir[j].values if "sectors" in prm else None))
            r.update(status="diuji", titik_era5=titik, kalibrasi=kinfo, sel_waverys=sel_wv, jarak_waverys_km=jw, n_pasangan=int(len(j)),
                     periode=f"{str(j.min())[:10]} – {str(j.max())[:10]}", produk=prod, lulus=lulus(prod.get("ERA5 terkalibrasi")))
    except Exception as ex:  # noqa: BLE001
        r.update(status=f"gagal: {type(ex).__name__}: {str(ex)[:160]}")
        traceback.print_exc()
    OUT.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(r, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    return r


def ringkas(res):
    uji = [r for r in res if r["status"] == "diuji"]
    out = {}
    for w in sorted({r["wilayah"] for r in uji}):
        g = [r for r in uji if r["wilayah"] == w]
        kal = [r for r in g if "ERA5 terkalibrasi" in r["produk"]]
        med = {k: round(float(np.median([r["produk"][k]["rmse"] for r in g if k in r["produk"]])), 3) if any(k in r["produk"] for r in g) else None
               for k in ("ERA5 asli", "ERA5 terkalibrasi", "WAVERYS")}
        out[w] = dict(n_buoy=len(g), n_kalibrasi=len(kal), median_rmse=med,
                      lulus_bias=sum(r["lulus"]["bias"] for r in kal), lulus_p99=sum(r["lulus"]["p99"] for r in kal),
                      lulus_besar=sum(bool(r["lulus"]["bias_besar"]) for r in kal), n_besar=sum(r["lulus"]["bias_besar"] is not None for r in kal),
                      kal_lebih_baik_dari_asli=sum(r["produk"]["ERA5 terkalibrasi"]["rmse"] < r["produk"]["ERA5 asli"]["rmse"] for r in kal),
                      kal_lebih_baik_dari_waverys=sum(r["produk"]["ERA5 terkalibrasi"]["rmse"] < r["produk"]["WAVERYS"]["rmse"] for r in kal))
    return out


def gambar(path, res):
    plt = peta.plt
    uji = [r for r in res if r["status"] == "diuji"]
    uji.sort(key=lambda r: (r["wilayah"], r["produk"]["ERA5 asli"]["rmse"]))
    warna = {"ERA5 asli": "#9ca3af", "ERA5 terkalibrasi": "#c2410c", "WAVERYS": "#0e7c86"}
    fig, axs = plt.subplots(1, 2, figsize=(14, 0.24 * len(uji) + 2.4), gridspec_kw=dict(width_ratios=[1.5, 1]))
    y = np.arange(len(uji))
    for k, mk in zip(warna, ("o", "D", "s")):
        axs[0].plot([r["produk"].get(k, {}).get("rmse", np.nan) for r in uji], y, mk, color=warna[k], ms=4.5, label=k, ls="none")
        axs[1].plot([r["produk"].get(k, {}).get("p99_rasio", np.nan) for r in uji], y, mk, color=warna[k], ms=4.5, label=k, ls="none")
    lab = [f"{r['kode']} {r['nama'][:14]} · {r['wilayah'].split(' ')[0]}" for r in uji]
    for ax in axs:
        ax.set_yticks(y); ax.set_yticklabels(lab, fontsize=6.8); ax.invert_yaxis(); ax.grid(alpha=0.3); ax.tick_params(axis="x", labelsize=7.5)
        for i in range(1, len(uji)):
            if uji[i]["wilayah"] != uji[i - 1]["wilayah"]:
                ax.axhline(i - 0.5, color="#111", lw=0.6)
    axs[1].set_yticklabels([])
    axs[1].axvspan(0.95, 1.05, color="#1f7a4d", alpha=0.12)
    axs[0].set_xlabel("RMSE Hs terhadap buoy (m)", fontsize=8); axs[1].set_xlabel("Rasio P99 produk / buoy (hijau = target 0,95–1,05)", fontsize=8)
    axs[0].legend(fontsize=7.5, loc="lower right")
    fig.suptitle(f"Kalibrasi v0.1 di {len(uji)} buoy: ERA5 asli, ERA5 terkalibrasi, WAVERYS (pra-registrasi c3ab48a)",
                 fontsize=11.5, fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, 0.005, "Buoy tetap CMEMS ≥ 100 km dari domain C, bukan buoy domain A, ≥ 1 tahun data valid; QC 1–2 + S1 (+ S4 khusus Laut Kuning). "
             f"Kalibrasi per titik ERA5 terdekat dengan kode v0.1 apa adanya. Dibuat {peta.HARI_INI} oleh riset/multibuoy.py.",
             fontsize=6.5, color="#444", wrap=True)
    fig.tight_layout(rect=(0, 0.02, 1, 0.96)); fig.savefig(path, dpi=150); plt.close(fig)


def main():
    kand, keluar = kandidat()
    print(f"kandidat {len(kand)}; dikeluarkan aturan 2: {len(keluar)} ({', '.join(keluar.code)})", flush=True)
    res = []
    for i, row in kand.iterrows():
        r = satu(row)
        res.append(r)
        p = r.get("produk", {})
        print(f"[{i + 1}/{len(kand)}] {row.code} {row.wilayah}: {r['status']}"
              + (f" | RMSE asli {p['ERA5 asli']['rmse']}, kal {p.get('ERA5 terkalibrasi', {}).get('rmse')}, WAVERYS {p['WAVERYS']['rmse']}" if p else ""), flush=True)
    rk = ringkas(res)
    (R / "multibuoy.json").write_text(json.dumps(dict(pra_registrasi="c3ab48a", dikeluarkan_aturan2=keluar.code.tolist(), ringkasan=rk, buoy=res),
                                                 ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(json.dumps(rk, ensure_ascii=False, indent=1), flush=True)
    gambar(peta.OUT / "f1b_07_multibuoy.png", res)
    mf = peta.OUT / "manifest.json"
    man = {g["id"]: g for g in json.loads(mf.read_text(encoding="utf-8"))}
    man["F1b-07"] = dict(id="F1b-07", tahap="F1b · Validasi dengan buoy KMA", judul="Kalibrasi v0.1 di banyak buoy (Korea, Taiwan, Australia, Pasifik)",
                         keterangan="RMSE dan rasio P99 ERA5 asli, ERA5 terkalibrasi, dan WAVERYS terhadap semua buoy yang lolos aturan pra-registrasi "
                                    "(UJI_MULTIBUOY.md). Kalibrasi v0.1 per titik, tanpa penyetelan.",
                         file="riset/gambar/f1b_07_multibuoy.png", dibuat=peta.HARI_INI,
                         ringkasan={w: f"{v['n_buoy']} buoy; median RMSE asli {v['median_rmse']['ERA5 asli']}, kal {v['median_rmse']['ERA5 terkalibrasi']}, "
                                       f"WAVERYS {v['median_rmse']['WAVERYS']}" for w, v in rk.items()})
    mf.write_text(json.dumps(sorted(man.values(), key=lambda g: g["id"]), ensure_ascii=False, indent=1), encoding="utf-8")
    peta.main(pilih={"-"})


if __name__ == "__main__":
    main()
