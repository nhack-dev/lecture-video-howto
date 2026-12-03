# 手順2：声と字幕の時刻を作る（edge-tts）

narration.json の各スライドを edge-tts で声にし、字幕の出る時刻（align.json）を作ります。
edge-tts は無料・鍵なしで使えます。

## 済みの形
- `remotion/public/audio/slide_N.mp3` が全スライド分あり、どれも10KB以上
- `remotion/public/audio/slide_N_align.json` の `subtitles` が1件以上・`duration` が入っている

## 動かす

```bash
python3 -m venv .venv && .venv/bin/pip install edge-tts   # 初回だけ
.venv/bin/python scripts/tts.py work/narration.json remotion/public/audio
```

声を変える時は `--voice`（例 `ja-JP-KeitaNeural`）。速さは `--rate +10%` など。
シリーズの中では声と速さを固定してください。

## 中でしていること
1. `edge-tts --voice ja-JP-NanamiNeural --text "<文>" --write-media slide_N.mp3 --write-subtitles slide_N.srt`
2. 字幕ファイル（SRT か VTT）の時刻を秒に直す
3. 字幕は文の終わり（。！？）で必ず切る。1文が1行に収まらない長さ（既定28字）の時だけ、読点「、」の所で分ける。時間は字数で割り振る（語の途中では切らない）
4. 長さは ffprobe で測る

## align.json の形

```json
{
  "text": "全文",
  "duration": 21.34,
  "subtitles": [
    {"text": "こんにちは。", "start": 0.10, "end": 0.95}
  ]
}
```

## 確かめ
- 全部の mp3 を1回は聞く。読み間違いがあれば、手順1の `say` を直してそのスライドだけ作り直す
- `say` を使った時、字幕は `text` のまま・時刻は `say` の声に合わせて字数で割り振られる

次 → [03-slides.md](03-slides.md)
