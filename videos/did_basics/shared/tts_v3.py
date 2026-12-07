"""DID (1) 전용 내레이션 생성기: ElevenLabs v3 + 목소리 설정 + 속도 후처리 + 음량 맞춤.

팀 도구(video.py audio)는 ElevenLabs에 speed만 넘긴다. 이 영상은 HJ가 고른
Jennie(eleven_v3, stability 0.0 Creative, [warm] 태그, 1.08배속)를 쓰므로 따로 만든다.
v3는 speed 값을 무시해서(실측) 속도는 ffmpeg atempo로 맞춘다(음높이 유지).
출력 형식(mp3 + .timings.json)은 팀 도구와 같아서 BeatClock이 그대로 읽는다.

usage:
  SSL_CERT_FILE=/etc/ssl/cert.pem python tts_v3.py --script narration/01_opening.txt \
      --output build/audio/01_opening.mp3 --env-file ../../.env
"""
import argparse
import math
import json
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

JENNIE = "z6Kj0hecH20CdetSElRT"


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
    paragraphs = [p.strip().replace("\n", " ") for p in Path(args.script).read_text(encoding="utf-8").split("\n\n") if p.strip()]
    output = Path(args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        silence = tmp / "gap.wav"
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=mono", "-t", str(args.gap), "-c:a", "pcm_s16le", str(silence)])
        pieces, chunks, cursor = [], [], 0.0
        for i, text in enumerate(paragraphs, 1):
            raw = tmp / f"{i:02d}.mp3"
            spoken = f"{args.tag} {text}" if args.tag else text
            raw.write_bytes(synthesize(key, args.voice, args.model, spoken, {"stability": args.stability}))
            done = tmp / f"{i:02d}.wav"
            filters = f"atempo={args.tempo},loudnorm=I={args.lufs}:TP=-1.5:LRA=11"
            run(["ffmpeg", "-y", "-i", str(raw), "-af", filters, "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(done)])
            length = duration(done)
            if i > 1:
                pieces.append(silence)
                cursor += args.gap
            pieces.append(done)
            chunks.append({"index": i, "text": text, "start": round(cursor, 3), "end": round(cursor + length, 3),
                           "duration": round(length, 3)})
            cursor += length
        listing = tmp / "list.txt"
        listing.write_text("".join(f"file '{p}'\n" for p in pieces))
        joined = tmp / "joined.wav"
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(joined)])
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
