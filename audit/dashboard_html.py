"""Tab "Dashboard Riset" dari audit/dashboard.json (dibuat audit/register.py).

Pakai: python audit/dashboard_html.py  → src/dashboard_section.html (disisipkan splice_metode.py di <!--DASHBOARD-->)
"""
import json
from html import escape as e
from pathlib import Path

R = Path(__file__).resolve().parent.parent
d = json.loads((R / "audit" / "dashboard.json").read_text(encoding="utf-8"))
ks, komp, asal = d["keputusan"], d["komponen"], d["asal"]
GH = "https://github.com/ksatriadipo/konfersi-hybrid-wave/blob/main/"


def link(s):
    lab, _, url = s.partition("|")
    return f'<a href="{e(url)}" target="_blank" rel="noopener">{e(lab)}</a>' if url else e(lab)


n = len(ks)
kpi = [("Keputusan", n), ("PENDING REVIEW", sum(k["status"] == "PENDING REVIEW" for k in ks)),
       ("APPROVED (oleh PI)", sum(k["status"] == "APPROVED" for k in ks)),
       ("REQUIRES EXPERIMENT", sum(k["status"] == "REQUIRES EXPERIMENT" for k in ks)),
       ("Dalam antrian PI", sum(bool(k.get("antrian")) for k in ks)),
       ("Melibatkan AI", sum("AI" in k["asal"] for k in ks)),
       ("Belum berjustifikasi", sum("UNJ" in k["asal"] for k in ks)),
       ("Butuh eksperimen", sum(bool(k["eksperimen"]) for k in ks))]

H = ['<div class="card pad mhero"><div class="eyebrow">Research Phase 0 · audit metodologi</div>',
     '<h2>Dashboard riset</h2>',
     '<p class="lead" style="margin-bottom:0">Status setiap komponen model dan setiap keputusan metodologis. '
     'Semua keputusan berstatus <b>PENDING REVIEW</b> sampai PI menetapkan APPROVED / REVISE / REJECTED / REQUIRES EXPERIMENT. '
     f'Objek audit: tag <code>{e(d["tag"])}</code>. Dokumen lengkap: '
     + " · ".join(f'<a href="#doc={f}">{f}</a>' for f in
                  ["METHODOLOGY_AUDIT", "METHODOLOGICAL_DECISION_REGISTER", "MATHEMATICAL_FOUNDATION",
                   "WORKED_CALCULATIONS", "LITERATURE_MATRIX", "RESEARCH_GAP_CANDIDATES", "AI_CONTRIBUTION_LOG"])
     + '.</p></div>',
     '<div class="dbk">' + "".join(f'<div class="card pad"><div class="v">{v}</div><div class="l">{e(l)}</div></div>' for l, v in kpi) + '</div>',
     '<h3>Komponen model</h3><div class="card pad" style="overflow-x:auto"><table class="dbt"><thead><tr>'
     '<th>Komponen</th><th>Pemahaman PI</th><th>Verifikasi</th><th>Keputusan</th><th>AI</th><th>Belum berjustifikasi</th><th>Eksperimen</th><th>Kode</th>'
     '</tr></thead><tbody>']
for c in komp:
    H.append(f'<tr><td><b>{e(c["id"])}</b> {e(c["nama"])}</td><td><span class="badge st-rencana">{e(c["paham_pi"])}</span></td>'
             f'<td>{e(c["verifikasi"])}</td><td>{c["pending"]} pending / {c["n_keputusan"]}</td><td>{c["ai"]}</td><td>{c["unj"]}</td>'
             f'<td>{c["eksperimen"]}</td><td>{"<br>".join(link(x) for x in c["kode"])}</td></tr>')
H.append('</tbody></table></div>')

H.append('<h3>Keputusan metodologis</h3><div class="chips" id="dbf">'
         '<button class="chip" data-f="" aria-pressed="true">Semua</button>'
         + "".join(f'<button class="chip" data-f="{a}" aria-pressed="false" title="{e(t)}">{a} · {e(t)}</button>' for a, t in asal.items())
         + '<button class="chip" data-f="EXP" aria-pressed="false">butuh eksperimen</button><button class="chip" data-f="Q" aria-pressed="false">antrian PI</button></div>'
         '<div class="card pad" style="overflow-x:auto"><table class="dbt" id="dbk"><thead><tr>'
         '<th>ID</th><th>Komp.</th><th>Keputusan</th><th>Asal</th><th>Status</th><th>Catatan PI</th><th>Kode</th><th>Eksperimen</th></tr></thead><tbody>')
for k in ks:
    tags = " ".join(k["asal"] + (["EXP"] if k["eksperimen"] else []) + (["Q"] if k.get("antrian") else []))
    st = "berjalan" if k["status"] == "REQUIRES EXPERIMENT" else "berhasil" if k["status"] == "APPROVED" else "rencana"
    cat = (f'<b>antrian {k["antrian"]}</b> · ' if k.get("antrian") else "") + e(k.get("catatan_pi") or "")
    H.append(f'<tr data-a="{tags}"><td><b>{e(k["id"])}</b></td><td>{e(k["komp"])}</td>'
             f'<td>{e(k["judul"])}<div class="dbn">{e(k["nilai"])}</div></td>'
             f'<td>{" ".join(f"<span class=dba>{e(a)}</span>" for a in k["asal"])}</td>'
             f'<td><span class="badge st-{st}">{e(k["status"])}</span></td><td>{cat or "—"}</td><td>{link(k["kode"]) if k["kode"] else "—"}</td>'
             f'<td>{e(k["eksperimen"]) or "—"}</td></tr>')
H.append('</tbody></table></div>')
H.append("""<style>
.dbk{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin:14px 0}
.dbk .v{font-size:28px;font-weight:700;color:var(--accent)} .dbk .l{color:var(--muted);font-size:13px}
table.dbt{border-collapse:collapse;width:100%;font-size:13.5px} .dbt th,.dbt td{border-bottom:1px solid var(--rule);padding:6px 8px;text-align:left;vertical-align:top}
.dbt th{color:var(--muted);font-weight:600} .dbt td:first-child b{white-space:nowrap} .dbn{color:var(--muted);font-size:12.5px;margin-top:2px}
.dba{display:inline-block;border:1px solid var(--rule);border-radius:6px;padding:0 5px;margin:1px;font-size:12px}
</style>
<script>
(function(){var b=document.querySelectorAll('#dbf .chip');b.forEach(function(x){x.onclick=function(){
b.forEach(function(y){y.setAttribute('aria-pressed',y===x)});var f=x.dataset.f;
document.querySelectorAll('#dbk tbody tr').forEach(function(r){r.style.display=!f||r.dataset.a.split(' ').indexOf(f)>=0?'':'none'})}})})();
</script>""")
(R / "src" / "dashboard_section.html").write_text("\n".join(H), encoding="utf-8", newline="\n")
print("dashboard_section.html", len(ks), "keputusan")
