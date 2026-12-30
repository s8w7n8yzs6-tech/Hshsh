"""Decupagem: cada plano é uma função que monta o set e devolve quadro(t, u) (t em s, u de 0 a 1)."""
import json, os
from cenarios import *
FPS = 24; CAUDA = 12   # quadros extras p/ fusão entre cenas
def deriva(N, t, d):  # nuvens: posição pelo tempo, nunca acumulada (retomar o render no meio do plano não pode deslocá-las)
    for n in N:
        if 'x0' not in n: n['x0'] = n.location.x
        n.location.x = n['x0']+(round(t*24)+1)*d
# nome: (quadro inicial, quadro final)
PLANOS = dict(p1a=(0, 100), p1b=(100, 160), p1c=(160, 204),
              p2a=(204, 304), p2b=(304, 384), p2c=(384, 462), p2d=(462, 538),
              p3a=(538, 612), p3b=(612, 656), p3c=(656, 700), p3d=(700, 790), p3e=(790, 850), p3f=(850, 898),
              p4a=(898, 980), p4b=(980, 1052), p4c=(1052, 1122), p4d=(1122, 1200),
              p5a=(1200, 1296), p5b=(1296, 1356), p5c=(1356, 1460),
              p6a=(1460, 1552), p6b=(1552, 1680), p6c=(1680, 1800))
FIM_CENA = {'p1c', 'p2d', 'p3f', 'p4d', 'p5c'}
R_ = math.radians
ENV = []
def voz(q): return ENV[q] if 0 <= q < len(ENV) else 0
def pisca(t, o=0):
    k = (t+o) % 2.7; return max(0, 1-abs(k-.12)/.09) if k < .22 else 0

def alvorada(sol=(.55, .8, .13), lamp=(-.75, -.45, .5), dens=.0035, forca=.85, lampada=3.4, glow=.9):
    ceu((62, 104, 178), (142, 160, 204), (255, 196, 146), sol, forca=forca, sol_lamp=lampada, sol_cor=(255, 206, 150), lamp_dir=lamp, glow=glow); nevoa(dens*.62, (240, 188, 160))
def dia(sol=(.5, .8, .3), lamp=(-.6, -.5, .7), dens=.003, forca=.95, lampada=3.3):
    ceu((58, 120, 200), (120, 170, 222), (236, 214, 200), sol, brilho=(255, 214, 160), forca=forca, sol_lamp=lampada, sol_cor=(255, 226, 186), lamp_dir=lamp, glow=.7); nevoa(dens, (206, 204, 214))
def dourado(sol=(.4, .85, .12), lamp=(-.7, -.5, .45), dens=.0028, lampada=3.6):
    ceu((74, 92, 168), (190, 150, 178), (255, 184, 116), sol, brilho=(255, 180, 100), forca=.85, sol_lamp=lampada, sol_cor=(255, 206, 150), lamp_dir=lamp); nevoa(dens, (246, 184, 146))

def vale(seed=1):
    def fn(x, y):
        k = suave(math.hypot(x*.7, y+2), 4, 16); cam = abs(x-1.2*math.sin(y*.12)*suave(y, 3, 20)); q = suave(cam, 1.0, 3.5)
        return (n2(x, y, .10, seed)*2.6+n2(x, y, .35, seed)*.5+suave(abs(x), 8, 30)*3)*k*q
    def cor(x, y, z, nz, r):
        return ('trilha' if r < .8 else 'terra') if abs(x-1.2*math.sin(y*.12)*suave(y, 3, 20)) < 1.15 else ('grama' if r < .6 else 'grama2')
    terreno(fn, (-32, 32), (-14, 70), 72, 90, cor, seed=seed); r = random.Random(seed); p = Peca()
    for i in range(70):
        x = r.choice((-1, 1))*r.uniform(3.6, 24); y = r.uniform(1, 55); pinheiro(p, x, y, fn(x, y)-.1, r.uniform(.9, 2.0))
    for i in range(30):
        x = r.choice((-1, 1))*r.uniform(1.7, 7); y = r.uniform(-3, 14); pedra(p, x, y, fn(x, y), r.uniform(.15, .5), i)
    p.obj('mata', .02, 1); return fn

def mapa():
    p = Peca(); pp = mat('papel', (246, 226, 184), .9); r = mat('rota', (222, 74, 48), .7); v = mat('mapa_v', (124, 160, 104), .9); z = mat('mapa_a', (100, 98, 120), .9)
    for i in range(4): p.add(prisma([(-.30+.15*i, -.2), (-.15+.15*i, -.2), (-.15+.15*i, .2), (-.30+.15*i, .2)], -.004, .004), pp, d=(0, 0, 0), m=M.Shear('XZ', 4, (0, 0)) if 0 else None)
    p.add(prisma([(-.24, -.14), (.0, .14), (.22, -.14)], -.009, -.004), z); p.add(prisma([(-.05, .08), (.0, .14), (.045, .08)], -.012, -.008), mat('tenis_branco', (238, 230, 226), .6))
    P = [(-.2, -.12), (-.06, -.08), (.09, -.05), (-.04, .0), (.05, .05), (0, .12)]
    for a, b in zip(P, P[1:]):
        p.add(varre([(a[0], -.014, a[1]), (b[0], -.014, b[1])], [.014]*2, [.004]*2, up=(0, -1, 0)), r)
    for a in P: p.add(prisma([(a[0]+.02*math.cos(k), a[1]+.02*math.sin(k)) for k in (0, 1.05, 2.1, 3.14, 4.19, 5.24)], -.018, -.010), r)
    return p.obj('mapa', 0)

def moedas(n): return [moeda() for _ in range(n)]
def poe(o, pos, giro=0, esc=1, tomb=0): o.matrix_basis = M.Translation(pos) @ M.Rotation(giro, 4, 'Z') @ M.Rotation(tomb, 4, 'X') @ M.Scale(max(.001, esc), 4)
def pop(t, t0, d=.35):
    """0->1 com leve ultrapassagem"""
    x = max(0, min(1, (t-t0)/d)); return 0 if x <= 0 else 1+2.0*(x-1)**3+1.0*(x-1)**2

