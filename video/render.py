"""Renderiza o vídeo quadro a quadro (skia + opencv).

  python render.py still 13.4 out.png     # um quadro
  python render.py check                  # checa sobreposição de textos/velas
  python render.py part 0 240 a.mp4       # intervalo de quadros
"""
import math
import os
import random
import subprocess
import sys
from multiprocessing import Pool

import cv2
import numpy as np
import skia

from timeline import *

cv2.setNumThreads(1)
HERE = os.path.dirname(os.path.abspath(__file__))
GS = 3  # brilho e sombra são calculados em 1/3 da resolução

TEAL, RED = (24, 206, 164), (250, 36, 52)
PURPLE, ORANGE, ALARM = (176, 96, 255), (255, 140, 48), (255, 184, 46)
CYAN, GREEN, TGT = (40, 226, 255), (44, 230, 120), (46, 255, 196)
WHITE, STOPC = (255, 255, 255), (255, 48, 60)


# ---------- utilidades ----------
def clamp(v, a=0.0, b=1.0):
    return a if v < a else b if v > b else v


def prog(t, a, b):
    return clamp((t - a) / (b - a))


def io(p):  # ease-in-out
    return p * p * p * (p * (p * 6 - 15) + 10)


def eo(p):  # ease-out
    return 1 - (1 - p) ** 3


def back(p):  # ease-out com leve passada do ponto
    p -= 1
    return 1 + 2.7 * p ** 3 + 1.7 * p ** 2


def fade(t, a0, a1, b0=99, b1=100):
    return prog(t, a0, a1) * (1 - prog(t, b0, b1))


def flash(t, t0, d=0.5):
    return 0.0 if t < t0 else math.exp(-(t - t0) / d * 3)


def Y(level):
    return -level * U


def col(c, a=1.0):
    return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(255 * clamp(a)))


def mix(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


# ---------- câmera ----------
CAM = [  # t, x, nível, zoom — enquadrado para nunca cortar um rótulo ao meio
    (0.0, 330, 1.20, 1.42), (3.2, 316, 0.92, 1.84), (5.2, 324, 0.86, 1.90), (7.4, 338, 0.76, 1.92),
    (8.5, 326, 0.30, 2.55), (9.5, 330, 0.74, 2.45), (10.6, 244, 0.50, 2.32), (11.8, 252, 0.56, 2.16),
    (13.2, 312, 0.94, 1.86), (14.5, 344, 1.12, 1.58), (15.8, 342, 1.18, 1.61),
    (17.5, 306, 1.02, 1.62), (19.2, 304, 1.00, 1.54), (20.6, 500, 1.30, 1.66),
    (22.15, 560, 1.72, 2.12), (23.0, 486, 1.74, 1.88), (24.0, 484, 1.62, 1.82),
    (25.2, 508, 0.62, 1.12), (26.0, 510, 1.05, 1.06), (27.4, 512, 1.62, 0.99),
    (28.3, 598, 2.35, 1.29), (30.0, 598, 3.02, 1.33), (30.75, 512, 1.62, 1.00), (33.0, 512, 1.62, 1.00),
]
HITS = [3.2, 8.0, 12.8, 16.0, 22.4, 25.5, 28.0, 30.0]


def _build_cam():
    n = int(33 * 120)
    ts = np.arange(n) / 120
    out = np.zeros((n, 3))
    for i, t in enumerate(ts):
        for a, b in zip(CAM, CAM[1:]):
            if a[0] <= t <= b[0]:
                k = (t - a[0]) / (b[0] - a[0])
                k = 0.72 * (k * k * (3 - 2 * k)) + 0.28 * k  # nunca para de todo
                out[i] = [a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k,
                          math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * k]
                break
    s = 0.14 * 120  # suaviza a emenda entre os trechos
    r = int(s * 3)
    ker = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2)
    ker /= ker.sum()
    return np.stack([np.convolve(np.pad(out[:, j], r, mode="edge"), ker, "valid") for j in range(3)], 1)


CAMP = _build_cam()


def camera(t):
    f = min(t * 120, len(CAMP) - 2)
    i = int(f)
    x, l, z = CAMP[i] + (CAMP[i + 1] - CAMP[i]) * (f - i)
    d = 1 - prog(t, 30.0, 30.7)
    x += d * (5 * math.sin(t * 0.9) + 2.5 * math.sin(t * 2.1 + 1))
    l += d * (0.018 * math.sin(t * 1.1 + 2) + 0.008 * math.sin(t * 2.7))
    punch = sum(0.03 * (1 - math.exp(-(t - h) / 0.03)) * math.exp(-(t - h) / 0.16) for h in HITS if h <= t < h + 1)
    return x, Y(l), math.exp(z) * (1 + punch)


