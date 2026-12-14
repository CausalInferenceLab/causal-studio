"""DID (1) 썸네일 2안 (3B1B식: 글자 최소, 큰 그림 하나, 파랑+노랑, 굵은 선).

렌더: python -m manim -qk -s ko/previews/thumbnail.py ThumbnailGraph   (4K PNG)
"""
import numpy as np
from manim import (
    BOLD, DOWN, LEFT, RIGHT, UP, Arrow, DashedLine, Dot, Line, MathTex, Scene, Text, VGroup,
)

from videos.did_basics.shared.common import BACKGROUND, CONTROL, EFFECT, INK, KR, MUTED, WARN


def kr(text, size, color=INK, weight=BOLD):
    return Text(text, font=KR, font_size=size, color=color, weight=weight)


def num(text, size, color=INK):
    return MathTex(text.replace(",", "{,}"), font_size=size, color=color)


def mini_chart(origin, width=6.0, height=4.6, stroke=12):
    """두 선 + 노란 점선. 값은 영상과 같은 10,000→12,000 / 8,000→9,000 / 점선 11,000."""
    x0, x1 = origin[0], origin[0] + width
    def y(v):
        return origin[1] + (v - 7_600) / 5_000 * height
    treated = Line([x0, y(10_000), 0], [x1, y(12_000), 0], color=INK, stroke_width=stroke)
    control = Line([x0, y(8_000), 0], [x1, y(9_000), 0], color=CONTROL, stroke_width=stroke)
    hidden = DashedLine([x0, y(10_000), 0], [x1, y(11_000), 0], dash_length=0.3, color=EFFECT, stroke_width=stroke * 0.85)
    dots = VGroup(*[Dot([x, y(v), 0], radius=0.16, color=c) for x, v, c in
                    [(x0, 10_000, INK), (x1, 12_000, INK), (x0, 8_000, CONTROL), (x1, 9_000, CONTROL), (x1, 11_000, EFFECT)]])
    gap = VGroup(Line([x1 + 0.45, y(11_000), 0], [x1 + 0.45, y(12_000), 0], color=EFFECT, stroke_width=10),
                 Line([x1 + 0.3, y(11_000), 0], [x1 + 0.6, y(11_000), 0], color=EFFECT, stroke_width=10),
                 Line([x1 + 0.3, y(12_000), 0], [x1 + 0.6, y(12_000), 0], color=EFFECT, stroke_width=10))
    return VGroup(control, treated, hidden, dots), gap, (x1, y(11_500))


class ThumbnailGraph(Scene):
    def construct(self):
        self.camera.background_color = BACKGROUND
        chart, gap, anchor = mini_chart(np.array([-2.2, -3.1, 0]), width=4.2, height=5.0)
        amount = num("+1,000", 104, EFFECT).next_to(gap, RIGHT, buff=0.22)
        mark = kr("?", 104, EFFECT).next_to(amount, RIGHT, buff=0.12)
        title = VGroup(kr("진짜 효과는", 112), kr("몇 건일까?", 112, EFFECT)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        title.to_corner(UP + LEFT, buff=0.7)
        series = kr("DID (1)", 56, CONTROL).next_to(title, DOWN, aligned_edge=LEFT, buff=0.55)
        self.add(chart, gap, amount, mark, title, series)


class ThumbnailNumbers(Scene):
    def construct(self):
        self.camera.background_color = BACKGROUND
        before = num("+2,000", 150, MUTED).move_to([-3.7, 1.0, 0])
        strike = Line(before.get_corner(DOWN + LEFT) + LEFT * 0.1, before.get_corner(UP + RIGHT) + RIGHT * 0.1,
                      color=WARN, stroke_width=16)
        after = num("+1,000", 180, EFFECT).move_to([3.4, 1.0, 0])
        arrow = Arrow(before.get_right(), after.get_left(), color=EFFECT, stroke_width=16,
                      max_tip_length_to_length_ratio=0.35, buff=0.35)
        caption = kr("기획전 성과, 진짜는 얼마?", 84).move_to([0, -1.75, 0])
        underline = Line(caption.get_corner(DOWN + LEFT) + DOWN * 0.2, caption.get_corner(DOWN + RIGHT) + DOWN * 0.2,
                         color=CONTROL, stroke_width=8)
        series = kr("DID (1)", 52, CONTROL).to_corner(UP + LEFT, buff=0.6)
        self.add(before, strike, arrow, after, caption, underline, series)
