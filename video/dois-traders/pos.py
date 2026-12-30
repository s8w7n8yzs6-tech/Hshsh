"""python pos.py <pasta_quadros> <saida.mp4> <ini> <fim> [amostra.png]: pós (2160x3840), textos e fusões; escreve o trecho [ini,fim)"""
import sys, os, json, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); cv2.setNumThreads(1)
E = int(os.environ.get('E', 2)); W, H = 1080*E, 1920*E  # E=2: 4K; E=1: Full HD
FPS = 24; CAUDA = 12
src = open(f'{D}/cenas.py').read(); i = src.index('PLANOS = dict('); PLANOS = eval(src[i+9:src.index('\nFIM_CENA')]); FIM = {'p1c', 'p2d', 'p3f', 'p4d', 'p5c'}
ORD = list(PLANOS); P = sys.argv[1]; SOL = {n: (json.load(open(f'{P}/{n}_sol.json')) if os.path.exists(f'{P}/{n}_sol.json') else {}) for n in ORD}
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIN = (1-.20*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.25)*1.9, 0, 1))[..., None]
h, w = 480, 270; sy, sx = np.mgrid[0:h, 0:w].astype(np.float32); sy /= h; sx /= w
rng = np.random.default_rng(2); GRAO = [rng.normal(0, .0035, (H, W, 1)).astype(np.float32) for _ in range(5)]
NEVE = {'p4a': 70, 'p4b': 60, 'p5a': 70, 'p5c': 55}; FL = rng.uniform(0, 1, (90, 5))
FEIXE = dict(p1b=.10, p2b=.12, p3a=.13, p3b=.13, p3c=.10, p3d=.13, p3e=.13, p3f=.12, p4a=.14, p4b=.06, p4d=.08, p6a=.05, p6b=.05, p6c=.05)

def feixes(t, f, az):
    a = np.arctan2(sy*1.78+.35, sx+.35); r = np.hypot(sx+.35, sy*1.78+.35); s = 0
    for k, (q, v, p) in enumerate(((9, .10, 0), (17, -.14, 2), (31, .2, 4))): s = s+np.sin(a*q+t*v+p+f)*(.5, .3, .2)[k]
    s = np.clip(s*.8+.15, 0, 1)*np.clip(1.35-r*.62, 0, 1); s = cv2.GaussianBlur(s, (0, 0), 2)
    return cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]*np.array((1, .72, .45) if az else (.55, .82, 1), np.float32)  # BGR

def plano(n, k):
    im = cv2.imread(f'{P}/{n}_{k:04d}.png'); assert im is not None, (n, k)
    im = im if im.shape[1] == W else cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA if im.shape[1] > W else cv2.INTER_LANCZOS4); im = im.astype(np.float32)/255
    im = np.clip(im+.10*(im-cv2.GaussianBlur(im, (0, 0), .8*E)), 0, 1); t = k/FPS; sala = n[:2] == 'p6'
    p = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA); l = p.max(2, keepdims=True); br = p*np.clip((l-(.80 if not sala else .55))/.25, 0, 1)
    bl = cv2.GaussianBlur(br, (0, 0), 5)*.55+cv2.GaussianBlur(br, (0, 0), 16)*.5; add = bl*(.20 if not sala else .55)
    s = SOL[n].get(str(k))
    if s and s[2] and -.2 < s[0] < 1.2 and -.1 < s[1] < .9:
        d = np.hypot(sx-s[0], (sy-s[1])*1.78); m = p*np.clip((l-.72)/.2, 0, 1)*np.exp(-(d/.16)**2)[..., None]; c = (s[0]*w, s[1]*h); z = m
        for g in (1.12, 1.25, 1.5, 1.9): z = .5*z+.62*cv2.warpAffine(z, np.float32([[g, 0, c[0]*(1-g)], [0, g, c[1]*(1-g)]]), (w, h))
        add = add+cv2.GaussianBlur(z, (0, 0), 1.5)*np.array((.42, .68, 1), np.float32)*.32
    f = cv2.resize(add.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); im = 1-(1-im)*(1-np.clip(f, 0, 1))
    if n in FEIXE: im = 1-(1-im)*(1-feixes(t, len(n)+ord(n[2]), sala)*FEIXE[n])
    if n in NEVE:
        q = np.zeros((h*4, w*4), np.float32)
        for a in FL[:NEVE[n]]:
            v = .05+.10*a[2]; X = (a[0]+t*(.05+.05*a[3])+.02*math.sin(t*2+a[4]*6)) % 1; Y = (a[1]+t*v) % 1; cv2.circle(q, (int(X*w*4*8), int(Y*h*4*8)), int((1.6+3.8*a[2]**2)*8), .35+.5*a[3], -1, cv2.LINE_AA, 3)
        q = cv2.resize(cv2.GaussianBlur(q, (0, 0), 1.6), (W, H)); im = im+(1-im)*q[..., None]*.75
    g = im.mean(2, keepdims=True); im = (g+(im-g)*1.14)*(1.07 if not sala else 1.12); im = np.clip(im, 0, 1); im = im+.20*(im-.5)*4*im*(1-im)   # saturação + curva S
    return im*VIN

