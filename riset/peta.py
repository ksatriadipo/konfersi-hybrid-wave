"""Gambar penelitian otomatis → riset/gambar/*.png, riset/gambar/manifest.json, dan PENELITIAN.md.

Jalankan dari akar repo:  python riset/peta.py
Unduhan (GEBCO, katalog CMEMS, altimeter IMOS) disimpan di riset/cache/ dan tidak di-commit.
Setiap gambar dicatat di manifest dengan tahap progres, sumber data, dan tanggal dibuat, sehingga galeri di halaman
(tab Penelitian) dan PENELITIAN.md selalu mengikuti progres. Tambah gambar baru dengan fungsi gambar_* + entri FIGS.

Kaidah kartografi tiap peta: judul, grid koordinat berlabel, panah utara, skala batang, legenda, peta indeks,
keterangan proyeksi/datum, sumber data, dan tanggal pembuatan.
"""
import csv
import datetime as dt
import json
import socket
import sys
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch, Rectangle  # noqa: E402

R = Path(__file__).resolve().parent
ROOT = R.parent
CACHE, OUT = R / "cache", R / "gambar"
CFG = json.loads((R / "lokasi.json").read_text(encoding="utf-8"))
HARI_INI = dt.date.today().isoformat()

# jaringan pengguna: IPv6 rusak, paksa IPv4 untuk urllib
_gai = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [x for x in _gai(*a, **k) if x[0] == socket.AF_INET] or _gai(*a, **k)

GEBCO = "/vsicurl/https://s3.us-west-2.amazonaws.com/us-west-2.opendata.source.coop/alexgleith/gebco-2024/GEBCO_2024.tif"
CMEMS_IDX = ("https://s3.waw3-1.cloudferro.com/mdl-native-01/native/INSITU_GLO_PHYBGCWAV_DISCRETE_MYNRT_013_030/"
             "cmems_obs-ins_glo_phybgcwav_mynrt_na_irr_202311/index_platform.txt")
IMOS = "https://imos-data.s3-ap-southeast-2.amazonaws.com/IMOS/SRS/Surface-Waves/Wave-Wind-Altimetry-DM00"
SUMBER = {"gebco": "GEBCO Compilation Group (2024) GEBCO 2024 Grid",
          "cmems": "Copernicus Marine In Situ TAC, INSITU_GLO_PHYBGCWAV_DISCRETE_MYNRT_013_030 (katalog 7 Des 2026)",
          "imos": "IMOS/AODN Wave-Wind-Altimetry-DM00 (Ribal & Young 2019)",
          "era5": "Grid gelombang ERA5 0,5° (Hersbach dkk. 2020)"}
MISI_WARNA = {"JASON-3": "#1f77b4", "SENTINEL-6A": "#17becf", "SENTINEL-3A": "#d62728", "SENTINEL-3B": "#ff7f0e",
              "CRYOSAT-2": "#9467bd", "SARAL": "#2ca02c", "CFOSAT": "#8c564b", "HY-2B": "#e377c2", "SWOT": "#7f7f7f"}
LAUT = plt.get_cmap("Blues_r")
DARAT = "#e8dfc8"


# ---------------------------------------------------------------- data
def unduh(url: str, tujuan: Path) -> Path:
    if not tujuan.exists():
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        tmp = tujuan.with_suffix(tujuan.suffix + ".part")
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "konfersi-hybrid-wave/riset"}), timeout=120) as r:
            tmp.write_bytes(r.read())
        tmp.replace(tujuan)
    return tujuan


def gebco(bbox, shape):
    """Elevasi GEBCO 2024 (m, negatif = laut) pada grid reguler; dibaca per potongan dari COG publik."""
    f = CACHE / f"gebco_{'_'.join(f'{v:g}' for v in bbox)}_{shape[0]}x{shape[1]}.npy"
    if f.exists():
        z = np.load(f)
    else:
        import rasterio
        from rasterio.enums import Resampling
        from rasterio.windows import from_bounds
        with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif"):
            with rasterio.open(GEBCO) as ds:
                z = ds.read(1, window=from_bounds(*bbox, ds.transform), out_shape=shape, resampling=Resampling.average).astype(np.float32)
        CACHE.mkdir(parents=True, exist_ok=True)
        np.save(f, z)
    return z


