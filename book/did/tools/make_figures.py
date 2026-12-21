"""그래프 이미지 생성: data.json -> figures/graph_*.png

실행: 이 폴더에서 `python make_figures.py` (numpy, matplotlib 필요)
색과 선 규칙은 장마다 같다. 참여군=청록 실선, 대조군=회색 실선, 참여하지 않았다면(방법의 추정)=금색 점선,
참값=검은 점선, 효과=붉은 영역.
"""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "figures"
OUT.mkdir(exist_ok=True)
D = json.loads((HERE / "data.json").read_text(encoding="utf-8"))

plt.rcParams["font.family"] = ["AppleGothic", "Malgun Gothic", "NanumGothic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#D3DCE0", "grid.linestyle": ":", "font.size": 11})
TREAT, CTRL, CF, BAD, INK = "#0E7C86", "#5E7C8C", "#9A6209", "#B3402A", "#16232C"


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", name)


def est_bars(ax, items, truth, xmax=None):
    """items: [(라벨, 값, 색)]. 가로 막대와 참값 세로선."""
    labels = [i[0] for i in items][::-1]
    vals = [i[1] for i in items][::-1]
    cols = [i[2] for i in items][::-1]
    ax.barh(labels, vals, color=cols, height=0.55)
    for y, v in enumerate(vals):
        ax.text(v + 0.3, y, f"{v:.1f}", va="center", fontweight="bold")
    ax.axvline(truth, color=INK, ls=":", lw=1.4)
    ax.text(truth, len(vals) - 0.35, f"참값 {truth:g}", ha="center", va="bottom")
    ax.set_xlim(0, xmax or max(vals + [truth]) * 1.18)
    ax.grid(axis="y", visible=False)


# ---------------- 그래프 1
d = D["f0"]; u = np.array(d["u"])
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.axvline(-0.5, color="#52646F", ls="--", lw=1)
post = u >= 0
ax.fill_between(u[post], np.array(d["cf"])[post], np.array(d["yt"])[post], color=BAD, alpha=0.14, lw=0)
ax.plot(u, d["yc"], color=CTRL, lw=2.4)
ax.plot(u, d["cf"], color=CF, lw=2.6, ls=(0, (4, 3)))
ax.plot(u, d["yt"], color=TREAT, lw=2.8)
ax.text(u[-1] + 0.2, d["yt"][-1], "참여", color=TREAT, fontweight="bold", va="center")
ax.text(u[-1] + 0.2, d["yc"][-1], "대조", color=CTRL, fontweight="bold", va="center")
ax.text(u[-1] + 0.2, d["cf"][-1] - 0.3, "참여 안 했다면", color=CF, fontweight="bold", va="center")
ax.text(-0.4, ax.get_ylim()[1], "기획전 시작", va="top", color="#52646F", fontsize=10)
ax.set_xlabel("기획전 시작까지의 주 (0 = 시작 주)"); ax.set_ylabel("매장당 주간 예약(건)")
ax.set_xlim(u[0], u[-1] + 2.6)
save(fig, "graph_1.png")

# ---------------- 그래프 2 (세 방법 비교)
d = D["f1"]; u = np.array(d["u"]); est = d["est"]
fig = plt.figure(figsize=(11, 6.2))
gs = fig.add_gridspec(2, 3, height_ratios=[3, 1.1], hspace=0.38, wspace=0.12)
panels = [("DID", "평균 변화량을 활용합니다", d["did_cf"], est["did"]),
          ("Synthetic Control", "수준과 모양을 맞춥니다", d["sc"], est["sc"]),
          ("SDID", "모양만 맞추고 수준은 흡수합니다", d["sd"], est["sdid"])]
