#!/usr/bin/env bash
# finalizar.sh <pasta build> <saida.mp4> : junta os blocos, aplica artes e áudio
set -euo pipefail
OUT=$(realpath -m "$2"); cd "$1"
# início/fim da cena 13 (onde entra o degradê) e duração total, no tempo da narração em uso
read -r A B FIM < <(python3 -c "import json;M=json.load(open('el/mapa.json'));c=M['cenas'];r=lambda i:round(c[i][1]*30)/30;print(f'{r(12)-.01:.3f} {r(13)-.02:.3f} {M[\"fim\"]:.4f}')")
ls final/c_?????.mkv | sort | sed "s#^#file '$PWD/#;s#\$#'#" > lista.txt
ffmpeg -v error -y -f concat -safe 0 -i lista.txt -loop 1 -framerate 30 -i fade.png -i mix.wav -filter_complex \
"[0:v]settb=1/30,setpts=N,scale=1080:1920:flags=lanczos:in_color_matrix=bt601:out_color_matrix=bt709:in_range=tv:out_range=tv,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709,unsharp=5:5:0.35[a];[a][1:v]overlay=0:0:shortest=1:enable='between(t,$A,$B)'[b];[b]ass=ov.ass:fontsdir=fonts,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709,format=yuv420p[v];[2:a]loudnorm=I=-14:TP=-2.5:LRA=11,aresample=48000[au]" \
-map "[v]" -map "[au]" -r 30 -c:v libx264 -preset medium -crf 20 -profile:v high -c:a aac -b:a 192k -movflags +faststart -t $FIM "$OUT"