def buoy_korea(bbox):
    """Buoy tetap di wilayah peta dari riset/buoy_cmems_asia.csv + posisi terakhir dari katalog platform CMEMS."""
    rows = [r for r in csv.DictReader(l for l in open(R / "buoy_cmems_asia.csv", encoding="utf-8") if not l.startswith("#"))
            if r["wilayah"] == "Korea & Laut Kuning" and r["jenis"].startswith("tetap")]
    akhir = {}
    try:
        for line in open(unduh(CMEMS_IDX, CACHE / "index_platform.txt"), encoding="utf-8"):
            if line.startswith("#"):
                continue
            p = line.rstrip("\n").split(",")
            try:
                akhir[p[0]] = (float(p[-3]), float(p[-2]))
            except ValueError:
                pass
    except OSError as e:
        print("katalog platform tidak terunduh:", e, file=sys.stderr)
    out = []
    for r in rows:
        lat = (float(r["lat_min"]) + float(r["lat_max"])) / 2
        lon = (float(r["lon_min"]) + float(r["lon_max"])) / 2
        if not (bbox[0] <= lon <= bbox[2] and bbox[1] <= lat <= bbox[3]):
            continue
        la2, lo2 = akhir.get(r["code"], (lat, lon))
        out.append(dict(code=r["code"], lat=lat, lon=lon, inst=r["institusi"], mulai=r["mulai"], selesai=r["selesai"],
                        param=r["parameter"], aktif=r["selesai"] >= "2026-11-01",
                        konsisten=abs(la2 - lat) < 0.05 and abs(lo2 - lon) < 0.05, lat_akhir=la2, lon_akhir=lo2))
    return sorted(out, key=lambda b: -b["lat"])


def altimeter(bbox, tahun, misi):
    """Posisi titik ukur altimeter IMOS (1 Hz) di bbox untuk satu tahun, per misi."""
    import xarray as xr
    hasil = {}
    for m in misi:
        lon_, lat_, kot = [], [], []
        for la in range(int(np.floor(bbox[1])), int(np.ceil(bbox[3]))):
            for lo in range(int(np.floor(bbox[0])), int(np.ceil(bbox[2]))):
                blok = f"{int(np.floor(la / 20) * 20):03d}N_{int(np.floor(lo / 20) * 20):03d}E"
                nama = f"IMOS_SRS-Surface-Waves_MW_{m}_FV02_{la:03d}N-{lo:03d}E-DM00.nc"
                f = CACHE / "imos" / m / nama
                try:
                    unduh(f"{IMOS}/{m}/{blok}/{nama}", f)
                except OSError:
                    continue   # kotak tanpa lintasan misi ini
                with xr.open_dataset(f) as d:
                    t = d["TIME"].values.astype("datetime64[Y]").astype(int) + 1970
                    k = t == tahun
                    lon_.append(d["LONGITUDE"].values[k]); lat_.append(d["LATITUDE"].values[k])
                    band = "KU" if "SWH_KU" in d else ("KA" if "SWH_KA" in d else None)
                    kot.append(d["DIST2COAST"].values[k] if "DIST2COAST" in d else np.full(k.sum(), np.nan))
        if lon_:
            hasil[m] = (np.concatenate(lon_), np.concatenate(lat_), np.concatenate(kot))
    return hasil


# ---------------------------------------------------------------- elemen kartografi
def fmt_lon(v, _=None):
    return f"{abs(v):g}°{'BT' if v >= 0 else 'BB'}"


def fmt_lat(v, _=None):
    return f"{abs(v):g}°{'LU' if v >= 0 else 'LS'}"