# ================= CENA 1 =================
def _c1():
    alvorada(); vale(); m = montanha((0, 215, -4), 1.0, giro=.4); trilha_montanha(m)
    horizonte(-14, 420, 6, esc=(.45, .7)); T = Boneco('thiago', 'grande'); A = Boneco('azul', 'pequena'); N = [nuvem((x, y, z), e, i) for i, (x, y, z, e) in enumerate(((-55, 130, 52, 11), (60, 140, 70, 13), (-20, 120, 34, 8), (42, 110, 26, 7), (-75, 170, 96, 14), (18, 150, 100, 9)))]
    return T, A, N
def p1a():
    T, A, N = _c1(); X = [n.location.x for n in N]
    def q(t, u, f):
        for n, x in zip(N, X): n.location.x = x+t*1.6
        for B, x, o in ((A, -.62, 0), (T, .62, .9)):
            B.anda(lambda d, x=x: (x, -2.6+d, 0), min(t, 2.6)*.85+o*.1, pare=suave(t, 2.6, 3.0), cab=(0, -.32*suave(t, 2.7, 3.4), 0), resp=math.sin(t*2)*suave(t, 2.6, 3))
        k = suave(u); camera(lerp((0, -9.5, 6.2), (0, -7.6, 1.5), k), lerp((0, 60, 30), (0, 40, 10.8), k), 25)
    return q
def p1b():
    T, A, N = _c1(); mp = mapa(); luz_area((0, -4, 3), (0, 0, 1.2), 90, (255, 222, 190), 3); C = moedas(3)
    # vista de frente: câmera do lado da montanha olhando para eles
    def q(t, u, f):
        ol = suave(t, 1.15, 1.7)
        A.pose((-.52, 0, 0), .10, cab=(.15*(1-ol), .22*(1-ol)-.30*ol, 0), maos=((-.13, -.29, .20), (.13, -.29, .20)), pisca=pisca(t), sobr=.7*ol, resp=math.sin(t*2), mao_rot=((.5, -1, 0), (-.5, -1, 0)))
        W = M.Translation((-.52, 0, 0)) @ M.Rotation(.10, 4, 'Z')
        for i, c in enumerate(C): poe(c, W @ V((-.07+.07*i, -.385, 1.0+.03*abs(math.sin(t*5+i)))), .3*i, .62, .9)
        T.pose((.55, 0, 0), -.10, cab=(-.05, .26*(1-ol)-.30*ol, 0), maos=((-.27, -.34, .27), (.27, -.34, .27)), pisca=pisca(t, .8), sobr=.5*ol, resp=math.sin(t*2+1), mao_rot=((.4, -1, .1), (-.4, -1, .1)))
        mp.matrix_basis = M.Translation((.55, 0, 0)) @ M.Rotation(-.10, 4, 'Z') @ M.Translation((0, -.42, 1.03)) @ M.Rotation(-.30, 4, 'X')
        camera(lerp((.25, -4.1, 1.55), (.05, -3.6, 1.35), suave(u)), (0, 0, 1.12), 36)
    return q
def p1c():
    T, A, N = _c1()
    def q(t, u, f):
        for B, x in ((A, -.58), (T, .58)): B.pose((x, 0, 0), math.pi, cab=(0, -.38, 0), resp=math.sin(t*2+x))
        deriva(N, t, .06)
        k = suave(u); camera((0, -3.4, .75), lerp((0, 10, 3.6), (0, 10, 6.6), k), lerp(24, 27, k))
    return q

# ================= CENA 2 =================
def p2a():
    alvorada((.75, .6, .12), (-.35, -.8, .55), dens=.005); tr = Trilha(.20, 0, 3, parede=0); m = montanha((70, 190, -30), .8, giro=1.2, res=110); trilha_montanha(m)
    horizonte(-34, 260, 6); N = mar_nuvens(-13, 45, 200, 130, 22); A = Boneco('azul', 'pequena'); placa(4.6, .95, tr.h(4.6), ['NÍVEL 1'], 1.1, .4, .2, h=1.05, seta=True)
    def q(t, u, f):
        d = t*.62; A.anda(tr.pos(.3), d, .34, chao=tr.chao, cab=(-.35, .05-.1*suave(u, .5, 1), 0), pisca=pisca(t)); x = .3+d
        camera((x+1.5-1.0*u, -5.2, tr.h(x)+1.9), (x+.5, 0, tr.h(x)+1.22), 30)
    return q
def p2b():
    dia((.6, .7, .2), (-.35, -.8, .6)); tr = Trilha(.20, .1, 5, parede=.42); A = Boneco('azul', 'pequena'); C = moedas(5); h = tr.h(1)
    p = Peca(); cb = mat('cabo', (120, 78, 46), .8); p.add(caixa((0, 0, .35), (.035, .035, .7)), cb); p.add(prisma([(-.2, .62), (0, .72), (.2, .64), (.2, .69), (0, .78), (-.2, .69)], -.02, .02), mat('aco', (190, 200, 212), .3, metal=.6)); pic = p.obj('pic', .006); luz_area((0, -4, h+3), (1, 0, h+1), 70, (255, 224, 196), 2.5)
    def q(t, u, f):
        g = suave(t, 1.75, 2.3)
        A.pose((1, 0, h), R_(18), cab=(.15, .20*(1-g), 0), maos=((-.12, -.33, .30), (.13, -.33, .30) if g < .01 else lerp((.13, -.33, .30), (.36, -.30, .42), g)), agacha=.02, mao_rot=((.5, -1, 0), (-.5, -1, 0, 1-g)), pisca=pisca(t, 1), sobr=.8*suave(t, .6, 1), resp=math.sin(t*2), sorriso=1.3,
               pes=((-.115, 0, tr.h(.9)-h), (.115, 0, tr.h(1.1)-h)))
        W = M.Translation((1, 0, h)) @ M.Rotation(R_(18), 4, 'Z')
        for i, c in enumerate(C):
            k = max(0, min(1, (t-.15-.22*i)/.42)); fim = V((-.03+.05*(i % 3-1), -.43, 1.045+.030*i)); z = W @ fim+V((0, 0, (1-k)**1.0*1.3)); poe(c, z, t*7*(1-k)+i, .8*(0 if k <= 0 else 1)*(1-suave(t, 1.6, 1.95)), 1.35)
        s = pop(t, 1.85, .4); pic.matrix_basis = W @ M.Translation((.40, -.40, .80+.05*s)) @ M.Rotation(-.15, 4, 'Y') @ M.Scale(max(.001, s), 4)
        camera(lerp((1.7, -3.7, h+1.55), (1.35, -3.1, h+1.45), suave(u)), (1.05, 0, h+1.18), 38)
    return q