# ---------- texto como contorno (zoom suave, sem hinting) ----------
FACE = skia.Typeface.MakeFromFile(os.path.join(HERE, "fonts", "Anton-Regular.ttf"))
FONT = skia.Font(FACE, 100)
FONT.setHinting(skia.FontHinting.kNone)
FONT.setSubpixel(True)
CAP = 0.0
_glyph = {}


def glyph(c):
    if c not in _glyph:
        g = FACE.unicharToGlyph(ord(c))
        assert g, f"fonte sem o caractere {c!r}"
        _glyph[c] = (FONT.getPath(g) if c != " " else None, FONT.getWidths([g])[0])
    return _glyph[c]


CAP = -glyph("H")[0].getBounds().top() / 100  # altura das maiúsculas (em)


def layout(s, size, sp=0.035):
    xs, x = [], 0.0
    for c in s:
        xs.append(x)
        x += (glyph(c)[1] / 100 + sp) * size
    return xs, x - sp * size


class Frame:
    def __init__(self, t):
        self.t = t
        self.cxw, self.cyw, self.z = camera(t)
        self.base = np.zeros((H, W, 4), np.uint8)
        self.fx = np.zeros((H, W, 4), np.uint8)
        self.glow = np.zeros((H // GS, W // GS, 4), np.uint8)
        self.shad = np.zeros((H // GS, W // GS, 4), np.uint8)
        self.sb, self.sf, self.sg, self.ss = (
            skia.Surface(a, colorType=skia.kBGRA_8888_ColorType, alphaType=skia.kPremul_AlphaType) for a in (self.base, self.fx, self.glow, self.shad))
        self.boxes = []  # (nome, retângulo de mundo) para a checagem de sobreposição
        for s, k in ((self.sb, 1), (self.sf, 1), (self.sg, 1 / GS), (self.ss, 1 / GS)):
            c = s.getCanvas()
            c.scale(k, k)
            c.translate(W / 2, H / 2)
            c.scale(self.z, self.z)
            c.translate(-self.cxw, -self.cyw)
        self.b, self.f, self.g, self.s = (s.getCanvas() for s in (self.sb, self.sf, self.sg, self.ss))

    def lw(self, w):  # espessura quase constante na tela
        return w / self.z ** 0.55

    def stroke(self, cv, path, c, w, a=1.0, dash=None, round_=True):
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w, Color=col(c, a))
        if round_:
            p.setStrokeCap(skia.Paint.kRound_Cap)
            p.setStrokeJoin(skia.Paint.kRound_Join)
        if dash:
            p.setPathEffect(skia.DashPathEffect.Make(dash[0], dash[1]))
        cv.drawPath(path, p)

    def neon(self, path, c, w=5, a=1.0, dash=None, fx=False, glow=1.0, core=0.6):
        """Linha neon: brilho + corpo colorido + miolo claro."""
        if a <= 0.003 or path.isEmpty():
            return
        w = self.lw(w)
        cv = self.f if fx else self.b
        r = dash is None
        self.stroke(self.g, path, c, w * 1.9, min(1, a * glow), dash, r)
        self.stroke(cv, path, c, w, a, dash, r)
        self.stroke(cv, path, mix(c, WHITE, 0.75), w * 0.36, a * core, dash, r)

    def rect(self, x0, l0, x1, l1, c, a):
        if a <= 0 or x1 <= x0 or l1 <= l0:
            return
        r = skia.Rect.MakeLTRB(x0, Y(l1), x1, Y(l0))
        sh = skia.GradientShader.MakeLinear([(0, Y(l1)), (0, Y(l0))], [col(c, a * 1.15), col(c, a * 0.8)])
        self.b.drawRect(r, skia.Paint(AntiAlias=True, Shader=sh))

    # ---- texto ----
    def text(self, key, x, level, size, anchor="c", a=1.0, pill=None, color=WHITE, glow=None, t0=None):
        s, ts, d = TYPE[key] if key in TYPE else (key, t0, 0.12)
        t = self.t
        if a <= 0.003 or t < ts - 0.15:
            return
        xs, w = layout(s, size)
        x = {"c": x - w / 2, "l": x, "r": x - w}[anchor]
        y = Y(level) + CAP * size / 2  # linha de base
        top, bot = y - CAP * size, y
        n = len(s)
        if pill:
            k = back(prog(t, ts - 0.15, ts + 0.2))
            px, py = size * 0.5, size * 0.40
            mid, hw = x + w / 2, (w / 2 + px) * k
            acc = CYAN if pill == "cyan" else GREEN
            # espaço para o acento de Ã/É/Í
            up = size * 0.12 if any(ch in s for ch in "ÃÉÍ") else 0
            r = skia.Rect.MakeLTRB(mid - hw, top - py - up, mid + hw, bot + py)
            rr = skia.RRect.MakeRectXY(r, r.height() * 0.5, r.height() * 0.5)
            path = skia.Path()
            path.addRRect(rr)
            al = a * prog(t, ts - 0.15, ts)
            self.s.save()
            self.s.translate(0, size * 0.18)
            self.s.drawPath(path, skia.Paint(AntiAlias=True, Color=col((0, 0, 0), al * 0.95)))
            self.s.restore()
            self.f.drawPath(path, skia.Paint(AntiAlias=True, Color=col((7, 13, 27), al * 0.95)))
            pulse = 1 + 0.35 * math.sin((min(t, HOLD) - ts) * 5) * math.exp(-(t - ts) * 0.6) if t > ts else 1
            self.neon(path, acc, 4.2, al, fx=True, glow=pulse * (1.0 if pill == "cyan" else 1.3))
            if a > .3:
                self.boxes.append((key, (r.left(), r.top(), r.right(), r.bottom())))
        elif a > .3:
            up = size * 0.16 if any(ch in s for ch in "ÃÉÍ") else 0
            self.boxes.append((key, (x, top - up, x + w, bot)))
        for i, ch in enumerate(s):
            p0 = ts + d * i / n
            k = prog(t, p0, p0 + 0.16)
            if k <= 0 or ch == " ":
                continue
            g, gw = glyph(ch)
            sc = size / 100 * (1 + 0.55 * (1 - eo(k)))
            m = skia.Matrix()
            cxg = gw / 2
            m.setTranslate(x + xs[i] + cxg * size / 100, y - CAP * size / 2)
            m.preScale(sc, sc)
            m.preTranslate(-cxg, CAP * 50)
            path = skia.Path(g)
            path.transform(m)
            al = a * min(1, k * 2.5)
            self.s.save()
            self.s.translate(size * 0.03, size * 0.09)
            self.stroke(self.s, path, (0, 0, 0), size * 0.17, al * 0.85)
            self.s.restore()
            self.stroke(self.f, path, (4, 8, 18), size * 0.13, al)
            hot = 1 - prog(t, p0 + 0.05, p0 + 0.35)
            self.f.drawPath(path, skia.Paint(AntiAlias=True, Color=col(mix(color, CYAN, hot * 0.7), al)))
            gl = max(hot * 0.8, 0.0 if glow is None else 0.4)
            if gl > 0.01:
                self.g.drawPath(path, skia.Paint(AntiAlias=True, Color=col(glow or CYAN, al * gl)))

    # ---- seta curva ----
    def arrow(self, pts, c, k, a=1.0, w=5, head=17):
        if k <= 0 or a <= 0:
            return
        pos = along([bez(pts, i / 60) for i in range(61)], k)
        if len(pos) < 3:
            return
        self.neon(poly(pos), c, w, a, fx=True)
        (x0, y0), (x1, y1) = pos[max(0, len(pos) - 5)], pos[-1]
        ang = math.atan2(y1 - y0, x1 - x0)
        h = head * min(1, k * 2)
        hp = poly([(x1 - h * math.cos(ang + s), y1 - h * math.sin(ang + s)) for s in (0.55,)] + [(x1, y1)]
                  + [(x1 - h * math.cos(ang - 0.55), y1 - h * math.sin(ang - 0.55))])
        self.neon(hp, c, w, a, fx=True)

    # ---- medidor vertical de duas pontas ----
    def bracket(self, x, l0, l1, c, a=1.0, dash=None, w=3.4, hot=0.0):
        if a <= 0 or l1 - l0 < 0.02:
            return
        y0, y1 = Y(l0) - 5, Y(l1) + 5
        c = mix(c, WHITE, hot)
        gl = 0.25 + hot * 0.6
        self.neon(poly([(x, y0), (x, y1)]), c, w, a, dash=dash, glow=gl)
        h = min(11, abs(y1 - y0) / 3)
        for y, s in ((y0, -1), (y1, 1)):
            self.neon(poly([(x - h * .7, y + s * h), (x, y), (x + h * .7, y + s * h)]), c, w, a, fx=True, glow=gl)
            self.neon(poly([(x - 14, y + s * -5), (x + 14, y + s * -5)]), c, w, a, glow=gl)


def poly(pts, close=False):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    return p


def bez(p, k):
    m = 1 - k
    c = (m ** 3, 3 * m * m * k, 3 * m * k * k, k ** 3)
    return tuple(sum(ci * q[j] for ci, q in zip(c, p)) for j in (0, 1))


def along(pts, k):
    """Ponto a uma fração k do comprimento da polilinha + trecho já percorrido."""
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    left = k * sum(seg)
    out = [pts[0]]
    for a, b, s in zip(pts, pts[1:], seg):
        if left <= s:
            f = left / s if s else 0
            out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
            return out
        left -= s
        out.append(b)
    return out


# ---------- geometria animada ----------
def box_r(t):
    """Borda direita comum de CA e C1: as caixas crescem juntas, sempre com a mesma largura."""
    r = cx(3) + 38
    for a, b, x in ((12.0, 12.8, cx(4) + 38), (19.5, 20.2, cx(5) + 38), (20.6, 21.1, cx(6) + 38),
                    (21.4, 22.0, cx(7) + 62), (24.3, 25.5, BOX_R_FINAL)):
        r += (x - r) * io(prog(t, a, b))
    return r


def rect_pts(l0, l1, r):
    # começa na linha de baixo, sobe, volta por cima e fecha
    return [(BOX_L, Y(l0)), (r, Y(l0)), (r, Y(l1)), (BOX_L, Y(l1)), (BOX_L, Y(l0))]


CA_PTS = rect_pts(0, 1, box_r(9))
C1_PTS = rect_pts(1, 2, box_r(17))
BL = lambda l, a=BOX_L, b=BOX_R_FINAL: [(a, Y(l)), (b, Y(l))]
CA_ARROW = [(104, Y(0.84)), (112, Y(1.0)), (176, Y(1.02)), (216, Y(0.80))]
EN_ARROW = [(438, Y(1.77)), (500, Y(1.755)), (566, Y(1.78)), (588, Y(1.975))]
_streak = [bez([(-140, Y(0.2)), (60, Y(1.5)), (260, Y(-0.5)), (520, Y(0.75))], i / 60) for i in range(61)]
_streak += [bez([(520, Y(0.75)), (640, Y(1.35)), (330, Y(1.25)), (cx(0), Y(0.22))], i / 60) for i in range(1, 61)]
bz = lambda p: [bez(p, i / 40) for i in range(41)]
TRACKS = sorted([
    (*STROKES["streak"], _streak), (*STROKES["ca"], CA_PTS), (*STROKES["dash"], BL(1, 433)),
    (*STROKES["ca_arrow"], bz(CA_ARROW)), (*STROKES["c1"], C1_PTS), (*STROKES["entry"], BL(2)),
    (*STROKES["entry_arrow"], bz(EN_ARROW)), (*STROKES["stop"], BL(STOP)), (*STROKES["target"], BL(TARGET)),
], key=lambda s: s[0])


def tip(t):
    """Posição e brilho da ponta luminosa que desenha tudo."""
    for i, (a, b, pts) in enumerate(TRACKS):
        if a <= t <= b:
            return along(pts, io(prog(t, a, b)))[-1], 1.0
        if i + 1 < len(TRACKS):
            a2, _, p2 = TRACKS[i + 1]
            if b < t < a2:
                if a2 - b <= 0.6:  # voa até o próximo traço
                    k = io(prog(t, b, a2))
                    p, q = pts[-1], p2[0]
                    return (p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k - 60 * math.sin(math.pi * k)), 0.7
                if t - b < 0.25:
                    return pts[-1], 1 - (t - b) / 0.25
                if a2 - t < 0.4:  # entra pela esquerda
                    k = eo(1 - (a2 - t) / 0.4)
                    q = p2[0]
                    return (q[0] - 260 * (1 - k), q[1] - 90 * (1 - k)), k
                return None, 0
        elif t - b < 0.25 and t > b:
            return pts[-1], 1 - (t - b) / 0.25
    return None, 0


# ---------- velas ----------
_ticks = {}


def candle_state(i, t):
    """Vela em formação: pavio primeiro, corpo tick a tick, tremida e fechamento."""
    o, c, lo, hi, t0, t1 = CANDLES[i]
    if t < t0:
        return None
    if t >= t1:
        return o, c, lo, hi, 1.0
    p = (t - t0) / (t1 - t0)
    if i not in _ticks:
        rnd = random.Random(40 + i)
        n = max(9, int((t1 - t0) * 15))
        v = []
        for j in range(n + 1):
            q = j / n
            g = io(clamp((q - 0.2) / 0.55))
            amp = 0.13 if q < 0.75 else 0.20 * (1 - (q - 0.75) / 0.25)
            v.append(0.0 if q < 0.18 else g + amp * rnd.uniform(-1, 1) * (g > 0.02))
        v[-1] = 1.0
        _ticks[i] = v
    v = _ticks[i]
    f = p * (len(v) - 1)
    j = min(int(f), len(v) - 2)
    k = min(1, (f - j) * 1.7)
    g = v[j] + (v[j + 1] - v[j]) * k * k * (3 - 2 * k)
    price = o + (c - o) * g
    e1, e2 = eo(clamp(p / 0.22)), eo(clamp((p - 0.08) / 0.28))
    first, second = (lo, hi) if c > o else (hi, lo)
    a, b = o + (first - o) * e1, o + (second - o) * e2
    lw, hw = min(a, b, o), max(a, b, o)
    price = clamp(price, lw, hw)
    return o, price, lw, hw, 0.0


def draw_candles(F):
    t = F.t
    for i in range(len(CANDLES)):
        st = candle_state(i, t)
        if not st:
            continue
        o, p, lo, hi, closed = st
        _, c, _, _, t0, t1 = CANDLES[i]
        color = TEAL if c > o else RED
        x = cx(i)
        fl = flash(t, t1, 0.45) if closed else 0
        live = 0.0 if closed else 0.35 + 0.25 * math.sin(t * 30)
        body = mix(color, WHITE, 0.5 * fl)
        F.stroke(F.b, poly([(x, Y(hi)), (x, Y(lo))]), color, 3.0, 1, round_=False)
        F.stroke(F.g, poly([(x, Y(hi)), (x, Y(lo))]), color, 4, 0.22 + 0.5 * fl, round_=False)
        top, bot = Y(max(o, p)), Y(min(o, p))
        if bot - top < 2.5:
            top, bot = (top + bot) / 2 - 1.25, (top + bot) / 2 + 1.25
        r = skia.Rect.MakeLTRB(x - 13, top, x + 13, bot)
        hl = mix(color, WHITE, 0.10)
        sh = skia.GradientShader.MakeLinear([(x - 13, 0), (x + 13, 0)],
                                            [col(mix(hl, WHITE, .5 * fl)), col(mix(body, (0, 0, 0), .10 * (1 - fl)))])
        F.b.drawRoundRect(r, 2, 2, skia.Paint(AntiAlias=True, Shader=sh))
        F.g.drawRect(r, skia.Paint(AntiAlias=True, Color=col(color, 0.24 + live * 0.35 + 0.7 * fl)))
        F.boxes.append((f"candle{i+1}", (x - 13, Y(hi), x + 13, Y(lo))))


def ring(F, x, level, t0, c, d=0.6, r=46):
    k = prog(F.t, t0, t0 + d)
    if 0 < k < 1:
        p = skia.Path()
        p.addCircle(x, Y(level), 5 + r * eo(k))
        F.neon(p, c, 4 * (1 - k) + .5, 1 - k, fx=True)


# ---------- cena ----------
def draw(t):
    t = min(t, HOLD)
    F = Frame(t)
    # fundo + grade
    F.b.save()
    F.b.resetMatrix()
    F.b.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial(
        (W / 2, H * 0.46), H * 0.66, [col((12, 21, 48)), col((8, 14, 34)), col((4, 8, 21))], [0, .55, 1])))
    F.b.restore()
    step = 37.5  # 1/8 de nível: a grade acompanha exatamente a geometria
    hw, hh = W / 2 / F.z, H / 2 / F.z
    gp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.15 / F.z, Color=col((168, 160, 164), 0.21))
    j = math.floor((F.cxw - hw) / step)
    while j * step < F.cxw + hw:
        F.b.drawLine(j * step, F.cyw - hh, j * step, F.cyw + hh, gp)
        j += 1
    j = math.floor((F.cyw - hh) / step)
    while j * step < F.cyw + hh:
        F.b.drawLine(F.cxw - hw, j * step, F.cxw + hw, j * step, gp)
        j += 1

    R = box_r(t)
    S = STROKES
    march = -(t * 26) % 1000

    # ---- zonas translúcidas ----
    ca_fill = prog(t, 9.1, 9.8)
    F.rect(BOX_L, 0, R, eo(ca_fill), PURPLE, 0.25 * (ca_fill > 0) + 0.18 * flash(t, 9.6))
    c1f = prog(t, 16.9, 17.6)
    F.rect(BOX_L, 1, R, 1 + eo(c1f), (214, 104, 28), 0.24 * (c1f > 0) + 0.18 * flash(t, 17.4))
    sf = eo(prog(t, 24.6, 25.1))
    F.rect(BOX_L, STOP - 0.40 * sf, BOX_R_FINAL, STOP, STOPC, 0.27 * (sf > 0) + .15 * flash(t, 24.8))
    gk = io(prog(t, *S["green"]))
    F.rect(BOX_L, ENTRY, BOX_R_FINAL, ENTRY + 2 * gk, GREEN, 0.17 * (gk > 0) + 0.12 * flash(t, 26.6) + 0.26 * flash(t, T_TAKE, 0.9))
    if 0 < gk < 1:
        F.neon(poly(BL(ENTRY + 2 * gk)), GREEN, 3, 0.8)

    # ---- CA ----
    k = io(prog(t, *S["ca"]))
    todash = prog(t, 9.7, 10.2)
    if k > 0:
        if k < 1:
            F.neon(poly(along(CA_PTS, k)), PURPLE, 5.5)
        else:
            for x in (BOX_L, R):
                F.neon(poly([(x, Y(0)), (x, Y(1))]), PURPLE, 5)
            for l in (0, 1):
                F.neon(poly(BL(l, BOX_L, R)), PURPLE, 5.5, 1 - todash)
    if todash > 0:
        ext = io(prog(t, *S["dash"]))
        xr = 433 + (BOX_R_FINAL - 433) * ext
        fl = max(flash(t, T_CROSS, .7) * (0.55 + 0.45 * math.cos((t - T_CROSS) * 26)), flash(t, 13.6, .6))
        for l in (0, 1):
            h = fl if l == 1 else 0
            F.neon(poly(BL(l, BOX_L, xr)), mix(ALARM, WHITE, h * .6), 4.6 + 6 * h, todash, dash=((17, 11), march), glow=.85 + h)
    ring(F, cx(0), 0, 8.35, WHITE)
    ring(F, cx(2), 1, 9.15, WHITE)

    # ---- C1 (só existe depois do rompimento) ----
    k = io(prog(t, *S["c1"]))
    if k > 0:
        if k < 1:
            F.neon(poly(along(C1_PTS, k)), ORANGE, 5.5)
        else:
            for x in (BOX_L, R):
                F.neon(poly([(x, Y(1)), (x, Y(2))]), ORANGE, 5)
            F.neon(poly(BL(2, BOX_L, R)), ORANGE, 5.5)

    # ---- medidores: CA = C1 e alvo = CA + C1 ----
    bx = R + 34
    k = io(prog(t, *S["br_ca"]))
    eq = max(flash(t, 18.9, .7), flash(t, 26.9, .7))
    F.bracket(bx, 0.5 - k / 2, 0.5 + k / 2, (214, 226, 246), k > 0, hot=eq)
    k = io(prog(t, *S["br_lift"]))  # uma cópia do medidor do CA sobe e encaixa no C1
    if t >= S["br_lift"][0]:
        F.bracket(bx, k, 1 + k, (214, 226, 246), 1, hot=max(eq, 0.5 * (k < 1)))
    k = io(prog(t, *S["br_target"]))  # CA + C1 inteiro sobe e vira a distância do alvo
    if t >= S["br_target"][0]:
        F.bracket(bx, 2 * k, 2 + 2 * k, WHITE, 1, dash=((13, 9), march if k < 1 else 0), hot=eq)

    # ---- entrada / stop / alvo ----
    k = io(prog(t, *S["entry"]))
    if k > 0:
        F.neon(poly(along(BL(2), k)), CYAN, 6.5, glow=1 + flash(t, 22.4))
    k = io(prog(t, *S["stop"]))
    if k > 0:
        F.neon(poly(along(BL(STOP), k)), STOPC, 6.5)
    k = io(prog(t, *S["target"]))
    if k > 0:
        fl = flash(t, T_TAKE, 1.0) * (0.6 + 0.4 * math.cos((t - T_TAKE) * 22)) if t >= T_TAKE else 0
        F.neon(poly(along(BL(TARGET), k)), mix(TGT, WHITE, fl * .5), 6.5 + 8 * fl, glow=1 + fl)

    draw_candles(F)

    # ---- ponta luminosa com rastro ----
    n = 26
    tr = [tip(t - i * 0.013) for i in range(n)]
    for i in range(n - 1):
        (p, a), (q, b) = tr[i], tr[i + 1]
        if p and q and math.dist(p, q) < 260:
            f = (1 - i / n) ** 1.6 * min(a, b)
            pth = poly([p, q])
            F.stroke(F.f, pth, mix(WHITE, CYAN, i / n), F.lw(7) * (1 - i / n) + .4, f * .9)
            F.stroke(F.g, pth, mix(WHITE, CYAN, i / n), F.lw(16) * (1 - i / n) + 1, f)
    p, a = tr[0]
    if p:
        F.f.drawCircle(p[0], p[1], F.lw(8), skia.Paint(AntiAlias=True, Color=col(WHITE, a)))
        F.g.drawCircle(p[0], p[1], F.lw(26), skia.Paint(AntiAlias=True, Color=col((190, 240, 255), a)))

    # ---- textos ----
    ta = fade(t, 0, .1, 7.45, 7.8)  # sai antes de a câmera descer para o pavio
    F.text("title", 330, 1.98, 132, a=ta, glow=CYAN)
    F.text("sub", 330, 1.60, 44, a=ta)
    for i in range(4):
        _, _, _, hi, _, t1 = CANDLES[i]
        a = fade(t, t1, t1 + .05, 15.2, 15.8)
        F.text(str(i + 1), cx(i), hi + 0.105, 34, a=a, t0=t1)
        ring(F, cx(i), hi + 0.105, t1, CYAN, .45, 24)
    F.text("velas", 316, -0.30, 46, a=fade(t, 7, 7.1, 14.6, 15.2), pill="cyan")
    F.text("ca", 104, 0.63, 100)
    F.arrow(CA_ARROW, CYAN, io(prog(t, *S["ca_arrow"])), a=fade(t, 10, 10.1, 19.2, 19.8))
    F.text("pavio", 104, 0.375, 32, a=fade(t, 10, 10.1, 19.2, 19.8))
    F.text("rompeu", 392, 1.62, 62, a=fade(t, 12, 12.1, 13.95, 14.14), glow=ALARM)
    a = fade(t, 14, 14.05, 16.0, 16.25)
    F.text("ainda", 362, 1.62, 44, a=a, pill="cyan")
    k = prog(t, T_X - .12, T_X + .1)
    if k > 0 and a > 0:
        s = 19 * back(k) * (1 + 0.45 * math.sin(math.pi * prog(t, T_X + .1, T_X + .5)))
        X, Yy = 362 + 270, Y(1.635)
        for q in ((-1, -1, 1, 1), (-1, 1, 1, -1)):
            pth = poly([(X + q[0] * s, Yy + q[1] * s), (X + q[2] * s, Yy + q[3] * s)])
            F.stroke(F.f, pth, (20, 2, 6), F.lw(17), a)
            F.neon(pth, STOPC, 11, a, fx=True, glow=1.2, core=.35)
        F.boxes.append(("x", (X - 19, Yy - 19, X + 19, Yy + 19)))
    F.text("c1", 104, 1.55, 100)
    F.text("entrada", 318, 1.76, 44, pill="cyan")
    F.arrow(EN_ARROW, CYAN, io(prog(t, *S["entry_arrow"])), w=5.5, head=18)
    ring(F, cx(7), 2.0, 22.4, WHITE, .7, 80)
    k = prog(t, T_MARK, T_MARK + .3)
    if k > 0:  # marcador branco de compra no ponto exato da entrada
        X, y0 = cx(7) + 34, Y(1.965) + 26 * (1 - back(k))
        m = poly([(X, y0), (X + 12, y0 + 15), (X + 4.6, y0 + 15), (X + 4.6, y0 + 38),
                  (X - 4.6, y0 + 38), (X - 4.6, y0 + 15), (X - 12, y0 + 15)], True)
        F.stroke(F.f, m, (4, 8, 18), 5, k)
        F.f.drawPath(m, skia.Paint(AntiAlias=True, Color=col(WHITE, k)))
        F.g.drawPath(m, skia.Paint(AntiAlias=True, Color=col(WHITE, k * .7)))
        ring(F, X, 1.965, T_MARK, WHITE, .5, 40)
    F.text("stop", BOX_L + 24, STOP - 0.205, 62, "l", color=(255, 226, 226), glow=STOPC)
    F.text("alvo", BOX_R_FINAL, 4.20, 54, "r", glow=TGT)
    F.text("take", 520, 3.60, 50, pill="green", glow=GREEN)
    F.text("sala", 512, -0.80, 44)
    F.text("user", 512, -1.015, 40, color=(196, 244, 255))
    # faíscas do take
    if T_TAKE < t < T_TAKE + .9:
        rnd = random.Random(7)
        d = t - T_TAKE
        for _ in range(26):
            an, v = rnd.uniform(0.15, 3.0), rnd.uniform(90, 330)
            q = lambda e: (cx(12) + math.cos(an) * v * eo(e), Y(3.92) + math.sin(an) * v * eo(e) + 60 * e * e)
            e = d / .9
            F.neon(poly([q(max(0, e - .07)), q(e)]), TGT, 3, (1 - e) ** 1.5, fx=True)
    return F


