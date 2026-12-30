#!/bin/bash
# montar.sh <quadros> <mix.wav> <saida.mp4>: pós em 4K em 4 processos + concatenação + áudio em -14 LUFS
set -e; cd "$(dirname "$0")"; PY=${PY:-python3}; T=$(mktemp -d)
for i in 0 1 2 3; do $PY pos.py "$1" $T/p$i.mp4 $((i*450)) $((i*450+450)) & P="$P $!"; echo "file '$T/p$i.mp4'" >> $T/l.txt; done
for p in $P; do wait $p; done
ffmpeg -y -loglevel error -f concat -safe 0 -i $T/l.txt -i "$2" -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.2:LRA=9 -ar 48000 -c:a aac -b:a 256k -t 75 -movflags +faststart "$3"; rm -r $T
