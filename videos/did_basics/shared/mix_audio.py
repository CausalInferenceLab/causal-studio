"""합본 영상(나레이션 포함)에 배경음악과 효과음을 섞는다.

- 배경음악: build/sound/bgm_raw.mp3를 3초 크로스페이드로 이어 붙여 영상 길이에 맞추고,
  나레이션(-16 LUFS)보다 BGM_BELOW dB 낮게 맞춘 뒤 처음·끝 3초 페이드.
- 효과음: 각 장면이 기록한 build/sfx/<script>.json의 시각(장면 기준) + 장면 시작 시각에 넣는다.
  효과음은 최고 음량(peak) 기준으로 나레이션보다 충분히 낮게 맞춘다.
- amix는 normalize=0 (기본 정규화가 나레이션을 깎는 함정이 있었다), 끝에 리미터.

usage: python mix_audio.py --video final/did_basics_ko.mp4 --scene-videos A.mp4 B.mp4 ... \
           --scripts 00_title 01_opening ... --build build --output final/did_basics_ko_mix.mp4
"""
import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

SFX_PEAK = {"swoosh": -27.0, "tick": -31.0, "pop": -27.0, "chime": -25.0}   # dBFS 최고 음량 목표
BGM_LUFS = -16.0 - 24.0                                                       # 나레이션보다 24 dB 낮게
FADE = 3.0


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                                check=True, text=True, stdout=subprocess.PIPE).stdout)


def peak_db(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
                         text=True, stderr=subprocess.PIPE).stderr
    return float(re.search(r"max_volume:\s*(-?[0-9.]+) dB", err).group(1))


def build_bgm(raw, total, out, tmp):
    loops, length, piece = [raw], duration(raw), duration(raw)
    while length < total + 1:
        loops.append(raw)
        length += piece - FADE
    current = tmp / "bgm_0.wav"
    run(["ffmpeg", "-y", "-i", str(raw), "-ac", "2", "-ar", "44100", str(current)])
    for i in range(1, len(loops)):
        nxt = tmp / f"bgm_{i}.wav"
        run(["ffmpeg", "-y", "-i", str(current), "-i", str(raw), "-filter_complex",
             f"[0:a][1:a]acrossfade=d={FADE}:c1=tri:c2=tri,aformat=channel_layouts=stereo:sample_rates=44100", str(nxt)])
        current = nxt
    run(["ffmpeg", "-y", "-i", str(current), "-af",
         f"atrim=0:{total:.3f},loudnorm=I={BGM_LUFS}:TP=-2:LRA=7,afade=t=in:d={FADE},afade=t=out:st={total - FADE:.3f}:d={FADE}",
         "-ar", "44100", "-ac", "2", str(out)])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True)
    parser.add_argument("--scene-videos", nargs="+", required=True)
    parser.add_argument("--scripts", nargs="+", required=True)
    parser.add_argument("--build", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--saturation", type=float, default=1.0, help="1.15 = 채도 +15%% (영상 재인코딩)")
    args = parser.parse_args()
    assert len(args.scene_videos) == len(args.scripts)

    build = Path(args.build)
    total = duration(args.video)
    offsets, cursor = {}, 0.0
    for video, script in zip(args.scene_videos, args.scripts):
        offsets[script] = cursor
        cursor += duration(video)

    events = []
    for script, start in offsets.items():
        path = build / "sfx" / f"{script}.json"
        if path.is_file():
            for cue in json.loads(path.read_text())["cues"]:
                events.append((start + cue["t"], cue["sfx"]))
    events.sort()

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        bgm = tmp / "bgm.wav"
        build_bgm(build / "sound" / "bgm_raw.mp3", total, bgm, tmp)
        levelled = {}
        for name, target in SFX_PEAK.items():
            src = build / "sound" / f"{name}.mp3"
            dst = tmp / f"{name}.wav"
            gain = target - peak_db(src)
            run(["ffmpeg", "-y", "-i", str(src), "-af", f"volume={gain:.2f}dB", "-ar", "44100", "-ac", "2", str(dst)])
            levelled[name] = dst

        inputs = ["-i", args.video, "-i", str(bgm)]
        chains, labels = [], ["[0:a]aformat=channel_layouts=stereo:sample_rates=44100[nar]", ]
        mix = ["[nar]", "[1:a]"]
        for k, (t, name) in enumerate(events, start=2):
            inputs += ["-i", str(levelled[name])]
            ms = max(0, int(round(t * 1000)))
            chains.append(f"[{k}:a]adelay={ms}|{ms}[s{k}]")
            mix.append(f"[s{k}]")
        graph = ";".join(labels + chains + [
            f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.95[out]"])
        if args.saturation != 1.0:
            # v2.2: 3B1B는 출력 때 채도를 올린다(1.5). 우리 팔레트는 이미 선명해서 +15%만.
            graph += f";[0:v]eq=saturation={args.saturation}[vid]"
            video = ["-map", "[vid]", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p"]
        else:
            video = ["-map", "0:v", "-c:v", "copy"]
        run(["ffmpeg", "-y", *inputs, "-filter_complex", graph, *video, "-map", "[out]",
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total:.3f}", args.output])
    print(json.dumps({"output": args.output, "duration": total, "sfx": len(events),
                      "by_type": {n: sum(1 for _, x in events if x == n) for n in SFX_PEAK}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