# ---------- composição ----------
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((_xx - W / 2) / (W * .75)) ** 2 + ((_yy - H / 2) / (H * .62)) ** 2)
VIG = (1 - 0.42 * np.clip(_r - .45, 0, 1) ** 1.5)[..., None]
_rng = np.random.default_rng(1)
GRAIN = [_rng.normal(0, 1.1, (H, W, 1)).astype(np.float32) for _ in range(6)]


def shift(a, n):  # desloca na horizontal sem dar a volta na borda
    o = np.zeros_like(a)
    if n > 0:
        o[:, n:] = a[:, :-n]
    elif n < 0:
        o[:, :n] = a[:, -n:]
    else:
        o = a
    return o


def compose(F, idx):
    base = F.base[..., :3].astype(np.float32) * VIG
    sh = cv2.GaussianBlur(F.shad[..., 3], (0, 0), 2.6 * F.z)
    sh = cv2.resize(sh, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
    base *= (1 - 0.72 * sh)[..., None]
    g = F.glow[..., :3].astype(np.float32)
    s = F.z ** .5
    g = cv2.GaussianBlur(g, (0, 0), 1.8 * s) * .50 + cv2.GaussianBlur(g, (0, 0), 6 * s) * .62 + cv2.GaussianBlur(g, (0, 0), 19 * s) * .45
    base += cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)
    # aberração cromática só na camada de textos/setas/diagonais: R para a esquerda, B para a direita
    d = 2
    fx = F.fx
    out = np.empty_like(base)
    for ch, sft in ((0, d), (1, 0), (2, -d)):
        c, a = shift(fx[..., ch], sft), shift(fx[..., 3], sft)
        out[..., ch] = np.minimum(base[..., ch], 255) * (1 - a.astype(np.float32) / 255) + c
    out += GRAIN[idx % 6]
    return np.clip(out, 0, 255).astype(np.uint8)


