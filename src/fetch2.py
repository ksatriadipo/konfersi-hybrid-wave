"""Pengutip paper turunan (HyWaves, BinWaves, Gouldby 2014, HyTCWaves, HySwash) via OpenAlex, paging per halaman tanpa API key."""
import json, socket, sys, time
from pathlib import Path
import requests
import urllib3.util.connection as c
c.allowed_gai_family = lambda: socket.AF_INET
DIR = Path(sys.argv[1]); H = {"User-Agent": "lineage-check/1.0"}
SEEDS = {"hywaves": "10.1016/j.ocemod.2023.102210", "binwaves": "10.1016/j.ocemod.2024.102346", "gouldby2014": "10.1016/j.coastaleng.2014.01.012",
         "hytcwaves": "10.1016/j.ocemod.2022.102100", "hyswash": "10.1016/j.oceaneng.2023.116419"}
SEL = "id,doi,title,publication_year,primary_location,authorships,abstract_inverted_index,cited_by_count,type"
def get(url, params=None):
    for k in range(8):
        try:
            r = requests.get(url, headers=H, timeout=90, params=params).json()
            if "error" not in r: return r
            print("  api:", str(r)[:120], flush=True)
        except Exception as e: print("  net:", type(e).__name__, flush=True)
        time.sleep(4 * (k + 1))
    raise RuntimeError(url)
def abstract(inv):
    return " ".join(w for _, w in sorted((p, w) for w, ps in inv.items() for p in ps)) if inv else ""
allw = {}
for tag, doi in SEEDS.items():
    wid = get(f"https://api.openalex.org/works/doi:{doi}")["id"].rsplit("/", 1)[1]
    page, n = 1, 0
    while page:
        r = get("https://api.openalex.org/works", {"filter": f"cites:{wid}", "per-page": 200, "page": page, "select": SEL})
        for x in r["results"]:
            e = allw.setdefault(x["id"], {"id": x["id"], "doi": x.get("doi"), "title": x.get("title"), "year": x.get("publication_year"),
                "venue": ((x.get("primary_location") or {}).get("source") or {}).get("display_name"),
                "authors": [a["author"]["display_name"] for a in x.get("authorships", [])][:6],
                "abstract": abstract(x.get("abstract_inverted_index")), "cited_by": x.get("cited_by_count"), "seeds": []})
            e["seeds"].append(tag); n += 1
        page = page + 1 if len(r["results"]) == 200 else None
        time.sleep(1)
    print(tag, wid, n, flush=True)
(DIR / "citing2.json").write_text(json.dumps(list(allw.values()), ensure_ascii=False), encoding="utf-8")
old = {w["id"] for w in json.load(open(DIR / "citing.json", encoding="utf-8"))}
print("unique", len(allw), "new (not in first set)", sum(1 for k in allw if k not in old))
