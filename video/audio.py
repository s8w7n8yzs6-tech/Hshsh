"""Trilha original estilo phonk (150 BPM) + efeitos, sintetizados do zero e
sincronizados com timeline.py.   python audio.py saida.wav"""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

from timeline import *

SR = 48000
N = int(SR * DUR)
rng = np.random.default_rng(5)
S16 = BEAT / 4


def tt(d):
    return np.arange(int(d * SR)) / SR


def filt(x, kind, f, order=2):
    return sosfilt(butter(order, f, kind, fs=SR, output="sos"), x)


def midi(n):
    return 440 * 2 ** ((n - 69) / 12)


def new():
    return np.zeros((N + SR * 4, 2))


def add(bus, x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0:
        x, i = x[-i:], 0
    x = x[: len(bus) - i]
    bus[i:i + len(x), 0] += x * g * np.cos((pan + 1) * np.pi / 4) * 1.414
    bus[i:i + len(x), 1] += x * g * np.sin((pan + 1) * np.pi / 4) * 1.414


def sweep(f, d):  # fase integrada de uma frequência variável
    return 2 * np.pi * np.cumsum(f) / SR


# ---------- instrumentos ----------
def kick():
    t = tt(.32)
    x = np.sin(sweep(46 + 190 * np.exp(-t * 38), .32)) * np.exp(-t * 9)
    x += .5 * filt(rng.normal(0, 1, len(t)), "high", 2500) * np.exp(-t * 260)
    return np.tanh(x * 2.6)


def clap():
    t = tt(.28)
    n = filt(rng.normal(0, 1, len(t)), "band", [900, 5200])
    e = sum(np.where(t >= o, np.exp(-(t - o) * 130), 0) for o in (0, .011, .022)) + .6 * np.where(t >= .03, np.exp(-(t - .03) * 20), 0)
    return np.tanh(n * e * 1.8)


def hat(d=.05):
    t = tt(d + .03)
    return filt(rng.normal(0, 1, len(t)), "high", 7800) * np.exp(-t / d * 3.2)


def snare():
    t = tt(.16)
    return np.tanh((filt(rng.normal(0, 1, len(t)), "band", [1200, 8000]) * 1.2 + np.sin(2 * np.pi * 190 * t) * .7) * np.exp(-t * 26))


def cowbell(n, d=.22):
    t, f = tt(d), midi(n)
    x = np.sign(np.sin(2 * np.pi * f * t)) + np.sign(np.sin(2 * np.pi * f * 1.483 * t)) * .75
    x = filt(x, "band", [f * .8, min(f * 5, 14000)])
    return np.tanh(x * 1.5) * (.75 * np.exp(-t * 26) + .4 * np.exp(-t * 8)) * np.minimum(1, (d - t) * 90)


def bass(n0, n1, d):
    t = tt(d)
    f = midi(n0) + (midi(n1) - midi(n0)) * np.clip((t - d * .55) / .09, 0, 1)
    ph = sweep(f, d)
    x = np.tanh((np.sin(ph) + .22 * np.sin(2 * ph)) * 3.4)
    return x * np.minimum(1, t * 250) * np.minimum(1, (d - t) * 45) * (.7 + .3 * np.exp(-t * 5))


def pad(notes, d):
    t = tt(d)
    x = sum(((t * midi(n) * k + rng.random()) % 1) * 2 - 1 for n in notes for k in (.996, 1, 1.005))
    return filt(x, "low", 900) * np.minimum(1, t * 3) * np.minimum(1, (d - t) * 6) / len(notes)


# ---------- efeitos ----------
def whoosh(d, up=True):
    d = max(.32, d) + .12
    t = tt(d)
    n = rng.normal(0, 1, len(t))
    k = t / d
    lo, mid, hi = filt(n, "band", [250, 900]), filt(n, "band", [900, 2800]), filt(n, "band", [2800, 9000])
    if not up:
        k = 1 - k
    w = lo * np.clip(1 - k * 1.6, 0, 1) + mid * np.exp(-((k - .5) / .25) ** 2) + hi * np.clip(k * 1.5 - .5, 0, 1) * .8
    return w * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5 * .55


def pop():
    t = tt(.09)
    return np.sin(sweep(420 + 900 * np.exp(-t * 70), .09)) * np.exp(-t * 55) + .35 * filt(rng.normal(0, 1, len(t)), "high", 3000) * np.exp(-t * 420)


def key():
    t = tt(.018)
    return filt(rng.normal(0, 1, len(t)), "band", [2200, 7000]) * np.exp(-t * 330)


def tick(up):
    t = tt(.03)
    return np.sin(2 * np.pi * (1500 if up else 1050) * t) * np.exp(-t * 170)


def beep(f=1180, d=.11):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t * 300) * np.minimum(1, (d - t) * 120)


