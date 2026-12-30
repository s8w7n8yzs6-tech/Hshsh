"""python labial.py <pasta_narracao> <env.json>: abertura da boca por quadro (24 fps)"""
import sys, json, numpy as np, soundfile as sf
from linha_tempo import *
N = int(DUR*24); env = np.zeros(N)
for c, t0 in INICIO.items():
    a, sr = sf.read(f'{sys.argv[1]}/n{c}.wav'); h = sr/24; r = np.array([np.sqrt((a[int(i*h):int((i+1)*h)]**2).mean()+1e-9) for i in range(int(len(a)/h))])
    r = np.clip(r/np.percentile(r, 92), 0, 1)**.8; r[r < .16] = 0; i0 = round(t0*24); env[i0:i0+len(r)] = r[:N-i0]
json.dump([round(float(x), 3) for x in env], open(sys.argv[2], 'w')); print('fala ativa em', int((env > 0).sum()), 'quadros')
