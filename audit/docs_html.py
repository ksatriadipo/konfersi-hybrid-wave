"""Tab "Dokumen" — semua dokumen Markdown repo dibaca langsung di halaman.

Pakai: python audit/docs_html.py  → src/docs_section.html (disisipkan splice_metode.py di <!--DOKUMEN-->)
Isi Markdown ditanam sebagai JSON lalu dirender di browser (marked + KaTeX + Mermaid).
Tautan langsung: index.html#doc=METHODOLOGY_AUDIT
"""
import json
from pathlib import Path

R = Path(__file__).resolve().parent.parent
GRUP = [
    ("Research Phase 0", [
        ("BRIEF_PHASE0", "Brief Phase 0"),
        ("RESEARCH_PROGRESS_DASHBOARD", "Dashboard"),
        ("METHODOLOGY_AUDIT", "Audit metodologi"),
        ("MODEL_ARCHITECTURE", "Arsitektur model"),
        ("MATHEMATICAL_FOUNDATION", "Fondasi matematis"),
        ("WORKED_CALCULATIONS", "Kalkulasi manual"),
        ("METHODOLOGICAL_DECISION_REGISTER", "Register keputusan"),
        ("LITERATURE_MATRIX", "Matriks literatur"),
        ("RESEARCH_GAP_CANDIDATES", "Kandidat celah riset"),
        ("AI_CONTRIBUTION_LOG", "Log kontribusi AI"),
    ]),
    ("Pengembangan", [
        ("ALUR", "Alur & intervensi"),
        ("BATASAN", "Batasan"),
        ("PENELITIAN", "Gambar penelitian"),
        ("CHANGELOG", "Log perubahan"),
        ("README", "README"),
    ]),
]
docs, nav = {}, []
for g, items in GRUP:
    nav.append('<div class="p0g">' + g + '</div><div class="chips">')
    for k, lab in items:
        f = R / f"{k}.md"
        if not f.exists():
            continue
        docs[k] = f.read_text(encoding="utf-8")
        nav.append(f'<button class="chip" data-doc="{k}" aria-pressed="false" title="{k}.md">{lab}</button>')
    nav.append('</div>')