def kerangka(ax, bbox, langkah=1.0):
    lat0 = (bbox[1] + bbox[3]) / 2
    ax.set_xlim(bbox[0], bbox[2]); ax.set_ylim(bbox[1], bbox[3])
    ax.set_aspect(1 / np.cos(np.deg2rad(lat0)))
    ax.set_xticks(np.arange(np.ceil(bbox[0] / langkah) * langkah, bbox[2] + 1e-9, langkah))
    ax.set_yticks(np.arange(np.ceil(bbox[1] / langkah) * langkah, bbox[3] + 1e-9, langkah))
    ax.xaxis.set_major_formatter(fmt_lon); ax.yaxis.set_major_formatter(fmt_lat)
    ax.tick_params(labelsize=8, top=True, right=True, labeltop=True, labelright=True)
    ax.grid(color="white", lw=0.5, alpha=0.6, ls=":")
    return lat0


def peta_dasar(ax, bbox, z, kontur=(-20, -50)):
    ext = (bbox[0], bbox[2], bbox[1], bbox[3])
    laut = np.ma.masked_where(z >= 0, -z)
    ax.imshow(np.where(z >= 0, 1, np.nan), extent=ext, cmap=matplotlib.colors.ListedColormap([DARAT]), zorder=1)
    im = ax.imshow(laut, extent=ext, cmap=LAUT, vmin=0, vmax=max(80, float(np.nanpercentile(laut.compressed(), 99))), zorder=0)
    lon = np.linspace(bbox[0], bbox[2], z.shape[1]); lat = np.linspace(bbox[3], bbox[1], z.shape[0])
    ax.contour(lon, lat, z, levels=[0], colors="#5b5b5b", linewidths=0.5, zorder=2)
    cs = ax.contour(lon, lat, z, levels=sorted(kontur), colors="#2f4f6f", linewidths=0.4, alpha=0.6, zorder=2)
    ax.clabel(cs, fmt=lambda v: f"{-v:g} m", fontsize=6)
    return im


def panah_utara(ax, x=0.94, y=0.9):
    ax.annotate("", xy=(x, y), xytext=(x, y - 0.07), xycoords="axes fraction",
                arrowprops=dict(facecolor="black", edgecolor="black", width=3, headwidth=10, headlength=10), zorder=10)
    ax.text(x, y + 0.012, "U", transform=ax.transAxes, ha="center", va="bottom", fontsize=11, fontweight="bold", zorder=10)


def skala_batang(ax, bbox, lat0, km=50):
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x0, y0 = bbox[0] + 0.04 * w, bbox[1] + 0.035 * h
    dlon = km / (111.32 * np.cos(np.deg2rad(lat0)))
    for i in range(4):
        ax.add_patch(Rectangle((x0 + i * dlon / 4, y0), dlon / 4, 0.012 * h, facecolor="black" if i % 2 == 0 else "white",
                               edgecolor="black", lw=0.6, zorder=10))
    for frac, lab in ((0, "0"), (0.5, f"{km // 2}"), (1, f"{km} km")):
        ax.text(x0 + frac * dlon, y0 + 0.02 * h, lab, ha="center", va="bottom", fontsize=7, zorder=10)


def peta_indeks(fig, rect, bbox_utama):
    box = (100.0, 10.0, 150.0, 48.0)
    ax = fig.add_axes(rect)
    z = gebco(box, (190, 250))
    ext = (box[0], box[2], box[1], box[3])
    ax.imshow(np.where(z >= 0, 1, 0), extent=ext, cmap=matplotlib.colors.ListedColormap(["#cfe3f3", DARAT]))
    ax.add_patch(Rectangle((bbox_utama[0], bbox_utama[1]), bbox_utama[2] - bbox_utama[0], bbox_utama[3] - bbox_utama[1],
                           fill=False, edgecolor="red", lw=1.2))
    for x, y, t in ((110, 2, "Indonesia"), (127.8, 36.2, "Korea"), (106, 33, "Tiongkok"), (136, 34, "Jepang")):
        if box[1] < y < box[3]:
            ax.text(x, y, t, fontsize=6, color="#444")
    ax.set_xlim(box[0], box[2]); ax.set_ylim(box[1], box[3]); ax.set_aspect(1 / np.cos(np.deg2rad(29)))
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_edgecolor("#333")
    ax.set_title("Peta indeks", fontsize=7, pad=2)