def p2c():
    dia((.2, .9, .3), (-.8, -.5, .5), dens=.004); tr = Trilha(.36, .4, 7, x0=-14, x1=20, parede=.40, res=(76, 56)); A = Boneco('azul', 'pequena'); N = [nuvem((-20+9*i, 7+3*(i % 2), 5+1.6*(i % 3)), 1.8, i) for i in range(5)]
    for x, n in ((-1.6, 'NÍVEL 1'), (3.6, 'NÍVEL 2')): placa(x, 1.0, tr.h(x), [n], 1.0, .36, .18, h=1.0)
    sol = bpy.data.objects['sol']; w = bpy.context.scene.world.node_tree.nodes
    def q(t, u, f):
        a = -1.1+2.2*u; d = V((math.sin(a)*1.0, -.55, .30+.55*math.cos(a))); sol.rotation_quaternion = d.to_track_quat('Z', 'Y'); c = suave(abs(u-.5)*2, .4, 1)
        sol.data.color = lerp(lin((255, 236, 214))[:3], lin((255, 164, 92))[:3], c); sol.data.energy = lerp(3.4, 2.7, c)
        for i, n in enumerate(N): n.location.x = -20+9*i+t*9
        A.anda(tr.pos(-2.5), t*1.75, .36, chao=tr.chao, cab=(-.2, -.05, 0))
        camera((.4, -9.2, tr.h(.4)+2.6), (.5+.3*u, 0, tr.h(.5)+1.25), 30)
    return q
def p2d():
    dourado((-.35, .9, .16), (-.8, -.3, .5)); tr = Trilha(.24, .5, 9, parede=0, x1=20); m = montanha((-16, 175, -28), .95, giro=2.2); trilha_montanha(m); mar_nuvens(-10, 40, 160, 90, 16); A = Boneco('azul', 'pequena'); h = tr.h(0); horizonte(-34, 300, 5)
    luz_area((-2, -4, h+3), (0, 0, h+1.2), 60, (255, 206, 160), 2.5)
    def q(t, u, f):
        k = suave(t, .5, 1.5); v = suave(t, .5, 3.6)
        A.pose((0, 0, h), lerp(R_(35), R_(150), k), cab=(.45*k*(1-.5*k), lerp(.12, -.34, k), 0), maos=(None, lerp((.32, -.03, .02), (.26, -.12, .1), k)), pisca=pisca(t, .5), sobr=.6*k, resp=math.sin(t*2.5)*1.5, pes=((-.115, 0, 0), (.115, 0, 0)))
        camera(lerp((.9, -3.1, h+1.5), (.75, -4.6, h+.95), v), lerp((0, 0, h+1.35), (-.3, 6, h+4.1), v), lerp(38, 27, v))
    return q

# ================= CENA 3 =================
def _camp(cheio=True):
    plato(.45, 3, 6.2, fundo=.30); barraca(-2.9, 2.4, 0, 1.25, (232, 112, 36), R_(24)); barraca(2.9, 2.7, 0, 1.25, (46, 96, 170), R_(-24)); barraca(0, 4.3, 0, 1.5, (236, 172, 52), 0)
    p = Peca()
    for a in ((-1.75, 1.2, 0, .5, .2), (-1.7, 1.25, .5, .4, .5), (1.85, 1.3, 0, .55, -.2), (2.45, 1.0, 0, .42, .4), (1.8, 1.3, .55, .36, .1)): caixote(p, *a)
    for x, y in ((-3.9, .6), (3.9, .8), (-1.6, 3.5), (1.75, 3.6)): bandeira(p, x, y, 0, 2.3, (246, 178, 52) if x < 0 else (222, 74, 48))
    r = random.Random(4)
    for i in range(18):
        a = r.uniform(0, 6.28); pedra(p, 6.0*math.cos(a)*1.2, abs(5.4*math.sin(a))+.5, .0, r.uniform(.25, .6), i)
    for k in range(3): p.add(aro(.17, .03, 14), mat('corda', (246, 190, 70), .8), d=(-1.72, 1.2, .92+.05*k))
    p.obj('camp', .012); lanterna(-2.45, .9, 0, 25); lanterna(1.85, 1.0, .91, 15)
    corda([(-3.9, .6, 2.15), (-2.6, 1.8, 1.95), (-1.6, 3.5, 2.2), (0, 3.55, 2.0), (1.75, 3.6, 2.2), (2.8, 2.2, 1.95), (3.9, .8, 2.15)], .012)
def p3a():
    dia((.5, .85, .22), (-.55, -.75, .6), dens=.004); _camp(); placa(0, 1.75, 0, ['MESA', 'PROPRIETÁRIA'], 2.1, .92, .27, h=2.35, cor=(44, 52, 88), corTx=(255, 206, 96))
    horizonte(-20, 220, 6); montanha((20, 160, -30), .8, giro=.6, res=100); T = Boneco('thiago', 'grande'); E1 = Boneco('equipe1'); E2 = Boneco('equipe2'); [nuvem((x, 60, z), 7, i) for i, (x, z) in enumerate(((-25, 26), (22, 32)))]
    def q(t, u, f):
        d = min(t*1.05, 2.62); y = -3.77; r = suave(t, 2.62/1.05, 2.85)  # para com os pés lado a lado
        T.anda(lambda d: (-.05, y+d, 0), d, .40, pare=r, cab=(0, -.12*r, 0), resp=math.sin(t*2)*r)
        E1.pose((-1.0, .55, 0), R_(12), maos=(None, lerp((.32, -.03, .02), (.46, -.12, .72+.06*math.sin(t*9)), suave(t, .5, .9))), sorriso=1.3, pisca=pisca(t), fala=0)
        E2.pose((1.05, .6, 0), R_(-14), maos=('cintura', 'cintura'), sorriso=1.2, pisca=pisca(t, 1), cab=(-.1, 0, 0))
        k = suave(u); camera(lerp((1.5, -8.2, 2.9), (.55, -6.2, 1.75), k), lerp((0, 1, 1.9), (0, .5, 1.62), k), 32)
    return q
