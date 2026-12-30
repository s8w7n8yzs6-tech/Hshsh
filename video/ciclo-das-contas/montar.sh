#!/usr/bin/env bash
# Refaz o vídeo do zero em ./build (Node 22, Python 3.13, ffmpeg e Playwright/Chromium instalados).
# O render usa 4 processos de Chromium (WebGL por CPU) e leva cerca de 1 hora numa máquina de 4 núcleos.
set -euo pipefail
cd "$(dirname "$0")"; SRC=$PWD; mkdir -p build/{tts,fonts,v}; cd build
[ -d venv ] || { python3 -m venv venv; venv/bin/pip -q install "sherpa-onnx<1.13" numpy scipy pillow; }
for f in Poppins-ExtraBold Poppins-Black Poppins-SemiBold; do [ -f fonts/$f.ttf ] || curl -sfL -o fonts/$f.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/$f.ttf; done
B=https://github.com/k2-fsa/sherpa-onnx/releases/download
cp "$SRC"/audio/*.py tts/; cp "$SRC"/{audio,ass}.py .; cp "$SRC"/cena3d/* v/
cd tts
[ -d dl_kokoro ] || { mkdir dl_kokoro; curl -sfL $B/tts-models/kokoro-multi-lang-v1_0.tar.bz2 | tar xj -C dl_kokoro; }
[ -d asr ] || { mkdir asr; curl -sfL $B/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8.tar.bz2 | tar xj -C asr; }
python3 script.py; for i in 0 1 2 3; do ../venv/bin/python narr.py $i 4 & done; wait   # narração
../venv/bin/python align.py; ../venv/bin/python ../audio.py; cd ..                      # tempo por palavra + trilha e efeitos
venv/bin/python ass.py                                                                  # etiquetas, legenda e aviso
(cd v; [ -d node_modules/three ] || { npm init -y >/dev/null; npm i three@0.188.0; }; node farm.js 864 6 ../final)
bash "$SRC"/finalizar.sh "$PWD" "$SRC/o-ciclo-das-contas.mp4"
