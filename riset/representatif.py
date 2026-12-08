"""F1b langkah 2 — apakah periode data buoy mewakili iklim gelombang 30 tahun? (representativeness check)

Jalankan dari akar repo:  python riset/representatif.py      (butuh ~/.cdsapirc; unduhan disimpan di riset/cache/era5/)

Untuk tiap buoy: deret Hs ERA5 (dataset 'reanalysis-era5-single-levels-timeseries', titik grid terdekat) 1995–2026.
Pembanding:
- iklim 30 tahun  = ERA5 1995-01-01 … 2024-12-31 (periode run acuan model);
- jendela buoy    = ERA5 hanya pada JAM-JAM ketika buoy punya Hs valid (QC 1–2, berkas riwayat CMEMS), sehingga celah data ikut diperhitungkan.
Yang dihitung: P50/P90/P99 dan maksimum di kedua periode, jumlah kejadian badai per tahun (Hs > P99 iklim, dipisah ≥ 48 jam),
dan peringkat maksimum tahunan jendela buoy di antara 30 maksimum tahunan.
Ini menilai ERA5, bukan buoy: tujuannya melihat apakah tahun-tahun yang tercakup buoy termasuk tahun biasa, tenang, atau berbadai.
"""
import json
import sys
from pathlib import Path

import numpy as np
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buoy  # noqa: E402
import peta  # noqa: E402

R = peta.R
CACHE = R / "cache" / "era5"
IKLIM = ("1995-01-01", "2024-12-31")
UNDUH = ("1995-01-01", "2026-11-30")


def era5_hs(lon, lat):
    import cdsapi
    out = CACHE / f"era5_swh_{lon:.3f}_{lat:.3f}_{UNDUH[0]}_{UNDUH[1]}.nc"
    if not out.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        cdsapi.Client(quiet=True).retrieve("reanalysis-era5-single-levels-timeseries", {
            "variable": ["significant_height_of_combined_wind_waves_and_swell"],
            "location": {"longitude": lon, "latitude": lat}, "date": [f"{UNDUH[0]}/{UNDUH[1]}"], "data_format": "netcdf"}).download(str(out))
    import zipfile
    if zipfile.is_zipfile(out):
        d = out.with_suffix("")
        if not d.exists():
            zipfile.ZipFile(out).extractall(d)
        ds = xr.merge([xr.open_dataset(p).load() for p in sorted(d.glob("*.nc"))], compat="override")
    else:
        ds = xr.open_dataset(out).load()
    tn = "valid_time" if "valid_time" in ds else "time"
    return ds[tn].values, ds["swh"].values.astype(float), (float(ds.longitude), float(ds.latitude))


def badai(t, h, ambang, jeda_jam=48):
    """Jumlah kejadian Hs > ambang; puncak yang berjarak < jeda_jam dianggap satu kejadian (declustering)."""
    i = np.where(h > ambang)[0]
    if not i.size:
        return 0
    jam = t[i].astype("datetime64[h]").astype(np.int64)
    return int(1 + np.sum(np.diff(jam) >= jeda_jam))


