"""python audio.py <pasta_narracao> <saida.wav>: trilha original + efeitos sintetizados + narração (75 s, 48 kHz)"""
import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
from linha_tempo import *
SR = 48000; N = int(DUR*SR); rng = np.random.default_rng(7)
Q = lambda f: f/24   # quadro -> segundos
def filt(x, f, tipo, o=2): return sosfilt(butter(o, f, tipo, fs=SR, output='sos'), x)
def T(d): return np.arange(int(d*SR))/SR
class Pista:
    def __init__(s): s.b = np.zeros((N+SR*6, 2))
    def poe(s, x, t, g=1, pan=0):
        i = int(t*SR)
        if i < 0 or i >= N: return
        x = x if x.ndim == 2 else np.stack([x*np.sqrt((1-pan)/2), x*np.sqrt((1+pan)/2)], 1)*1.41
        x = x[:len(s.b)-i]; s.b[i:i+len(x)] += x*g
def reverb(x, seg=2.6, mix=.25, br=5000):
    n = int(seg*SR); ir = rng.normal(size=(n, 2))*np.exp(-np.arange(n)/SR*6.9/seg)[:, None]; ir = np.stack([filt(ir[:, k], [180, br], 'band') for k in (0, 1)], 1); ir /= np.sqrt((ir**2).sum(0))
    w = np.stack([fftconvolve(x[:, k], ir[:, k])[:len(x)] for k in (0, 1)], 1); return x*(1-mix*.4)+w*mix
hz = lambda m: 440*2**((m-69)/12)
def env(n, a, r):
    e = np.ones(n); a = int(a*SR); r = int(r*SR); e[:a] = np.linspace(0, 1, a)**1.5 if a else 1; e[-r:] *= np.linspace(1, 0, r)**1.5; return e

# ---------------- música (96 bpm; compasso = 2,5 s; 30 compassos) ----------------
B = .625; ACOR = {'Bm': (47, 54, 59, 62, 66), 'G': (43, 55, 59, 62, 67), 'D': (50, 57, 62, 66, 69), 'A': (45, 57, 61, 64, 69), 'Em': (40, 55, 59, 64, 67), 'F#m': (42, 54, 57, 61, 66)}
SEQ = ['D', 'A', 'Bm', 'G'] + ['Bm', 'G', 'D', 'A', 'Em'] + ['G', 'D', 'A', 'Bm', 'G', 'A'] + ['Bm', 'G', 'D', 'A', 'G'] + ['D', 'A', 'Bm', 'G', 'A'] + ['D', 'G', 'Bm', 'A', 'D']
#       pad  piano cordas tambor baixo sino
FORCA = [(.55, .45, 0, 0, 0, 0)]*3+[(.6, .5, 0, 0, .3, 0)] + [(.5, .7, 0, 0, .35, 0)]*3+[(.6, .7, .25, 0, .45, 0)]*2 + [(.6, .7, .45, .35, .6, .2)]*3+[(.75, .8, .6, .55, .7, .5)]*3 + \
        [(.8, .7, .85, .85, .85, .4)]*4+[(.95, .8, 1, 1, .9, .6)] + [(1.1, .9, .8, .9, .9, .9)]*2+[(.9, .9, .5, .4, .7, .5)]*2+[(.8, .7, .4, .3, .6, .3)] + [(.6, .6, .5, .55, .7, .3)]*4+[(.9, .9, 0, .5, .8, .8)]
def serra(f, d, det=(0, .06, -.07, .12)):
    t = T(d); x = np.zeros((len(t), 2))
    for i, c in enumerate(det):
        ff = f*2**(c/12); ph = rng.uniform(0, 6.28); s = sum(np.sin(2*np.pi*ff*k*t+ph*k)/k**1.35 for k in range(1, 9) if ff*k < 9000); p = (-.6, .6, -.25, .25)[i]
        x += np.stack([s*(1-p)/2, s*(1+p)/2], 1)
    return x
def piano(m, d=2.6):
    t = T(d); f = hz(m); return sum(a*np.sin(2*np.pi*f*k*np.sqrt(1+.0004*k*k)*t)*np.exp(-t*(1.3+.75*k)) for k, a in enumerate((1, .55, .32, .16, .1, .05), 1))*np.minimum(1, t/.004)*env(len(t), 0, .2)
