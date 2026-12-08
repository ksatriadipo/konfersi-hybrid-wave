"""Tab "Dashboard riset" dari audit/dashboard.json (dibuat audit/register.py).

Pakai: python audit/dashboard_html.py  → src/dashboard_section.html (disisipkan splice_metode.py di <!--DASHBOARD-->)
Urutan informasi: angka utama → komposisi status → antrian PI → komponen → register keputusan (cari + saring).
"""
import json
from html import escape as e
from pathlib import Path

R = Path(__file__).resolve().parent.parent
d = json.loads((R / "audit" / "dashboard.json").read_text(encoding="utf-8"))
ks, komp, asal = d["keputusan"], d["komponen"], d["asal"]
n = len(ks)

# status: kelas warna, ikon (status tidak pernah hanya warna), label tampilan
ST = {"APPROVED": ("ok", "✓", "Disetujui PI"), "REQUIRES EXPERIMENT": ("exp", "⚗", "Perlu eksperimen"),
      "REVISE": ("rev", "↻", "Revisi"), "REJECTED": ("rej", "✕", "Ditolak"), "PENDING REVIEW": ("pend", "○", "Menunggu tinjauan")}
cnt = {s: sum(k["status"] == s for k in ks) for s in ST}
ASAL_PENDEK = {"C13": "Camus 2013", "LIT": "Literatur lain", "PI": "Keputusan PI", "AI": "Keputusan AI", "UNJ": "Belum berjustifikasi"}


def pill(s):
    c, i, lab = ST[s]
    return f'<span class="stp st-{c}" title="{e(s)}"><i aria-hidden="true">{i}</i>{e(lab)}</span>'


def link(s):
    lab, _, url = s.partition("|")
    return f'<a href="{e(url)}" target="_blank" rel="noopener">{e(lab)}</a>' if url else e(lab)


H = []
# ---------------------------------------------------------------- judul
H.append(f"""<div class="mhero"><div class="eyebrow">Research Phase 0 · audit metodologi</div>
<h2>Dashboard riset</h2>
<p class="lead">Status setiap keputusan metodologis model <code>{e(d["tag"])}</code>. Hanya PI yang bisa memberi status
<b>Disetujui</b>, <b>Revisi</b>, <b>Ditolak</b>, atau <b>Perlu eksperimen</b>. Uraian lengkap ada di tab
<a href="#doc=METHODOLOGY_AUDIT">Dokumen</a>.</p></div>""")

# ---------------------------------------------------------------- ringkasan: angka utama + komposisi status + 3 tile
seg = "".join(f'<span class="seg st-{ST[s][0]}" style="flex:{cnt[s]}" title="{e(ST[s][2])}: {cnt[s]} dari {n}"></span>'
              for s in ST if cnt[s])
leg = "".join(f'<li><span class="sw st-{ST[s][0]}"></span>{e(ST[s][2])}<b>{cnt[s]}</b></li>' for s in ST if cnt[s])
aria = ", ".join(f"{ST[s][2]} {cnt[s]}" for s in ST if cnt[s])
tinjau = n - cnt["PENDING REVIEW"]
antri = sorted({k["antrian"] for k in ks if k.get("antrian")})
tiles = [("Ditinjau PI", f"{tinjau}", f"dari {n} keputusan"),
         ("Dalam antrian PI", f"{sum(bool(k.get('antrian')) for k in ks)}", f"{len(antri)} tahap berurutan"),
         ("Butuh eksperimen", f"{sum(bool(k['eksperimen']) for k in ks)}", "menurut audit AI")]
H.append(f"""<div class="dsum">
<div class="card pad dhero"><div class="dl">Keputusan disetujui PI</div>
<div class="dv">{cnt["APPROVED"]}<small> / {n}</small></div>
<div class="sbar" role="img" aria-label="Komposisi status: {aria}">{seg}</div>
<ul class="sleg">{leg}</ul></div>
<div class="dtiles">""" + "".join(f'<div class="card pad dtile"><div class="dl">{a}</div><div class="tv">{b}</div><div class="ds">{c}</div></div>'
                                  for a, b, c in tiles) + "</div></div>")

# ---------------------------------------------------------------- antrian PI
if antri:
    H.append('<section class="dblock"><div class="dhead"><h3>Antrian tinjauan PI</h3>'
             '<span class="ds">dikerjakan berurutan; tahap berikutnya menunggu tahap sebelumnya selesai</span></div><ol class="queue card">')
    for i, q in enumerate(antri):
        its = [k for k in ks if k.get("antrian") == q]
        body = "".join(f'<div class="qr"><a href="#dr={k["id"]}" class="qid">{e(k["id"])}</a><span class="qt">{e(k["judul"])}</span>{pill(k["status"])}</div>'
                       for k in its)
        note = f'<div class="qnote">{e(its[0]["catatan_pi"])}</div>' if i == 0 and its[0].get("catatan_pi") else ""
        H.append(f'<li class="qi{" now" if i == 0 else ""}"><span class="qn">{q}</span><div class="qb">{body}{note}</div></li>')
    H.append('</ol></section>')

