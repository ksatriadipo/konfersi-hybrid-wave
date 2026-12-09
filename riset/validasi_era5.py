"""F1b langkah 3 — validasi Hs ERA5 terhadap buoy KMA di DOMAIN A saja.

Jalankan dari akar repo:  python riset/validasi_era5.py   (memakai cache dari riset/buoy.py dan riset/representatif.py)

Mengapa hanya domain A: domain C adalah uji independen (DR-45). Melihat kinerja apa pun di C sebelum model final dibekukan
bisa memengaruhi keputusan kalibrasi secara tidak sadar (kebocoran informasi), sehingga C tidak lagi independen.

Pasangan data: jam yang sama (buoy dibulatkan ke jam terdekat, toleransi ±30 menit), buoy QC 1–2 (DR-48), ERA5 titik grid terdekat.
Metrik (o = buoy, m = ERA5): bias = mean(m − o); RMSE; SI = RMSE / mean(o) (satu definisi, lihat T-03); r Pearson;
rasio kuantil m/o pada P50, P90, P99 (apakah ERA5 terlalu tinggi/rendah di ekor sebaran).
Spike (DR-49, belum diputuskan PI): hanya DIHITUNG dan dilaporkan dengan/tanpa, tidak dibuang dari hasil utama.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buoy  # noqa: E402
import peta  # noqa: E402
import representatif  # noqa: E402
import spike as saringan  # noqa: E402

R = peta.R
DOMAIN = "A"


def spike(t_jam, h, ambang=3.0):
    """Calon spike: menyimpang > ambang (m) dari median jendela ±3 jam (hanya jam berurutan yang ada)."""
    s = np.zeros(h.size, bool)
    idx = {v: i for i, v in enumerate(t_jam.astype(np.int64))}
    for i, v in enumerate(t_jam.astype(np.int64)):
        w = [h[idx[v + d]] for d in range(-3, 4) if d and (v + d) in idx]
        if len(w) >= 2 and abs(h[i] - np.median(w)) > ambang:
            s[i] = True
    return s


def metrik(o, m):
    e = m - o
    q = {f"P{p}": round(float(np.percentile(m, p) / np.percentile(o, p)), 3) for p in (50, 90, 99)}
    return dict(n=int(o.size), obs_rata=round(float(o.mean()), 3), era5_rata=round(float(m.mean()), 3), bias=round(float(e.mean()), 3),
                rmse=round(float(np.sqrt((e ** 2).mean())), 3), si=round(float(np.sqrt((e ** 2).mean()) / o.mean()), 3),
                r=round(float(np.corrcoef(o, m)[0, 1]), 3), rasio_kuantil=q)


def pasangan(b):
    bb = buoy.baca(b["kode"])
    ok = np.isfinite(bb["hs"]) & np.isin(bb["qc"], [1, 2])
    tb = bb["t"][ok]; hb = bb["hs"][ok]
    jam = (tb + np.timedelta64(30, "m")).astype("datetime64[h]")  # bulatkan ke jam terdekat
    jam, iu = np.unique(jam, return_index=True); hb = hb[iu]
    te, he, titik = representatif.era5_hs(b["lon"], b["lat"])
    ke = dict(zip(te.astype("datetime64[h]").astype(np.int64), he))
    m = np.array([ke.get(v, np.nan) for v in jam.astype(np.int64)])
    sel = np.isfinite(m)
    jarak = 111.32 * np.hypot((titik[0] - b["lon"]) * np.cos(np.radians(b["lat"])), titik[1] - b["lat"])
    return jam[sel], hb[sel], m[sel], titik, round(float(jarak), 1)


def gambar(path, res, utama):
    plt = peta.plt
    r0 = next(r for r in res if r["kode"] == utama)
    o, m = np.array(r0["_o"]), np.array(r0["_m"])
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.4))
    lim = max(o.max(), m.max()) * 1.05
    hb = axs[0].hexbin(o, m, gridsize=45, extent=(0, lim, 0, lim), mincnt=1, bins="log", cmap="GnBu")
    axs[0].plot([0, lim], [0, lim], color="#111", lw=0.8)
    for s in r0["_spike"]:
        axs[0].plot(*s, marker="x", color="#c2410c", ms=6, mew=1.5)
    axs[0].set(xlim=(0, lim), ylim=(0, lim), xlabel="Hs buoy (m)", ylabel="Hs ERA5 (m)", aspect="equal")
    axs[0].set_title(f"{r0['kode']} {r0['nama']}: pasangan per jam", fontsize=9.5)
    st = r0["semua"]
    axs[0].text(0.03, 0.97, f"n = {st['n']:,}\nbias = {st['bias']:+.2f} m\nRMSE = {st['rmse']:.2f} m\nSI = {st['si']:.2f}\nr = {st['r']:.2f}".replace(",", "."),
                transform=axs[0].transAxes, va="top", fontsize=8, bbox=dict(fc="white", ec="#ccc"))
    fig.colorbar(hb, ax=axs[0], fraction=0.046, pad=0.02).set_label("jumlah jam (log)", fontsize=7.5)
    # Q-Q semua buoy domain A
    p = np.linspace(1, 99.9, 60)
    for r, c in zip(res, ["#0e7c86", "#6b4fbb", "#c2410c", "#64748b"]):
        oo, mm = np.array(r["_o"]), np.array(r["_m"])
        axs[1].plot(np.percentile(oo, p), np.percentile(mm, p), "o", ms=3, color=c, label=f"{r['kode']} {r['nama']}")
    q = max(axs[1].get_xlim()[1], axs[1].get_ylim()[1])
    axs[1].plot([0, q], [0, q], color="#111", lw=0.8); axs[1].set(xlim=(0, q), ylim=(0, q), aspect="equal",
                                                                  xlabel="Kuantil Hs buoy (m)", ylabel="Kuantil Hs ERA5 (m)")
    axs[1].set_title("Q–Q, P1–P99,9: titik di bawah garis = ERA5 lebih rendah", fontsize=9.5); axs[1].legend(fontsize=7)
    # bias per kelas Hs buoy
    kel = np.arange(0, 4.01, 0.5)
    for r, c in zip(res, ["#0e7c86", "#6b4fbb", "#c2410c", "#64748b"]):
        oo, mm = np.array(r["_o"]), np.array(r["_m"])
        mid, bs = [], []
        for a, b2 in zip(kel[:-1], kel[1:]):
            s = (oo >= a) & (oo < b2)
            if s.sum() >= 30:
                mid.append((a + b2) / 2); bs.append((mm[s] - oo[s]).mean())
        axs[2].plot(mid, bs, "-o", ms=3.5, color=c, label=r["kode"])
    axs[2].axhline(0, color="#111", lw=0.8)
    axs[2].set(xlabel="Kelas Hs buoy (m)", ylabel="Bias ERA5 − buoy (m)")
    axs[2].set_title("Bias per kelas Hs (kelas dengan ≥ 30 jam)", fontsize=9.5); axs[2].legend(fontsize=7); axs[2].grid(alpha=0.3)
    for ax in axs:
        ax.tick_params(labelsize=7.5)
    fig.suptitle("Validasi Hs ERA5 terhadap buoy KMA, domain A saja (domain C disimpan untuk uji independen)", fontsize=11.5,
                 fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, 0.01, "Buoy QC 1–2 (CMEMS); ERA5 titik grid terdekat (0,5°), jam yang sama. × = jam yang dibuang saringan S1 + S4 (DR-49); "
             f"metrik di panel = tanpa saringan, versi dengan saringan di riset/validasi_era5_A.json. SI = RMSE / rata-rata buoy. Dibuat {peta.HARI_INI} oleh riset/validasi_era5.py.",
             fontsize=6.5, color="#444", wrap=True)
    fig.tight_layout(rect=(0, 0.05, 1, 0.93)); fig.savefig(path, dpi=150); plt.close(fig)


def main():
    inv = [b for b in json.loads((R / "buoy_inventaris.json").read_text(encoding="utf-8")) if b["domain"] == DOMAIN]
    res = []
    for b in inv:
        t, o, m, titik, jarak = pasangan(b)
        sp = np.isin(t.astype("datetime64[h]"), saringan.saring(b["kode"]).values.astype("datetime64[h]"))  # DR-49: S1 + S4
        r = dict(kode=b["kode"], nama=b["nama"], peran=b["peran"], titik_era5=titik, jarak_km=jarak,
                 periode=f"{str(t[0])[:10]} – {str(t[-1])[:10]}", semua=metrik(o, m), n_dibuang_S1_S4=int(sp.sum()),
                 dengan_saringan=metrik(o[~sp], m[~sp]),
                 spike=[dict(waktu=str(x)[:13], buoy=float(y), era5=round(float(z), 2)) for x, y, z in zip(t[sp], o[sp], m[sp])])
        r["_o"], r["_m"], r["_spike"] = o.tolist(), m.tolist(), list(zip(o[sp].tolist(), m[sp].tolist()))
        res.append(r)
        print({k: v for k, v in r.items() if not k.startswith("_")}, flush=True)
    (R / "validasi_era5_A.json").write_text(json.dumps([{k: v for k, v in r.items() if not k.startswith("_")} for r in res],
                                                      ensure_ascii=False, indent=1), encoding="utf-8")
    gambar(peta.OUT / "f1b_03_validasi_era5_A.png", res, "2200185")
    mf = peta.OUT / "manifest.json"
    man = {g["id"]: g for g in json.loads(mf.read_text(encoding="utf-8"))}
    man["F1b-03"] = dict(id="F1b-03", tahap="F1b · Validasi dengan buoy KMA", judul="Validasi Hs ERA5 terhadap buoy, domain A",
                         keterangan="Pasangan per jam ERA5 vs buoy KMA di domain A (Incheon sebagai panel utama), Q–Q, dan bias per kelas Hs. "
                                    "Domain C sengaja tidak dilihat agar tetap menjadi uji independen.",
                         file="riset/gambar/f1b_03_validasi_era5_A.png", dibuat=peta.HARI_INI,
                         ringkasan={r["kode"]: f"bias {r['semua']['bias']:+.2f} m, RMSE {r['semua']['rmse']:.2f} m, P99 ERA5/buoy {r['semua']['rasio_kuantil']['P99']}"
                                    for r in res})
    mf.write_text(json.dumps(sorted(man.values(), key=lambda g: g["id"]), ensure_ascii=False, indent=1), encoding="utf-8")
    peta.main(pilih={"-"})


if __name__ == "__main__":
    main()
