"""SRT 자막의 한글 숫자를 아라비아 숫자로 바꾼다 (HJ 결정: 자막은 아라비아 숫자).

내레이션 파일은 TTS가 정확히 읽도록 한글 숫자로 두고, 자막만 이 스크립트로 바꾼다.
usage: python srt_digits.py INPUT.srt OUTPUT.srt
"""
import re
import sys

NUMBERS = {  # 긴 것부터 맞춘다
    "만 천육백": "11,600", "만 이천": "12,000", "만 천": "11,000", "천육백": "1,600",
    "이천": "2,000", "팔천": "8,000", "구천": "9,000", "육백": "600", "사백": "400", "천": "1,000", "만": "10,000",
}
WORDS = [
    (r"디퍼런스 인 디퍼런시스", "Difference-in-Differences"),
    (r"디아이디", "DID"),
    (r"(?<![가-힣])백 곳", "100곳"),
    (r"(?<![가-힣])두 주", "2주"),
    (r"(?<![가-힣])여덟 주", "8주"),
]
NUMBER_RE = re.compile(r"(?<![가-힣])(" + "|".join(map(re.escape, NUMBERS)) + r") ?(?=건)")


def convert(text: str) -> str:
    text = NUMBER_RE.sub(lambda m: NUMBERS[m.group(1)], text)
    for pattern, repl in WORDS:
        text = re.sub(pattern, repl, text)
    return text


def _self_test() -> None:
    cases = {
        "예약이 이천 건 늘었습니다": "예약이 2,000건 늘었습니다",
        "만 건에서 만 이천 건으로": "10,000건에서 12,000건으로",
        "만 천육백 건까지": "11,600건까지",
        "육백 건이나": "600건이나",
        "참여 매장 백 곳의 예약": "참여 매장 100곳의 예약",
        "전후 비교만으로는": "전후 비교만으로는",
        "디아이디의 답": "DID의 답",
        "기획전 전 여덟 주를": "기획전 전 8주를",
    }
    for src, want in cases.items():
        got = convert(src)
        assert got == want, (src, got, want)


_self_test()

if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, encoding="utf-8") as f:
        text = f.read()
    with open(dst, "w", encoding="utf-8") as f:
        f.write(convert(text))
    print(f"wrote {dst}")
