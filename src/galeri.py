"""Galeri penelitian dari riset/gambar/manifest.json → src/galeri_section.html (tab Penelitian).

Jalankan setelah riset/peta.py:  python src/galeri.py src .
Gambar dirujuk dengan jalur relatif (riset/gambar/...), jadi halaman perlu disajikan dari akar repo (Codespaces/Pages).
"""
import html
import json
import sys
from pathlib import Path


def section(root: Path) -> str:
    e = html.escape
    cfg = json.loads((root / "riset" / "lokasi.json").read_text(encoding="utf-8"))
    mf = root / "riset" / "gambar" / "manifest.json"
    items = json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else []
    dom = "".join(f"<li><b>{'Domain' if d.get('peran') else 'Kandidat'} {e(d['id'])} · {e(d['nama'])}</b>{(' — <i>' + e(d['peran']) + '</i>') if d.get('peran') else ''} ({d['bbox'][0]}–{d['bbox'][2]}°BT, {d['bbox'][1]}–{d['bbox'][3]}°LU): {e(d['catatan'])}</li>"
                  for d in cfg["kandidat_domain"])
    out = [f'''<div class="card pad mhero">
    <div class="eyebrow">Penelitian aktif</div>
    <h2>{e(cfg["nama"])}</h2>
    <p class="lead" style="margin-bottom:6px">Status: {e(cfg["status"])}. Semua gambar di bawah dibuat otomatis oleh <code>riset/peta.py</code>
      dan dikelompokkan per tahap progres; setiap tahap baru menambah gambar, gambar lama tetap disimpan.</p>
    <ul class="dom">{dom}</ul>
  </div>''']
    tahap = None
    for g in items:
        if g["tahap"] != tahap:
            if tahap is not None:
                out.append("</div>")
            out.append(f'<h3>{e(g["tahap"])}</h3><div class="galeri">')
            tahap = g["tahap"]
        out.append(f'''<figure class="card fig"><a href="{e(g["file"])}" target="_blank" rel="noopener"><img loading="lazy" src="{e(g["file"])}" alt="{e(g["judul"])}"></a>
      <figcaption><b>{e(g["id"])} · {e(g["judul"])}</b><br>{e(g["keterangan"])}<br><span class="count">Dibuat {e(g["dibuat"])} · klik untuk ukuran penuh</span></figcaption></figure>''')
    if tahap is not None:
        out.append("</div>")
    if not items:
        out.append('<div class="note">Belum ada gambar. Jalankan <code>python riset/peta.py</code>.</div>')
    return "\n".join(out)


if __name__ == "__main__":
    src, root = Path(sys.argv[1]), Path(sys.argv[2])
    (src / "galeri_section.html").write_text(section(root), encoding="utf-8", newline="\n")
    print("galeri ok")
