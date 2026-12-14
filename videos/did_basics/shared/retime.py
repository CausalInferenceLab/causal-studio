"""검수한 음성을 다시 만들지 않고 문단별 말 속도만 고르게 맞춘다 (v2.2).

문단(=화면 박자)마다 침묵을 뺀 말 속도 r(자/초)을 재고, 목표 T와의 중간
r' = (r + T) / 2 가 되도록 atempo 배수 r'/r 를 곱한다 (0.9~1.1로 제한).
HJ 결정(2026-12-07): "자동 맞춤과 지금 속도의 중간". 발음이 바뀌지 않게 v2.1 음성을 그대로 잘라 쓴다.
--replace 로 특정 문단만 새로 만든 음성(tts_v3 결과)으로 바꿔 끼울 수 있다.

usage: python retime.py --src build/audio_v21 --dst build/audio_v22 --narration ko/narration \
           --replace 09_summary:1=build/audio_v22_parts/09_p1.mp3
"""
import argparse
import json
import math
import re
import subprocess
import tempfile
from pathlib import Path

PAUSE = re.compile(r"⏸\s*([0-9.]+)")


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                                check=True, text=True, stdout=subprocess.PIPE).stdout)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True)
    parser.add_argument("--dst", required=True)
    parser.add_argument("--narration", required=True)
    parser.add_argument("--target", type=float, default=5.6)
    parser.add_argument("--blend", type=float, default=0.5, help="0=지금 속도, 1=완전 자동 맞춤")
    parser.add_argument("--gap", type=float, default=0.4)
    parser.add_argument("--replace", action="append", default=[], help="script:index=path.mp3")
    args = parser.parse_args()

    src, dst, nar = Path(args.src), Path(args.dst), Path(args.narration)
    dst.mkdir(parents=True, exist_ok=True)
    replace = {}
    for item in args.replace:
        key, path = item.split("=", 1)
        script, index = key.split(":")
        replace[(script, int(index))] = Path(path)

    report = []
    for timing in sorted(src.glob("*.timings.json")):
        script = timing.name[: -len(".timings.json")]
        meta = json.loads(timing.read_text(encoding="utf-8"))
        text_path = nar / f"{script}.txt"
        if not text_path.is_file():
            text_path = nar.parent / "previews" / f"{script}.txt"
        paragraphs = [p.strip() for p in text_path.read_text(encoding="utf-8").split("\n\n") if p.strip()]
        assert len(paragraphs) == len(meta["chunks"]), script
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            gap = tmp / "gap.wav"
            run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{args.gap:.3f}", "-c:a", "pcm_s16le", str(gap)])
            pieces, chunks, cursor = [], [], 0.0
            for chunk, paragraph in zip(meta["chunks"], paragraphs):
                i = chunk["index"]
                raw = tmp / f"{i:02d}_raw.wav"
                if (script, i) in replace:
                    run(["ffmpeg", "-y", "-i", str(replace[(script, i)]), "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(raw)])
                else:
                    run(["ffmpeg", "-y", "-ss", f"{chunk['start']:.3f}", "-t", f"{chunk['end'] - chunk['start']:.3f}",
                         "-i", str(src / f"{script}.mp3"), "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", str(raw)])
                pause = sum(float(x) for x in PAUSE.findall(paragraph))
                chars = len(re.sub(r"\s", "", PAUSE.sub("", paragraph)))
                rate = chars / max(duration(raw) - pause, 0.5)
                wanted = rate + args.blend * (args.target - rate)
                factor = min(max(wanted / rate, 0.9), 1.1)
                done = tmp / f"{i:02d}.wav"
                run(["ffmpeg", "-y", "-i", str(raw), "-af", f"atempo={factor:.4f}", "-ar", "44100", "-ac", "1",
                     "-c:a", "pcm_s16le", str(done)])
                length = duration(done)
                if i > 1:
                    pieces.append(gap)
                    cursor += args.gap
                pieces.append(done)
                chunks.append({"index": i, "text": " ".join(PAUSE.sub(" ", paragraph).split()), "start": round(cursor, 3),
                               "end": round(cursor + length, 3), "duration": round(length, 3)})
                cursor += length
                report.append((script, i, rate, chars / max(length - pause * factor, 0.5), factor))
            listing = tmp / "list.txt"
            listing.write_text("".join(f"file '{p}'\n" for p in pieces))
            joined = tmp / "all.wav"
            run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(joined)])
            out = dst / f"{script}.mp3"
            run(["ffmpeg", "-y", "-i", str(joined), "-c:a", "libmp3lame", "-b:a", "192k", str(out)])
        actual = math.floor(duration(out) * 1000) / 1000
        chunks[-1]["end"] = min(chunks[-1]["end"], actual)
        chunks[-1]["duration"] = round(chunks[-1]["end"] - chunks[-1]["start"], 3)
        meta.update(chunks=chunks, chunkCount=len(chunks), totalDuration=actual, outputPath=str(out.resolve()),
                    retime={"target": args.target, "blend": args.blend})
        out.with_suffix(".timings.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    for script, i, before, after, factor in report:
        print(f"{script:24s} {i}  {before:4.2f} → {after:4.2f} 자/초  (×{factor:.3f})")


if __name__ == "__main__":
    main()