def sino(m, d=2.2):
    t = T(d); f = hz(m); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k, a, q in ((1, 1, 2.2), (2.01, .45, 3), (3.9, .22, 5), (6.7, .1, 8)))*env(len(t), .002, .2)
def tambor(f=62, d=1.3, dur=1):
    t = T(d); x = np.sin(2*np.pi*(f*t+26*(1-np.exp(-t*24))/24*2))*np.exp(-t*4.6/dur); return np.tanh(1.6*x)+filt(rng.normal(size=len(t)), 900, 'low')*np.exp(-t*30)*.8
def musica():
    pad, pn, st, tb, bx, sn = (Pista() for _ in range(6)); cache = {}
    def c(k, fn):
        if k not in cache: cache[k] = fn()
        return cache[k]
    for i, (a, F) in enumerate(zip(SEQ, FORCA)):
        t0 = i*4*B; n = ACOR[a]; ult = i == len(SEQ)-1
        for m in n[1:]:
            x = c(('p', m), lambda: serra(hz(m), 4*B+1.4)); pad.poe(x*env(len(x), .7, 1.3)[:, None], t0, .055*F[0])
        if F[0] > .7:
            m = n[2]+12; x = c(('p', m), lambda: serra(hz(m), 4*B+1.4)); pad.poe(x*env(len(x), .9, 1.3)[:, None], t0, .035*F[0])
        arp = [n[1]+12, n[2]+12, n[3]+12, n[4]+12, n[3]+12, n[2]+12, n[4]+12, n[3]+12]
        if ult: [pn.poe(piano(m, 4), t0+.03*k, .16*F[1]) for k, m in enumerate(n+(n[2]+12, n[4]+12))]
        else:
            for k, m in enumerate(arp):
                if i < 4 and k % 2: continue
                pn.poe(c(('n', m), lambda: piano(m)), t0+k*B/2+rng.uniform(-.006, .006), .13*F[1]*(1.15 if k == 0 else .9), pan=.25*np.sin(k))
        if F[2]:
            for k in range(8 if not ult else 0):   # ostinato de cordas
                m = n[2] if k % 4 in (0, 3) else n[3 if k % 4 == 1 else 4]
                x = c(('o', m), lambda: serra(hz(m), .34, (0, .08, -.08))*env(int(.34*SR), .015, .2)[:, None]); st.poe(x, t0+k*B/2, .075*F[2]*(1.3 if k % 4 == 0 else .85))
        if F[4]:
            for k in ((0, 2) if F[3] else (0,)):
                t = T(2*B*1.05 if F[3] else 4*B); f = hz(n[0]-12 if n[0] > 45 else n[0]); x = (np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)+.12*np.sin(6*np.pi*f*t))*env(len(t), .02, .25); bx.poe(x, t0+k*B, .20*F[4])
        if F[3]:
            pat = [(0, 1), (1.5, .55), (2, .8), (3, .5), (3.5, .65)] if not ult else [(0, 1.2)]
            for b, g in pat: tb.poe(c(('t', b in (0, 2)), lambda: tambor(58 if b in (0, 2) else 84)), t0+b*B, .34*F[3]*g, pan=(b-1.7)*.12)
            if F[3] > .5 and not ult:
                for k in range(8): z = T(.07); tb.poe(filt(rng.normal(size=len(z)), 6500, 'high')*np.exp(-z*70), t0+k*B/2, .05*F[3]*(1 if k % 2 else .5), pan=.3)
        if F[5]: sn.poe(sino(n[4]+24), t0, .05*F[5], .3); sn.poe(sino(n[2]+24), t0+2.5*B, .035*F[5], -.3)
    for t0, d in ((35.0, 2.5), (47.5, 2.5)):   # crescendos
        t = T(d); x = filt(rng.normal(size=len(t)), [700, 7000], 'band')*(t/d)**3; tb.poe(x, t0, .16)
    for t0 in (37.5, 50.0): t = T(3); tb.poe(filt(rng.normal(size=len(t)), 3500, 'high')*np.exp(-t*1.7), t0, .10); tb.poe(tambor(46, 2.4, 2), t0, .5)
    m = pad.b*1; m = np.stack([filt(m[:, k], 3200, 'low') for k in (0, 1)], 1)
    y = reverb(m, 3.2, .35)+reverb(pn.b, 2.6, .35)+reverb(st.b, 1.8, .25)+reverb(tb.b, 2.2, .22)+bx.b+reverb(sn.b, 3, .5)
    return y[:N]*env(N, .4, .5)[:, None]