blob = json.dumps(docs, ensure_ascii=False).replace("</", "<\\/")
H = """<div class="card pad mhero"><div class="eyebrow">Dokumen riset</div><h2>Dokumen</h2>
<p class="lead" style="margin-bottom:0">Semua dokumen Markdown repo, termasuk brief dan deliverable Research Phase 0, bisa dibaca langsung di sini.
Rumus dan diagram ikut dirender. Tautan antardokumen terbuka di halaman ini. Bagikan satu dokumen dengan alamat <code>#doc=NAMA</code>.</p></div>
<div class="card pad p0nav">""" + "".join(nav) + """</div>
<div class="card pad"><div class="p0head"><b id="p0name"></b><a id="p0gh" target="_blank" rel="noopener">buka di GitHub ↗</a></div>
<article class="p0doc" id="p0doc"><p>Memuat…</p></article></div>
<script type="application/json" id="p0data">""" + blob + """</script>
<style>
.p0g{font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.05em;margin:4px 0 6px}
.p0head{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:baseline;justify-content:space-between;border-bottom:1px solid var(--rule);padding-bottom:8px;margin-bottom:8px}
.p0head b{font-family:ui-monospace,monospace;font-size:13px;color:var(--muted)} .p0head a{font-size:13px}
.p0doc{font-size:15px;line-height:1.65;max-width:980px;overflow-wrap:anywhere}
.p0doc h1{font-size:24px;margin:.4em 0 .6em} .p0doc h2{font-size:20px;margin:1.6em 0 .5em;border-bottom:1px solid var(--rule);padding-bottom:4px}
.p0doc h3{font-size:17px;margin:1.3em 0 .4em} .p0doc h4{font-size:15px;margin:1.1em 0 .3em}
.p0doc .tw{overflow-x:auto;margin:10px 0} .p0doc table{border-collapse:collapse;font-size:13.5px;min-width:60%}
.p0doc th,.p0doc td{border:1px solid var(--rule);padding:5px 8px;text-align:left;vertical-align:top;overflow-wrap:normal}
.p0doc th{background:var(--soft)} .p0doc code{background:var(--soft);padding:1px 4px;border-radius:4px;font-size:.9em}
.p0doc pre{background:var(--soft);padding:10px;border-radius:8px;overflow-x:auto} .p0doc pre code{background:none;padding:0}
.p0doc blockquote{border-left:3px solid var(--accent);margin:10px 0;padding:4px 12px;color:var(--muted)}
.p0doc .katex-display{overflow-x:auto;overflow-y:hidden;padding:4px 0} .p0doc img{max-width:100%;height:auto}
.p0doc .mermaid{overflow-x:auto} .p0doc details{margin:6px 0}
</style>
<script>
(function () {
  const D = JSON.parse(document.getElementById('p0data').textContent);
  const art = document.getElementById('p0doc'), GH = 'https://github.com/ksatriadipo/konfersi-hybrid-wave/blob/main/';
  const chips = document.querySelectorAll('.p0nav .chip');
  let cur = null, libs = null;
  function load(src) { return new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = no; document.head.appendChild(s); }); }
  function ready() {
    if (!libs) libs = Promise.all([
      window.marked ? 0 : load('https://cdnjs.cloudflare.com/ajax/libs/marked/12.0.2/marked.min.js'),
      new Promise(ok => { const t = setInterval(() => { if (window.katex) { clearInterval(t); ok(); } }, 100); setTimeout(() => { clearInterval(t); ok(); }, 8000); })
    ]);
    return libs;
  }
  // rumus diamankan dulu agar _ dan \\ tidak dimakan Markdown; kode tidak disentuh
  function render(md) {
    const M = [];
    const put = (x, disp) => { M.push([x, disp]); return 'KTXM' + (M.length - 1) + 'Q'; };
    md = md.split(/(```[\\s\\S]*?```|`[^`\\n]*`)/).map((p, i) => i % 2 ? p :
      p.replace(/\\$\\$([\\s\\S]+?)\\$\\$/g, (_, x) => put(x, true)).replace(/\\$([^$\\n]+?)\\$/g, (_, x) => put(x, false))).join('');
    let h = marked.parse(md);
    h = h.replace(/KTXM(\\d+)Q/g, (_, i) => {
      const [x, disp] = M[+i];
      try { return window.katex ? katex.renderToString(x, { displayMode: disp, throwOnError: false }) : (disp ? '$$' + x + '$$' : '$' + x + '$'); }
      catch (e) { return x; }
    });
    return h;
  }
  function mermaidRun() {
    const ns = [...art.querySelectorAll('pre > code.language-mermaid')].map(c => {
      const d = document.createElement('div'); d.className = 'mermaid'; d.textContent = c.textContent; c.parentNode.replaceWith(d); return d;
    });
    if (!ns.length) return;
    const draw = () => {
      const t = document.documentElement.dataset.theme, dark = t ? t === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
      mermaid.initialize({ startOnLoad: false, theme: dark ? 'dark' : 'default', securityLevel: 'strict', flowchart: { htmlLabels: true, useMaxWidth: false } });
      mermaid.run({ nodes: ns }).catch(() => {});
    };
    window.mermaid ? draw() : load('https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js').then(draw);
  }
  function open(k, anchor) {
    if (!D[k]) k = 'BRIEF_PHASE0';
    chips.forEach(c => c.setAttribute('aria-pressed', c.dataset.doc === k));
    document.getElementById('p0name').textContent = k + '.md';
    document.getElementById('p0gh').href = GH + k + '.md';
    if (cur === k && !anchor) return;
    cur = k;
    ready().then(() => {
      art.innerHTML = render(D[k]);
      art.querySelectorAll('table').forEach(t => { const w = document.createElement('div'); w.className = 'tw'; t.replaceWith(w); w.appendChild(t); });
      art.querySelectorAll('a[href]').forEach(a => {
        const u = a.getAttribute('href');
        const m = u.match(/^(?:\\.\\.\\/konfersi-hybrid-wave\\/|\\.\\/)?([A-Za-z0-9_]+)\\.md(#.*)?$/);
        if (m && D[m[1]]) { a.href = '#doc=' + m[1] + (m[2] ? '&' + m[2].slice(1) : ''); a.removeAttribute('target'); }
        else if (u.startsWith('#')) a.href = '#doc=' + k + '&' + u.slice(1);
        else if (!/^(https?:|mailto:)/.test(u)) { a.href = GH + u; a.target = '_blank'; a.rel = 'noopener'; }
        else { a.target = '_blank'; a.rel = 'noopener'; }
      });
      mermaidRun();
      const el = anchor && (document.getElementById(anchor) || document.getElementById(anchor.toLowerCase()));
      requestAnimationFrame(() => (el || art.parentNode).scrollIntoView());
    }).catch(() => { art.innerHTML = '<pre></pre>'; art.firstChild.textContent = D[k]; });
  }
  chips.forEach(c => c.onclick = () => { location.hash = 'doc=' + c.dataset.doc; });
  function fromHash() {
    const h = decodeURIComponent(location.hash.slice(1));
    if (!h.startsWith('doc=')) return;
    const [k, anchor] = h.slice(4).split('&');
    showTab('dokumen'); open(k, anchor);
  }
  window.addEventListener('hashchange', fromHash);
  fromHash();
  // buka dokumen pertama saat tab dibuka tanpa hash
  const tabBtn = document.querySelector('nav.tabs [data-t="dokumen"]');
  if (tabBtn) tabBtn.addEventListener('click', () => { if (!cur) open('BRIEF_PHASE0'); });
})();
</script>"""
(R / "src" / "docs_section.html").write_text(H, encoding="utf-8", newline="\n")
print("docs_section.html", len(docs), "dokumen,", len(blob) // 1024, "KB")
