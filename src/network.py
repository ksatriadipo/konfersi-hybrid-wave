"""Peta ko-okurensi istilah gaya VOSviewer dari judul + abstrak karya terkurasi.

Istilah: n-gram 1–3 kata (tanpa stopword di tepi), sinonim digabung, istilah umum dibuang, ≥ MIN_DOCS karya.
Bobot garis: jumlah karya yang memuat kedua istilah; kekuatan asosiasi (VOSviewer) = c_ij / (n_i n_j) untuk tata letak.
Warna: (a) cabang klasifikasi dengan proporsi kemunculan relatif terbesar; (b) klaster komunitas Louvain.
"""
import collections
import itertools
import json
import math
import re
import sys
from pathlib import Path

import networkx as nx
import numpy as np

S = Path(sys.argv[1])
D = json.loads((S / "data.json").read_text(encoding="utf-8"))
W = D["works"]
MIN_DOCS, MAX_TERMS = 3, 120

STOP = set("""a an the of and or in on at to for from by with without into onto over under between among within across along per via
is are was were be been being this that these those it its their there here we our us they them which who whom whose what when where
while than then thus also as such both each other any all some more most less least many much several very can could may might will
would should must not no nor only same so too however therefore moreover furthermore although though because since due using used use
based new present presents presented paper study studies work approach approaches method methods methodology results result show shows
shown propose proposed proposes developed develop development allows allow allowing provide provides provided provides including include
includes obtain obtained one two three four first second different various well good high higher low lower large larger small smaller
important particular specific given different respectively order terms term case cases set sets number numbers time times type types
level levels process processes value values analysis analyses assessment assessments estimate estimation estimates estimated main
key total full long short term long-term short-term useful effective efficient efficiently accurate accuracy significant significantly
specially especially however commonly common often usually typically generally recent recently current currently future past able
need needs required require requires application applications applied apply area areas region regions location locations site sites
data model models modelling modeling framework tool tools technique techniques condition conditions parameter parameters variable
variables information""".split())
SYN = {"radial basis functions": "radial basis function", "rbf": "radial basis function", "rbfs": "radial basis function",
       "maximum dissimilarity algorithm": "maximum dissimilarity", "mda": "maximum dissimilarity", "maxdiss": "maximum dissimilarity",
       "maximum dissimilarity selection algorithm": "maximum dissimilarity", "simulating waves nearshore": "swan", "swan model": "swan",
       "significant wave heights": "significant wave height", "hs": "significant wave height", "tropical cyclones": "tropical cyclone",
       "tcs": "tropical cyclone", "tc": "tropical cyclone", "metamodels": "metamodel", "meta-model": "metamodel", "meta-models": "metamodel",
       "emulators": "emulator", "surrogate models": "surrogate model", "neural networks": "neural network", "anns": "neural network",
       "ann": "neural network", "artificial neural networks": "neural network", "artificial neural network": "neural network",
       "wave spectra": "wave spectrum", "directional wave spectra": "directional wave spectrum", "weather types": "weather type",
       "sea states": "sea state", "wave climates": "wave climate", "hybrid models": "hybrid model", "coastal areas": "coastal area",
       "wind turbines": "wind turbine", "offshore wind turbines": "offshore wind turbine", "ports": "port", "harbours": "harbour",
       "harbors": "harbour", "harbor": "harbour", "estuaries": "estuary", "beaches": "beach", "atolls": "atoll", "reefs": "reef",
       "coral reefs": "coral reef", "storm surges": "storm surge", "reanalyses": "reanalysis", "hindcasts": "hindcast", "buoys": "buoy",
       "simulations": "simulation", "numerical simulations": "numerical simulation", "climate projections": "climate projection",
       "waves": "wave", "swells": "swell", "storms": "storm", "floods": "flood", "flooding": "flood", "statistical techniques": "statistical technique",
       "dynamical downscaling": "dynamical downscaling", "deep learning model": "deep learning", "machine learning techniques": "machine learning",
       "representative sea states": "representative sea state", "xbeach model": "xbeach", "swash model": "swash", "era5 reanalysis": "era5"}
