#!/usr/bin/env python3
"""台本(narration.json) -> スライドごとの声(slide_N.mp3) と 字幕の時刻(slide_N_align.json)

使い方:
  .venv/bin/python scripts/tts.py work/narration.json remotion/public/audio [--voice ja-JP-NanamiNeural] [--rate +0%] [--max-chars 28]
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

TS = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")


def to_sec(h, m, s, ms):
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / (10 ** len(ms))


def parse_subs(path):
    """SRT と VTT のどちらでも読む"""
    subs = []
    lines = open(path, encoding="utf-8").read().splitlines()
    i = 0
    while i < len(lines):
        m = TS.search(lines[i])
        if m:
            g = m.groups()
            start, end = to_sec(*g[:4]), to_sec(*g[4:])
            i += 1
            buf = []
            while i < len(lines) and lines[i].strip():
                buf.append(lines[i].strip())
                i += 1
            text = "".join(buf)
            if text:
                subs.append({"text": text, "start": round(start, 3), "end": round(end, 3)})
        i += 1
    return subs


def split_long(sub, max_chars):
    """1行に収まらない字幕を読点で分け、時間を字数で割り振る"""
    text = sub["text"]
    parts = []
    # 文の終わり（。！？）では必ず切り、1文が長い時だけ読点（、）で分ける
    for sentence in re.split(r"(?<=[。！？])", text):
        if not sentence:
            continue
        cur = ""
        for piece in re.split(r"(?<=、)", sentence):
            if not piece:
                continue
            if cur and len(cur) + len(piece) > max_chars:
                parts.append(cur)
                cur = piece
            else:
                cur += piece
        if cur:
            parts.append(cur)
    if len(parts) <= 1:
        return [sub]
    total = sum(len(p) for p in parts)
    dur = sub["end"] - sub["start"]
    out, t = [], sub["start"]
    for p in parts:
        d = dur * len(p) / total
        out.append({"text": p, "start": round(t, 3), "end": round(t + d, 3)})
        t += d
    return out


def remap_to_text(subs, text):
    """say(読み)で作った時刻を、字幕に出す text へ字数の比で付け替える"""
    if not subs:
        return subs
    start, end = subs[0]["start"], subs[-1]["end"]
    return [{"text": text, "start": start, "end": end}]


def duration(mp3):
    out = subprocess.check_output(
        ["ffprobe", "-i", mp3, "-show_entries", "format=duration", "-v", "quiet", "-of", "csv=p=0"]
    )
    return round(float(out.strip()), 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("narration")
    ap.add_argument("outdir")
    ap.add_argument("--voice", default="ja-JP-NanamiNeural")
    ap.add_argument("--rate", default="+0%")
    ap.add_argument("--max-chars", type=int, default=28)
    a = ap.parse_args()

    exe = shutil.which("edge-tts") or os.path.join(os.path.dirname(sys.executable), "edge-tts")
    if not os.path.exists(exe) and not shutil.which("edge-tts"):
        sys.exit("edge-tts が見つかりません: python3 -m venv .venv && .venv/bin/pip install edge-tts")

    os.makedirs(a.outdir, exist_ok=True)
    slides = json.load(open(a.narration, encoding="utf-8"))
    for s in slides:
        n = s["slide"]
        text = s["text"]
        say = s.get("say") or text
        mp3 = os.path.join(a.outdir, f"slide_{n}.mp3")
        sub = os.path.join(a.outdir, f"slide_{n}.srt")
        subprocess.run(
            [exe, "--voice", a.voice, f"--rate={a.rate}", "--text", say,
             "--write-media", mp3, "--write-subtitles", sub],
            check=True,
        )
        subs = parse_subs(sub)
        if s.get("say"):
            subs = remap_to_text(subs, text)
        lines = []
        for x in subs:
            lines.extend(split_long(x, a.max_chars))
        align = {"text": text, "duration": duration(mp3), "subtitles": lines}
        json.dump(align, open(os.path.join(a.outdir, f"slide_{n}_align.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)
        size = os.path.getsize(mp3)
        print(f"slide {n}: {align['duration']}s  字幕 {len(lines)}行  mp3 {size // 1024}KB" + ("  ※10KB未満" if size < 10240 else ""))


if __name__ == "__main__":
    main()
