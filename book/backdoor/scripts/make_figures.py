"""Write the static figures used in backdoor_{ko,en}.ipynb.

Each figure is a small hand-built SVG, so the script needs no extra packages.
Files are written to ../assets with a language suffix, for example graph_backdoor_ko.svg.
To add another language, add its labels to LABELS and rerun.

Usage: python book/backdoor/scripts/make_figures.py
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

LABELS = {
    "ko": {
        "X": "X 활동성", "T": "T 쿠폰 지급", "Y": "Y 구매", "M": "M 앱 방문", "S": "S 설문 응답",
        "causal": "인과 경로: 쿠폰이 만든 추가 구매",
        "backdoor": "뒷문 경로: 활동성이 만든 착시",
        "observed": "관찰한 데이터",
        "intervened": "모두의 쿠폰 여부를 똑같이 맞춘 세계",
        "controlled": "통제한 변수",
        "causal_short": "인과 경로",
        "blocked": "통제해서 막힌 곳",
        "opened": "통제해서 새로 열린 길",
        "heavy": "헤비 유저", "light": "라이트 유저",
        "row_treated": "쿠폰을 받은 1,000명", "row_control": "받지 않은 1,000명", "row_all": "전체 2,000명",
    },
}

INK, BLUE, GREEN, ORANGE, RED = "#1a1a1a", "#378ADD", "#639922", "#E08A1E", "#C0392B"
BOX, FIXED, MUTED = "#f6f6f6", "#F6DCD2", "#555555"
FONT = "Pretendard, 'Apple SD Gothic Neo', 'Noto Sans KR', 'Malgun Gothic', sans-serif"


def svg(width, height, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="{FONT}" font-size="14">\n'
        '<defs><marker id="head" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>\n'
        f'<rect width="{width}" height="{height}" rx="10" fill="#ffffff"/>\n' + "\n".join(body) + "\n</svg>\n"
    )


def box(cx, cy, label, w=130, h=40, fixed=False, size=14):
    return (
        f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="8" '
        f'fill="{FIXED if fixed else BOX}" stroke="{INK}"/>'
        f'<text x="{cx}" y="{cy + size * 0.36}" text-anchor="middle" font-size="{size}" fill="{INK}">{label}</text>'
    )


def arrow(x1, y1, x2, y2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="1.6" marker-end="url(#head)"/>'


def trace(d, color):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="3.5" stroke-linecap="round"/>'


def cross(x, y, r=6):
    return (
        f'<path d="M{x - r} {y - r} L{x + r} {y + r} M{x - r} {y + r} L{x + r} {y - r}" '
        f'stroke="{RED}" stroke-width="2.6" stroke-linecap="round"/>'
    )


def text(x, y, s, size=12, anchor="start", color=MUTED, weight="400"):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{s}</text>'


def legend_line(x, y, color, label):
    return f'<line x1="{x}" y1="{y}" x2="{x + 34}" y2="{y}" stroke="{color}" stroke-width="3.5" stroke-linecap="round"/>' + text(x + 44, y + 4, label)


def legend_box(x, y, label):
    return f'<rect x="{x}" y="{y - 8}" width="24" height="16" rx="4" fill="{FIXED}" stroke="{INK}"/>' + text(x + 34, y + 4, label)


def graph_backdoor(L):
    """Fork with the causal path and the backdoor path traced beside the arrows."""
    return svg(560, 290, [
        trace("M95 166 C95 40 190 18 280 18 C370 18 465 40 465 166", GREEN),
        trace("M120 226 L440 226", BLUE),
        box(280, 70, L["X"]), box(110, 190, L["T"]), box(450, 190, L["Y"], w=110),
        arrow(246, 92, 150, 166), arrow(314, 92, 414, 166), arrow(177, 190, 391, 190),
        legend_line(40, 264, BLUE, L["causal"]), legend_line(310, 264, GREEN, L["backdoor"]),
    ])


def graph_do(L):
    """Observed world next to the world where everyone's coupon status is set by us."""
    def panel(cx, title, cut):
        parts = [
            text(cx, 24, title, size=13, anchor="middle", color=INK, weight="700"),
            box(cx, 66, L["X"], w=104, h=34, size=13),
            box(cx - 88, 166, L["T"], w=108, h=34, size=13),
            box(cx + 88, 166, L["Y"], w=88, h=34, size=13),
            arrow(cx + 26, 85, cx + 76, 145), arrow(cx - 32, 166, cx + 40, 166),
        ]
        if cut:
            parts.append(f'<line x1="{cx - 26}" y1="85" x2="{cx - 74}" y2="143" stroke="#bbbbbb" stroke-width="1.6" stroke-dasharray="5,4"/>')
            parts.append(cross(cx - 50, 114))
        else:
            parts.append(arrow(cx - 26, 85, cx - 76, 145))
        return parts
    return svg(620, 205, panel(160, L["observed"], False) + panel(460, L["intervened"], True))


