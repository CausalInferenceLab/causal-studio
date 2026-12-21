"""DID (1) 기초 영상의 공용 스타일, 그래프, 장면 뼈대.

팔레트는 팀 DID 예제(videos/did/shared/common.py)와 같은 3Blue1Brown 색을 쓴다.
한글은 Pretendard Variable, 숫자는 Charter(라이닝 숫자 세리프).
"""
from inspect import getfile
import json
from pathlib import Path

import numpy as np
from manim import (
    BOLD, DOWN, LEFT, MEDIUM, NORMAL, RIGHT, UP, DashedLine, Dot, Line, MathTex, Scene, Text, VGroup, config,
)

# v2.2 (HJ 결정 2026-12-07): 30fps 고정 — 검수는 1080p30, 최종 업로드만 4K30(-qk). 3B1B 설정과 같다.
config.frame_rate = 30
from manimpango import list_fonts
from manim_timing import BeatClock

from videos.did_basics.shared.data import (
    CONTROL_AFTER, CONTROL_BEFORE, TREAT_AFTER, TREAT_BEFORE, WITHOUT_PROMO,
)

# BLACK, WHITE, GREY_B, GREY_D, BLUE_C, YELLOW_C (3Blue1Brown 팔레트) + 경고용 RED_B
BACKGROUND = "#000000"
INK = "#FFFFFF"
MUTED = "#BBBBBB"
GUIDE = "#444444"
CONTROL = "#58C4DD"
EFFECT = "#FFFF00"
WARN = "#FC6255"

FONTS = set(list_fonts())
KR = next((f for f in ("Pretendard Variable", "Apple SD Gothic Neo") if f in FONTS), "sans-serif")
NUM = next((f for f in ("Charter", "Georgia") if f in FONTS), "serif")

# 2주 합계 그래프의 좌표
BEFORE_X, AFTER_X = -4.3, 2.3
MEASURE_X = 4.55
Y_BASE, Y_FROM, Y_SCALE = -2.3, 7_600, 0.00088


TEXT_SCALE = 1.25     # v2.2: 3B1B(clt) 기준 36~60에 맞춰 글자를 한 단계 키운다
NUM_SCALE = 1.3       # 숫자는 LaTeX(CM) — Text보다 작게 보여서 조금 더 키운다


def label(text, size=28, color=INK, weight=None):
    weight = weight if weight is not None else MEDIUM       # 한글 라벨은 한 단계 굵게 (휴대폰 가독성)
    return Text(text, font=KR, font_size=size * TEXT_SCALE, color=color, weight=weight)


def numeral(value, size=38, color=INK, sign=False):
    text = f"{value:+,}" if sign else f"{value:,}"
    return MathTex(text.replace(",", "{,}"), font_size=size * NUM_SCALE, color=color)   # v2.2: 숫자는 CM(3B1B 글꼴)로 통일


def at(x, y):
    return np.array([x, y, 0.0])


def vy(value):
    return Y_BASE + (value - Y_FROM) * Y_SCALE


def rides(x, value):
    return at(x, vy(value))


def endpoint(x, value, color=INK, *, hollow=False, side=None, size=36, text=None, buff=0.18):
    point = Dot(rides(x, value), radius=0.09, color=color)
    if hollow:
        point.set_fill(BACKGROUND, opacity=1).set_stroke(color, width=2.6)
    side = side if side is not None else (LEFT if x <= BEFORE_X else RIGHT)
    number = (text if text is not None else numeral(value, size=size, color=color)).next_to(point, side, buff=buff)
    return VGroup(point, number).set_z_index(3)


def measure(low, high, color, *, x=MEASURE_X, sign=True, size=44, note=None, note_side=DOWN):
    """세로 괄호 + 변화량 숫자. note가 있으면 숫자 아래에 작은 글씨."""
    bottom, top = rides(x, low), rides(x, high)
    tick = 0.09 * RIGHT
    span = VGroup(Line(bottom, top), Line(bottom - tick, bottom + tick), Line(top - tick, top + tick))
    span.set_stroke(color, width=3.2)
    amount = numeral(high - low, size=size, color=color, sign=sign).next_to(span, RIGHT, buff=0.2)
    group = VGroup(span, amount)
    if note is not None:
        if note_side is UP:
            group.add(label(note, 24, color).next_to(amount, UP, buff=0.08))
        elif note_side is RIGHT:
            group.add(label(note, 24, color).next_to(amount, RIGHT, buff=0.15))
        else:
            group.add(label(note, 22, color).next_to(amount, DOWN, buff=0.1, aligned_edge=LEFT))
    guides = VGroup(*[
        DashedLine(rides(AFTER_X + 1.25, v), rides(x - 0.12, v), dash_length=0.06, color=GUIDE, stroke_width=1.3)
        for v in (low, high)
    ])
    return VGroup(guides, group)


