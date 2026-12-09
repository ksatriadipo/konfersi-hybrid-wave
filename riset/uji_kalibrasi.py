"""F1b langkah 4 — uji kalibrasi v0.1 (QM linear per sektor dari altimeter IMOS) terhadap buoy lepas pantai domain A.

Jalankan dari akar repo:  python riset/uji_kalibrasi.py
Butuh paket swan_hybrid pada tag v0.1-exploratory-prototype (HYBRID_WAVE_SRC atau ../UI Simulation/swan_hybrid) dan ~/.cdsapirc.

Prosedur = Pipeline.calibrate_auto() v0.1, dipanggil lewat fungsi paket yang sama (tanpa penyetelan):
  altimeter IMOS QC 1–2 dalam kotak titik ±1°, 1995–2024 → collocate_point(R 50 km, ≥ 5 titik, ±0,5 jam, ≥ 20 km dari pantai;
  bila < 100 pasangan ulang tanpa syarat pantai; < 60 → kalibrasi dilewati) → fit_directional pada tahun genap, uji pada ganjil →
  fit final: per sektor bila ≥ 3 sektor punya ≥ 40 sampel, selain itu global → apply() ke Hs ERA5 dengan arah mwd.
Penilaian: buoy KMA QC 1–2 (2200185, 2200307) — TIDAK pernah dipakai dalam kalibrasi.
Target terkunci sebelum hasil dilihat (commit 6866d3d, kartu F1b): |bias| ≤ 0,05 m; rasio P99 0,95–1,05; |bias| Hs ≥ 3 m ≤ 0,3 m.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buoy  # noqa: E402
import peta  # noqa: E402
import spike as saringan  # noqa: E402

R = peta.R
SRC = Path(os.environ.get("HYBRID_WAVE_SRC", peta.ROOT.parent / "UI Simulation" / "swan_hybrid"))
sys.path.insert(0, str(SRC))
from swan_hybrid import calib  # noqa: E402
from swan_hybrid.data import imos  # noqa: E402
from swan_hybrid.data.common import BBox  # noqa: E402

TITIK = (125.5, 37.0)  # titik grid ERA5 terdekat untuk 2200185 dan 2200307 (F1b-03)
BUOY = ["2200185", "2200307"]
KAL = ("1995-01-01", "2024-12-31")
TARGET = dict(bias=0.05, p99=(0.95, 1.05), bias_besar=0.3, ambang_besar=3.0)


def era5():
    import cdsapi
    out = R / "cache" / "era5" / f"era5_swh_mwd_{TITIK[0]}_{TITIK[1]}_1995-01-01_2026-11-30.nc"
    if not out.exists():
        cdsapi.Client(quiet=True).retrieve("reanalysis-era5-single-levels-timeseries", {
            "variable": ["significant_height_of_combined_wind_waves_and_swell", "mean_wave_direction"],
            "location": {"longitude": TITIK[0], "latitude": TITIK[1]}, "date": ["1995-01-01/2026-11-30"],
            "data_format": "netcdf"}).download(str(out))
    import xarray as xr
    import zipfile
    if zipfile.is_zipfile(out):
        d = out.with_suffix("")
        if not d.exists():
            zipfile.ZipFile(out).extractall(d)
        ds = xr.merge([xr.open_dataset(p).load() for p in sorted(d.glob("*.nc"))], compat="override")
    else:
        ds = xr.open_dataset(out).load()
    tn = "valid_time" if "valid_time" in ds else "time"
    return pd.DataFrame({"hs": ds["swh"].values.ravel(), "dir": ds["mwd"].values.ravel()}, index=pd.to_datetime(ds[tn].values)).dropna()


def kalibrasi(df):
    """Salinan alur Pipeline.calibrate_auto() v0.1 untuk satu titik (fungsi paket, parameter apa adanya)."""
    lon, lat = TITIK
    alt = imos.load(BBox(lon - 1, lat - 1, lon + 1, lat + 1), *KAL, log=print)
    s = df["hs"][KAL[0]:KAL[1]]
    col = calib.collocate_point(alt, s, lon, lat, "swh_adjusted", 50, 5, 0.5, 20)
    syarat_pantai = 20
    if len(col) < 100:
        col = calib.collocate_point(alt, s, lon, lat, "swh_adjusted", 50, 5, 0.5, 0); syarat_pantai = 0
    if len(col) < 60:
        return None, dict(n=len(col), catatan="< 60 lintasan: kalibrasi dilewati (perilaku v0.1)")
    col["dir"] = df["dir"].reindex(col.time.dt.round("h")).values
    col = col.dropna()
    # disimpan untuk contoh hitungan di tab Calculation (tidak memengaruhi kalibrasi)
    col.to_csv(R / "kolokasi_titik_incheon.csv", index=False)
    d = np.hypot((alt.lon - lon) * np.cos(np.deg2rad(lat)), alt.lat - lat) * calib.KM_PER_DEG
    a = alt[(d <= 50) & (alt.distance_to_coast >= syarat_pantai * 1000) & alt.swh_adjusted.notna()].copy()
    a["d_km"] = d[a.index]
    a["pass"] = calib.passes(a)
    t_contoh = col.loc[col.obs.idxmax(), "time"]  # lintasan dengan Hs satelit tertinggi (kondisi badai)
    g = a[a["pass"] == a.loc[(a.time - t_contoh).abs().idxmin(), "pass"]]
    g.assign(w=np.clip(1 - g.d_km / 50, 1e-3, None))[["time", "satellite", "lon", "lat", "d_km", "w", "swh_adjusted"]] \
        .to_csv(R / "contoh_lintasan_incheon.csv", index=False)
    ev = col.time.dt.year % 2 == 0
    pdir = calib.fit_directional(col[ev].model.values, col[ev].obs.values, col[ev].dir.values)
    n_ok = sum(not v["fallback"] for v in pdir["sectors"].values())
    final = calib.fit_directional(col.model.values, col.obs.values, col.dir.values) if n_ok >= 3 else \
        {"global": calib.qm_fit(col.model.values, col.obs.values)}
    info = dict(n_lintasan=len(col), syarat_pantai_km=syarat_pantai, misi=sorted(alt.satellite.unique().tolist()),
                sektor_valid_tahun_genap=n_ok, bentuk="per sektor" if "sectors" in final else "global",
                parameter={k: dict(n=v["n"], a=round(v["ab"][0], 3), b=round(v["ab"][1], 3), fallback=v["fallback"])
                           for k, v in final.get("sectors", {}).items()} or {"global": [round(x, 3) for x in final["global"]]})
    return final, info


def nilai(o, m):
    e = m - o
    besar = o >= TARGET["ambang_besar"]
    out = dict(n=int(o.size), bias=round(float(e.mean()), 3), rmse=round(float(np.sqrt((e ** 2).mean())), 3),
               r=round(float(np.corrcoef(o, m)[0, 1]), 3), p99_rasio=round(float(np.percentile(m, 99) / np.percentile(o, 99)), 3),
               n_besar=int(besar.sum()), bias_besar=round(float(e[besar].mean()), 3) if besar.sum() >= 10 else None)
    out["lulus"] = dict(bias=abs(out["bias"]) <= TARGET["bias"],
                        p99=TARGET["p99"][0] <= out["p99_rasio"] <= TARGET["p99"][1],
                        bias_besar=None if out["bias_besar"] is None else abs(out["bias_besar"]) <= TARGET["bias_besar"])
    return out


def gambar(path, hasil):
    plt = peta.plt
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.4))
    kel = np.arange(0, 4.51, 0.5)
    for h, c in zip(hasil, ["#c2410c", "#64748b"]):
        o, mr, mc = (np.array(h[k]) for k in ("_o", "_raw", "_cal"))
        p = np.linspace(1, 99.9, 60)
        axs[0].plot(np.percentile(o, p), np.percentile(mr, p), "o", ms=3, mfc="none", color=c, label=f"{h['kode']} ERA5 asli")
        axs[0].plot(np.percentile(o, p), np.percentile(mc, p), "o", ms=3.5, color=c, label=f"{h['kode']} ERA5 terkalibrasi")
        for arr, ls in ((mr, "--"), (mc, "-")):
            mid, bs = [], []
            for a, b in zip(kel[:-1], kel[1:]):
                s = (o >= a) & (o < b)
                if s.sum() >= 30:
                    mid.append((a + b) / 2); bs.append((arr[s] - o[s]).mean())
            axs[1].plot(mid, bs, ls, marker="o", ms=3.5, color=c, label=f"{h['kode']} {'asli' if ls == '--' else 'terkalibrasi'}")
    q = max(axs[0].get_xlim()[1], axs[0].get_ylim()[1])
    axs[0].plot([0, q], [0, q], color="#111", lw=0.8); axs[0].set(xlim=(0, q), ylim=(0, q), aspect="equal",
                                                                  xlabel="Kuantil Hs buoy (m)", ylabel="Kuantil Hs ERA5 (m)")
    axs[0].set_title("Q–Q sebelum (kosong) dan sesudah (isi) kalibrasi", fontsize=9.5); axs[0].legend(fontsize=6.8)
    axs[1].axhline(0, color="#111", lw=0.8)
    for y in (TARGET["bias_besar"], -TARGET["bias_besar"]):
        axs[1].axhline(y, color="#1f7a4d", lw=0.8, ls=":")
    axs[1].axvspan(TARGET["ambang_besar"], kel[-1], color="#1f7a4d", alpha=0.06)
    axs[1].set(xlabel="Kelas Hs buoy (m)", ylabel="Bias ERA5 − buoy (m)")
    axs[1].set_title("Bias per kelas Hs (area hijau = target Hs ≥ 3 m, ±0,3 m)", fontsize=9.5)
    axs[1].legend(fontsize=6.8); axs[1].grid(alpha=0.3)
    for ax in axs:
        ax.tick_params(labelsize=7.5)
    fig.suptitle("Uji kalibrasi v0.1 (QM linear per sektor, altimeter IMOS) terhadap buoy lepas pantai domain A",
                 fontsize=11.5, fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, 0.01, "Kalibrasi dihitung dari satelit saja (1995–2024) dengan kode v0.1 apa adanya; buoy hanya menilai. Target dikunci sebelum uji "
             f"(commit 6866d3d). Dibuat {peta.HARI_INI} oleh riset/uji_kalibrasi.py.", fontsize=6.5, color="#444", wrap=True)
    fig.tight_layout(rect=(0, 0.05, 1, 0.93)); fig.savefig(path, dpi=150); plt.close(fig)


def main():
    df = era5()
    prm, info = kalibrasi(df)
    print("kalibrasi:", info, flush=True)
    hasil = []
    for kode in BUOY:
        bb = buoy.baca(kode)
        ok = np.isfinite(bb["hs"]) & np.isin(bb["qc"], [1, 2])
        sb = pd.Series(bb["hs"][ok], index=pd.to_datetime(bb["t"][ok]).round("h")).groupby(level=0).first()
        j = sb.index.intersection(df.index)
        o, mr, d = sb[j].values, df.loc[j, "hs"].values, df.loc[j, "dir"].values
        mc = calib.apply(mr, prm, d if "sectors" in prm else None) if prm else mr
        h = dict(kode=kode, nama=bb["nama"], asli=nilai(o, mr), terkalibrasi=nilai(o, mc))
        keep = ~j.isin(saringan.saring(kode))  # DR-49: S1 + S4 (disetujui PI 2026-12-09)
        h["dengan_saringan_S1_S4"] = dict(n_dibuang=int((~keep).sum()), asli=nilai(o[keep], mr[keep]), terkalibrasi=nilai(o[keep], mc[keep]))
        h["_o"], h["_raw"], h["_cal"] = o.tolist(), mr.tolist(), np.asarray(mc).tolist()
        hasil.append(h)
        print(kode, "asli", h["asli"], "\n        kalibrasi", h["terkalibrasi"], "\n        saringan", h["dengan_saringan_S1_S4"], flush=True)
    (R / "uji_kalibrasi_A.json").write_text(json.dumps(dict(target=TARGET, target_commit="6866d3d", titik_era5=TITIK, kalibrasi=info,
                                                            hasil=[{k: v for k, v in h.items() if not k.startswith("_")} for h in hasil]),
                                                       ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    gambar(peta.OUT / "f1b_04_uji_kalibrasi_A.png", hasil)
    mf = peta.OUT / "manifest.json"
    man = {g["id"]: g for g in json.loads(mf.read_text(encoding="utf-8"))}
    man["F1b-04"] = dict(id="F1b-04", tahap="F1b · Validasi dengan buoy KMA", judul="Uji kalibrasi v0.1 terhadap buoy, domain A",
                         keterangan="Kalibrasi QM linear per sektor dari altimeter IMOS (kode v0.1 apa adanya) dinilai terhadap buoy lepas pantai "
                                    "domain A. Target dikunci sebelum uji (commit 6866d3d).",
                         file="riset/gambar/f1b_04_uji_kalibrasi_A.png", dibuat=peta.HARI_INI,
                         ringkasan={h["kode"]: f"bias {h['asli']['bias']:+.2f}→{h['terkalibrasi']['bias']:+.2f} m; P99 rasio "
                                               f"{h['asli']['p99_rasio']}→{h['terkalibrasi']['p99_rasio']}" for h in hasil})
    mf.write_text(json.dumps(sorted(man.values(), key=lambda g: g["id"]), ensure_ascii=False, indent=1), encoding="utf-8")
    peta.main(pilih={"-"})


if __name__ == "__main__":
    main()