# ---------------------------------------------------------------- komponen
H.append('<section class="dblock"><div class="dhead"><h3>Komponen model</h3><span class="ds">K1–K9 · pemahaman PI diisi oleh PI</span></div><div class="kgrid">')
for c in komp:
    ds = [k for k in ks if k["komp"] == c["id"]]
    done = sum(k["status"] != "PENDING REVIEW" for k in ds)
    paham = c["paham_pi"]
    pc, pi_ = ("ok", "✓") if paham == "paham" else ("rev", "◐") if paham == "sebagian" else ("pend", "○")
    kode = "<br>".join(link(x) for x in c["kode"]) or "—"
    H.append(f"""<article class="card kc"><header><span class="kid">{e(c["id"])}</span><h4>{e(c["nama"])}</h4></header>
<div><span class="stp st-{pc}"><i aria-hidden="true">{pi_}</i>Pemahaman PI: {e(paham)}</span></div>
<div class="kprog"><div class="kbar"><span style="width:{100 * done / max(len(ds), 1):.0f}%"></span></div><span>{done}/{len(ds)} ditinjau</span></div>
<dl class="kstat"><div><dt>Asal AI</dt><dd>{c["ai"]}</dd></div><div><dt>Belum berjustifikasi</dt><dd>{c["unj"]}</dd></div><div><dt>Butuh eksperimen</dt><dd>{c["eksperimen"]}</dd></div></dl>
<p class="kver"><span>Verifikasi</span>{e(c["verifikasi"])}</p>
<details class="kcode"><summary>Lokasi kode</summary>{kode}</details>
<a class="kfil" href="#" data-k="{e(c["id"])}">Lihat {len(ds)} keputusan →</a></article>""")
H.append('</div></section>')

# ---------------------------------------------------------------- register keputusan


def opt(pairs):
    return "".join(f'<option value="{e(v)}">{e(lab)}</option>' for v, lab in pairs)


H.append('<section class="dblock" id="dreg"><div class="dhead"><h3>Register keputusan</h3><span class="ds" id="dcount"></span></div>'
         '<div class="dtool"><input type="search" id="dq" placeholder="Cari ID, judul, atau nilai…" aria-label="Cari keputusan">'
         f'<select id="dk" aria-label="Komponen"><option value="">Semua komponen</option>{opt((c["id"], c["id"] + " · " + c["nama"]) for c in komp)}</select>'
         f'<select id="ds" aria-label="Status"><option value="">Semua status</option>{opt((s, ST[s][2]) for s in ST)}<option value="Q">Dalam antrian PI</option></select>'
         f'<select id="da" aria-label="Asal"><option value="">Semua asal</option>{opt((a, ASAL_PENDEK[a]) for a in asal)}<option value="EXP">Butuh eksperimen</option></select>'
         '<button class="btn" id="dreset" type="button">Atur ulang</button></div>'
         '<div class="card dlist"><div class="dlh" aria-hidden="true"><span>ID</span><span>Keputusan</span><span>Asal</span><span>Status</span></div>')
for k in ks:
    tags = " ".join(k["asal"] + (["EXP"] if k["eksperimen"] else []))
    txt = (k["id"] + " " + k["judul"] + " " + k["nilai"]).lower()
    catatan = (f'<b>Antrian {k["antrian"]}.</b> ' if k.get("antrian") else "") + e(k.get("catatan_pi") or "")
    kode = "; ".join(link(x) for x in k["kode"].split(";")) if k["kode"] else "—"
    rows = [("Nilai di kode", e(k["nilai"])), ("Bukti klasifikasi", e(k["bukti"])), ("Catatan PI", catatan or "—"),
            ("Usulan AI (tidak mengikat)", e(k["usulan_ai"])), ("Eksperimen yang diusulkan", e(k["eksperimen"]) or "—"), ("Lokasi kode", kode)]
    aps = "".join(f'<abbr class="ap" title="{e(asal[a])}">{e(ASAL_PENDEK[a])}</abbr>' for a in k["asal"])
    det = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows)
    H.append(f'<details class="dr" id="dr-{e(k["id"])}" data-k="{k["komp"]}" data-s="{e(k["status"])}" data-q="{1 if k.get("antrian") else 0}" '
             f'data-a="{tags}" data-t="{e(txt)}"><summary><span class="rid">{e(k["id"])}</span>'
             f'<span class="rt">{e(k["judul"])}<small>{e(k["komp"])}</small></span><span class="ra">{aps}</span>'
             f'<span class="rs">{pill(k["status"])}</span></summary><dl class="rdet">{det}</dl></details>')
