"""Render the PC skeleton-search steps used in the Section 2 tabs of 02_pc_algorithm_{ko,en}.ipynb.

Writes assets/pc_step0.svg (fully connected) and pc_step1..N.svg (one per deleted edge),
plus English copies with an _en suffix.
The data generating process must match the notebook; if you change it, rerun this script
and update the p-values written in the tab captions.

Usage: python book/causal_discovery/scripts/make_pc_steps.py
"""
import itertools
from pathlib import Path
import graphviz, numpy as np, pandas as pd
from scipy import stats

OUT = Path(__file__).resolve().parent.parent / "assets"
rng = np.random.default_rng(0); n = 5000
C = rng.binomial(1, 1 / 6, size=n)
T = 2 * C + rng.normal(size=n); D = 5 * C + rng.normal(size=n)
V = 0.7 * T + 0.7 * D + rng.normal(size=n); Y = 0.9 * V + rng.normal(size=n)
df = pd.DataFrame({"C": C, "T": T, "D": D, "V": V, "Y": Y})

def fisher_z(data, x, y, cond=()):
    Z = np.column_stack([np.ones(len(data))] + [data[c] for c in cond])
    rx = data[x] - Z @ np.linalg.lstsq(Z, data[x], rcond=None)[0]
    ry = data[y] - Z @ np.linalg.lstsq(Z, data[y], rcond=None)[0]
    r = np.corrcoef(rx, ry)[0, 1]
    z = 0.5 * np.log((1 + r) / (1 - r)) * np.sqrt(len(data) - len(cond) - 3)
    return r, 2 * (1 - stats.norm.cdf(abs(z)))

nodes = list(df.columns)
adj = {v: set(nodes) - {v} for v in nodes}
steps = []
k = 0
while any(len(adj[x] - {y}) >= k for x in nodes for y in adj[x]):
    for x, y in itertools.combinations(nodes, 2):
        if y not in adj[x]:
            continue
        for cond in itertools.combinations(sorted(adj[x] - {y}, key=nodes.index), k):
            r, p = fisher_z(df, x, y, cond)
            if p > 0.05:
                edges = sorted({tuple(sorted((a, b), key=nodes.index)) for a in nodes for b in adj[a]})
                steps.append((x, y, cond, p, k, edges))
                adj[x].discard(y); adj[y].discard(x)
                break
    k += 1

LABELS_BY_LANG = {
    "ko": {"C": "C 연말 시즌", "T": "T 광고 집행", "D": "D 자연 수요", "V": "V 방문자", "Y": "Y 매출"},
    "en": {"C": "C Year-end", "T": "T Ads", "D": "D Natural demand", "V": "V Visitors", "Y": "Y Sales"},
}
POS = {"C": (0, 2.3), "T": (-1.9, 1.2), "D": (1.9, 1.2), "V": (0, 0), "Y": (0, -1.5)}

def frame(edges, labels, drop=None, fixed=()):
    g = graphviz.Graph(engine="neato", graph_attr={"splines": "true", "bgcolor": "transparent", "pad": "0.2"})
    g.attr("node", shape="box", style="rounded,filled", fontname="Helvetica", fontsize="12")
    for v, (px, py) in POS.items():
        g.node(v, labels[v], pos=f"{px},{py}!", fillcolor="#F6DCD2" if v in fixed else "white")
    for a, b in edges:
        if drop and {a, b} == set(drop):
            g.edge(a, b, color="#D62728", style="dashed", penwidth="2.5")
        else:
            g.edge(a, b, color="#555555")
    return g

all_edges = list(itertools.combinations(nodes, 2))
for lang, labels in LABELS_BY_LANG.items():
    suffix = "" if lang == "ko" else f"_{lang}"
    frame(all_edges, labels).render(f"{OUT}/pc_step0{suffix}", format="svg", cleanup=True)
    for i, (x, y, cond, p, k, edges) in enumerate(steps, 1):
        frame(edges, labels, drop=(x, y), fixed=cond).render(f"{OUT}/pc_step{i}{suffix}", format="svg", cleanup=True)
for i, (x, y, cond, p, k, edges) in enumerate(steps, 1):
    print(i, x, y, cond, round(p, 2), "k=", k)