SYN.update({"dissimilarity algorithm": "maximum dissimilarity", "algorithm mda": "maximum dissimilarity",
            "dissimilarity algorithm mda": "maximum dissimilarity", "maximum dissimilarity algorithm mda": "maximum dissimilarity",
            "basis functions": "radial basis function", "basis function": "radial basis function", "radial basis": "radial basis function",
            "wave heights": "wave height", "significant wave height": "wave height", "spectra": "wave spectrum", "wave spectra": "wave spectrum",
            "directional wave spectrum": "directional wave spectrum", "coastal flood": "coastal flooding", "flood": "coastal flooding",
            "structures": "coastal structures", "structure": "coastal structures", "climate change scenarios": "climate projection",
            "scenario": "climate projection", "climate projections": "climate projection", "simulating waves": "swan",
            "simulating waves nearshore swan": "swan", "principal component": "principal component analysis", "pca": "principal component analysis",
            "multimodal wave spectra": "multimodal wave", "multimodal wave spectrum": "multimodal wave", "forecast": "forecasting",
            "offshore wind farms": "offshore wind", "offshore wind farm": "offshore wind", "nearshore wave climate": "nearshore wave",
            "nearshore waves": "nearshore wave", "offshore waves": "offshore wave", "storm surges": "storm surge", "tropical cyclones": "tropical cyclone",
            "estuarine environments": "estuary", "wave reanalysis": "reanalysis", "reanalysis databases": "reanalysis", "wave hindcast": "hindcast",
            "sea states": "sea state", "representative sea states": "sea state"})
GENERIC = {"wave", "waves", "coastal", "climate", "nearshore", "ocean", "sea", "water", "approach", "hybrid", "statistical", "numerical",
           "downscaling", "model", "method", "conditions", "computational", "high-resolution", "resolution", "simulation", "simulations",
           "dynamical", "spatial", "temporal", "local", "global", "regional", "offshore", "deep", "shallow", "physical", "process-based",
           "computationally", "cost", "costs", "computational cost", "time series", "series", "historical", "risk", "hazard", "impact",
           "impacts", "change", "changes", "variability", "distribution", "distributions", "field", "fields", "range", "scale", "scales"}


def norm(t):
    import unicodedata
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"[^a-z0-9\-\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def terms_of(text):
    toks = norm(text).split()
    out = set()
    for n in (3, 2, 1):
        for i in range(len(toks) - n + 1):
            g = toks[i:i + n]
            if g[0] in STOP or g[-1] in STOP or any(len(x) < 2 for x in g) or any(x.isdigit() for x in g):
                continue
            if n > 1 and any(x in STOP for x in g[1:-1]):
                continue
            t = " ".join(g)
            for _ in range(3):  # rantai sinonim (floods → flood → coastal flooding)
                t = SYN.get(t, t)
            if t.endswith("s") and t[:-1] in SYN.values():
                t = t[:-1]
            out.add(t)
    return out


UNI = set("""swan swash xbeach era5 gow reanalysis hindcast emulator metamodel surrogate flood storm wind swell tide surge reef estuary
beach atoll port harbour buoy altimeter satellite salinity shoreline run-up overtopping erosion typhoon hurricane kriging clustering
k-means pca energy power turbine mooring fatigue downtime operability agitation calibration validation uncertainty extreme interpolation
propagation refraction bathymetry coastline sediment morphology infragravity set-up projection scenario cmip6 enso monsoon cyclone
spectrum spectra partition partitions sea-level breakwater structure structures loads forecast forecasting nowcasting island islands
weather precipitation discharge wetland mangrove vegetation lagoon bay gulf strait atolls""".split())
MULTI_BAD = set("""has have had limited complex performance addition generated compared associated mean states systems validated able
john wiley sons published elsevier copyright rights reserved author authors height peak computationally computational cost effort efficiency
expensive intensive demanding spatial ocean numerical coastal multivariate resolution""".split()) - {"coastal"}
SYN.update({"southern oscillation": "enso", "el nino": "enso", "el nino southern oscillation": "enso", "nino southern oscillation": "enso",
            "wave reanalysis databases": "reanalysis", "local wave climate": "wave climate", "hybrid statistical": "hybrid statistical dynamical",
            "statistical dynamical": "hybrid statistical dynamical", "flooding events": "coastal flooding", "coastal flooding events": "coastal flooding",
            "sea-level rise": "sea-level", "compound coastal flooding": "compound flooding", "coastal flood risk": "flood risk", "wind farms": "offshore wind",
            "wind turbines": "wind turbine", "spectral wave": "wave spectrum", "extreme events": "extreme", "generalized extreme": "extreme value",
            "extreme value analysis": "extreme value", "extremes": "extreme"})
BAD_TERMS = {"wide range", "combining statistical", "local wave", "northern spain", "southern california", "wave height peak", "height peak period", "ocean wave", "coastal wave", "numerical wave", "multivariate wave", "spatial resolution",
             "spatial variability", "wave generation", "climate variability", "john wiley sons"}

docs = []
for w in W:
    txt = (w["title"] or "") + ". " + (w["abstract"] or "")
    docs.append(terms_of(txt))
