"""DID (1) 전용 내레이션 생성기: ElevenLabs v3 + 목소리 설정 + 침묵 + 속도 후처리 + 음량 맞춤.

대본 원본(narration/*.txt)은 화면·자막용이다(아라비아 숫자, DID). 이 도구는
  1) 문단(빈 줄) = 화면 박자 하나로 나누고,
  2) 문단 안의 "⏸0.8" 표시에서 문장을 쪼개 그 길이만큼 침묵을 넣고,
  3) TTS로 보낼 때만 숫자·약어를 한글 발음으로 바꾼다(to_speech).
타이밍 파일의 text에는 원본 문장이 들어가서, 자막에 한글 숫자가 끼어들 수 없다.

설정(HJ 선택 2026-12-07): Jennie, eleven_v3, stability 0.0(Creative), [warm], 1.08배속.
v3는 speed 값을 무시해서(실측) 속도는 ffmpeg atempo로 맞춘다(음높이 유지).
음량은 문단 단위로 -16 LUFS에 맞춘다. 출력 형식(mp3 + .timings.json)은 팀 도구와 같다.

usage:
  SSL_CERT_FILE=/etc/ssl/cert.pem python tts_v3.py --script narration/01_opening.txt \
      --output build/audio/01_opening.mp3 --env-file ../../.env
"""
import argparse
import json
import math
import re
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

JENNIE = "z6Kj0hecH20CdetSElRT"
PAUSE = re.compile(r"⏸\s*([0-9.]+)")

# 긴 것부터 바꾼다 (11,000건 안의 1,000건을 먼저 바꾸지 않도록)
SPEECH = [
    ("Difference-in-Differences", "디퍼런스 인 디퍼런시스"), ("DID", "디아이디"),
    ("11,600건", "만 천육백 건"), ("12,000건", "만 이천 건"), ("11,000건", "만 천 건"), ("10,000건", "만 건"),
    ("9,000건", "구천 건"), ("8,000건", "팔천 건"), ("2,000건", "이천 건"), ("1,600건", "천육백 건"),
    ("1,000건", "천 건"), ("600건", "육백 건"), ("400건", "사백 건"),
    ("100곳", "백 곳"), ("2주", "두 주"), ("8주", "여덟 주"),
]


def to_speech(text):
    for written, spoken in SPEECH:
        text = text.replace(written, spoken)
    if re.search(r"\d", text):
        raise ValueError(f"TTS 문장에 바꾸지 못한 숫자가 남았습니다: {text}")
    return text


def display(text):
    return " ".join(PAUSE.sub(" ", text).split())


def segments(paragraph):
    """'문장 ⏸0.4 문장 ⏸0.8' → [(문장, 0.4), (문장, 0.8)] (마지막 쉼이 없으면 0)."""
    parts, cursor = [], 0
    for match in PAUSE.finditer(paragraph):
        piece = paragraph[cursor:match.start()].strip()
        if piece:
            parts.append([piece, float(match.group(1))])
        elif parts:
            parts[-1][1] += float(match.group(1))
        cursor = match.end()
    rest = paragraph[cursor:].strip()
    if rest:
        parts.append([rest, 0.0])
    return [(" ".join(p.split()), pause) for p, pause in parts]


def read_env(path):
    values = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def synthesize(key, voice, model, text, settings, retries=3):
    body = {"model_id": model, "text": text, "voice_settings": settings}
    request = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), method="POST",
        headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"},
    )
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code in (429, 500, 502, 503) and attempt < retries - 1:
                time.sleep(3 * (attempt + 1))
                continue
            raise RuntimeError(f"ElevenLabs HTTP {error.code}: {error.read()[:200]!r}") from error


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         check=True, text=True, stdout=subprocess.PIPE).stdout
    return float(out.strip())


def silence(path, seconds):
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{seconds:.3f}", "-c:a", "pcm_s16le", str(path)])


def concat(files, out):
    listing = out.with_suffix(".txt")
    listing.write_text("".join(f"file '{f}'\n" for f in files))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(out)])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--script", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--env-file", required=True)
    parser.add_argument("--voice", default=JENNIE)
    parser.add_argument("--model", default="eleven_v3")
    parser.add_argument("--stability", type=float, default=0.0)
    parser.add_argument("--tag", default="[warm]")
    parser.add_argument("--tempo", type=float, default=1.08)
    parser.add_argument("--gap", type=float, default=0.4)
    parser.add_argument("--lufs", type=float, default=-16.0)
    args = parser.parse_args()

    key = read_env(args.env_file)["ELEVENLABS_API_KEY"]
    paragraphs = [p.strip() for p in Path(args.script).read_text(encoding="utf-8").split("\n\n") if p.strip()]
    output = Path(args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        gap = tmp / "gap.wav"
        silence(gap, args.gap)
        pieces, chunks, cursor = [], [], 0.0
        for i, paragraph in enumerate(paragraphs, 1):
            parts = []
            for j, (text, pause) in enumerate(segments(paragraph), 1):
                raw = tmp / f"{i:02d}_{j:02d}.mp3"
                spoken = to_speech(text)
                raw.write_bytes(synthesize(key, args.voice, args.model, f"{args.tag} {spoken}" if args.tag else spoken,
                                           {"stability": args.stability}))
                sped = tmp / f"{i:02d}_{j:02d}.wav"
                run(["ffmpeg", "-y", "-i", str(raw), "-af", f"atempo={args.tempo}", "-ar", "44100", "-ac", "1",
                     "-c:a", "pcm_s16le", str(sped)])
                parts.append(sped)
                if pause > 0:
                    rest = tmp / f"{i:02d}_{j:02d}_pause.wav"
                    silence(rest, pause)
                    parts.append(rest)
            joined = tmp / f"{i:02d}_joined.wav"
            concat(parts, joined)
            done = tmp / f"{i:02d}.wav"                      # 음량은 문단 단위로 맞춘다
            run(["ffmpeg", "-y", "-i", str(joined), "-af", f"loudnorm=I={args.lufs}:TP=-1.5:LRA=11",
                 "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(done)])
            length = duration(done)
            if i > 1:
                pieces.append(gap)
                cursor += args.gap
            pieces.append(done)
            chunks.append({"index": i, "text": display(paragraph), "start": round(cursor, 3),
                           "end": round(cursor + length, 3), "duration": round(length, 3)})
            cursor += length
        joined = tmp / "all.wav"
        concat(pieces, joined)
        run(["ffmpeg", "-y", "-i", str(joined), "-c:a", "libmp3lame", "-b:a", "192k", str(output)])

    actual = math.floor(duration(output) * 1000) / 1000      # 자막 검증: 문단 끝이 음성 길이를 넘으면 안 된다
    chunks[-1]["end"] = min(chunks[-1]["end"], actual)
    chunks[-1]["duration"] = round(chunks[-1]["end"] - chunks[-1]["start"], 3)
    meta = dict(provider="elevenlabs", voice=args.voice, modelId=args.model, outputFormat="mp3",
                scriptPath=args.script, outputPath=str(output), speed=args.tempo, gap=args.gap,
                voiceSettings={"stability": args.stability}, tag=args.tag, tempo=args.tempo, lufs=args.lufs,
                totalDuration=actual, chunkCount=len(chunks), chunks=chunks)
    output.with_suffix(".timings.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