def ringkas(b):
    t, h, titik = era5_hs(b["lon"], b["lat"])
    ok = np.isfinite(h)
    t, h = t[ok], h[ok]
    ik = (t >= np.datetime64(IKLIM[0])) & (t <= np.datetime64(IKLIM[1]) + np.timedelta64(23, "h"))
    bb = buoy.baca(b["kode"])
    jam_buoy = np.unique(bb["t"][np.isfinite(bb["hs"]) & np.isin(bb["qc"], [1, 2])].astype("datetime64[h]"))
    jd = np.isin(t.astype("datetime64[h]"), jam_buoy)
    hk, hj = h[ik], h[jd]
    p99 = float(np.percentile(hk, 99))
    th_ik = (t[ik][-1] - t[ik][0]).astype("timedelta64[h]").astype(float) / 8766
    th_jd = jd.sum() / 8766  # tahun efektif = jam yang benar-benar berdata
    tahun = t[ik].astype("datetime64[Y]").astype(int) + 1970
    maks_th = np.array([hk[tahun == y].max() for y in np.unique(tahun)])
    mj = float(hj.max())
    return dict(
        kode=b["kode"], nama=b["nama"], domain=b["domain"], titik_era5=[round(titik[0], 3), round(titik[1], 3)],
        jendela=f"{b['mulai']} – {b['selesai']} (hanya jam berdata)", tahun_jendela=round(float(th_jd), 1),
        iklim=dict(p50=round(float(np.percentile(hk, 50)), 2), p90=round(float(np.percentile(hk, 90)), 2), p99=round(p99, 2),
                   maks=round(float(hk.max()), 2), badai_per_tahun=round(float(badai(t[ik], hk, p99) / th_ik), 1)),
        jendela_buoy=dict(p50=round(float(np.percentile(hj, 50)), 2), p90=round(float(np.percentile(hj, 90)), 2),
                          p99=round(float(np.percentile(hj, 99)), 2), maks=round(mj, 2),
                          badai_per_tahun=round(float(badai(t[jd], hj, p99) / max(th_jd, 1e-9)), 1)),
        # Hs tertinggi selama jam berdata buoy dibanding 30 maksimum tahunan ERA5 (1 = melebihi semua; > 30 = di bawah semua)
        maks_jendela_peringkat=(f"{int(np.sum(maks_th > mj)) + 1} dari {len(maks_th)} maksimum tahunan 1995–2024"
                                if np.sum(maks_th > mj) < len(maks_th) else f"di bawah semua {len(maks_th)} maksimum tahunan 1995–2024"),
        _ecdf=(np.sort(hk)[:: max(1, hk.size // 2000)].round(3).tolist(), np.sort(hj)[:: max(1, hj.size // 2000)].round(3).tolist()),
    )


def gambar(path, res):
    plt = peta.plt
    n = len(res)
    fig, axs = plt.subplots(1, n, figsize=(2.3 * n + 1, 3.6), sharey=True)
    for ax, r in zip(np.atleast_1d(axs), res):
        a, b = (np.array(x) for x in r["_ecdf"])
        ax.plot(a, 1 - np.linspace(0, 1, a.size, endpoint=False), color="#9ca3af", lw=2, label="ERA5, seluruh 1995–2024")
        ax.plot(b, 1 - np.linspace(0, 1, b.size, endpoint=False), color="#0e7c86", lw=2, label="ERA5, hanya jam saat buoy berdata")
        ax.set_yscale("log"); ax.set_ylim(1e-3, 1); ax.set_xlim(0, max(a.max(), b.max()) * 1.05)
        ax.axvline(r["iklim"]["p99"], color="#c2410c", lw=0.8, ls="--")
        ax.set_title(f"{r['kode']} · {r['domain']}\n{r['nama']}", fontsize=8.5)
        ax.text(0.97, 0.97, f"P99 iklim {r['iklim']['p99']:.1f} m\nP99 buoy {r['jendela_buoy']['p99']:.1f} m\n"
                f"badai/th {r['iklim']['badai_per_tahun']} → {r['jendela_buoy']['badai_per_tahun']}\n{r['tahun_jendela']} th efektif",
                transform=ax.transAxes, ha="right", va="top", fontsize=6.8)
        ax.set_xlabel("Hs ERA5 (m)", fontsize=8); ax.tick_params(labelsize=7); ax.grid(alpha=0.3)
    axs[0].set_ylabel("Peluang terlampaui", fontsize=8)
    axs[0].legend(fontsize=6.8, loc="lower left")
    fig.suptitle("Apakah periode data buoy mewakili iklim gelombang 30 tahun? (ERA5 di titik buoy)", fontsize=11, fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, 0.01, "KEDUA kurva adalah ERA5 (bukan data buoy): abu-abu = seluruh 1995–2024, hijau = hanya jam ketika buoy punya data; hijau di bawah abu-abu = periode buoy lebih tenang. Garis putus = P99 iklim. Badai = kejadian Hs > P99 iklim, dipisah ≥ 48 jam. "
             f"Sumber: ERA5 (Hersbach dkk. 2020), dataset timeseries CDS, titik grid terdekat. Dibuat {peta.HARI_INI} oleh riset/representatif.py.",
             fontsize=6.5, color="#444", wrap=True)
    fig.tight_layout(rect=(0, 0.06, 1, 0.92)); fig.savefig(path, dpi=150); plt.close(fig)


def main():
    inv = json.loads((R / "buoy_inventaris.json").read_text(encoding="utf-8"))
    res = []
    for b in inv:
        print("ERA5", b["kode"], flush=True)
        res.append(ringkas(b))
    for r in res:
        print({k: v for k, v in r.items() if k != "_ecdf"}, flush=True)
    (R / "representatif.json").write_text(json.dumps([{k: v for k, v in r.items() if k != "_ecdf"} for r in res],
                                                     ensure_ascii=False, indent=1), encoding="utf-8")
    gambar(peta.OUT / "f1b_02_representativitas.png", res)
    mf = peta.OUT / "manifest.json"
    man = {g["id"]: g for g in json.loads(mf.read_text(encoding="utf-8"))}
    man["F1b-02"] = dict(id="F1b-02", tahap="F1b · Validasi dengan buoy KMA", judul="Representativitas periode buoy terhadap iklim 30 tahun",
                         keterangan="Sebaran Hs ERA5 di titik tiap buoy: iklim 1995–2024 dibanding periode buoy punya data valid. "
                                    "Menilai apakah tahun-tahun validasi termasuk tahun biasa, tenang, atau berbadai.",
                         file="riset/gambar/f1b_02_representativitas.png", dibuat=peta.HARI_INI,
                         ringkasan={r["kode"]: f"P99 {r['iklim']['p99']}→{r['jendela_buoy']['p99']} m; maks jendela peringkat {r['maks_jendela_peringkat']}"
                                    for r in res})
    mf.write_text(json.dumps(sorted(man.values(), key=lambda g: g["id"]), ensure_ascii=False, indent=1), encoding="utf-8")
    peta.main(pilih={"-"})


if __name__ == "__main__":
    main()