def p3b():
    dia((.5, .85, .22), (-.55, -.75, .6), dens=.004); _camp(); T = Boneco('thiago'); E1 = Boneco('equipe1', 'mega'); mo = E1.mochila; O = Boneco('azul', 'grande'); O.pose((0, 0, -20)); O.mochila.matrix_basis = M.Translation((1.25, .55, .08)) @ M.Rotation(2.6, 4, 'Z'); horizonte(-20, 220, 6); luz_area((0, -4, 3), (0, 0, 1.2), 70, (255, 224, 196), 2.5)
    def q(t, u, f):
        k = suave(t, .15, .8); g = suave(t, .85, 1.6); r = suave(t, .95, 1.55); pega = suave(t, .45, .85); x = .52
        # o guia entrega e a mochila voa num arco até as costas (antes ela trocava de mãos num quadro só)
        T.pose((x, 0, 0), lerp(R_(-52), R_(-12), r), cab=(-.1, 0, 0), maos=tuple(lerp(lerp((sx*.32, -.03, .02), (sx*.17, -.40, .34), pega), (sx*.17, -.24, .46), r) for sx in (-1, 1)), sorriso=1.35, pisca=pisca(t, .4), sobr=.6, agacha=.03*pega*(1-r))
        E1.pose((-.62, 0, 0), R_(52), maos=tuple(lerp(lerp((sx*.17, -.33, .30), (sx*.17, -.42, .34), k), (sx*.32, -.03, .02), suave(t, .95, 1.4)) for sx in (-1, 1)), sorriso=1.3, pisca=pisca(t))
        p0 = V(lerp((-.30, -.15, .62), (.02, -.12, .67), k)); C = T.P['tronco'].matrix_basis; arco = math.sin(math.pi*g)
        mo.matrix_basis = M.Translation(p0.lerp(C.translation, g)+V((-.10*arco, .10*arco, .95*arco))) @ M.Rotation(lerp(R_(150), R_(-12), g), 4, 'Z')
        camera(lerp((.1, -4.4, 1.55), (.15, -3.9, 1.45), u), (.02, 0, 1.15), 36)
    return q
def _sobe(alt, seed, incl, moch, ceu_fn, nivel=None):
    ceu_fn(); tr = Trilha(incl, alt, seed, parede=.45); T = Boneco('thiago', moch); h = tr.h
    if nivel: placa(2.6, 1.0, h(2.6), [nivel], 1.1, .4, .2, h=1.05, seta=True)
    xs = [i*.9-7 for i in range(22)]; p = Peca()
    for x in xs[::2]: p.add(caixa((x, .88, h(x)+.35), (.05, .05, .8)), mat('aco', (190, 200, 212), .3, metal=.6))
    p.obj('est', .006); corda([(x, .88, h(x)+(.68 if i % 2 == 0 else .55)) for i, x in enumerate(xs)], .018)
    return tr, T
def p3c():
    tr, T = _sobe(.5, 12, .42, 'mega', lambda: dia((.7, .7, .2), (-.35, -.8, .6))); [nuvem((3+5*i, 9, 7+i), 1.6, i) for i in range(3)]
    def q(t, u, f):
        d = t*1.15; x = -.6+d; T.anda(tr.pos(-.6), d, .42, chao=tr.chao, cab=(-.25, -.05, 0), pisca=pisca(t), maos=(None, ('m', V((x+.28+.0, .72, tr.h(x+.3)+.66)))) if 0 else (None, None))
        camera((x+1.9, -4.6, tr.h(x)+1.0), (x+.25, 0, tr.h(x)+1.25), 32)
    return q
def _apoio():
    plato(.6, 5, 5.0, fundo=.28); p = Peca(); barraca(-2.7, 2.6, 0, 1.2, (46, 96, 170), R_(20))
    for a in ((1.9, 1.6, 0, .55, .2), (2.5, 1.5, 0, .45, -.3), (1.95, 1.6, .55, .4, .5)): caixote(p, *a)
    bandeira(p, -1.5, 1.8, 0, 2.5); bandeira(p, 3.0, 2.0, 0, 2.7, (222, 74, 48)); p.obj('ap', .012); lanterna(1.35, 1.25, 0, 20); horizonte(-25, 220, 6)