# ---------- textos (coordenadas em 1080x1920; Lapis multiplica por E) ----------
LW = 1080
F = lambda p, s: ImageFont.truetype(f'{D}/fontes/Poppins-{p}.ttf', s*E)
class Lapis:
    def __init__(s, im): s.d = ImageDraw.Draw(im)
    def _(s, v): return tuple(x*E for x in v)
    def rounded_rectangle(s, c, r, fill=None, outline=None, width=1): s.d.rounded_rectangle(s._(c), r*E, fill=fill, outline=outline, width=width*E)
    def ellipse(s, c, fill): s.d.ellipse(s._(c), fill=fill)
    def line(s, c, fill, width, joint=None): s.d.line(s._(c), fill=fill, width=width*E, joint=joint)
    def text(s, c, t, font, fill, anchor): s.d.text(s._(c), t, font=font, fill=fill, anchor=anchor)
    def textlength(s, t, font): return s.d.textlength(t, font=font)/E
tela = lambda h: Image.new('RGBA', (W, h*E), (0, 0, 0, 0))
def esp(d, xy, t, f, fill, tr=0):
    """texto centralizado com espaçamento"""
    ws = [d.textlength(c, font=f) for c in t]; x = xy[0]-(sum(ws)+tr*(len(t)-1))/2
    for c, q in zip(t, ws): d.text((x, xy[1]), c, font=f, fill=fill, anchor='ls'); x += q+tr
def sombra(im, r=14, op=.75):
    a = im.split()[3]; b = Image.fromarray(cv2.GaussianBlur((np.asarray(a).astype(np.float32)*op).astype(np.uint8), (0, 0), r*E)); o = Image.new('RGBA', im.size, (4, 6, 18, 0)); o.putalpha(b); return Image.alpha_composite(o, im)
def cartao():
    im = tela(560); d = Lapis(im)
    d.rounded_rectangle((70, 40, LW-70, 470), 40, fill=(12, 16, 38, 244), outline=(255, 184, 76, 255), width=4)
    esp(d, (LW/2, 205), 'SALA VELTRO', F('ExtraBold', 122), (255, 255, 255, 255), 2)
    d.ellipse((168, 253, 200, 285), fill=(255, 70, 76, 255)); esp(d, (LW/2+24, 291), 'OPERAÇÕES AO VIVO', F('Bold', 62), (255, 196, 92, 255), 3)
    d.line((150, 332, LW-150, 332), fill=(255, 255, 255, 70), width=3)
    esp(d, (LW/2, 418), 'TODOS OS DIAS ÀS 10H E ÀS 21H', F('Bold', 48), (255, 255, 255, 255), 1); return im
