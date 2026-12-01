"""Detail karya kunci (penulis + institusi + negara, abstrak, sitasi) dari OpenAlex, dicari per DOI atau per judul dari set pengutip."""
import json, socket, sys, time, re
from pathlib import Path
import requests
import urllib3.util.connection as c
c.allowed_gai_family = lambda: socket.AF_INET
S = Path(sys.argv[1]); H = {"User-Agent": "lineage-check/1.0"}
DOIS = """10.1016/j.coastaleng.2011.02.003 10.1016/j.coastaleng.2011.05.007 10.1016/j.coastaleng.2012.09.002 10.1175/jtech-d-11-00027.1
10.1109/oceans-spain.2011.6003590 10.1016/j.coastaleng.2012.03.003 10.1175/jtech-d-11-00008.1 10.1016/j.coastaleng.2012.08.001 10.1002/2014jc010141
10.1002/we.1542 10.1002/we.1840 10.1002/we.2028 10.1016/j.apor.2026.105010 10.1016/j.coastaleng.2021.104011 10.1016/j.coastaleng.2022.104140
10.1016/j.oceaneng.2023.115053 10.1016/j.coastaleng.2019.01.007 10.1038/s41558-020-00937-z 10.1016/j.coastaleng.2014.01.012 10.1051/e3sconf/20160704002
10.2112/jcoastres-d-16-00198.1 10.1016/j.ocemod.2016.06.008 10.1016/j.cageo.2019.03.004 10.1029/2019jc015312 10.1029/2021ef002285
10.1088/1748-9326/ad96ce 10.1016/j.ecss.2024.108705 10.1016/j.coastaleng.2026.105124 10.1016/j.ecss.2026.110271 10.3390/jmse9111191
10.1016/j.coastaleng.2024.104490 10.1038/s41467-018-04568-z 10.1175/jpo-d-16-0191.1 10.1002/2017gl075272 10.1016/j.ocemod.2023.102210
10.1016/j.ocemod.2024.102346 10.1016/j.coastaleng.2024.104556 10.1029/2026jc024543 10.3389/fmars.2026.1768972 10.1007/978-3-032-15473-6_72
10.1029/2020jc016919 10.1016/j.ocemod.2022.102100 10.1016/j.ocemod.2024.102341 10.1016/j.wace.2026.100899 10.9753/icce.v38.papers.61
10.1016/j.oceaneng.2023.116419 10.9753/icce.v38.currents.26 10.1029/2024jh000523 10.1016/j.coastaleng.2025.104837 10.1016/j.coastaleng.2026.105146
10.1016/j.oceaneng.2023.115380 10.1016/j.ocemod.2023.102168 10.1007/s40722-025-00426-5 10.1016/j.oceaneng.2026.126118 10.1016/j.coastaleng.2024.104557
10.1038/s43247-026-04004-x 10.1016/j.oceaneng.2026.127612 10.1016/j.ocemod.2023.102231 10.3133/ofr20231094 10.1016/j.csr.2025.105551
10.3390/jmse14060544 10.1007/s12040-021-01612-3 10.3390/w13060859 10.1590/0001-3765201520140329 10.1016/j.apor.2016.01.004 10.1016/j.ocemod.2017.06.004
10.1007/s10236-025-01682-7 10.1007/978-3-032-15473-6_46 10.1002/2016jc011957 10.1007/978-3-032-15477-4_1 10.1016/j.ocemod.2020.101695
10.1016/j.coastaleng.2020.103771 10.1016/j.ocemod.2025.102584 10.1016/j.oceaneng.2025.121174""".split()
TITLES = ["The use of wave propagation and reduced complexity inundation models and metamodels", "Weather-type statistical downscaling for ocean wave climate in the Chinese",
          "Downscaling Changing Coastlines in a Changing Climate", "Gaussian Process Emulators in coastal wave modelling", "Hybrid Maritime Climate Reconstruction",
          "Desarrollo de un hindcast híbrido de oleaje espectral", "Compound flood hazard assessment of atoll islands", "Development of Hybrid Approaches for Predicting and Estimating Salt Wedge"]
pool = json.load(open(S / "citing.json", encoding="utf-8")) + json.load(open(S / "citing2.json", encoding="utf-8"))
for t in TITLES:
    m = next((w for w in pool if w["title"] and t.lower() in w["title"].lower()), None)
    print("title", t[:40], "->", m and (m["doi"] or m["id"]))
    if m: DOIS.append(m["doi"].replace("https://doi.org/", "") if m["doi"] else m["id"])
SEL = "id,doi,title,publication_year,primary_location,authorships,abstract_inverted_index,cited_by_count,type,open_access"
def get(params):
    for k in range(8):
        try:
            r = requests.get("https://api.openalex.org/works", headers=H, timeout=90, params=params).json()
            if "results" in r: return r["results"]
            print("  api:", str(r)[:120], flush=True)
        except Exception as e: print("  net:", type(e).__name__, flush=True)
        time.sleep(4 * (k + 1))
    raise RuntimeError(params)
def ab(inv): return " ".join(w for _, w in sorted((p, w) for w, ps in inv.items() for p in ps)) if inv else ""
out = {}
dois = [d for d in dict.fromkeys(DOIS) if not d.startswith("https://openalex")]
ids = [d.rsplit("/", 1)[1] for d in DOIS if d.startswith("https://openalex")]
for i in range(0, len(dois), 40):
    for x in get({"filter": "doi:" + "|".join(dois[i:i + 40]), "per-page": 50, "select": SEL}): out[x["id"]] = x
    time.sleep(1)
if ids:
    for x in get({"filter": "openalex:" + "|".join(ids), "per-page": 50, "select": SEL}): out[x["id"]] = x
rows = []
for x in out.values():
    au = [{"name": a["author"]["display_name"], "inst": [i.get("display_name") for i in a.get("institutions", [])][:2],
           "cc": sorted({i.get("country_code") for i in a.get("institutions", []) if i.get("country_code")})} for a in x.get("authorships", [])]
    rows.append({"openalex": x["id"], "doi": (x.get("doi") or "").replace("https://doi.org/", "").lower(), "title": x["title"], "year": x["publication_year"],
                 "venue": ((x.get("primary_location") or {}).get("source") or {}).get("display_name"), "type": x.get("type"),
                 "cited_by": x["cited_by_count"], "oa": (x.get("open_access") or {}).get("oa_url"), "authors": au, "abstract": ab(x.get("abstract_inverted_index"))})
(S / "details.json").write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")
found = {r["doi"] for r in rows}
print("records", len(rows), "missing", [d for d in dois if d.lower() not in found])