def boom(d=1.3):
    t = tt(d)
    return np.tanh(np.sin(sweep(34 + 70 * np.exp(-t * 7), d)) * np.exp(-t * 3) * 2) + .25 * filt(rng.normal(0, 1, len(t)), "low", 1500) * np.exp(-t * 9)


def riser(d):
    t = tt(d)
    k = t / d
    n = filt(rng.normal(0, 1, len(t)), "high", 1800) * k ** 2.4 * .6
    return n + np.sin(sweep(180 * 2 ** (k * 2.6), d)) * k ** 2 * .22


def cash():
    """Caixa registradora: tranco da gaveta + dois sinos."""
    t = tt(1.7)
    x = np.zeros_like(t)
    for o, g in ((0, .9), (.05, .6), (.10, 1.0)):
        i = int(o * SR)
        e = np.exp(-t[: len(t) - i] * 75)
        x[i:] += g * filt(rng.normal(0, 1, len(e)), "band", [1400, 7500]) * e
    for o, f0, g in ((.12, 2093, 1.0), (.21, 2637, .9)):
        i = int(o * SR)
        u = t[: len(t) - i]
        for r, a, dc in ((1, 1, 4), (2.01, .5, 6), (2.76, .4, 8), (5.4, .2, 14)):
            x[i:] += g * a * .5 * np.sin(2 * np.pi * f0 * r * u) * np.exp(-u * dc)
    return x


# ---------- música (fá# menor, melodia original) ----------
drums, low, mel, fxb = new(), new(), new(), new()
K, C, SN = kick(), clap(), snare()
ROOT = [30, 30, 26, 28]  # F# F# D E, um por compasso
LEAD = [  # (passo de 1/16, nota) — 2 compassos
    [(0, 78), (3, 78), (6, 81), (8, 80), (11, 78), (14, 73)],
    [(0, 76), (3, 76), (6, 78), (8, 73), (10, 71), (12, 73), (14, 76)],
    [(0, 74), (3, 74), (6, 78), (8, 76), (11, 74), (14, 73)],
    [(0, 71), (2, 73), (4, 76), (7, 80), (10, 78), (12, 76), (14, 75)],
]
BAR = BEAT * 4
add(mel, pad([54, 57, 61], 3.3), 0, .16)
add(fxb, riser(3.2), 0, .30)
for j, (s, n) in enumerate(LEAD[0] + [(16 + s, n) for s, n in LEAD[1]]):  # intro: sino distante
    add(mel, filt(cowbell(n), "low", 1100), s * S16, .22, .3 * (-1) ** j)

kicks = []
for b in range(2, 20):
    t0 = b * BAR
    tense = 14.0 <= t0 + 1e-6 < 16.0          # "ainda não é entrada": bateria sai
    end = t0 >= 30.0 - 1e-6
    build = abs(t0 - 20.8) < .01 or abs(t0 - 28.8) < .01
    root = ROOT[b % 4]
    for s in range(16):
        t = t0 + s * S16
        if t >= 30.0 - 1e-6:
            break
        hush = 14.0 <= t < 16.0 - 1e-6
        if s in (0, 4, 8, 12) and not hush and not (21.6 <= t < 22.4 - 1e-6):
            kicks.append(t)
            add(drums, K, t, .95)
        if s in (7, 10) and not hush and not build:
            kicks.append(t)
            add(drums, K, t, .6)
        if s in (4, 12) and not hush:
            add(drums, C, t, .55)
        g = (.20, .09, .15, .09)[s % 4]
        add(drums, hat(.10 if s % 4 == 2 else .04), t, g * (.6 if hush else 1), .25 * (-1) ** s)
        if (s >= 14 and b % 2) or (hush and t > 15.2):  # rufos de chimbal
            add(drums, hat(.03), t + S16 / 2, .12, -.3)
    # 808 com slides
    for s, d, slide in ((0, 5, 0), (6, 3.5, 0), (10, 5.5, 5 if b % 2 else -2)):
        t = t0 + s * S16
        if t < 30.0 - 1e-6 and not (14.0 <= t < 16.0) and not (21.6 <= t < 22.4 - 1e-6):
            add(low, bass(root + 0, root + slide, min(d * S16, max(.1, 30.0 - t))), t, .50)
    for s, n in LEAD[b % 4]:
        t = t0 + s * S16
        if t < 30.0 - 1e-6:
            x = cowbell(n)
            if 14.0 <= t < 16.0:
                x = filt(x, "low", 900)
            oct_ = t >= 22.4 - 1e-6
            add(mel, x, t, .30, .12)
            if oct_:
                add(mel, cowbell(n - 12), t, .20, -.25)
    add(mel, pad([root + 24, root + 31, root + 36], min(BAR, max(.2, 30.2 - t0))) if t0 < 30 else np.zeros(10), t0, .10)
# rufo de caixa antes da entrada e antes do take
for a, b in ((21.6, 22.4), (29.2, 30.0), (15.2, 16.0)):
    n = 16
    for i in range(n):
        add(drums, SN, a + (b - a) * i / n, .10 + .28 * i / n)