def kaki(fig, sumber, catatan=""):
    teks = ("Proyeksi: geografis, datum WGS 84 (EPSG:4326); rasio aspek dikoreksi cos(lintang tengah).  "
            f"Sumber: {'; '.join(sumber)}.  Dibuat {HARI_INI} oleh riset/peta.py.")
    if catatan:
        teks = catatan + "\n" + teks
    fig.text(0.02, 0.012, teks, fontsize=6.5, color="#444", wrap=True, va="bottom")


# ---------------------------------------------------------------- gambar
def gambar_peta_regional(path):
    bbox = CFG["wilayah_peta"]
    z = gebco(bbox, (880, 800))
    bs = buoy_korea(bbox)
    fig = plt.figure(figsize=(11, 11))
    ax = fig.add_axes([0.07, 0.2, 0.66, 0.72])
    lat0 = kerangka(ax, bbox)
    im = peta_dasar(ax, bbox, z)
    # titik grid ERA5 gelombang 0,5° (hanya di laut)
    gx, gy = np.meshgrid(np.arange(np.ceil(bbox[0] * 2) / 2, bbox[2], 0.5), np.arange(np.ceil(bbox[1] * 2) / 2, bbox[3], 0.5))
    ii = np.clip(((bbox[3] - gy) / (bbox[3] - bbox[1]) * (z.shape[0] - 1)).astype(int), 0, z.shape[0] - 1)
    jj = np.clip(((gx - bbox[0]) / (bbox[2] - bbox[0]) * (z.shape[1] - 1)).astype(int), 0, z.shape[1] - 1)
    laut = z[ii, jj] < 0
    ax.plot(gx[laut], gy[laut], "+", color="#444", ms=5, mew=0.7, zorder=3)
    warna_dom = {"A": "#c2410c", "C": "#7c3aed"}
    for d in CFG["kandidat_domain"]:
        b = d["bbox"]
        ax.add_patch(Rectangle((b[0], b[1]), b[2] - b[0], b[3] - b[1], fill=False, lw=2, ls="--", edgecolor=warna_dom.get(d["id"], "k"), zorder=4))
        ax.text(b[0] + 0.02, b[3] - 0.02, f"Kandidat {d['id']}", color=warna_dom.get(d["id"], "k"), fontsize=8, fontweight="bold", va="top", zorder=6,
                bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=1))
    for b in bs:
        mk = "^" if b["konsisten"] else "v"
        ax.plot(b["lon"], b["lat"], mk, ms=8, mfc="#facc15" if b["aktif"] else "white", mec="black", mew=0.9, zorder=7)
        ax.text(b["lon"] + 0.05, b["lat"] + 0.03, b["code"], fontsize=6.5, zorder=8,
                bbox=dict(facecolor="white", alpha=0.7, edgecolor="none", pad=0.6))
        if not b["konsisten"]:
            ax.annotate("", xy=(b["lon_akhir"], b["lat_akhir"]), xytext=(b["lon"], b["lat"]),
                        arrowprops=dict(arrowstyle="->", color="#b91c1c", lw=0.8), zorder=7)
    for x, y, t in ((124.0, 36.6, "LAUT KUNING"), (127.0, 36.3, "SEMENANJUNG\nKOREA")):
        ax.text(x, y, t, fontsize=10, color="#1e3a5f" if "LAUT" in t else "#5b4a2a", ha="center", style="italic", alpha=0.8, zorder=5)
    panah_utara(ax)
    skala_batang(ax, bbox, lat0)
    peta_indeks(fig, [0.76, 0.7, 0.22, 0.2], bbox)
    cb = fig.colorbar(im, cax=fig.add_axes([0.80, 0.3, 0.02, 0.33]))
    cb.set_label("Kedalaman (m)", fontsize=8); cb.ax.tick_params(labelsize=7); cb.ax.invert_yaxis()
    leg = [Line2D([], [], marker="^", ls="", mfc="#facc15", mec="k", ms=8, label="Buoy KMA aktif (data s.d. Nov 2026)"),
           Line2D([], [], marker="^", ls="", mfc="white", mec="k", ms=8, label="Buoy KMA berhenti"),
           Line2D([], [], marker="v", ls="", mfc="white", mec="k", ms=8, label="Posisi katalog tidak konsisten (panah = posisi terakhir)"),
           Line2D([], [], marker="+", ls="", color="#444", ms=7, label="Titik grid gelombang ERA5 (0,5°)"),
           Patch(fill=False, ls="--", edgecolor="#c2410c", lw=2, label="Kandidat domain SWAN (belum diputuskan)"),
           Line2D([], [], color="#2f4f6f", lw=0.6, label="Kontur kedalaman 20 & 50 m")]
    fig.legend(handles=leg, loc="lower left", bbox_to_anchor=(0.07, 0.065), ncol=2, fontsize=7.5, frameon=False)
    ax.set_title("Lokasi studi: Laut Kuning, pantai barat Korea", fontsize=13, fontweight="bold", pad=24)
    kaki(fig, [SUMBER["gebco"], SUMBER["cmems"], SUMBER["era5"]],
         "Kode buoy = kode platform CMEMS (KMA/Meteorological Research Institute). Nama stasiun belum dicocokkan.")
    fig.savefig(path, dpi=150); plt.close(fig)
    return dict(buoy=len(bs), aktif=sum(b["aktif"] for b in bs), tidak_konsisten=[b["code"] for b in bs if not b["konsisten"]])


