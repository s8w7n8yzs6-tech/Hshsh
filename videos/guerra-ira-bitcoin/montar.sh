#!/bin/bash
# bash montar.sh <pasta de trabalho com mix.wav> <saida.mp4>
set -e; W=$1; for i in 0 1 2 3; do node render.js $i 4 $W/p$i.mp4 & done; wait
for i in 0 1 2 3; do echo "file '$W/p$i.mp4'"; done > $W/l.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/l.txt -i $W/mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart $2
