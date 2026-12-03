# 手順4：Remotion で合成して書き出す

声・字幕・スライドを1本の mp4 にします。

## 済みの形
- 書き出しの終わりの数字が0（エラーなし）
- `remotion/out/lecture.mp4` があり、長さが全部の声の合計とほぼ同じ（差0.5秒以内）

## 動かす

```bash
(cd remotion && npm install)                                  # 初回だけ
python3 scripts/build_timeline.py work/narration.json remotion  # 設計図 remotion/src/timeline.json を作る
(cd remotion && npx remotion render src/index.ts Lecture out/lecture.mp4 --codec h264)
```

見ながら直す時は `(cd remotion && npx remotion studio src/index.ts)` でブラウザに出ます。

## 型の中身（remotion/src）
- `index.ts` … 入口
- `Root.tsx` … `timeline.json` の合計の長さから `durationInFrames` を決める（fps 30・1920x1080）
- `LectureVideo.tsx` … スライドごとに `<Sequence>` を並べ、声を `<Audio>`、画面を `<Img>`（無ければ文字カード）、字幕を下に1行で出す

## 字幕の決まり（大事）
- 全文（要約しない）・1行（2行にしない）・声と同じ時刻（フレーム単位）
- 一番下に固定し、スライドの字と重ねない
- 画面の切り替えは8フレームでふわっと出す。字幕の出入りも短いフェード

## 仕上げ（任意）
- 音量をそろえる：`ffmpeg -i out/lecture.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:v copy out/lecture-14lufs.mp4`
- 少し速くする（1.2倍がちょうど良いと言われた例あり。声の高さは変わらない）：
  `ffmpeg -i out/lecture.mp4 -filter_complex "[0:v]setpts=PTS/1.2[v];[0:a]atempo=1.2[a]" -map "[v]" -map "[a]" out/lecture-x1.2.mp4`
- 人に渡すのは仕上げた1本だけ。等速の元は控えに残す

## つまずき
- 部品の中で定義した部品を `<X />` で描くと、描き直しのたびに作り直されて動画が頭に戻ることがある。部品はファイルの外側（トップレベル）で定義する
- style を長い1行に書くと esbuild が落ちることがある。改行して書く
- 画像が真っ白：`staticFile()` に渡すパスが `public/` からの相対（例 `slides/s1_1.png`）になっているか見る

次 → [05-review.md](05-review.md)