ymin = min(min(d["yt"]), min(d["y0t"]), min(min(r) for r in d["donors"])) - 2
ymax = max(max(d["yt"]), max(d["y0t"])) + 4
for k, (name, sub, cf, e) in enumerate(panels):
    ax = fig.add_subplot(gs[0, k])
    for r in d["donors"]:
        ax.plot(u, r, color=CTRL, lw=0.9, alpha=0.28)
    ax.axvline(-0.5, color="#52646F", ls="--", lw=1)
    post = u >= 0
    ax.fill_between(u[post], np.array(cf)[post], np.array(d["yt"])[post], color=BAD, alpha=0.14, lw=0)
    if name == "DID":
        ax.plot(u, d["dmean"], color=CTRL, lw=2.4)
    ax.plot(u, d["y0t"], color=INK, lw=1.3, ls=":")
    ax.plot(u, cf, color=CF, lw=2.6, ls=(0, (4, 3)))
    ax.plot(u, d["yt"], color=TREAT, lw=2.8)
    ax.set_ylim(ymin, ymax); ax.set_xticks([-14, -7, 0])
    if k:
        ax.set_yticklabels([])
    ax.set_title(f"{name}\n", fontweight="bold", loc="left", fontsize=11)
    ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=9.5, color="#52646F")
    ax.text(0.04, 0.92, f"추정 효과 +{e:.1f}", transform=ax.transAxes, ha="left", va="top", color=BAD, fontweight="bold",
            bbox=dict(facecolor="white", edgecolor="none", pad=2))
axb = fig.add_subplot(gs[1, :])
est_bars(axb, [("DID", est["did"], BAD), ("SC", est["sc"], BAD), ("SDID", est["sdid"], TREAT)], est["true"], xmax=32)
fig.supylabel("매장당 주간 예약(건)", x=0.06, fontsize=10)
save(fig, "graph_2.png")

# 그래프 2 부록: 가중치
fig, axs = plt.subplots(1, 3, figsize=(11, 2.8))
for ax, (t, w) in zip(axs, [("SC 매장 가중치 (상위 12)", d["wsc"]), ("SDID 매장 가중치 (상위 12)", d["wsd"]),
                            ("SDID 시점 가중치 (사전 14주)", d["lam"])]):
    ax.bar(range(len(w)), w, color=TREAT, alpha=0.8)
    ax.set_title(t, fontsize=10.5, loc="left"); ax.set_xticks([])
save(fig, "graph_2_weights.png")

# ---------------- 그래프 3
d = D["f2"]; e = d["est"]
fig = plt.figure(figsize=(8.4, 6.4))
gs = fig.add_gridspec(2, 1, height_ratios=[4, 1.3], hspace=0.5)
ax = fig.add_subplot(gs[0])
ax.scatter(d["xc"], d["yc"], s=9, color=CTRL, alpha=0.5, lw=0)
ax.scatter(d["xt"], d["yt"], s=9, color=TREAT, alpha=0.55, lw=0)
ax.plot(d["xs"], d["lc"], color=CTRL, lw=2.4); ax.plot(d["xs"], d["lt"], color=TREAT, lw=2.4)
lin = lambda l, x: l[0] + (l[1] - l[0]) * (x - d["xs"][0]) / (d["xs"][1] - d["xs"][0])
mx = d["mt"][0]
ax.annotate("", xy=(mx, lin(d["lt"], mx)), xytext=(mx, lin(d["lc"], mx)), arrowprops=dict(arrowstyle="<->", color=BAD, lw=1.8))
ax.text(mx + 1, (lin(d["lt"], mx) + lin(d["lc"], mx)) / 2, f"같은 인기도: +{lin(d['lt'], mx) - lin(d['lc'], mx):.1f}",
        color=BAD, fontweight="bold", va="center", bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.5))
for m, c in [(d["mc"], CTRL), (d["mt"], TREAT)]:
    ax.scatter([m[0]], [m[1]], s=120, facecolor="white", edgecolor=c, lw=2.8, zorder=5)