def estimate(value, color=INK, *, text=None):
    path = DashedLine(rides(BEFORE_X, TREAT_BEFORE), rides(AFTER_X, value),
                      dash_length=0.18, dashed_ratio=0.55, color=color, stroke_width=4.4)
    point = endpoint(AFTER_X, value, color, hollow=True, text=text, buff=0.34)   # 점선 끝 숫자는 점선에서 더 띄운다
    if 0 < TREAT_AFTER - value < 700:          # 실제 12,000 라벨과 붙지 않게 살짝 내린다
        point[1].shift(DOWN * 0.2 * (700 - (TREAT_AFTER - value)) / 700)
    elif TREAT_AFTER - value <= 0:             # 실제 값과 같아지면 숫자가 겹치므로 점선 쪽 숫자는 숨긴다
        point[1].set_opacity(0)
    return path, point


class Chart:
    """2주 합계 그래프. 장면마다 새로 만들어도 같은 자리에 같은 모양이 나온다."""

    def __init__(self):
        self.time_rule = Line(at(BEFORE_X - 0.7, -2.62), at(AFTER_X + 0.7, -2.62), color=GUIDE, stroke_width=2.2)
        self.dates = VGroup(
            label("기획전 전 2주", 24, MUTED).move_to(at(BEFORE_X, -2.95)),
            label("기획전 2주", 24, MUTED).move_to(at(AFTER_X, -2.95)),
        )
        self.unit = label("예약 건수 (2주 합계)", 22, MUTED).move_to(at(-6.75, 2.3), aligned_edge=LEFT)   # v2.2: 큰 부제와 겹치지 않게
        self.frame = VGroup(self.time_rule, self.dates, self.unit)

        self.treated_line = Line(rides(BEFORE_X, TREAT_BEFORE), rides(AFTER_X, TREAT_AFTER), color=INK, stroke_width=5)
        self.treated_from = endpoint(BEFORE_X, TREAT_BEFORE)
        self.treated_to = endpoint(AFTER_X, TREAT_AFTER)
        self.treated_name = label("참여 매장 100곳", 26).move_to(at(-1.0, vy(11_000) + 0.55)).rotate(0.12)
        self.treated = VGroup(self.treated_line, self.treated_from, self.treated_to, self.treated_name)

        self.control_line = Line(rides(BEFORE_X, CONTROL_BEFORE), rides(AFTER_X, CONTROL_AFTER), color=CONTROL, stroke_width=5)
        self.control_from = endpoint(BEFORE_X, CONTROL_BEFORE, CONTROL)
        self.control_to = endpoint(AFTER_X, CONTROL_AFTER, CONTROL)
        self.control_name = label("참여하지 않은 매장 100곳", 26, CONTROL).move_to(at(-1.0, vy(8_500) - 0.5)).rotate(0.06)
        self.control_label = label("대조군", 30, CONTROL, BOLD).move_to(self.control_name)
        self.control = VGroup(self.control_line, self.control_from, self.control_to, self.control_name)

        self.treat_growth = measure(TREAT_BEFORE, TREAT_AFTER, INK)
        self.control_growth = measure(CONTROL_BEFORE, CONTROL_AFTER, CONTROL)
        self.counterfactual = estimate(WITHOUT_PROMO)


def goal_card():
    return VGroup(label("오늘 구할 값", 26, MUTED), label("순증분", 40, EFFECT, BOLD)).arrange(RIGHT, buff=0.3).to_edge(UP, buff=0.4)


def top_text(text, size=34, color=INK, weight=None):
    return label(text, size, color, weight).to_edge(UP, buff=0.42)


class BasicsScene(Scene):
    script = ""
    preview_durations = ()
    tail = 0.6

    def construct(self):
        self.camera.background_color = BACKGROUND
        self.chart = Chart()
        edition = Path(getfile(type(self))).resolve().parents[1]
        path = edition / "build" / "audio" / f"{self.script}.timings.json"
        self.clock = BeatClock(self, path, self.preview_durations)
        self.cues = []
        self.animate_explanation()
        self.clock.finish(tail=self.tail)
        sfx = edition / "build" / "sfx"
        sfx.mkdir(parents=True, exist_ok=True)
        (sfx / f"{self.script}.json").write_text(json.dumps({"script": self.script, "cues": self.cues}, ensure_ascii=False, indent=1))

    def cue(self, name):
        """효과음 위치 기록(장면 시작 기준 초). 합본 뒤 mix_audio가 이 시각에 효과음을 넣는다."""
        self.cues.append({"t": round(self.renderer.time, 3), "sfx": name})

    def animate_explanation(self):
        raise NotImplementedError


def cf_tag(point):
    """'참여하지 않았더라면' 라벨: 점선 끝 숫자 아래, 점선에서 떨어진 쪽(오른쪽)에 둔다."""
    # 점선 오른쪽 끝 아래 빈 공간 (오른쪽의 +1,000 괄호, 위의 11,000 숫자와 겹치지 않게)
    return label("참여하지 않았더라면", 24, INK).move_to(at(AFTER_X - 1.1, vy(WITHOUT_PROMO) - 0.72))
