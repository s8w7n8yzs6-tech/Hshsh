"""python legendas.py <pasta_narracao> <saida.srt>: legendas sincronizadas (até ~42 caracteres por linha)"""
import sys, json, textwrap
from linha_tempo import INICIO
fmt = lambda t: '%02d:%02d:%02d,%03d' % (t//3600, t//60 % 60, t % 60, round(t % 1*1000) % 1000)
TROCA = {'trêiders': 'traders', 'Fórex': 'Forex', 'às dez da manhã e às vinte e uma horas': 'às 10 da manhã e às 21 horas'}
out, k = [], 0
for c, t0 in INICIO.items():
    for a, b, tx in json.load(open(f'{sys.argv[1]}/n{c}.json')):
        for x, y in TROCA.items(): tx = tx.replace(x, y)
        L = textwrap.wrap(tx, 42); B = ['\n'.join(L[i:i+2]) for i in range(0, len(L), 2)]; tot = sum(map(len, B)); t = t0+a
        for q in B:
            d = (b-a)*len(q)/tot; k += 1; out.append(f'{k}\n{fmt(t)} --> {fmt(t+d-.03)}\n{q}\n'); t += d
open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join(out)); print(k, 'legendas')
