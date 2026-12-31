#!/usr/bin/env bash
# Renderiza em 4 processos, gera o áudio e junta tudo em $1 (padrão: fimathe.mp4)
set -euo pipefail
OUT=$(realpath -m "${1:-fimathe.mp4}"); cd "$(dirname "$0")"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
pids=()
for i in 0 1 2 3; do python3 render.py part $((i*240)) $((i*240+240)) "$TMP/$i.mkv" & pids+=($!); echo "file '$TMP/$i.mkv'" >> "$TMP/l.txt"; done
python3 audio.py "$TMP/a.wav"
for p in "${pids[@]}"; do wait "$p"; done
ffmpeg -v error -y -f concat -safe 0 -i "$TMP/l.txt" -i "$TMP/a.wav" -c:v libx264 -preset slow -crf 17 -profile:v high \
  -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -r 30 -c:a aac -b:a 256k -ar 48000 -t 32 -movflags +faststart "$OUT"