def botao():
    im = tela(230); d = Lapis(im); d.rounded_rectangle((250, 30, LW-250, 190), 80, fill=(255, 178, 58, 255)); f = F('ExtraBold', 82); esp(d, (LW/2+44, 139), 'SEGUIR', f, (20, 20, 40, 255), 2)
    d.rounded_rectangle((316, 103, 372, 117), 6, fill=(20, 20, 40, 255)); d.rounded_rectangle((337, 82, 351, 138), 6, fill=(20, 20, 40, 255)); return sombra(im, 16, .6)
def seta():
    im = tela(130); d = Lapis(im); d.line((LW/2-62, 32, LW/2, 88, LW/2+62, 32), fill=(255, 178, 58, 255), width=24, joint='curve')
    for x, y in ((-62, 32), (62, 32)): d.ellipse((LW/2+x-12, y-12, LW/2+x+12, y+12), fill=(255, 178, 58, 255))
    return sombra(im, 8, .8)
def aviso():
    im = tela(110); d = Lapis(im); f = F('SemiBold', 27)
    for i, t in enumerate(('Conteúdo educativo. Operar Forex envolve risco de perda.', 'Resultados e aprovações não são garantidos.')): d.text((LW/2, 32+38*i), t, font=f, fill=(255, 255, 255, 225), anchor='mm')
    return sombra(im, 6, .9)
TX = {k: np.asarray(f()).astype(np.float32)/255 for k, f in dict(cartao=cartao, botao=botao, seta=seta, aviso=aviso).items()}
def cola(im, k, y, op=1, esc=1):
    if op <= 0 or esc <= .02: return im
    o = TX[k]; hh = o.shape[0]; y *= E; M = np.float32([[esc, 0, W/2*(1-esc)], [0, esc, y+hh/2*(1-esc)]])
    pm = o.copy(); pm[..., :3] *= pm[..., 3:]; q = cv2.warpAffine(pm, M, (W, H), flags=cv2.INTER_LINEAR); a = q[..., 3:]*op; return im*(1-a)+q[..., 2::-1]*op
def su(x): x = min(1, max(0, x)); return x*x*(3-2*x)
def mola(x): return 0 if x <= 0 else (1 if x >= 1 else 1+2.4*(x-1)**3+1.4*(x-1)**2)
def textos(im, f):
    t = (f-1552)/FPS
    if t >= .05:
        im = cola(im, 'cartao', 150-60*(1-su((t-.05)/.45)), su((t-.05)/.3), .9+.1*mola((t-.05)/.5))
        im = cola(im, 'aviso', 1724, su((t-.5)/.5)*.95)
    u = (f-1680)/FPS
    if u >= .3:
        im = cola(im, 'botao', 1400, su((u-.3)/.2), mola((u-.3)/.45)*(1+.03*math.sin(u*6.5)))
        im = cola(im, 'seta', 1580+16*abs(math.sin(u*4)), su((u-.6)/.3))
    return im

def quadro(f):
    j = max(i for i, n in enumerate(ORD) if PLANOS[n][0] <= f); n = ORD[j]; k = f-PLANOS[n][0]; im = plano(n, k)
    if j and ORD[j-1] in FIM and k < CAUDA:
        a = ORD[j-1]; x = su((k+1)/(CAUDA+1)); im = plano(a, PLANOS[a][1]-PLANOS[a][0]+k)*(1-x)+im*x
    im = textos(im, f); im = im+GRAO[f % 5]
    if f < 14: im = im*su((f+1)/14)
    if f > 1791: im = im*(1-.0*f)
    return (np.clip(im, 0, 1)*255+.5).astype(np.uint8)
if __name__ == '__main__':
    a, b = int(sys.argv[3]), int(sys.argv[4])
    if len(sys.argv) > 5: cv2.imwrite(sys.argv[5], quadro(a)); sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-threads', '1', sys.argv[2]], stdin=subprocess.PIPE)
    for f in range(a, b): ff.stdin.write(quadro(f).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
