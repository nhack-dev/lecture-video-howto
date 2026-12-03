#!/usr/bin/env python3
"""slide-design.json -> スライド画像（画像生成 API・任意の手順）

使い方:
  export GEMINI_API_KEY=...        # 鍵は環境変数で渡す（ファイルに書かない）
  python3 scripts/gen_slides.py work/slide-design.json remotion/public/slides [--only 2_1]
環境変数 IMAGE_MODEL でモデル名を変えられる（使える名前は Google の公式の頁で確かめる）
"""
import argparse
import base64
import json
import os
import sys
import time
import urllib.request

COMMON = ("Clean presentation slide, white or light background, 16:9 landscape, "
          "professional business style, calm colors, large readable Japanese text, "
          "keep the bottom 15% empty for subtitles, no watermark. ")


def generate(prompt, key, model):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = json.dumps({
        "contents": [{"parts": [{"text": COMMON + prompt}]}],
        "generationConfig": {"responseModalities": ["IMAGE", "TEXT"]},
    }).encode()
    req = urllib.request.Request(url, data=body, headers={
        "Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.load(r)
    for part in data["candidates"][0]["content"]["parts"]:
        inline = part.get("inlineData") or part.get("inline_data")
        if inline:
            return base64.b64decode(inline["data"])
    raise RuntimeError("画像が返りませんでした: " + json.dumps(data)[:300])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("design")
    ap.add_argument("outdir")
    ap.add_argument("--only", default=None, help="例 2_1（そのスライドの区切りだけ作り直す）")
    a = ap.parse_args()
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        sys.exit("環境変数 GEMINI_API_KEY がありません")
    model = os.environ.get("IMAGE_MODEL", "gemini-2.5-flash-image")
    os.makedirs(a.outdir, exist_ok=True)
    items = json.load(open(a.design, encoding="utf-8"))
    if len(items) > 25:
        print(f"注意: {len(items)}枚。1本あたり25枚以内を勧めます")
    for d in items:
        name = f"{d['slide']}_{d['screen']}"
        if a.only and a.only != name:
            continue
        for attempt in range(3):
            try:
                png = generate(d["prompt"], key, model)
                path = os.path.join(a.outdir, f"s{name}.png")
                open(path, "wb").write(png)
                print(f"{path}  {len(png) // 1024}KB")
                break
            except Exception as e:  # 回数制限などは少し置いてやり直す
                print(f"s{name}: {e}  やり直し {attempt + 1}/3")
                time.sleep(3)


if __name__ == "__main__":
    main()