def p3d():
    dourado((.45, .85, .2), (-.55, -.75, .6)); _apoio(); luz_area((0, -4, 3), (0, 0, 1.2), 70, (255, 224, 196), 2.5)
    placa(.32, 1.7, 0, ['PRIMEIRO SAQUE'], 2.1, .5, .22, h=2.5, cor=(196, 118, 32), corTx=(255, 250, 226)); T = Boneco('thiago', 'mega'); C = moedas(16); r = random.Random(3)
    b = Peca(); cx = mat('bau', (142, 88, 48), .8); fr = mat('bau_f', (240, 184, 66), .35, metal=.4); b.add(caixa((0, 0, .2), (.78, .5, .4)), cx)
    for x in (-.3, .3): b.add(caixa((x, 0, .2), (.07, .53, .42)), fr)
    b.obj('bau', .012).location = (-.62, -.42, 0); tp = Peca(); tp.add(prisma([(-.25, 0), (.25, 0), (.21, .14), (.0, .2), (-.21, .14)], -.39, .39, 'x'), cx, d=(0, -.25, 0))
    for x in (-.3, .3): tp.add(prisma([(-.265, 0), (.265, 0), (.225, .15), (.0, .215), (-.225, .15)], x-.035, x+.035, 'x'), fr, d=(0, -.25, 0))
    tp.add(caixa((0, -.52, .0), (.12, .04, .14)), fr); tp = tp.obj('tampa', .01); g = Peca(); g.add(loft([(0, .34, .2, .05), (.05, .26, .13, .05)]), mat('ouro', (255, 196, 50), .28, metal=.35), d=(-.62, -.42, .37)); g.obj('monte', .01)
    nota = Peca(); nv = mat('nota', (98, 180, 112), .8); nota.add(caixa((0, 0, 0), (.30, .15, .07)), nv); nota.add(caixa((0, 0, 0), (.07, .156, .076)), mat('nota2', (240, 232, 200), .8)); nota = nota.obj('nota', .006)
    K = [(r.uniform(-1, 1), r.uniform(-.6, .2), r.uniform(1.8, 3.1), r.uniform(0, 6), .35+.05*i) for i in range(16)]
    def q(t, u, f):
        ab = suave(t, .2, .65); tp.matrix_basis = M.Translation((-.62, -.17, .4)) @ M.Rotation(-1.75*ab, 4, 'X')
        for c, (vx, vy, vz, a, t0) in zip(C, K):
            s = max(0, t-t0); z = .45+vz*s-3.6*s*s; poe(c, (-.62+vx*s, -.42+vy*s, max(.03, z)), a+t*6*(z > .03), .9 if s > 0 else 0, a if z > .03 else 1.57)
        k = suave(t, 1.0, 1.6); m = tuple(lerp((sx*.32, -.03, .05), (sx*.13, -.34, .32), k) for sx in (-1, 1)); up = suave(t, 2.3, 2.8)
        T.pose((.42, .0, 0), lerp(R_(-38), R_(2), k), cab=(.0, lerp(.28, .25, k)*(1-up), 0), maos=m, agacha=.02+.02*abs(math.sin(t*6))*(1-k), sorriso=1.5, sobr=.9*suave(t, .5, .9), pisca=pisca(t, .9), resp=math.sin(t*2), mao_rot=((.5, -1, .1, k), (-.5, -1, .1, k)))
        nota.matrix_basis = M.Translation((.42, -.43, 1.08)) @ M.Rotation(.1, 4, 'Z') @ M.Rotation(.5, 4, 'X') @ M.Scale(max(.001, pop(t, 1.25, .35)), 4)
        v = suave(t, .9, 2.4); camera(lerp((.0, -5.3, 1.75), (.32, -3.0, 1.50), v), lerp((-.05, 0, 1.25), (.36, 0, 1.36), v), 34)
    return q
def _item(nome):
    p = Peca(); ac = mat('aco', (190, 200, 212), .3, metal=.6); cb = mat('cabo', (120, 78, 46), .8)
    if nome == 'corda':
        for k in range(4): p.add(aro(.20-.006*k, .032, 14), mat('corda', (246, 190, 70), .8), d=(0, 0, .035+.055*k))
    elif nome == 'mochila':
        p.add(loft([(0, .17, .1, .04), (.06, .20, .13, .05), (.46, .19, .12, .05), (.54, .12, .07, .04)]), mat('moch_az', (52, 112, 190), .85)); p.add(caixa((0, -.14, .2), (.24, .06, .2)), mat('moch_az2', (34, 70, 130), .85))
    elif nome == 'mochila2':
        p.add(loft([(0, .17, .1, .04), (.06, .20, .13, .05), (.50, .19, .12, .05), (.58, .12, .07, .04)]), mat('moch_vd', (70, 150, 110), .85)); p.add(caixa((0, -.14, .2), (.24, .06, .2)), mat('moch_vd2', (44, 100, 76), .85))
    elif nome == 'capacete': p.add(loft([(0, .2, .22, .08), (.05, .2, .22, .08), (.14, .16, .17, .08), (.19, .08, .09, .04)]), mat('capacete2', (228, 70, 50), .4))
    elif nome == 'picareta': p.add(caixa((0, 0, .3), (.04, .04, .6)), cb); p.add(prisma([(-.24, .52), (0, .62), (.2, .55), (.2, .60), (0, .68), (-.22, .59)], -.02, .02), ac)
    elif nome == 'gancho':
        for x in (-.1, .1): p.add(aro(.1, .018, 10), ac, m=M.Translation((x, 0, .12)) @ M.Rotation(math.pi/2, 4, 'X') @ M.Diagonal((.7, 1.1, 1, 1)))
    elif nome == 'tenda': p.add(prisma([(-.34, 0), (.34, 0), (0, .42)], -.3, .3), mat('b(236, 172, 52)', (236, 172, 52), .85))
    return p.obj(nome, .01)
def p3e():
    dourado((.45, .85, .2), (-.55, -.75, .6)); _apoio(); luz_area((0, -4, 3), (0, 0, 1.2), 70, (255, 224, 196), 2.5); placa(-1.05, 1.6, 0, ['NOVOS TESTES', 'NOVAS ROTAS'], 1.75, .72, .185, h=2.2, cor=(44, 52, 88), corTx=(255, 206, 96), rumo=.12)
    E = Boneco('equipe2'); T = Boneco('thiago', 'mega'); p = Peca(); caixote(p, -.72, -.15, 0, .52, .1); caixote(p, -.16, -.15, 0, .52, -.05); p.obj('balcao', .012); I = [(_item('corda'), (-.85, -.15, .52), .25), (_item('picareta'), (-.45, .10, .52), .6), (_item('capacete'), (-.12, -.18, .52), .95)]; C = moedas(5)
    def q(t, u, f):
        for o, pos, t0 in I: poe(o, V(pos)+V((0, 0, .25*(1-suave(t, t0, t0+.4)))), .4+.3*(1-suave(t, t0, t0+.5)), pop(t, t0))
        for i, c in enumerate(C): k = max(0, min(1, (t-.1-.12*i)/.45)); a, b = V((.42, -.38, 1.12)), V((-.42+.06*i, -.35, .56)); poe(c, a.lerp(b, k)+V((0, 0, .45*math.sin(k*math.pi))), t*8+i, .8 if 0 < k < 1 else (.8 if k >= 1 else 0), 1.57 if k >= 1 else .3)
        g = suave(t, 1.3, 1.75); T.pose((.68, -.05, 0), lerp(R_(-55), R_(-25), g), cab=(-.1, .2*(1-g), 0), maos=(lerp((-.18, -.40, .36), (-.30, -.30, .62), g), None), sorriso=1.4, pisca=pisca(t, 2), sobr=.6)
        E.pose((-1.35, .35, 0), R_(38), maos=(None, lerp((.32, -.03, .02), (.2, -.36, .22), suave(t, .2, .6))), sorriso=1.3, pisca=pisca(t), cab=(.1, .1, 0))
        camera(lerp((.2, -4.9, 1.7), (.0, -4.3, 1.55), suave(u)), (-.18, 0, 1.18), 34)
    return q