def graph_chain(L):
    """Coupon -> app visit -> purchase: controlling the mediator blocks the causal path."""
    return svg(600, 290, [
        trace("M110 216 L282 216", BLUE), trace("M318 216 L490 216", BLUE), cross(300, 216),
        box(300, 60, L["X"], fixed=True), box(100, 180, L["T"]), box(300, 180, L["M"], fixed=True), box(500, 180, L["Y"], w=110),
        arrow(256, 82, 142, 156), arrow(300, 82, 300, 156), arrow(344, 82, 462, 156),
        arrow(167, 180, 231, 180), arrow(367, 180, 441, 180),
        legend_box(40, 262, L["controlled"]), legend_line(170, 262, BLUE, L["causal_short"]),
        cross(322, 262, r=5), text(336, 266, L["blocked"]),
    ])


def graph_collider(L):
    """Coupon -> survey <- purchase: controlling the collider opens a new path."""
    return svg(600, 370, [
        trace("M92 186 C92 296 200 316 300 316 C400 316 508 296 508 186", ORANGE),
        trace("M186 176 L424 176", BLUE),
        box(300, 55, L["X"], fixed=True), box(110, 160, L["T"]), box(490, 160, L["Y"], w=110), box(300, 255, L["S"], fixed=True),
        arrow(256, 77, 150, 136), arrow(344, 77, 452, 136), arrow(177, 160, 431, 160),
        arrow(142, 182, 244, 233), arrow(458, 182, 356, 233),
        legend_box(40, 346, L["controlled"]), legend_line(170, 346, ORANGE, L["opened"]), legend_line(390, 346, BLUE, L["causal_short"]),
    ])


def composition(L):
    """Share of heavy and light users among coupon recipients, non-recipients, and everyone."""
    x0, w, heavy, light = 190, 380, "#44546A", "#D9DEE5"
    parts = [
        f'<rect x="{x0}" y="14" width="14" height="14" rx="3" fill="{heavy}"/>', text(x0 + 20, 26, L["heavy"]),
        f'<rect x="{x0 + 110}" y="14" width="14" height="14" rx="3" fill="{light}"/>', text(x0 + 130, 26, L["light"]),
    ]
    for y, label, share in [(46, L["row_treated"], 800 / 1000), (90, L["row_control"], 200 / 1000), (152, L["row_all"], 0.5)]:
        a = w * share
        parts += [
            text(x0 - 12, y + 21, label, size=13, anchor="end", color=INK),
            f'<rect x="{x0}" y="{y}" width="{a:.1f}" height="32" fill="{heavy}"/>',
            f'<rect x="{x0 + a:.1f}" y="{y}" width="{w - a:.1f}" height="32" fill="{light}"/>',
            text(x0 + a / 2, y + 21, f"{share * 100:.0f}%", size=13, anchor="middle", color="#ffffff", weight="700"),
            text(x0 + a + (w - a) / 2, y + 21, f"{(1 - share) * 100:.0f}%", size=13, anchor="middle", color=INK, weight="700"),
        ]
    parts.append(f'<line x1="24" y1="137" x2="{x0 + w}" y2="137" stroke="#cccccc" stroke-dasharray="4,4"/>')
    return svg(600, 200, parts)


FIGURES = {
    "composition": composition, "graph_backdoor": graph_backdoor, "graph_do": graph_do,
    "graph_chain": graph_chain, "graph_collider": graph_collider,
}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for lang, labels in LABELS.items():
        for name, draw in FIGURES.items():
            path = OUT / f"{name}_{lang}.svg"
            path.write_text(draw(labels), encoding="utf-8")
            print("wrote", path.relative_to(OUT.parent.parent))