def gambar_inventaris_buoy(path):
    bs = buoy_korea(CFG["wilayah_peta"])
    dom = {d["id"]: d["bbox"] for d in CFG["kandidat_domain"]}
    fig, ax = plt.subplots(figsize=(10, 0.32 * len(bs) + 1.8))
    for i, b in enumerate(bs):
        t0 = dt.date.fromisoformat(b["mulai"]); t1 = dt.date.fromisoformat(b["selesai"])
        x0 = t0.year + t0.timetuple().tm_yday / 365.25; x1 = t1.year + t1.timetuple().tm_yday / 365.25
        di = [k for k, bb in dom.items() if bb[0] <= b["lon"] <= bb[2] and bb[1] <= b["lat"] <= bb[3]]
        ax.barh(i, x1 - x0, left=x0, height=0.6, color="#0e7c86" if b["aktif"] else "#9ca3af", edgecolor="none")
        ax.text(x1 + 0.15, i, ("di domain " + "/".join(di)) if di else "", va="center", fontsize=7, color="#c2410c", fontweight="bold")
    ax.set_yticks(range(len(bs)))
    ax.set_yticklabels([f"{b['code']}  ({b['lat']:.2f}°LU, {b['lon']:.2f}°BT)" for b in bs], fontsize=7)
    ax.invert_yaxis(); ax.set_xlim(2006, 2028.5); ax.grid(axis="x", alpha=0.3)
    ax.set_xticks(range(2006, 2029, 2))
    ax.set_xlabel("Tahun", fontsize=8); ax.tick_params(axis="x", labelsize=8)
    ax.set_title("Inventaris buoy gelombang KMA di wilayah studi (urut dari utara)", fontsize=12, fontweight="bold")
    ax.legend(handles=[Patch(color="#0e7c86", label="Aktif"), Patch(color="#9ca3af", label="Berhenti")], fontsize=7, loc="lower left")
    fig.text(0.01, 0.005, "Batang = awal–akhir periode menurut metadata katalog; celah data di dalam periode belum terlihat (perlu unduh data per buoy). "
             f"Parameter: VGHS (Hs), VTPK (Tp), VDIR (arah), VZMX (H maks), VGTA (periode rata-rata).  Sumber: {SUMBER['cmems']}.  Dibuat {HARI_INI}.",
             fontsize=6.5, color="#444", wrap=True)
    fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(path, dpi=150); plt.close(fig)
    return dict(buoy=len(bs))