H.append('<p class="dempty" id="dempty" hidden>Tidak ada keputusan yang cocok dengan saringan ini.</p></div></section>')

H.append("""<style>
.dsum{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:16px;margin-bottom:28px}
.dhero{display:flex;flex-direction:column;gap:10px}
.dl{font-size:13px;color:var(--muted)}
.dv{font-size:52px;font-weight:650;line-height:1;letter-spacing:-.02em}
.dv small{font-size:20px;color:var(--muted);font-weight:500}
.sbar{display:flex;gap:2px;height:12px;border-radius:6px;overflow:hidden;background:var(--soft)}
.sbar .seg{min-width:6px}
.seg.st-ok,.sw.st-ok{background:var(--st-ok)} .seg.st-exp,.sw.st-exp{background:var(--st-exp)} .seg.st-rev,.sw.st-rev{background:var(--st-rev)}
.seg.st-rej,.sw.st-rej{background:var(--st-rej)} .seg.st-pend,.sw.st-pend{background:var(--rule)}
.sleg{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13px;color:var(--muted)}
.sleg li{display:flex;align-items:center;gap:6px} .sleg b{color:var(--ink);font-weight:600}
.sw{width:10px;height:10px;border-radius:3px;display:inline-block}
.dtiles{display:grid;grid-template-rows:repeat(3,1fr);gap:10px}
.dtile{display:grid;grid-template-columns:1fr auto;grid-template-areas:"l v" "s v";align-items:center;padding:12px 16px}
.dtile .dl{grid-area:l} .dtile .ds{grid-area:s} .dtile .tv{grid-area:v;font-size:26px;font-weight:650}
.ds{font-size:12.5px;color:var(--faint)}
.dblock{margin-bottom:32px}
.dhead{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 12px;margin-bottom:10px}
.dhead h3{margin:0;font-size:17px}
.stp{display:inline-flex;align-items:center;gap:5px;font-size:12.5px;line-height:1;padding:4px 8px;border-radius:999px;border:1px solid var(--rule);
  color:var(--ink);background:var(--panel);white-space:nowrap}
.stp i{font-style:normal;font-size:11px}
.stp.st-ok i{color:var(--st-ok)} .stp.st-exp i{color:var(--st-exp)} .stp.st-rev i{color:var(--st-rev)} .stp.st-rej i{color:var(--st-rej)} .stp.st-pend i{color:var(--st-pend)}
.stp.st-ok{border-color:var(--st-ok)} .stp.st-exp{border-color:var(--st-exp)}
.queue{list-style:none;margin:0;padding:6px 0}
.qi{display:grid;grid-template-columns:40px minmax(0,1fr);gap:12px;padding:12px 18px;border-top:1px solid var(--rule)}
.qi:first-child{border-top:0}
.qn{width:28px;height:28px;border-radius:50%;display:grid;place-items:center;font-size:13px;font-weight:650;background:var(--soft);color:var(--muted)}
.qi.now .qn{background:var(--accent);color:var(--accent-ink)}
.qr{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;padding:3px 0}
.qid{font-weight:600;font-variant-numeric:tabular-nums;min-width:48px}
.qt{flex:1;min-width:200px}
.qnote{margin-top:6px;font-size:13px;color:var(--muted)}
.kgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}
.kc{padding:16px 18px;display:flex;flex-direction:column;gap:10px}
.kc header{display:flex;align-items:baseline;gap:8px}
.kc h4{margin:0;font-size:15px;line-height:1.3}
.kid{font-size:12px;font-weight:650;color:var(--accent);background:var(--soft);border-radius:6px;padding:2px 6px}
.kprog{display:flex;align-items:center;gap:10px;font-size:12.5px;color:var(--muted)}
.kbar{flex:1;height:6px;border-radius:3px;background:var(--soft);overflow:hidden}
.kbar span{display:block;height:100%;background:var(--st-ok);border-radius:3px}
.kstat{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:0}
.kstat div{background:var(--soft);border-radius:8px;padding:6px 8px}
.kstat dt{font-size:11.5px;color:var(--muted);line-height:1.25} .kstat dd{margin:2px 0 0;font-size:17px;font-weight:650}
.kver{margin:0;font-size:13px;color:var(--ink)} .kver span{display:block;font-size:11.5px;color:var(--muted)}
.kcode{font-size:13px} .kcode summary{cursor:pointer;color:var(--link)}
.kfil{margin-top:auto;font-size:13px;font-weight:600}
.dtool{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:10px}
.dtool input{flex:1 1 220px;padding:8px 12px;border:1px solid var(--rule);border-radius:9px;background:var(--panel);color:var(--ink);font:inherit;font-size:14px}
.dtool select{flex:0 1 auto;max-width:100%}
.dlist{overflow:hidden}
.dlh,.dr>summary{display:grid;grid-template-columns:64px minmax(0,1fr) 220px 170px;gap:12px;align-items:center;padding:10px 16px}
.dlh{font-size:12px;color:var(--muted);font-weight:600;background:var(--soft)}
.dr{border-top:1px solid var(--rule)}
.dr>summary{cursor:pointer;list-style:none}
.dr>summary::-webkit-details-marker{display:none}
.dr>summary:hover,.dr[open]>summary{background:var(--soft)}
.rid{font-weight:600;font-variant-numeric:tabular-nums;white-space:nowrap}
.rt{line-height:1.35} .rt small{display:block;color:var(--faint);font-size:12px}
.ra{display:flex;flex-wrap:wrap;gap:4px}
.ap{font-size:11.5px;border:1px solid var(--rule);border-radius:6px;padding:1px 6px;color:var(--muted);text-decoration:none;white-space:nowrap}
.rdet{margin:0;padding:6px 16px 16px 92px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 24px;font-size:13.5px}
.rdet dt{font-size:12px;color:var(--muted);font-weight:600} .rdet dd{margin:2px 0 0;overflow-wrap:anywhere}
.dr.flash>summary{background:var(--hl)}
.dempty{padding:20px 16px;color:var(--muted);margin:0}
@media (max-width:1100px){.dlh,.dr>summary{grid-template-columns:56px minmax(0,1fr) 160px}.dlh span:nth-child(3),.ra{display:none}}
@media (max-width:760px){
  .dsum{grid-template-columns:1fr}
  .dtiles{grid-template-rows:none;grid-template-columns:repeat(3,1fr)}
  .dtile{grid-template-columns:1fr;grid-template-areas:"l" "v" "s"}
  .dlh{display:none}
  .dr>summary{grid-template-columns:auto minmax(0,1fr);grid-template-areas:"id rs" "rt rt";gap:6px 10px}
  .rid{grid-area:id} .rs{grid-area:rs;justify-self:end} .rt{grid-area:rt}
  .rdet{padding:4px 16px 14px;grid-template-columns:1fr}
}
@media (max-width:480px){.dtiles{grid-template-columns:1fr}.dtile{grid-template-columns:1fr auto;grid-template-areas:"l v" "s v"}}
</style>
<script>
(function () {
  const $ = id => document.getElementById(id), rows = [...document.querySelectorAll('#dreg details.dr')];
  function apply() {
    const q = $('dq').value.trim().toLowerCase(), k = $('dk').value, s = $('ds').value, a = $('da').value; let n = 0;
    rows.forEach(r => {
      const ok = (!q || r.dataset.t.includes(q)) && (!k || r.dataset.k === k) &&
        (!s || (s === 'Q' ? r.dataset.q === '1' : r.dataset.s === s)) && (!a || r.dataset.a.split(' ').includes(a));
      r.hidden = !ok; if (ok) n++;
    });
    $('dcount').textContent = n === rows.length ? rows.length + ' keputusan' : n + ' dari ' + rows.length + ' keputusan';
    $('dempty').hidden = n > 0;
  }
  ['dq', 'dk', 'ds', 'da'].forEach(id => $(id).addEventListener('input', apply));
  $('dreset').onclick = () => { ['dq', 'dk', 'ds', 'da'].forEach(id => $(id).value = ''); apply(); };
  document.querySelectorAll('.kfil').forEach(b => b.onclick = ev => {
    ev.preventDefault(); $('dq').value = ''; $('ds').value = ''; $('da').value = ''; $('dk').value = b.dataset.k; apply();
    $('dreg').scrollIntoView({ behavior: 'smooth' });
  });
  function fromHash() {
    const h = decodeURIComponent(location.hash.slice(1));
    if (!h.startsWith('dr=')) return;
    const r = $('dr-' + h.slice(3)); if (!r) return;
    showTab('dashboard'); ['dq', 'dk', 'ds', 'da'].forEach(id => $(id).value = ''); apply();
    r.open = true; r.classList.add('flash'); setTimeout(() => r.classList.remove('flash'), 1600);
    requestAnimationFrame(() => r.scrollIntoView({ block: 'center' }));
  }
  window.addEventListener('hashchange', fromHash);
  apply(); document.addEventListener('DOMContentLoaded', fromHash);
})();
</script>""")
(R / "src" / "dashboard_section.html").write_text("\n".join(H), encoding="utf-8", newline="\n")
print("dashboard_section.html", n, "keputusan")
