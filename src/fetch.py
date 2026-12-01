import json, socket, sys, time
from pathlib import Path
import requests
import urllib3.util.connection as c
c.allowed_gai_family = lambda: socket.AF_INET
OUT = Path(sys.argv[1])
H = {"User-Agent": "lineage-check/1.0"}
SEEDS = {"camus2011_hybrid": "10.1016/j.coastaleng.2011.05.007", "camus2011_selection": "10.1016/j.coastaleng.2011.02.003",
         "camus2013_dow": "10.1016/j.coastaleng.2012.09.002"}
def abstract(inv):
    if not inv: return ""
    pos = sorted((p, w) for w, ps in inv.items() for p in ps)
    return " ".join(w for _, w in pos)
works = {}
for tag, doi in SEEDS.items():
    w = requests.get(f"https://api.openalex.org/works/doi:{doi}", headers=H, timeout=60).json()
    wid = w["id"].rsplit("/", 1)[1]
    print(tag, wid, w["cited_by_count"], flush=True)
    page = 1
    while page:
        for k in range(6):
            r = requests.get("https://api.openalex.org/works", headers=H, timeout=90, params={
                "filter": f"cites:{wid}", "per-page": 200, "page": page,
                "select": "id,doi,title,publication_year,primary_location,authorships,abstract_inverted_index,cited_by_count,type"}).json()
            if "results" in r:
                break
            print("retry", k, str(r)[:150], flush=True)
            time.sleep(5 * (k + 1))
        for x in r["results"]:
            e = works.setdefault(x["id"], {"id": x["id"], "doi": x.get("doi"), "title": x.get("title"), "year": x.get("publication_year"),
                 "venue": ((x.get("primary_location") or {}).get("source") or {}).get("display_name"),
                 "authors": [a["author"]["display_name"] for a in x.get("authorships", [])][:6],
                 "abstract": abstract(x.get("abstract_inverted_index")), "cites": [], "cited_by": x.get("cited_by_count"), "type": x.get("type")})
            e["cites"].append(tag)
        page = page + 1 if len(r["results"]) == 200 else None
        time.sleep(0.3)
OUT.write_text(json.dumps(list(works.values()), ensure_ascii=False), encoding="utf-8")
print("total unique citing works", len(works))