def p3f():
    tr, T = _sobe(.6, 15, .5, 'mega', lambda: dourado((.6, .75, .2), (-.4, -.8, .55)), 'NÍVEL 3'); N = [nuvem((-3+5*i, 8, 6+1.5*i), 1.8, i) for i in range(4)]
    def q(t, u, f):
        d = t*1.25; x = -.4+d; T.anda(tr.pos(-.4), d, .44, chao=tr.chao, cab=(-.3, -.08, 0), pisca=pisca(t))
        deriva(N, t, .02)
        camera((x+1.0-.6*u, -5.2, tr.h(x)+1.9-.5*u), (x+.5, 0, tr.h(x)+1.3), 30)
    return q

# ================= CENA 4 =================
def p4a():
    dia((.8, .5, .3), (-.55, -.8, .75), dens=.004); parede(); T = Boneco('thiago', 'mega'); co = corda([(.0, -.17+.03*math.sin(z*2), z) for z in [i*.5-7 for i in range(40)]], .024); N = [nuvem((-9+6*i, -1.5+(i % 2)*1.2, -5.5+(i % 3)*.7), 1.7, i) for i in range(4)]; horizonte(-60, 200, 5, dirc=0, arco=1.6)
    p = Peca(); ac = mat('aco', (190, 200, 212), .3, metal=.6)
    for i in range(9): p.add(aro(.07, .014, 10), ac, m=M.Translation((.0, -.13, -4+1.7*i)) @ M.Rotation(math.pi/2, 4, 'X'))
    p.obj('pinos', 0)
    def q(t, u, f):
        v = .62; z = -.8+v*t; ph = v*t/.62  # um ciclo alterna mãos/pés
        def tr(o, a, amp):  # posição quantizada: agarra e solta
            k = (ph+o) % 1; n = math.floor(ph+o); return (n+suave(k, .55, 1)-o)*amp, math.sin(max(0, (k-.55)/.45)*math.pi)
        mz, pz = [], []
        for i in range(2):
            a, l = tr(.5*i, 0, .62); mz.append((a, l)); a, l = tr(.5*i+.5, 0, .62); pz.append((a, l))
        base = -.8; sway = .05*math.sin(ph*2*math.pi)
        mao = tuple(('m', V((-.40 if i == 0 else .34, -.24-.14*mz[i][1], base+1.80+mz[i][0]-.05))) for i in range(2))
        yb = -.62; pes = tuple(((-1 if i == 0 else 1)*-.20*-1, -.34+.12*pz[i][1], (base+.30+pz[i][0]*1.0)-(z), -.75) for i in range(2))
        T.pose((sway, yb, z), math.pi, inclina=.02, agacha=.10, tomba=sway*.8, cab=(.35*math.sin(t*.9), -.30, 0), maos=mao, pes=pes, polo=((-1.2, .2, -.8), (1.2, .2, -.8)), pisca=pisca(t))
        deriva(N, t, .012)
        k = suave(u); camera(lerp((2.6, -4.4, z-.9), (1.9, -4.6, z+2.4), k), (.0, -.3, z+1.25), 30)
    return q
def p4b():
    dia((.45, .85, .2), (-.75, -.55, .45), lampada=2.5, forca=.7); plato(.9, 8, 5.2, fundo=.30); luz_area((0, -4, 3), (0, 0, 1.4), 28, (255, 230, 206), 2.5); horizonte(-25, 220, 6); T = Boneco('thiago', 'mega')
    placa(.05, 1.7, 0, ['ACAMPAMENTO 4'], 2.3, .5, .23, h=2.5, cor=(44, 52, 88), corTx=(255, 206, 96)); L = [('mochila', (-1.0, -.1, 0), 0), ('mochila2', (-1.45, .35, 0), .3), ('corda', (-.62, -.5, 0), .55), ('tenda', (1.3, .5, 0), .8), ('capacete', (.85, -.45, 0), 1.05), ('mochila', (1.05, .05, 0), 1.3), ('picareta', (-.98, .45, 0), 1.5), ('gancho', (.55, -.75, 0), 1.7)]; I = [(_item(n), p, t0*.95+.1) for n, p, t0 in L]
    p = Peca(); bandeira(p, -2.3, 1.5, 0, 2.6); bandeira(p, 2.3, 1.5, 0, 2.6, (222, 74, 48)); p.obj('bd', .01); barraca(-2.4, 3.0, 0, 1.25, (232, 112, 36), .35); barraca(2.4, 3.0, 0, 1.25, (46, 96, 170), -.35)
    def q(t, u, f):
        for i, (o, pos, t0) in enumerate(I): s = pop(t, t0); poe(o, V(pos)+V((0, 0, .5*(1-suave(t, t0, t0+.35)))), .5*(i % 3-1)+.8*(1-suave(t, t0, t0+.5)), s*1.12)
        a = suave(t, 2.0, 2.6); T.pose((0, 0, 0), .05, cab=(.55*math.sin(t*1.7+.6)*(1-a), .18*(1-a), 0), maos=('cintura', 'cintura'), sorriso=1.1, sobr=-.35, pisca=pisca(t, 1.9), resp=math.sin(t*2))
        ag = R_(-26+34*suave(u)); camera((4.7*math.sin(ag), -4.7*math.cos(ag), 1.75), (0, 0, 1.22), 32)
    return q
