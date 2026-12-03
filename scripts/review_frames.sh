#!/usr/bin/env bash
# 書き出した動画から1秒ごとのコマと一覧の1枚を切り出す
# 使い方: bash scripts/review_frames.sh remotion/out/lecture.mp4 work/review
set -euo pipefail
IN="$1"; OUT="${2:-work/review}"
mkdir -p "$OUT"
ffmpeg -loglevel error -y -i "$IN" -vf "fps=1,scale=960:-1" "$OUT/f_%04d.jpg"
N=$(ls "$OUT"/f_*.jpg | wc -l | tr -d ' ')
COLS=6; ROWS=$(( (N + COLS - 1) / COLS ))
ffmpeg -loglevel error -y -i "$IN" -vf "fps=1,scale=320:-1,tile=${COLS}x${ROWS}" -frames:v 1 "$OUT/sheet.jpg"
DUR=$(ffprobe -v quiet -show_entries format=duration -of csv=p=0 "$IN")
echo "コマ ${N}枚 → $OUT/f_*.jpg ／ 一覧 → $OUT/sheet.jpg ／ 長さ ${DUR}秒"