# ---------------- efeitos ----------------
def passo(neve=False):
    t = T(.22); r = rng.normal(size=len(t)); x = filt(r, [250, 1500], 'band')*np.exp(-t*(28 if not neve else 17))
    for _ in range(9 if not neve else 26): k = int(rng.uniform(0, .10 if not neve else .15)*SR); w = T(.012); g = filt(rng.normal(size=len(w)), [1800, 6500], 'band')*np.exp(-w*380); x[k:k+len(w)] += g*rng.uniform(.3, 1)
    return x*rng.uniform(.8, 1.1)
def metal(): t = T(.7); f = rng.uniform(2300, 3100); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*q) for k, a, q in ((1, 1, 9), (1.47, .7, 12), (2.09, .5, 16), (2.76, .35, 22)))*np.minimum(1, t/.001)
def moeda(): t = T(.5); f = rng.uniform(2900, 3700); return (np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*1.51*t)+.3*np.sin(2*np.pi*f*2.3*t))*np.exp(-t*11)
def corda_(d=.4): t = T(d); return filt(rng.normal(size=len(t)), [500, 2400], 'band')*np.sin(np.pi*t/d)**2*(1+.7*np.sin(2*np.pi*46*t))
def pop(f=420): t = T(.14); return np.sin(2*np.pi*(f*t+f*3*t*t))*np.exp(-t*26)
def vuush(d=.9): t = T(d); r = rng.normal(size=len(t)); return (filt(r, [300, 1400], 'band')*np.sin(np.pi*t/d)**3+.6*filt(r, [1400, 5000], 'band')*np.sin(np.pi*np.clip(t/d*1.2-.2, 0, 1))**4)
def conquista(g=1):
    p = Pista(); p.b = np.zeros((SR*4, 2))
    for k, m in enumerate((74, 78, 81, 86)): x = sino(m, 2.4); i = int(k*.085*SR); p.b[i:i+len(x)] += x[:, None]*.5*g
    return p.b