def p4c():
    alvorada((.75, .6, .14), (-.35, -.8, .55), dens=.004); tr = Trilha(.27, .45, 17, parede=0); horizonte(-34, 240, 6); mar_nuvens(-9, 35, 160, 110, 20); A = Boneco('azul', 'pequena'); placa(3.1, .95, tr.h(3.1), ['NÍVEL 2'], 1.1, .4, .2, h=1.05, seta=True)
    p = Peca(); p.add(caixa((0, 0, -.42), (.035, .035, 1.05)), mat('cabo', (120, 78, 46), .8)); bs = p.obj('bastao', .006)
    def q(t, u, f):
        d = t*.72; x = .2+d; A.anda(tr.pos(.2), d, .36, chao=tr.chao, cab=(-.35, -.05, 0), sorriso=1.3, pisca=pisca(t), maos=(('m', V((x+.36, -.33, tr.h(x)+.92+.02*math.sin(t*6)))), None))
        bs.matrix_basis = M.Translation((x+.38, -.36, tr.h(x)+.92+.02*math.sin(t*6))) @ M.Rotation(.12*math.sin(t*5), 4, 'Y')
        camera((x+1.9-.5*u, -4.2, tr.h(x)+1.35), (x+.35, 0, tr.h(x)+1.25), 31)
    return q
def p4d():
    dourado((-.5, .85, .15), (-.75, -.6, .5), dens=.0030)
    m = montanha((0, 60, -30), .42, giro=.9, res=150); T_ = trilha_montanha(m, larg=2.2); horizonte(-55, 330, 7); mar_nuvens(-22, 10, 200, 150, 34, esc=(6, 14)); bpy.context.view_layer.update(); W = m.matrix_world
    # ampliados para leitura: bonecos-gigantes no percurso
    f_ = [i for i, p in enumerate(T_) if (W @ p).y < 58]; T = Boneco('thiago', 'mega'); A = Boneco('azul', 'pequena'); p = Peca()
    def frente(a, b, x0): return min((i for i in range(int(a*229), int(b*229)) if (W @ T_[i]).y < 58), key=lambda i: abs((W @ T_[i]).x-x0))
    ia, it = frente(.15, .62, -5), frente(.62, .92, 1)
    for i in range(8, 229, 22): w = W @ T_[i]; bandeira(p, w.x, w.y, w.z, 3.6, (246, 178, 52) if i % 44 < 22 else (222, 74, 48), 2.4)
    p.obj('bds', 0); N = [nuvem((x, y, z), e, i) for i, (x, y, z, e) in enumerate(((-24, 20, -4, 4.5), (22, 24, 8, 4), (-20, 36, 22, 4), (26, 30, -12, 5)))]
    def cam(j, B, t, esc, v):
        k = j+t*v; i = int(k); g = k-i; a, b = W @ T_[i], W @ T_[i+1]; pos = a.lerp(b, g); d = b-a; B.anda(lambda d_: tuple(pos+d.normalized()*d_*.0), t*1.1, .4, rumo=math.atan2(d.x, -d.y), escala=esc)
    def q(t, u, f):
        for j, B, e, v in ((ia-1, A, 4.2, .45), (it-1, T, 4.2, .7)):
            k = j+t*v; i = int(k); a, b = W @ T_[i], W @ T_[i+1]; pos = a.lerp(b, k-i)+V((0, -1.1, .5)); d = b-a; ph = t*4.2; sw = math.sin(ph)
            B.pose(tuple(pos), math.atan2(d.x, -d.y), inclina=.15, escala=e, gira=.1*sw, agacha=.05, pes=((-.105, -.2*sw, .1*max(0, math.cos(ph))), (.105, .2*sw, .1*max(0, -math.cos(ph)))), maos=((-.31, .17*sw, .08), (.31, -.17*sw, .08)))
        deriva(N, t, .03)
        k = suave(u); camera(lerp((7, -26, 0), (-3, -27, 17), k), lerp((-1, 40, 4), (0, 40, 11), k), 33)
    return q

# ================= CENA 5 =================
def _cume(sol=(.10, .97, .10), lamp=(-.6, -.6, .5)):
    dourado(sol, lamp, dens=.0022); plato(1, 21, 3.4, ext=20, res=70); mar_nuvens(-11, 26, 260, 210, 52); horizonte(-46, 260, 9, esc=(.45, .85), arco=2.8); p = Peca(); bandeira(p, 1.75, 1.5, 0, 3.4, (246, 178, 52), 1.5)
    for i, (x, y) in enumerate(((-2.4, 1.6), (2.6, .9), (-2.9, .3), (-1.7, 2.3), (2.5, 2.2))): pedra(p, x, y, 0, .3+.08*i, i+3, 'neve' if i % 2 else 'rocha')
    p.obj('bdc', .012)
def p5a():
    _cume(); T = Boneco('thiago', 'mega')
    def q(t, u, f):
        d = min(t*.95, 1.82); r = suave(t, 1.82/.95, 2.3); k = suave(t, 2.15, 2.9)
        T.anda(lambda d: (-.1, -1.6+d, 0), d, .40, pare=r, cab=(.45*math.sin(max(0, t-2.1)*1.1)*suave(t, 2.1, 2.8), -.05, 0), resp=math.sin(t*2)*r, polo=tuple(lerp((sx*.45, 1, -.25), (sx*1.6, .5, 0), k) for sx in (-1, 1)),
               **({} if k <= 0 else dict(maos=tuple(lerp((sx*.32, -.03, .02), (sx*.235, -.08, .10), k) for sx in (-1, 1)))))
        k = suave(u); camera(lerp((.35, -5.0, 1.35), (-.6, -7.0, 3.2), k), lerp((0, 4, 1.7), (0, 6, .9), k), lerp(29, 25, k))
    return q