add(fxb, riser(1.6), 20.8, .34)
add(fxb, riser(1.2), 14.8, .26)
add(fxb, riser(1.6), 28.4, .30)
# final: acorde + 808 longo sustentando o quadro parado
add(mel, pad([54, 61, 66, 69], 2.0), 30.0, .22)
add(low, bass(30, 30, 1.9) * np.exp(-tt(1.9) * 1.3), 30.0, .6)
for j, n in enumerate((78, 81, 85, 90)):
    add(mel, cowbell(n, .5), 30.0 + j * S16 * 2, .22, .3 * (-1) ** j)

# ---------- efeitos sincronizados ----------
for name, (a, b) in STROKES.items():
    add(fxb, whoosh(b - a), a - .04, .62 if name != "streak" else .8, .25 if name.startswith("br") else -.1)
for a in (8.0, 8.55, 8.95, 9.35, 16.0, 16.5, 16.9, 17.2):  # um sopro curto por lado da caixa
    add(fxb, whoosh(.2), a, .52, .2)
for s, t, d in TYPE.values():
    add(fxb, pop(), t, .62)
    for i, c in enumerate(s):
        if c != " ":
            add(fxb, key(), t + d * i / len(s), .30, .2)
for i, (*_, t0, t1) in enumerate(CANDLES):  # ticks do preço e fechamento
    n = max(3, int((t1 - t0) / .1))
    for j in range(1, n):
        add(fxb, tick(rng.random() > .4), t0 + (t1 - t0) * j / n, .045, .3)
    add(fxb, pop(), t1, .42)
for d, g in ((0, .22), (.2, .22), (.8, .16)):  # alarme suave: rompeu o CA
    add(fxb, beep(), T_CROSS + d, g)
for d in (0, .14):  # X vermelho
    add(fxb, np.tanh(beep(196, .12) * 2.5), T_X + d, .20)
for t, g in ((3.2, .55), (8.0, .45), (12.8, .35), (16.0, .55), (22.4, .75), (25.5, .4), (28.0, .45), (30.0, .75)):
    add(fxb, boom(), t, g)
add(fxb, pop(), T_MARK, .6)
add(fxb, cash(), T_TAKE, .62)

# ---------- mixagem ----------
duck = np.ones(len(low))
for k in kicks:
    i = int(k * SR)
    e = 1 - .62 * np.exp(-tt(.3) * 13)
    duck[i:i + len(e)] = np.minimum(duck[i:i + len(e)], e)
verb = mel * .8 + fxb * .5
wet = np.zeros_like(verb)
for d, g in ((.031, .4), (.047, .34), (.2, .30), (.3, .16), (.4, .12)):
    i = int(d * SR)
    wet[i:] += verb[:-i, ::(-1 if d in (.047, .3) else 1)] * g
for c in (0, 1):
    wet[:, c] = filt(filt(wet[:, c], "low", 5200), "high", 300)
    mel[:, c] = filt(mel[:, c], "high", 180)
music = drums * .62 + (low * .50 + mel * 1.25 + wet * .6) * duck[:, None]
# a música abre espaço para os efeitos que ensinam: alarme, X, entrada e caixa registradora
for t, d, g in ((12.75, 1.1, .35), (15.0, .4, .3), (22.4, .3, .15), (30.0, 1.3, .35)):
    i, e = int(t * SR), np.ones(int(d * SR))
    r = int(.05 * SR)
    e[:r], e[-r * 3:] = np.linspace(0, 1, r), np.linspace(1, 0, r * 3)
    music[i:i + len(e)] *= (1 - g * e)[:, None]
sfx = fxb * 1.35
m = (music + sfx)[:N]
if len(sys.argv) > 2:  # diagnóstico: quanto cada efeito aparece sobre a música (1–8 kHz)
    bp = lambda x: filt(x[:N].mean(1), "band", [1000, 8000])
    A, B = bp(music), bp(sfx)
    for n, t, d in (("whoosh CA", 8.0, .5), ("alarme", 12.8, .12), ("X", 15.05, .12), ("whoosh C1", 16.0, .5), ("whoosh entrada", 22.4, .4),
                    ("pop ENTRADA", 22.95, .05), ("whoosh stop", 24.3, .5), ("whoosh alvo", 26.6, .4), ("caixa", 30.0, .5)):
        p, q = (np.sqrt((z[int(t * SR):int((t + d) * SR)] ** 2).mean()) for z in (A, B))
        print(f"{n:15s} {20 * np.log10(q / p):+.1f} dB")
m[:, 0], m[:, 1] = filt(m[:, 0], "high", 28), filt(m[:, 1], "high", 28)
m = np.tanh(m * .85)
fo = np.ones(N)
k = int(.35 * SR)
fo[-k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 1.2
m *= fo[:, None]
m *= .63 / np.abs(m).max()
wavfile.write(sys.argv[1], SR, (m * 32767).astype(np.int16))