def gambar_lintasan_altimeter(path):
    bbox = CFG["wilayah_peta"]; th = CFG["tahun_altimeter"]; rad = CFG["radius_kolokasi_km"]
    z = gebco(bbox, (880, 800))
    bs = buoy_korea(bbox)
    alt = altimeter(bbox, th, CFG["misi_altimeter"])
    fig = plt.figure(figsize=(11, 11))
    ax = fig.add_axes([0.07, 0.2, 0.66, 0.72])
    lat0 = kerangka(ax, bbox)
    ext = (bbox[0], bbox[2], bbox[1], bbox[3])
    ax.imshow(np.where(z >= 0, 1, 0), extent=ext, cmap=matplotlib.colors.ListedColormap(["#eef4fa", DARAT]), zorder=0)
    lon = np.linspace(bbox[0], bbox[2], z.shape[1]); lat = np.linspace(bbox[3], bbox[1], z.shape[0])
    ax.contour(lon, lat, z, levels=[0], colors="#5b5b5b", linewidths=0.5, zorder=1)
    leg, jumlah = [], {}
    for m, (x, y, dc) in alt.items():
        dekat = np.nan_to_num(dc, nan=99) < 5
        ax.scatter(x[~dekat], y[~dekat], s=1.2, color=MISI_WARNA.get(m, "k"), lw=0, zorder=2)
        ax.scatter(x[dekat], y[dekat], s=1.2, color="#bbbbbb", lw=0, zorder=2)
        jumlah[m] = int(len(x))
        leg.append(Line2D([], [], marker="o", ls="", ms=5, color=MISI_WARNA.get(m, "k"), label=f"{m} ({len(x):,} titik)".replace(",", ".")))
    leg.append(Line2D([], [], marker="o", ls="", ms=5, color="#bbbbbb", label="Titik < 5 km dari pantai (dibuang saat validasi)"))
    # lingkaran kolokasi di sekitar buoy aktif + hitung lintasan
    lintasan = {}
    for b in bs:
        if not b["aktif"]:
            continue
        t = np.linspace(0, 2 * np.pi, 120)
        ax.plot(b["lon"] + rad / (111.32 * np.cos(np.deg2rad(b["lat"]))) * np.cos(t), b["lat"] + rad / 111.32 * np.sin(t),
                color="#111", lw=0.5, ls=":", zorder=3)
        ax.plot(b["lon"], b["lat"], "^", ms=7, mfc="#facc15", mec="k", zorder=5)
        ax.text(b["lon"] + 0.04, b["lat"] + 0.03, b["code"], fontsize=6, zorder=6, bbox=dict(facecolor="white", alpha=0.7, edgecolor="none", pad=0.5))
    for d in CFG["kandidat_domain"]:
        bb = d["bbox"]
        ax.add_patch(Rectangle((bb[0], bb[1]), bb[2] - bb[0], bb[3] - bb[1], fill=False, lw=1.8, ls="--", edgecolor="#c2410c", zorder=4))
        ax.text(bb[0] + 0.02, bb[3] - 0.02, f"Kandidat {d['id']}", color="#c2410c", fontsize=8, fontweight="bold", va="top", zorder=6,
                bbox=dict(facecolor="white", alpha=0.75, edgecolor="none", pad=1))
    leg += [Line2D([], [], marker="^", ls="", mfc="#facc15", mec="k", ms=7, label="Buoy KMA aktif"),
            Line2D([], [], color="#111", lw=0.6, ls=":", label=f"Radius kolokasi {rad} km"),
            Patch(fill=False, ls="--", edgecolor="#c2410c", lw=2, label="Kandidat domain SWAN")]
    fig.legend(handles=leg, loc="lower left", bbox_to_anchor=(0.07, 0.065), ncol=3, fontsize=7.5, frameon=False, markerscale=1.2)
    panah_utara(ax); skala_batang(ax, bbox, lat0)
    peta_indeks(fig, [0.76, 0.7, 0.22, 0.2], bbox)
    ax.set_title(f"Titik ukur altimeter tahun {th} per misi (1 Hz, ±7 km antar titik)", fontsize=13, fontweight="bold", pad=24)
    kaki(fig, [SUMBER["imos"], SUMBER["cmems"], SUMBER["gebco"]],
         "Setiap garis titik = satu lintasan satelit. Misi mode SAR (Sentinel-3/6, CryoSat-2) umumnya lebih andal dekat pantai.")
    fig.savefig(path, dpi=150); plt.close(fig)
    return dict(titik_per_misi=jumlah)


