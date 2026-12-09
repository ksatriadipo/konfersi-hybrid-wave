import re, sys
from pathlib import Path
S = Path(sys.argv[1])
t = (S / "template.html").read_text(encoding="utf-8")
sec = (S / "metode_section.html").read_text(encoding="utf-8")
if (S / "batasan_table.html").exists():
    sec = sec.replace("<!--BATASAN-->", (S / "batasan_table.html").read_text(encoding="utf-8"))
if (S / "alur_section.html").exists():
    sec = sec.replace("<!--ALUR-->", (S / "alur_section.html").read_text(encoding="utf-8"))
if (S / "changelog_section.html").exists():
    sec = sec.replace("<!--CHANGELOG-->", (S / "changelog_section.html").read_text(encoding="utf-8"))
if (S / "galeri_section.html").exists():
    sec = sec.replace("<!--GALERI-->", (S / "galeri_section.html").read_text(encoding="utf-8"))
if (S / "dashboard_section.html").exists():
    sec = sec.replace("<!--DASHBOARD-->", (S / "dashboard_section.html").read_text(encoding="utf-8"))
if (S / "docs_section.html").exists():
    sec = sec.replace("<!--DOKUMEN-->", (S / "docs_section.html").read_text(encoding="utf-8"))
if (S / "calc_section.html").exists():
    sec = sec.replace("<!--CALC-->", (S / "calc_section.html").read_text(encoding="utf-8"))
css = (S / "metode.css").read_text(encoding="utf-8")

a = t.index("<!-- ================================================================ METODE KONFERSI WAVE -->")
b = t.index("<!-- ================================================================ SILSILAH -->")
t = t[:a] + sec + t[b:]

tsec = (S / "teori_section.html").read_text(encoding="utf-8")
if "<!-- ================================================================ TEORI GELOMBANG -->" in t:
    a = t.index("<!-- ================================================================ TEORI GELOMBANG -->")
    b = t.index("<!-- ================================================================ METODE KONFERSI WAVE -->")
    t = t[:a] + tsec + t[b:]
else:
    a = t.index("<!-- ================================================================ METODE KONFERSI WAVE -->")
    t = t[:a] + tsec + t[a:]

a = t.index("/* metode */")
b = t.index(".toast{position:fixed;")
t = t[:a] + css + t[b:]

# urutan penting: teori.js memakai helper window.KWA dari metode_anim.js
for sid, fn in [("metode-js", "metode.js"), ("metode-anim", "metode_anim.js"), ("teori-js", "teori.js")]:
    t = re.sub(r'<script id="%s">.*?</script>\n' % sid, "", t, flags=re.S)
for sid, fn in [("metode-js", "metode.js"), ("metode-anim", "metode_anim.js"), ("teori-js", "teori.js")]:
    code = (S / fn).read_text(encoding="utf-8")
    i = t.rindex("</body>")
    t = t[:i] + '<script id="%s">\n' % sid + code + "</script>\n" + t[i:]
(S / "template.html").write_text(t, encoding="utf-8", newline="\n")
print("ok", len(t))
