from manim import *

# Skill defaults: pure black, CM serif title, project palette only.
BG = "#000000"
TEAL = "#4DD0C4"   # 주요 강조: 한글 부제
YELLOW = "#C8A630"  # 핵심: collider 화살표
GREY = "#AAAAAA"    # 중립: 남은 선, 노드
FONT = "Pretendard"  # same family as the video; heavy sans reads better than CM serif at thumbnail size

# Graph on the right, same shape as the video (C top, T/D sides, V middle, Y bottom).
POS = {
    "C": [4.4, 1.9, 0],
    "T": [2.4, 0.3, 0],
    "D": [6.4, 0.3, 0],
    "V": [4.4, -1.3, 0],
    "Y": [4.4, -3.1, 0],
}
R = 0.42
# C–Y is left out: its trace would sit on top of C–V and V–Y.
ERASED = [("C", "V"), ("T", "D"), ("T", "Y"), ("D", "Y")]


def ends(a, b):
    pa, pb = np.array(POS[a]), np.array(POS[b])
    u = (pb - pa) / np.linalg.norm(pb - pa)
    return pa + u * R, pb - u * R


def glow(a, b, color, width):
    """Soft halo under a line, like the RDD thumbnails."""
    s, e = ends(a, b)
    return VGroup(*[
        Line(s, e, color=color, stroke_width=w, stroke_opacity=o)
        for w, o in [(width * 7, 0.05), (width * 3.5, 0.12), (width * 1.8, 0.3)]
    ])


def arrow(a, b, color, width):
    s, e = ends(a, b)
    return Arrow(s, e, buff=0, color=color, stroke_width=width,
                 max_tip_length_to_length_ratio=0.18, tip_length=0.32)


class ThumbnailPCKorean(Scene):
    """
    PC 알고리즘 썸네일 (ko)
    선을 지워 남은 뼈대 위에서 collider(T → V ← D)가 방향을 정한다는 한 장면.
    manim -s --resolution 1920,1080 --media_dir videos/pc_algorithm/ko/build/manim videos/pc_algorithm/tools/thumbnail.py ThumbnailPCKorean
    """

    SUBTITLE = "데이터로 인과 그래프 찾기"

    def construct(self):
        self.camera.background_color = BG

        # ── 지운 선: 흔적만 ──────────────────────────────
        erased = VGroup()
        for a, b in ERASED:
            path = Line(*ends(a, b))
            erased.add(DashedVMobject(path.set_stroke(GREY, 3, opacity=0.28), num_dashes=16))

        # ── 남은 선 ─────────────────────────────────────
        plain = VGroup(
            glow("C", "T", GREY, 4), Line(*ends("C", "T"), color=GREY, stroke_width=4),
            glow("C", "D", GREY, 4), Line(*ends("C", "D"), color=GREY, stroke_width=4),
            glow("V", "Y", WHITE, 4), arrow("V", "Y", WHITE, 5),
        )
        # ── collider: 시선이 먼저 가는 곳 ───────────────
        collider = VGroup(
            glow("T", "V", YELLOW, 6), arrow("T", "V", YELLOW, 7),
            glow("D", "V", YELLOW, 6), arrow("D", "V", YELLOW, 7),
        )

        # ── 노드 ────────────────────────────────────────
        nodes = VGroup()
        for k, p in POS.items():
            ring_color = YELLOW if k == "V" else GREY
            halo = Circle(radius=R * 1.7, stroke_width=0, fill_color=ring_color,
                          fill_opacity=0.12 if k == "V" else 0.05).move_to(p)
            ring = Circle(radius=R, color=ring_color, stroke_width=4, fill_color=BG, fill_opacity=1).move_to(p)
            letter = Text(k, font=FONT, weight=BOLD, color=WHITE if k != "V" else YELLOW).scale(0.95).move_to(p)
            nodes.add(VGroup(halo, ring, letter))

        # ── 제목 (왼쪽 위) ──────────────────────────────
        title = Text("PC Algorithm", font=FONT, weight=HEAVY, color=WHITE).scale(1.75)
        sub_ko = Text(self.SUBTITLE, font=FONT, weight=ULTRABOLD, color=TEAL).scale(0.85)
        # "Causal Discovery" lives in the YouTube title, so the thumbnail keeps two lines.
        head = VGroup(title, sub_ko).arrange(DOWN, aligned_edge=LEFT, buff=0.4)
        head.to_corner(UL, buff=0.75)

        self.add(erased, plain, collider, nodes, head)


class ThumbnailPCEnglish(ThumbnailPCKorean):
    """
    PC 알고리즘 썸네일 (en). 부제만 영어로 바꾼다.
    manim -s --resolution 1920,1080 --media_dir videos/pc_algorithm/en/build/manim videos/pc_algorithm/tools/thumbnail.py ThumbnailPCEnglish
    """

    SUBTITLE = "Causal graphs from data alone"
