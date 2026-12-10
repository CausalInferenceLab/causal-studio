"""DID (1) 영상용 가상 데이터. 모든 장면은 이 모듈의 값만 쓴다.

세계관: 한 예약 서비스가 연말에 두 주짜리 기획전을 연다.
참여 매장 100곳, 참여하지 않은 매장(대조군) 100곳.
단위는 예약 건수. "전"은 기획전 직전 두 주 합계, "후"는 기획전 두 주 합계.
"""

STORES_PER_GROUP = 100

# 두 주 합계 (장면 01~06, 09)
TREAT_BEFORE, TREAT_AFTER = 10_000, 12_000
CONTROL_BEFORE, CONTROL_AFTER = 8_000, 9_000

TREAT_CHANGE = TREAT_AFTER - TREAT_BEFORE          # 2,000: 전후 비교의 답
CONTROL_CHANGE = CONTROL_AFTER - CONTROL_BEFORE    # 1,000: 연말이라 늘어난 몫
WITHOUT_PROMO = TREAT_BEFORE + CONTROL_CHANGE      # 11,000: 점선(평행추세 가정)
NET_EFFECT = TREAT_AFTER - WITHOUT_PROMO           # 1,000: 순증분 = DID
DID = TREAT_CHANGE - CONTROL_CHANGE                # 같은 값을 차이의 차이로

# 장면 07 슬라이더: 기획전이 없었어도 참여 매장이 늘었을 폭(가정)
SLIDER_MIN, SLIDER_MAX = 1_000, 2_000
SLIDER_STOPS = (1_000, 1_600, 2_000)               # 내레이션이 읽는 세 지점


def true_effect(assumed_growth: int) -> int:
    """기획전이 없었어도 assumed_growth만큼 늘었다면 남는 진짜 효과."""
    return TREAT_AFTER - (TREAT_BEFORE + assumed_growth)


# 장면 08: 기획전 전 8주와 기획전 2주의 주별 예약. 사전 추세 질감은 두 가지 중 HJ가 고른다.
PRE_WEEKS = 8
PRE_STEP = 50              # exact: 두 집단 모두 매주 50건씩 늘었다(간격 정확히 1,000)
WEEKLY_GAP = (TREAT_BEFORE - CONTROL_BEFORE) // 2   # 1,000: 두 주 합계 간격 2,000의 주별 몫


def _pre_exact(two_week_total: int) -> list[int]:
    last_two = (two_week_total - PRE_STEP) // 2      # 마지막 두 주의 앞 주
    return [last_two - (PRE_WEEKS - 2 - k) * PRE_STEP for k in range(PRE_WEEKS)]


PRE_SERIES = {
    "exact": (_pre_exact(TREAT_BEFORE), _pre_exact(CONTROL_BEFORE)),
    # natural: 간격 1,000±20으로 조금씩 흔들리지만 마지막 두 주 합계는 같다(다른 세션 제안, 2026-12-06)
    "natural": ([4_760, 4_840, 4_790, 4_910, 4_970, 4_880, 4_960, 5_040],
                [3_750, 3_850, 3_800, 3_900, 3_950, 3_900, 3_950, 4_050]),
}
PRE_STYLE = "natural"     # HJ 결정 2026-12-06: 실제 데이터처럼 ±20 흔들림
TREAT_PRE_WEEKLY, CONTROL_PRE_WEEKLY = PRE_SERIES[PRE_STYLE]

CONTROL_POST_WEEKLY = [4_400, 4_600]               # 연말 두 주
WITHOUT_PROMO_POST_WEEKLY = [c + WEEKLY_GAP for c in CONTROL_POST_WEEKLY]   # 대조군과 같은 폭으로 늘었다면
WEEKLY_EFFECT = NET_EFFECT // 2
TREAT_POST_WEEKLY = [w + WEEKLY_EFFECT for w in WITHOUT_PROMO_POST_WEEKLY]

# 장면 08 반대 사례: 같은 10,000에 도착하지만 기획전 전부터 간격이 점점 벌어진 가상 선
BROKEN_PRE_WEEKLY = [4_100, 4_200, 4_320, 4_450, 4_600, 4_740, 4_920, 5_080]


def _check() -> None:
    assert (TREAT_CHANGE, CONTROL_CHANGE, WITHOUT_PROMO, NET_EFFECT, DID) == (2_000, 1_000, 11_000, 1_000, 1_000)
    assert true_effect(CONTROL_CHANGE) == NET_EFFECT == 1_000
    assert [true_effect(x) for x in SLIDER_STOPS] == [1_000, 400, 0]
    assert sum(TREAT_PRE_WEEKLY[-2:]) == TREAT_BEFORE
    assert sum(CONTROL_PRE_WEEKLY[-2:]) == CONTROL_BEFORE
    assert sum(CONTROL_POST_WEEKLY) == CONTROL_AFTER
    assert sum(WITHOUT_PROMO_POST_WEEKLY) == WITHOUT_PROMO
    assert sum(TREAT_POST_WEEKLY) == TREAT_AFTER
    for style, (treat, control) in PRE_SERIES.items():
        assert len(treat) == len(control) == PRE_WEEKS, style
        assert sum(treat[-2:]) == TREAT_BEFORE and sum(control[-2:]) == CONTROL_BEFORE, style
        gaps = [t - c for t, c in zip(treat, control)]
        assert all(abs(g - WEEKLY_GAP) <= 25 for g in gaps), (style, gaps)   # 기획전 전 간격이 거의 일정 = 나란함
    assert PRE_SERIES["exact"][0][1] - PRE_SERIES["exact"][0][0] == PRE_STEP
    assert sum(BROKEN_PRE_WEEKLY[-2:]) == TREAT_BEFORE                     # 같은 10,000에 도착
    broken_gaps = [b - c for b, c in zip(BROKEN_PRE_WEEKLY, CONTROL_PRE_WEEKLY)]
    assert broken_gaps[-1] - broken_gaps[0] > 500, broken_gaps              # 간격이 뚜렷이 벌어진다


_check()

if __name__ == "__main__":
    print("주   참여(실제)  참여(없었더라면)  대조군")
    for i, (t, c) in enumerate(zip(TREAT_PRE_WEEKLY, CONTROL_PRE_WEEKLY), 1):
        print(f"전{i:<2} {t:>9,} {t:>16,} {c:>7,}")
    for i, (t, w, c) in enumerate(zip(TREAT_POST_WEEKLY, WITHOUT_PROMO_POST_WEEKLY, CONTROL_POST_WEEKLY), 1):
        print(f"후{i:<2} {t:>9,} {w:>16,} {c:>7,}")
    print(f"두 주 합계: 참여 {TREAT_BEFORE:,}→{TREAT_AFTER:,}, 대조군 {CONTROL_BEFORE:,}→{CONTROL_AFTER:,}, "
          f"점선 {WITHOUT_PROMO:,}, 순증분 {NET_EFFECT:,}")
    print("슬라이더:", {x: true_effect(x) for x in SLIDER_STOPS})
    print("사전 추세 질감:", PRE_STYLE, "/ 반대 사례:", BROKEN_PRE_WEEKLY)