xr = ax.get_xlim()[1]
ax.annotate("", xy=(xr, d["mt"][1]), xytext=(xr, d["mc"][1]), arrowprops=dict(arrowstyle="<->", color=CF, lw=1.8), annotation_clip=False)
ax.text(xr + 0.8, (d["mt"][1] + d["mc"][1]) / 2, f"단순 비교\n+{d['mt'][1] - d['mc'][1]:.1f}", color=CF, fontweight="bold", va="center")
ax.set_xlabel("기획전 전 평균 예약 (인기도, 건)"); ax.set_ylabel("전후 증가분 (건)")
axb = fig.add_subplot(gs[1])
est_bars(axb, [("단순 DID", e["did"], BAD), ("층화 DID", e["strat"], CTRL), ("DR-DID", e["dr"], TREAT)], e["true"], xmax=9)
save(fig, "graph_3.png")

# ---------------- 그래프 4 (Goodman-Bacon)
d = D["f3"]
fig, ax = plt.subplots(figsize=(8, 4.8))
ax.axhline(0, color="#52646F", lw=1)
ax.axhline(d["true"], color=INK, ls=":", lw=1.4); ax.text(0.253, d["true"], f"참값 {d['true']:.1f}", va="center")
ax.axhline(d["twfe"], color=CF, ls=(0, (4, 3)), lw=2.4); ax.text(0.253, d["twfe"], f"TWFE {d['twfe']:.2f}", color=CF, fontweight="bold", va="center")
for c in d["gb"]:
    if c["type"] == "늦게 vs 빨리":
        ax.scatter(c["w"], c["est"], s=110, color=BAD, zorder=4)
    elif c["type"] == "빨리 vs 늦게":
        ax.scatter(c["w"], c["est"], s=110, facecolor="white", edgecolor=TREAT, lw=2.4, zorder=4)
    else:
        ax.scatter(c["w"], c["est"], s=110, color=TREAT, zorder=4)
ax.scatter([], [], s=70, color=TREAT, label="처치 vs 불참"); ax.scatter([], [], s=70, facecolor="white", edgecolor=TREAT, lw=2, label="빨리 vs 늦게")
ax.scatter([], [], s=70, color=BAD, label="늦게 vs 빨리 (금지된 비교)")
ax.legend(frameon=False, loc="upper left", fontsize=9.5)
ax.set_xlim(0, 0.25); ax.set_xticks([0, .05, .1, .15, .2, .25]); ax.set_xticklabels(["0%", "5%", "10%", "15%", "20%", "25%"])
ax.set_xlabel("TWFE 계수에서 차지하는 가중치"); ax.set_ylabel("2×2 비교의 추정치")
save(fig, "graph_4.png")

# ---------------- 그래프 5
es = np.arange(len(d["es_true"]))
fig, ax = plt.subplots(figsize=(8, 4.4))
ax.axhline(d["twfe"], color=CF, ls=(0, (4, 3)), lw=2.4); ax.text(es[-1] + 0.15, d["twfe"], f"TWFE {d['twfe']:.2f}", color=CF, fontweight="bold", va="center")
ax.plot(es, d["es_true"], color=INK, ls=":", lw=1.6); ax.text(es[-1] + 0.15, d["es_true"][-1] + 0.4, "참값", va="center")
ax.plot(es, d["es_cs"], color=TREAT, lw=2.6, marker="o", ms=6); ax.text(es[-1] + 0.15, d["es_cs"][-1] - 0.6, "CS-DID", color=TREAT, fontweight="bold", va="center")
ax.set_xlim(-0.3, es[-1] + 1.3); ax.set_xlabel("합류 후 경과 주 (e)"); ax.set_ylabel("효과 (건)")
save(fig, "graph_5.png")

