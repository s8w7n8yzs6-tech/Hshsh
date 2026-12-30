#!/bin/bash
# fila.sh <pasta_quadros> <env.json> [processos]: renderiza os 23 planos em 4K; pode ser interrompido e repetido (retoma de onde parou)
cd "$(dirname "$0")"; export PY=${PY:-python3} Q=$1 ENVJ=$2; mkdir -p "$Q"
printf '%s\n' p6b p6c p5c p2a p1a p5a p6a p3d p4d p2d p4a p2b p2c p3a p4b p4c p5b p3e p3f p1b p1c p3b p3c |
  xargs -P${3:-4} -I{} bash -c '$PY render.py {} "$Q" --amostras 2 --larg 2160 --threads 1 --env "$ENVJ" 2>&1 | grep -E "^OK|Error" >> "$Q/fila.log"'
