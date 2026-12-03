#!/usr/bin/env python3
"""声・字幕・スライドを1枚の設計図 remotion/src/timeline.json にまとめる

使い方:
  python3 scripts/build_timeline.py work/narration.json remotion [--design work/slide-design.json] [--gap 0.4]
"""
import argparse
import glob
import json
import os
import re


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("narration")
    ap.add_argument("remotion_dir")
    ap.add_argument("--design", default=None, help="slide-design.json（at で切り替えの言葉を指定した時だけ）")
    ap.add_argument("--gap", type=float, default=0.4, help="スライドの間の無音（秒）")
    a = ap.parse_args()

    pub = os.path.join(a.remotion_dir, "public")
    narration = json.load(open(a.narration, encoding="utf-8"))
    design = {}
    if a.design and os.path.exists(a.design):
        for d in json.load(open(a.design, encoding="utf-8")):
            design[(d["slide"], d["screen"])] = d

    slides, t = [], 0.0
    for s in narration:
        n = s["slide"]
        align = json.load(open(os.path.join(pub, "audio", f"slide_{n}_align.json"), encoding="utf-8"))
        subs = align["subtitles"]
        imgs = sorted(
            glob.glob(os.path.join(pub, "slides", f"s{n}_*.png")),
            key=lambda p: int(re.search(r"_(\d+)\.png$", p).group(1)),
        )
        screens = []
        for i, p in enumerate(imgs):
            k = int(re.search(r"_(\d+)\.png$", p).group(1))
            start = 0.0
            at = design.get((n, k), {}).get("at")
            if at:
                hit = next((x for x in subs if at in x["text"]), None)
                start = hit["start"] if hit else 0.0
            elif i > 0 and subs:
                idx = round(len(subs) * i / len(imgs))
                start = subs[min(idx, len(subs) - 1)]["start"]
            screens.append({"image": os.path.relpath(p, pub), "start": round(start, 3)})
        dur = align["duration"] + a.gap
        slides.append({
            "slide": n,
            "title": s.get("title", ""),
            "points": s.get("points", []),
            "audio": f"audio/slide_{n}.mp3",
            "start": round(t, 3),
            "duration": round(dur, 3),
            "screens": screens,
            "subtitles": subs,
        })
        t += dur

    out = {"fps": 30, "width": 1920, "height": 1080, "total": round(t, 3), "slides": slides}
    path = os.path.join(a.remotion_dir, "src", "timeline.json")
    json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{path}: スライド {len(slides)}枚・合計 {t:.2f}秒・画像 {sum(len(x['screens']) for x in slides)}枚")


if __name__ == "__main__":
    main()