def p5b():
    dourado((.55, .8, .13), (-.45, -.75, .5)); tr = Trilha(.26, .55, 23, parede=0); m = montanha((60, 160, -36), 1.0, giro=1.9); trilha_montanha(m); mar_nuvens(-9, 35, 160, 110, 18); A = Boneco('azul', 'pequena'); horizonte(-34, 300, 5); luz_area((3, -4, tr.h(1)+3), (1, 0, tr.h(1)+1), 50, (255, 214, 170), 2.5)
    def q(t, u, f):
        d = t*.7; x = .2+d; A.anda(tr.pos(.2), d, .36, chao=tr.chao, cab=(-.3, -.18, 0), sorriso=1.4, sobr=.4, pisca=pisca(t))
        camera((x+1.4, -4.8, tr.h(x)+.95), (x+.55, 0, tr.h(x)+1.55), 29)
    return q
def p5c():
    _cume((-.28, .95, .13)); T = Boneco('thiago', 'mega'); luz_area((1.8, -4, 2.8), (0, 0, 1.4), 95, (255, 216, 176), 2.2)
    def q(t, u, f):
        k = suave(t, .1, .95); b = suave(t, 2.0, 2.5)*(1-suave(t, 3.9, 4.3)); mv = math.sin(t*4)*.03
        T.pose((0, 0, 0), lerp(math.pi, 2*math.pi+.08, k), cab=(.35*math.sin(k*math.pi), .02*math.sin(t*3), .03*math.sin(t*1.7)), maos=('cintura', lerp((.235, -.08, .10), (.30, -.36, .36+mv), b)), fala=voz(f), sorriso=1.2, sobr=.35+.4*voz(f), pisca=pisca(t, .3), resp=math.sin(t*2), mao_rot=(None, (.35, -1, .55, b)), polo=((-1.6, .5, 0), (1.6, .5, -.4)))
        camera(lerp((.5, -4.5, 1.6), (.12, -2.65, 1.58), suave(u, 0, .95)), lerp((0, 0, 1.35), (0, 0, 1.47), suave(u)), 34)
    return q

# ================= CENA 6 =================
def _s6():
    ceu((30, 36, 70), (34, 40, 80), (40, 42, 84), forca=1.0); nevoa(0, (0, 0, 0)); S = sala()
    luz_area((-3, -3.6, 3.6), (0, -.4, 1.2), 420, (255, 206, 160), 1.8); luz_area((3.6, -1.8, 2.8), (0, -.4, 1.3), 190, (130, 160, 255), 1.6); luz_area((-2.6, 1.6, 3.4), (0, 0, 1.5), 170, (255, 170, 90), 1); luz_area((0, 2.2, 2.4), (0, 0, 1.0), 50, (110, 150, 255), 2); return S, Boneco('thiago')
def p6a():
    S, T = _s6()
    def q(t, u, f):
        for m in S: m.tempo(t+3)
        a = suave(t, .35, .85); b = suave(t, 2.6, 3.1); v = voz(f)
        T.pose((-.55, -.35, 0), lerp(lerp(.15, R_(14), a), .0, b), cab=(lerp(.0, .75, a*(1-suave(t, 1.2, 1.7)))-.35*suave(t, 1.2, 1.7)*(1-b), -.12*a*(1-suave(t, 1.2, 1.7))+.02*math.sin(t*4), 0), fala=v, sorriso=1.2, sobr=.3+.5*v,
               maos=('bolso' if t < 99 else None, lerp(lerp((.32, -.03, .02), (.66, -.04, .84+.02*math.sin(t*5)), a), (.32, -.03, .02), b)), dedo=(0, a*(1-b)), polo=((-1.6, .5, 0), (.6, .4, -1)), pisca=pisca(t, .4), resp=math.sin(t*2))
        k = suave(u); camera(lerp((1.0, -6.0, 1.8), (.35, -4.7, 1.6), k), lerp((0, .8, 1.95), (0, .6, 1.78), k), 31)
    return q
def p6b():
    S, T = _s6()
    def q(t, u, f):
        for m in S: m.tempo(t+7)
        v = voz(f); g = .04*math.sin(t*4.4); a = suave(t, .2, .7); b = suave(t, 4.3, 4.9)
        T.pose((0, -.45, 0), .02+.05*math.sin(t*1.1), cab=(.06*math.sin(t*1.9), .03*math.sin(t*3.1), .04*math.sin(t*1.4)), fala=v, sorriso=1.2, sobr=.3+.6*v, pisca=pisca(t, 1.2), resp=math.sin(t*2),
               maos=tuple(lerp((sx*.32, -.03, .02), (sx*(.31+.03*math.sin(t*2.6+sx)), -.36, .32+g*sx), a) for sx in (-1, 1)), mao_rot=((-.45, -1, .35, a), (.45, -1, .35, a)))
        camera(lerp((.35, -4.8, 1.5), (-.2, -4.2, 1.5), suave(u)), (0, 0, 1.66), 32)
    return q
def p6c():
    S, T = _s6()
    def q(t, u, f):
        for m in S: m.tempo(t+12.5)
        v = voz(f); a = suave(t, .15, .6); k = abs(math.sin(t*3.6))*.085*a
        T.pose((0, -.45, 0), .0, cab=(.05*math.sin(t*1.9), .05+.04*math.sin(t*3.6), .05*math.sin(t*1.6)), fala=v, sorriso=1.45, sobr=.5+.5*v, pisca=pisca(t, .2), resp=math.sin(t*2), inclina=.05*a,
               maos=tuple(lerp((sx*.31, -.2, .2), (sx*.21, -.42, .46-k), a) for sx in (-1, 1)), mao_rot=((.12, -.12, -1, a), (-.12, -.12, -1, a)), dedo=(a, a), polo=((-1.3, .4, .1), (1.3, .4, .1)))
        camera(lerp((0, -4.2, 1.5), (0, -3.9, 1.5), suave(u)), lerp((0, -.45, 1.41), (0, -.45, 1.45), suave(u)), 33)   # cabeça sempre abaixo do cartão
    return q
