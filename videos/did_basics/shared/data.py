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


# 장면 08: 기획전 전 8주와 기획전 2주의 주별 예약
PRE_WEEKS = 8
PRE_STEP = 50              # 기획전 전에는 두 집단 모두 매주 50건씩 늘었다(나란함)


def _pre_series(two_week_total: int) -> list[int]:
    last_two = (two_week_total - PRE_STEP) // 2      # 마지막 두 주의 앞 주
    return [last_two - (PRE_WEEKS - 2 - k) * PRE_STEP for k in range(PRE_WEEKS)]


TREAT_PRE_WEEKLY = _pre_series(TREAT_BEFORE)       # 4,675 → 5,025
CONTROL_PRE_WEEKLY = _pre_series(CONTROL_BEFORE)   # 3,675 → 4,025
CONTROL_POST_WEEKLY = [4_400, 4_600]               # 연말 두 주
WITHOUT_PROMO_POST_WEEKLY = [                      # 대조군과 같은 폭으로 늘었다면
    TREAT_PRE_WEEKLY[-1] + (w - CONTROL_PRE_WEEKLY[-1]) for w in CONTROL_POST_WEEKLY
]
WEEKLY_EFFECT = NET_EFFECT // 2
TREAT_POST_WEEKLY = [w + WEEKLY_EFFECT for w in WITHOUT_PROMO_POST_WEEKLY]


def _check() -> None:
    assert (TREAT_CHANGE, CONTROL_CHANGE, WITHOUT_PROMO, NET_EFFECT, DID) == (2_000, 1_000, 11_000, 1_000, 1_000)
    assert true_effect(CONTROL_CHANGE) == NET_EFFECT == 1_000
    assert [true_effect(x) for x in SLIDER_STOPS] == [1_000, 400, 0]
    assert sum(TREAT_PRE_WEEKLY[-2:]) == TREAT_BEFORE
    assert sum(CONTROL_PRE_WEEKLY[-2:]) == CONTROL_BEFORE
    assert sum(CONTROL_POST_WEEKLY) == CONTROL_AFTER
    assert sum(WITHOUT_PROMO_POST_WEEKLY) == WITHOUT_PROMO
    assert sum(TREAT_POST_WEEKLY) == TREAT_AFTER
    gaps = {t - c for t, c in zip(TREAT_PRE_WEEKLY, CONTROL_PRE_WEEKLY)}
    assert gaps == {TREAT_BEFORE // 2 - CONTROL_BEFORE // 2}, gaps   # 기획전 전 간격이 일정 = 나란함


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
