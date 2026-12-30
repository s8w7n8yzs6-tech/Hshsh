#!/usr/bin/env bash
# montar.sh <narracao.mp3> : refaz o vídeo em ./build com essa narração (mesmo texto de audio/script.py).
# Precisa de Node 22, Python 3.13, ffmpeg e Playwright/Chromium. O render usa 4 processos e leva cerca de 50 min em 4 núcleos.
set -euo pipefail
VOZ=$(realpath "$1"); cd "$(dirname "$0")"; SRC=$PWD; mkdir -p build/{tts,fonts,v,el}; cd build
[ -d venv ] || { python3 -m venv venv; venv/bin/pip -q install "sherpa-onnx<1.13" numpy scipy pillow; }
for f in Poppins-ExtraBold Poppins-Black Poppins-SemiBold; do [ -f fonts/$f.ttf ] || curl -sfL -o fonts/$f.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/$f.ttf; done
cp "$SRC"/audio/*.py tts/; cp "$SRC"/{audio,ass}.py .; cp "$SRC"/cena3d/* v/; cp "$SRC"/audio/timeline-original.json el/tl_velho.json; cp "$SRC"/audio/mapa.py el/
ffmpeg -v error -y -i "$VOZ" -ac 1 -ar 16000 el/v16.wav; ffmpeg -v error -y -i "$VOZ" -ac 1 -ar 48000 el/v48.wav
cd tts
[ -d asr ] || { mkdir asr; curl -sfL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8.tar.bz2 | tar xj -C asr; }
../venv/bin/python transcrever.py; cd ..            # tempo de cada palavra
venv/bin/python el/mapa.py; cp el/mapa.json v/      # liga o tempo das cenas ao da narração
(cd tts; ../venv/bin/python ../audio.py)            # voz + trilha + efeitos
venv/bin/python ass.py                              # etiquetas, legenda e aviso
(cd v; [ -d node_modules/three ] || { npm init -y >/dev/null; npm i three@0.188.0; }; rm -f ../final/c_*.mkv; node farm.js 864 6 ../final)
bash "$SRC"/finalizar.sh "$PWD" "$SRC/build/o-ciclo-das-contas.mp4"