# ---------------- 그래프 6 (이벤트 스터디)
d = D["f4"]; u = np.array(d["u"]); b = np.array(d["beta"]); ci = np.array(d["ci"])
fig, ax = plt.subplots(figsize=(8, 4.4))
ax.axvline(-0.5, color="#52646F", ls="--", lw=1)
ax.step([u[0] - 0.5, -0.5, -0.5, u[-1] + 0.5], [0, 0, d["est"]["true"], d["est"]["true"]], color=INK, ls=":", lw=1.4)
ax.text(u[-1] + 0.7, d["est"]["true"], "참값 4", va="center")
cols = [CTRL if x < 0 else BAD for x in u]
ax.errorbar(u, b, yerr=ci, fmt="none", ecolor=cols, elinewidth=2)
ax.scatter(u, b, c=cols, s=28, zorder=4)
ax.set_xlabel("기획전 시작까지의 주 (0 = 시작 주)"); ax.set_ylabel("참여 − 대조 (건)")
ax.set_xlim(u[0] - 0.8, u[-1] + 2)
save(fig, "graph_6.png")

# ---------------- 그래프 7 (가짜 날짜)
fig, ax = plt.subplots(figsize=(8, 2.6))
ax.scatter(d["fake"], np.zeros(len(d["fake"])) + (np.arange(len(d["fake"])) % 3) * 0.12, s=60, color=CTRL, alpha=0.85)
ax.text(0, 0.62, "가짜 날짜 7개", ha="center", color=CTRL, fontweight="bold")
ax.axvline(d["est"]["true"], color=INK, ls=":", lw=1.4); ax.text(d["est"]["true"], 0.75, "참값 4", ha="center")
ax.scatter([d["est"]["did"]], [0.12], marker="D", s=110, color=BAD); ax.text(d["est"]["did"], 0.34, f"실제 DID {d['est']['did']:.1f}", ha="center", color=BAD, fontweight="bold")
ax.set_ylim(-0.2, 0.95); ax.set_yticks([]); ax.set_xlim(-1, 10); ax.set_xlabel("DID 추정치 (건)"); ax.grid(axis="y", visible=False)
ax.spines["left"].set_visible(False)
save(fig, "graph_7.png")

# ---------------- 그래프 8
e = d["est"]
fig, ax = plt.subplots(figsize=(8, 2.8))
est_bars(ax, [("단순 DID", e["did"], BAD), ("DR-DID", e["dr"], TREAT), ("전년 동기 보정", e["yoy"], TREAT)], e["true"], xmax=10)
save(fig, "graph_8.png")

# ---------------- 그래프 9 (점수판)
mat = D["f5"]["mat"]
cols = [("S0", "0장\n평행추세"), ("S1", "1장\n처치 소수, 숨은 요인"), ("S2", "2장\n관측된 인기도"), ("S3", "3장\n합류일 다름")]
rows = [("did", "DID / TWFE"), ("cs", "CS-DID"), ("dr", "DR-DID"), ("sc", "Synthetic Control"), ("sdid", "SDID")]
fig, ax = plt.subplots(figsize=(9, 3.9))
ax.set_xlim(0, len(cols)); ax.set_ylim(len(rows), 0); ax.axis("off")
for j, (_, lab) in enumerate(cols):
    ax.text(j + 0.5, -0.25, lab, ha="center", va="bottom", fontweight="bold", fontsize=10)
for i, (rk, rl) in enumerate(rows):
    ax.text(-0.04, i + 0.5, rl, ha="right", va="center", fontweight="bold")
    for j, (ck, _) in enumerate(cols):
        v = mat[ck][rk]
        if v is None:
            bg, tx, fg = "#E4EBEF", "해당 없음", "#52646F"
        else:
            a = abs(v["med"])
            bg, fg = ("#D9EEF0", TREAT) if a <= 10 else (("#F6E8CC", CF) if a <= 30 else ("#F7DED8", BAD))
            tx = f"{v['med']:+.0f}%"
        ax.add_patch(plt.Rectangle((j + 0.02, i + 0.04), 0.96, 0.92, color=bg))
        ax.text(j + 0.5, i + 0.5, tx, ha="center", va="center", color=fg, fontweight="bold", fontsize=12)
save(fig, "graph_9.png")