df = collections.Counter(t for d in docs for t in d)
cand = [t for t, c in df.items() if c >= MIN_DOCS and t not in GENERIC and t not in STOP
        and t not in BAD_TERMS and ((" " in t and not set(t.split()) & MULTI_BAD) or t in UNI or t in SYN.values())]
# buang unigram/bigram yang hampir selalu muncul sebagai bagian dari frasa yang lebih panjang (gaya VOSviewer)
cand.sort(key=lambda t: (-df[t], -len(t)))
keep = []
for t in cand:
    sup = [u for u in keep if f" {t} " in f" {u} " and u != t]
    if sup and max(df[u] for u in sup) >= 0.7 * df[t]:
        continue
    # frasa panjang yang jarang dan sub-frasanya lebih kuat → biarkan subfrasa
    keep.append(t)
keep = sorted(keep, key=lambda t: -df[t])[:MAX_TERMS]
idx = {t: i for i, t in enumerate(keep)}
co = collections.Counter()
occ = collections.defaultdict(list)
for k, d in enumerate(docs):
    ts = sorted(idx[t] for t in d if t in idx)
    for i in ts:
        occ[i].append(k)
    for a, b in itertools.combinations(ts, 2):
        co[(a, b)] += 1
# warna per cabang: cabang dengan lift (proporsi dalam cabang / proporsi global) × jumlah terbesar
bcount = collections.Counter(w["b"] for w in W)
br_of = {}
for i, t in enumerate(keep):
    c = collections.Counter(W[k]["b"] for k in occ[i])
    br_of[i] = max(c, key=lambda b: (c[b] / math.sqrt(bcount[b]), c[b]))  # jumlah, dinormalisasi setengah oleh ukuran cabang
# graf untuk tata letak & komunitas: kekuatan asosiasi
G = nx.Graph()
G.add_nodes_from(range(len(keep)))
for (a, b), c in co.items():
    if c >= 2:
        G.add_edge(a, b, weight=c / (df[keep[a]] * df[keep[b]]) * 100, c=c)
iso = [n for n in G.nodes if G.degree(n) == 0]
G.remove_nodes_from(iso)
comm = nx.community.louvain_communities(G, weight="weight", resolution=1.1, seed=7)
cl_of = {n: k for k, cs in enumerate(sorted(comm, key=len, reverse=True)) for n in cs}
# tata letak: Kamada–Kawai dengan jarak ∝ 1/√(kekuatan asosiasi), dimulai dari spring layout (lebih merata dari spring saja)
for a, b, d in G.edges(data=True):
    d["dist"] = 1.0 / math.sqrt(d["weight"])
init = nx.spring_layout(G, weight="weight", k=2.0 / math.sqrt(G.number_of_nodes()), iterations=300, seed=11)
pos = nx.kamada_kawai_layout(G, weight="dist", pos=init)
P = np.array([pos[n] for n in G.nodes])
lo, hi = P.min(0), P.max(0)
nodes = []
for n in G.nodes:
    x, y = (pos[n] - lo) / (hi - lo)
    nodes.append({"id": n, "t": keep[n], "n": df[keep[n]], "b": br_of[n], "c": cl_of[n], "x": round(float(x), 4), "y": round(float(y), 4),
                  "docs": [W[k]["key"] for k in occ[n]]})
# tampilkan garis terkuat saja (VOSviewer default ±1.000 garis untuk peta besar; di sini cukup ±420)
E = sorted(G.edges(data=True), key=lambda e: -e[2]["c"] * e[2]["weight"])
edges = [{"s": a, "t": b, "c": d["c"]} for a, b, d in E[:420]]
order = sorted(comm, key=len, reverse=True)
labels = [", ".join(sorted((keep[i] for i in cs), key=lambda t: -df[t])[:3]) for cs in order]
net = {"cluster_labels": labels, "nodes": nodes, "edges": edges, "clusters": len(comm), "min_docs": MIN_DOCS, "docs_used": len(W),
       "docs_with_abstract": sum(bool(w["abstract"]) for w in W)}
D["network"] = net
(S / "data.json").write_text(json.dumps(D, ensure_ascii=False), encoding="utf-8")
print("terms", len(keep), "nodes", len(nodes), "edges", len(edges), "removed isolated", [keep[i] for i in iso], "clusters", len(comm))
for k, cs in enumerate(sorted(comm, key=len, reverse=True)):
    print(k, sorted((keep[i] for i in cs), key=lambda t: -df[t])[:14])
print("top terms", [(t, df[t]) for t in keep[:40]])