def efeitos():
    p, seco = Pista(), Pista()
    t = np.arange(N)/SR; v = np.zeros((N, 2))
    for k in (0, 1):  # vento
        r = rng.normal(size=N); g = np.interp(t, np.arange(0, 80, 1.3), rng.uniform(.25, 1, 62)); v[:, k] = filt(r, [160, 620], 'band')*g+.25*filt(r, [700, 1500], 'band')*g**3
    nivel = np.interp(t, [0, 1, 8, 9, 22, 23, 36, 37.5, 41, 43, 50, 51, 60, 61.2], [.8, 1, .8, .6, .7, .4, .4, .9, .9, .6, 1.2, 1.2, .9, 0]); seco.b[:N] += v*nivel[:, None]*.085
    for f0, dt, ate, g, nv in ((0, .494, 2.6, .20, 0), (204, .548, 4.2, .26, 0), (384, .206, 3.2, .13, 0), (538, .381, 2.33, .24, 0), (656, .365, 1.8, .28, 0), (850, .352, 2.0, .28, 0), (1052, .5, 2.9, .28, 0), (1200, .421, 2.0, .30, 1), (1296, .514, 2.5, .28, 0)):
        for i in range(int(ate/dt)): seco.poe(passo(nv), Q(f0)+dt*(i+.5), g, .15*(-1)**i)
    for i in range(5): p.poe(moeda(), Q(304)+.57+.22*i, .075, .1); 
    p.poe(conquista(.6), Q(304)+1.9, .12); p.poe(metal(), Q(304)+1.95, .05)
    p.poe(corda_(.35), Q(612)+.2, .12); p.poe(metal(), Q(612)+.85, .06); p.poe(passo(), Q(612)+1.1, .3); p.poe(metal(), Q(612)+1.25, .05); p.poe(conquista(.7), Q(612)+1.1, .10)
    for i in range(4): p.poe(corda_(), Q(656)+.2+.42*i, .06); p.poe(metal(), Q(850)+.3+.5*i, .022)
    z = T(.35); p.poe(filt(rng.normal(size=len(z)), [200, 900], 'band')*np.sin(np.pi*z/.35)*(1+np.sin(2*np.pi*31*z)), Q(700)+.2, .10)   # baú
    p.poe(conquista(1.1), Q(700)+.45, .20); p.poe(conquista(1), Q(700)+1.3, .12)
    for i in range(16): p.poe(moeda(), Q(700)+.35+.05*i+rng.uniform(.5, .8), .05, rng.uniform(-.6, .4))
    for i in range(5): p.poe(moeda(), Q(790)+.1+.12*i+.45, .05)
    for k, t0 in enumerate((.25, .6, .95)): p.poe(pop(380+60*k), Q(790)+t0, .16); p.poe(metal(), Q(790)+t0+.25, .03)
    for i in range(7): p.poe(metal(), Q(898)+.05+.5*i, .045, .2*(-1)**i); p.poe(corda_(.36), Q(898)+.28+.5*i, .13, -.2*(-1)**i); seco.poe(passo(), Q(898)+.5*i+.3, .16)
    for k in range(8): p.poe(pop(340+45*k), Q(980)+.1+[0, .3, .55, .8, 1.05, 1.3, 1.5, 1.7][k]*.95, .15, (-.4, -.5, -.2, .5, .3, .4, -.4, .2)[k])
    p.poe(conquista(.8), Q(980)+2.0, .12); p.poe(conquista(1.2), Q(1200)+2.1, .17)
    for f in (204, 538, 898, 1200, 1460): p.poe(vuush(), Q(f)-.35, .16)
    # computadores
    a, d = Q(1460), DUR-Q(1460); t = T(d); h = (np.sin(2*np.pi*60*t)*.5+np.sin(2*np.pi*120*t)*.35+filt(rng.normal(size=len(t)), [250, 900], 'band')*.35)*env(len(t), .8, .6); seco.poe(h, a, .016)
    k = a+.6
    while k < 74:
        for _ in range(rng.integers(2, 6)): z = T(.03); seco.poe(filt(rng.normal(size=len(z)), [1500, 5000], 'band')*np.exp(-z*190), k, .05, .4); k += rng.uniform(.08, .17)
        k += rng.uniform(.7, 1.8)
    for q, f in ((1.4, 1320), (4.3, 1568), (7.8, 1320), (11, 1760)): z = T(.12); p.poe(np.sin(2*np.pi*f*z)*np.exp(-z*30), a+q, .035, -.3)
    p.poe(vuush(.5), Q(1552)+.05, .10); p.poe(pop(500), Q(1680)+.35, .16); p.poe(conquista(.6), Q(1680)+3.0, .09)
    return (seco.b+reverb(p.b, 1.6, .22, 8000))[:N]

def main():
    nar = np.zeros(N)
    for c, t0 in INICIO.items():
        a, sr = sf.read(f'{sys.argv[1]}/n{c}.wav'); a = a/np.sqrt((a[np.abs(a) > .02]**2).mean())*.13; i = int(t0*SR); nar[i:i+len(a)] += a[:N-i]
    nar = filt(nar, 70, 'high'); nar = nar+.35*filt(nar, [90, 220], 'band')+.18*filt(nar, 3500, 'high')   # corpo + presença
    e = np.sqrt(np.maximum(0, sosfiltfilt(butter(2, 12, 'low', fs=SR, output='sos'), nar**2))+1e-9); nar *= np.where(e > .11, (.11/e)**.45, 1)
    d = np.clip(sosfiltfilt(butter(1, 1.6, 'low', fs=SR, output='sos'), (e > .015).astype(float)), 0, 1)
    mus, fx = musica(), efeitos(); mus *= .15/np.sqrt((mus[int(40*SR):int(50*SR)]**2).mean())
    voz = reverb(np.stack([nar, nar], 1), .7, .06)*1.35
    out = voz+mus*(1-.70*d)[:, None]*.80+fx*(1-.35*d)[:, None]
    print('dB voz %.1f | musica sob voz %.1f | fx %.1f' % tuple(20*np.log10(np.sqrt((x[int(39*SR):int(43*SR)]**2).mean())+1e-9) for x in (voz, mus*(1-.70*d)[:, None]*.8, fx)))
    out = np.tanh(out*1.05)/1.05; out[-int(.35*SR):] *= np.linspace(1, 0, int(.35*SR))[:, None]
    sf.write(sys.argv[2], out*min(1, .97/np.abs(out).max()), SR, subtype='PCM_16')
main()
