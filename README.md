# 講義動画の作り方（AI がそのまま動かせる手順書）

テーマを1つ渡すと、**台本 → 音声 → スライド → 合成 → 目視確認** の5手順で、
字幕つきの講義動画（mp4）ができあがります。
人が読んでも、コーディング用の AI エージェントに読ませても、同じ順で動かせるように書いてあります。

## AI への頼み方（これだけ貼れば動きます）

```
このリポジトリの README.md と docs/ の 01〜05 を順に読み、
テーマ「AIで議事録を作る」で講義動画を1本作ってください。
各手順の「済みの形」を満たしてから次へ進み、最後に 05 の確かめを全部通してください。
```

## できあがる物

- `remotion/out/lecture.mp4` … 1920x1080・30fps・字幕は下に1行・声は日本語の女性（edge-tts の ja-JP-NanamiNeural）
- 途中の物：`work/narration.json`（台本）／`remotion/public/audio/`（声と字幕の時刻）／`remotion/public/slides/`（スライド画像）／`remotion/src/timeline.json`（合成の設計図）

## 5つの手順

| # | 手順 | 読む紙 | 出る物 |
|---|---|---|---|
| 1 | 台本を書く | [docs/01-script.md](docs/01-script.md) | `work/narration.json` |
| 2 | 声と字幕の時刻を作る（edge-tts） | [docs/02-tts.md](docs/02-tts.md) | `slide_N.mp3`・`slide_N_align.json` |
| 3 | スライドを用意する | [docs/03-slides.md](docs/03-slides.md) | `slides/sN_M.png`（無くても文字カードで動く） |
| 4 | Remotion で合成して書き出す | [docs/04-compose.md](docs/04-compose.md) | `remotion/out/lecture.mp4` |
| 5 | 目で見て確かめる | [docs/05-review.md](docs/05-review.md) | 確かめのコマ画像・合否 |

手順2と3は互いに待たずに並行で進めてかまいません。
5で落ちたら、字幕のずれ→4へ、スライドの中身→3へ、台本→1へ戻ります。

## 最短で通す（例の台本で試す）

```bash
# 0. 道具（初回だけ）
python3 -m venv .venv && .venv/bin/pip install edge-tts
(cd remotion && npm install)

# 1. 台本（例をそのまま使う）
mkdir -p work && cp examples/narration.json work/narration.json

# 2. 声と字幕の時刻
.venv/bin/python scripts/tts.py work/narration.json remotion/public/audio

# 3. スライド（画像を作らない場合は飛ばしてよい＝文字カードになる）

# 4. 合成の設計図 → 書き出し
python3 scripts/build_timeline.py work/narration.json remotion
(cd remotion && npx remotion render src/index.ts Lecture out/lecture.mp4 --codec h264)

# 5. 確かめのコマを切り出す
bash scripts/review_frames.sh remotion/out/lecture.mp4 work/review
```

## 要る物

- Python 3.10 以上・Node.js 18 以上・ffmpeg（ffprobe も）
- スライドを画像生成 AI で作る時だけ、その API の鍵（環境変数 `GEMINI_API_KEY`）。鍵はファイルに書かず、環境変数で渡します

## 守ると仕上がりが良くなる決まり（作ってきて分かった事）

- **わかりやすく、動きで解説する**のがゴール。1つの画面が長く止まらないよう、1スライドを2〜4枚の画面に分けて、話に合わせて切り替える
- 白か淡い色の背景・落ち着いた配色で統一する。揺れ・衝撃・派手な効果は入れない
- 字幕は**全文**（要約しない）・**下に1行**・声と同じ時刻で出す。スライドの字と重ねない
- 声・デザインはシリーズで固定する（1本ごとに変えると一貫性がなくなる）
- 「次回は〜」の予告は入れない（あとで並べ替えることがあるため）
- 途中の版は人に見せず、05 の確かめを通った完成品だけを1回渡す

## フォルダ

```
README.md            この紙
docs/01〜05          手順ごとの紙
scripts/tts.py       台本 → 声（mp3）＋字幕の時刻（align.json）
scripts/gen_slides.py スライド画像を画像生成 API で作る（任意）
scripts/build_timeline.py 声・字幕・スライドを1枚の設計図（timeline.json）にまとめる
scripts/review_frames.sh  書き出した動画から確かめ用のコマを切り出す
examples/narration.json   例の台本（テーマ「AIで議事録を作る」）
remotion/            合成の型（Remotion のプロジェクト）
```

## 使っている道具の公式

- edge-tts … https://github.com/rany2/edge-tts
- Remotion … https://www.remotion.dev/docs/
- ffmpeg … https://ffmpeg.org/documentation.html