FIGS = [
    dict(id="S1-01", tahap="S1 · Lokasi studi Laut Kuning", fn=gambar_peta_regional, file="s1_01_peta_regional.png",
         judul="Peta regional lokasi studi",
         ket="Batimetri GEBCO, buoy gelombang KMA dari katalog CMEMS, titik grid ERA5 0,5°, dan dua kandidat domain SWAN. "
             "Domain belum diputuskan; kandidat A (Teluk Gyeonggi) punya dua buoy di dalam domain, kandidat C (barat daya) satu."),
    dict(id="S1-02", tahap="S1 · Lokasi studi Laut Kuning", fn=gambar_inventaris_buoy, file="s1_02_inventaris_buoy.png",
         judul="Inventaris periode data buoy",
         ket="Periode data tiap buoy menurut katalog. Celah data belum terlihat; perlu unduh data buoy pada tahap F1b."),
    dict(id="S1-03", tahap="S1 · Lokasi studi Laut Kuning", fn=gambar_lintasan_altimeter, file="s1_03_lintasan_altimeter.png",
         judul="Lintasan altimeter per misi",
         ket="Titik ukur altimeter IMOS satu tahun per misi, radius kolokasi 50 km di sekitar buoy aktif, dan kandidat domain. "
             "Bahan untuk validasi multi-satelit (F1d): misi mana yang melintas dekat buoy."),
]


def main(pilih=None):
    OUT.mkdir(parents=True, exist_ok=True)
    mf = OUT / "manifest.json"
    man = {g["id"]: g for g in json.loads(mf.read_text(encoding="utf-8"))} if mf.exists() else {}
    for f in FIGS:
        if pilih and f["id"] not in pilih:
            continue
        print("membuat", f["id"], f["judul"], flush=True)
        info = f["fn"](OUT / f["file"])
        man[f["id"]] = dict(id=f["id"], tahap=f["tahap"], judul=f["judul"], keterangan=f["ket"], file=f"riset/gambar/{f['file']}",
                            dibuat=HARI_INI, ringkasan=info)
        print("  ", info, flush=True)
    items = sorted(man.values(), key=lambda g: g["id"])
    mf.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    # PENELITIAN.md
    L = ["# Penelitian: gambar per tahap progres", "", f"Lokasi studi: **{CFG['nama']}** ({CFG['status']}).", "",
         "Dihasilkan oleh `riset/peta.py`; jalankan ulang setelah tiap progres. Gambar yang sama tampil di tab Penelitian halaman.", ""]
    tahap = None
    for g in items:
        if g["tahap"] != tahap:
            L += [f"## {g['tahap']}", ""]; tahap = g["tahap"]
        L += [f"### {g['id']} · {g['judul']}", "", f"![{g['judul']}]({g['file']})", "", g["keterangan"], "", f"_Dibuat {g['dibuat']}._", ""]
    (ROOT / "PENELITIAN.md").write_text("\n".join(L), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(set(sys.argv[1:]) or None)