def _boxes(i):
    return draw(i / FPS).boxes


def check():
    """Nenhum texto pode encostar em outro texto nem em uma vela."""
    bad = {}
    with Pool(4) as pool:
        frames = pool.map(_boxes, range(int(DUR * FPS)), 40)
    for i, B in enumerate(frames):
        t = i / FPS
        for a in range(len(B)):
            for b in range(a + 1, len(B)):
                (n, p), (m, q) = B[a], B[b]
                if n[0:6] == m[0:6] == "candle":
                    continue
                if p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]:
                    bad.setdefault((n, m), []).append(t)
    for k, v in bad.items():
        print("SOBREPOSIÇÃO", k, f"{v[0]:.2f}–{v[-1]:.2f}s")
    print("ok" if not bad else f"{len(bad)} problemas")
    # o que está legível no quadro final precisa caber na tela
    F = draw(HOLD)
    for n, r in F.boxes:
        x0, x1 = ((r[k] - F.cxw) * F.z + W / 2 for k in (0, 2))
        y0, y1 = ((r[k] - F.cyw) * F.z + H / 2 for k in (1, 3))
        if not n.startswith("candle"):
            print(f"{n:8s} x {x0:5.0f}–{x1:5.0f}  y {y0:5.0f}–{y1:5.0f}", "" if x0 > 20 and x1 < W - 20 and y0 > 60 and y1 < H - 60 else "FORA")


if __name__ == "__main__":
    m = sys.argv[1]
    if m == "still":
        cv2.imwrite(sys.argv[3], compose(draw(float(sys.argv[2])), 0))
    elif m == "check":
        check()
    elif m == "part":
        a, b, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "ultrafast", "-qp", "0",
                               "-threads", "1", out], stdin=subprocess.PIPE)
        for i in range(a, b):
            ff.stdin.write(compose(draw(i / FPS), i).tobytes())
        ff.stdin.close()
        sys.exit(ff.wait())
