"""Cenários: montanha gigante, trilhas, acampamento, parede de escalada, cume e sala ao vivo."""
import os
from personagens import *
FONTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fontes', 'Poppins-Bold.ttf')

def n2(x, y, s=1, o=0): return noise.noise(V((x*s+o, y*s-o, o*.37)))
def crista(x, y, s, o=0): return 1-abs(n2(x, y, s, o))*2

PAL = dict(grama=(104, 136, 74), grama2=(84, 116, 66), terra=(158, 118, 82), rocha=(122, 108, 112), rocha2=(96, 86, 98), rochaq=(160, 128, 108), neve=(232, 236, 246), trilha=(190, 150, 108))
def M_(k): return mat(k, PAL[k], .95)

def terreno(fn, xr, yr, nx, ny, cor, nome='terreno', jit=.35, seed=1):
    """malha triangulada irregular; cor(x,y,z,nz,rnd) -> chave da paleta"""
    rnd = random.Random(seed); vs = []; fs = []; dx, dy = (xr[1]-xr[0])/nx, (yr[1]-yr[0])/ny
    for j in range(ny+1):
        for i in range(nx+1):
            x = xr[0]+i*dx+rnd.uniform(-jit, jit)*dx*(0 < i < nx); y = yr[0]+j*dy+rnd.uniform(-jit, jit)*dy*(0 < j < ny)
            vs.append((x, y, fn(x, y)))
    keys = []; ks = []
    for j in range(ny):
        for i in range(nx):
            a = j*(nx+1)+i; q = (a, a+1, a+nx+2, a+nx+1)
            for t in (((q[0], q[1], q[2]), (q[0], q[2], q[3])) if rnd.random() < .5 else ((q[0], q[1], q[3]), (q[1], q[2], q[3]))):
                A, B, C = (V(vs[k]) for k in t); nz = (B-A).cross(C-A).normalized().z; c = (A+B+C)/3
                fs.append(t); keys.append(cor(c.x, c.y, c.z, nz, rnd.random()))
    me = bpy.data.meshes.new(nome); me.from_pydata(vs, [], fs); ks = sorted(set(keys))
    for k in ks: me.materials.append(M_(k))
    me.polygons.foreach_set('material_index', [ks.index(k) for k in keys])
    o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o); return o

# ---------- montanha gigante (vista de longe) ----------
def h_montanha(x, y, R=150, H=170, o=3.1):
    r = math.hypot(x, y)/R; a = math.atan2(y, x)
    if r >= 1.25: return -2
    base = max(0, 1-r); h = H*(base**1.55)
    h *= 1+.16*math.sin(a*5+1.3+r*3)*min(1, r*3)
    h += 26*crista(x, y, .021, o)*base*min(1, r*3.0)+9*n2(x, y, .07, o)*min(1, r*4)
    passo = 13; q = h/passo; f = q-math.floor(q); h = passo*(math.floor(q)+suave(f, .25, .95)*.75+f*.25)
    return h-3
def cor_mont(H=170):
    def c(x, y, z, nz, r):
        t = z/H+.05*n2(x, y, .05, 9)
        if t > .50 and (nz > .36 or t > .72): return 'neve'
        if t < .16: return ('grama' if r < .6 else 'grama2') if nz > .55 else 'rocha'
        if t < .26 and nz > .72: return 'grama2'
        return 'rocha' if r < .5 else ('rocha2' if r < .82 else 'rochaq')
    return c
def montanha(pos=(0, 0, 0), esc=1, giro=0, res=130, R=150, H=170, o=3.1, seed=2):
    ob = terreno(lambda x, y: h_montanha(x, y, R, H, o), (-R*1.15, R*1.15), (-R*1.15, R*1.15), res, res, cor_mont(H), 'montanha', seed=seed)
    ob.location = pos; ob.scale = (esc,)*3; ob.rotation_euler = (0, 0, giro); return ob

def trilha_montanha(ob, n=230, voltas=2.3, larg=1.9, ate=.93, a0=-1.9):
    """fita clara em espiral + acampamentos com bandeiras em cada nível; devolve pontos locais"""
    p = Peca(); pts = []; rs = []; an = []
    for i in range(n):  # altura sempre crescente: procura o raio em que a encosta atinge a cota
        t = i/(n-1); alvo = lerp(6, 158*ate, t**.95); a = a0+voltas*2*math.pi*t; r = 150
        while r > 3 and h_montanha(r*math.cos(a), r*math.sin(a)) < alvo: r -= .6
        rs.append(r); an.append(a)
    for i in range(n):
        j = range(max(0, i-3), min(n, i+4)); r = sum(rs[k] for k in j)/len(j)+1.2; x, y = r*math.cos(an[i]), r*math.sin(an[i])
        alvo = lerp(6, 158*ate, (i/(n-1))**.95); pts.append(V((x, y, max(alvo, h_montanha(x, y))*.5+alvo*.5+.6)))
    p.add(varre([tuple(q) for q in pts], [larg]*n, [2.2]*n), mat('trilha_clara', (240, 190, 124), .9))
    o = p.obj('trilha_m', 0); o.parent = ob; o.rotation_mode = 'XYZ'; return pts

def bandeira(p, x, y, z, h=1.6, cor=(246, 178, 52), k=1):
    p.add(caixa((x, y, z+h/2), (.05*k, .05*k, h)), mat('mastro', (110, 76, 50))); p.add(prisma([(0, h), (.62*k, h-.2*k), (0, h-.42*k)], -.02*k, .02*k), mat(f'band{cor}', cor, .8), d=(x, y, z))

def nuvem(pos, esc=1, seed=0, k=6, achat=.5, emite=.18):
    r = random.Random(seed); p = Peca()
    m = mat('nuvem', (252, 244, 244), 1)
    for i in range(k):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r.uniform(.6, 1.15)); 
        d = V(((i-(k-1)/2)*.85+r.uniform(-.3, .3), r.uniform(-.5, .5), r.uniform(-.12, .3)))
        for v in bm.verts: v.co *= 1+.13*noise.noise(v.co*1.8+d); v.co.z *= achat*1.25
        bm.verts.ensure_lookup_table(); p.add(([tuple(v.co+d) for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces]), m); bm.free()
    o = p.obj('nuvem', 0); o.location = pos; o.scale = (esc,)*3; return o

def mar_nuvens(z, y0=40, y1=260, larg=220, n=46, seed=4, esc=(9, 20)):
    r = random.Random(seed); L = []
    for i in range(n):
        y = lerp(y0, y1, (i/n)**1.2); L.append(nuvem((r.uniform(-larg, larg)*(.35+.65*y/y1), y, z+r.uniform(-3, 3)), r.uniform(*esc), seed+i, k=5, achat=.42))
    return L

def horizonte(z, dist=300, n=7, seed=5, esc=(.5, .9), arco=2.4, dirc=math.pi/2):
    r = random.Random(seed); base = montanha(res=70, o=7.7, seed=8); obs = [base]
    for i in range(n):
        a = dirc+(i/(n-1)-.5)*arco; d = dist*r.uniform(.8, 1.35); o = base if i == 0 else base.copy()
        if i: bpy.context.scene.collection.objects.link(o)
        e = r.uniform(*esc); o.location = (d*math.cos(a), d*math.sin(a), z); o.scale = (e, e, e*r.uniform(.8, 1.2)); o.rotation_euler = (0, 0, r.uniform(0, 6)); obs.append(o)
    return obs

# ---------- adereços ----------
def pedra(p, x, y, z, s, seed, m='rocha'):
    r = random.Random(seed); q = loft([(-.4*s, .5*s, .42*s, .16*s), (.1*s, .52*s*r.uniform(.8, 1.1), .45*s, .18*s, r.uniform(-.05, .05)*s), (.42*s*r.uniform(.7, 1.2), .3*s, .27*s, .12*s, r.uniform(-.1, .1)*s, 0)])
    p.add(q, M_(m), m=M.Rotation(r.uniform(0, 6), 4, 'Z'), d=(x, y, z))
def pinheiro(p, x, y, z, s=1, neve=False):
    p.add(loft([(-.3*s, .09*s, .09*s, .03*s), (.6*s, .07*s, .07*s, .02*s)]), mat('tronco_a', (104, 72, 50)), d=(x, y, z))
    for i, (zz, w) in enumerate(((.45, .62), (.95, .48), (1.4, .33))):
        p.add(loft([(zz*s, w*s, w*s, .2*s), ((zz+.62)*s, .1*s, .1*s, .04*s)]), mat('pinho', (58, 98, 72), .95) if not (neve and i) else mat('pinho_n', (214, 228, 236), .95), d=(x, y, z))
def moeda(nome='moeda', r=.09):
    p = Peca(); o = mat('ouro', (255, 196, 50), .28, metal=.35); a = [(math.cos(k*math.pi/6), math.sin(k*math.pi/6)) for k in range(12)]
    p.add(prisma([(r*x, r*z) for x, z in a], -.014, .014), o); p.add(prisma([(r*.68*x, r*.68*z) for x, z in a], -.02, .02), mat('ouro2', (240, 160, 30), .3, metal=.35)); return p.obj(nome, .004, 1)
def placa(x, y, z, linhas, larg=1.2, alt=.42, tam=.17, rumo=0, h=1.0, cor=(150, 100, 60), corTx=(255, 240, 214), seta=False):
    """placa de madeira de frente para -Y (rumo gira)"""
    p = Peca(); m = mat(f'pl{cor}', cor, .85); e = mat('poste', (104, 70, 46), .9)
    for sx in ((-1, 1) if larg > .95 else (0,)): p.add(caixa((sx*larg*.36, .05, h/2), (.08, .08, h+.1)), e)
    L, A = larg/2, alt/2; pol = [(-L, -A), (L, -A), (L+(alt*.5 if seta else 0), 0), (L, A), (-L, A)] if seta else [(-L, -A), (L, -A), (L, A), (-L, A)]
    p.add(prisma(pol, -.04, .04), m, d=(0, 0, h)); o = p.obj('placa', .012); R = M.Translation((x, y, z)) @ M.Rotation(rumo, 4, 'Z'); o.matrix_basis = R
    n = len(linhas); T = []
    for i, tx in enumerate(linhas):
        t = texto(tx, (0, 0, 0), tam if i == 0 or n == 1 else tam*(.86 if larg > 2 else .8), mat(f'tx{corTx}', corTx, .6, emit=.75), fonte=FONTE, prof=.008)
        t.matrix_basis = R @ M.Translation((0, -.055, h-tam*.04+((n-1)/2-i)*tam*1.12)) @ M.Rotation(math.pi/2, 4, 'X'); T.append(t)
    return [o]+T
def barraca(x, y, z, s=1, cor=(232, 112, 36), rumo=0):
    p = Peca(); m = mat(f'b{cor}', cor, .85); d = mat(f'b2{cor}', tuple(int(k*.72) for k in cor), .85); dn = mat('dentro', (60, 44, 48), .9)
    p.add(prisma([(-.95, 0), (.95, 0), (.62, .72), (0, 1.12), (-.62, .72)], -.95, .95), m); p.add(prisma([(-.42, 0), (.42, 0), (.0, .86)], -.97, -.93), dn)
    p.add(prisma([(-.99, -.02), (-.93, -.02), (-.60, .70), (0, 1.09), (0, 1.17), (-.66, .76)], -1.05, 1.05), d); p.add(prisma([(.99, -.02), (.93, -.02), (.60, .70), (0, 1.09), (0, 1.17), (.66, .76)], -1.05, 1.05), d)
    o = p.obj('barraca', .02); o.matrix_basis = M.Translation((x, y, z)) @ M.Rotation(rumo, 4, 'Z') @ M.Scale(s, 4); return o
def caixote(p, x, y, z, s=.5, r=0, cor=(164, 116, 72)):
    m = mat(f'cx{cor}', cor, .9); e = mat('cx_e', (112, 78, 50), .9); p.add(caixa((x, y, z+s/2), (s, s, s), r), m)
    for a in (.09, .91): p.add(caixa((x, y, z+s*a), (s*1.06, s*1.06, s*.13), r), e)
def corda(pts, r=.02, m=None):
    p = Peca(); n = len(pts); p.add(varre(pts, [r*2]*n, [r*2]*n, up=(.3, .8, .5)), m or mat('corda', (246, 190, 70), .8)); return p.obj('corda', 0)
def lanterna(x, y, z, e=30):
    p = Peca(); p.add(caixa((0, 0, .03), (.13, .13, .06)), mat('lt', (60, 60, 70))); p.add(caixa((0, 0, .13), (.10, .10, .14)), mat('luzq', (255, 200, 110), emit=5)); p.add(caixa((0, 0, .23), (.13, .13, .05)), mat('lt', (60, 60, 70)))
    o = p.obj('lant', .01); o.location = (x, y, z)
    if e: L = bpy.data.lights.new('p', 'POINT'); L.energy = e; L.color = lin((255, 180, 100))[:3]; L.shadow_soft_size = .12; q = bpy.data.objects.new('p', L); q.location = (x, y-.1, z+.45); bpy.context.scene.collection.objects.link(q)
    return o

# ---------- trilha em encosta: caminho segue +X subindo ----------
class Trilha:
    def __init__(s, incl=.22, alt=0, seed=1, x0=-16, x1=26, parede=1, larg=.95, res=(84, 60), y0=-26, y1=24, arvores=True):
        """alt 0=vale verde, .5=rocha, 1=neve. parede=+1 encosta atrás (y+), 0 = crista com vista dos dois lados"""
        s.incl, s.seed = incl, seed
        def fn(x, y):
            c = s.h(x); a = abs(y); k = suave(a, larg*.8, larg*2.4); nz = n2(x, y, .32, seed)*1.0+n2(x, y, .9, seed+4)*.35
            if y > 0: z = (y-larg)*1.05*parede+nz*1.3 if parede else -(y-larg)*.85+nz
            else: z = -(a-larg)*(.95 if parede else .8)+nz*.9
            if y > 0 and parede: z += 1.1*parede*suave(y, larg*1.1, larg*2.2)
            return c+(z*k if a > larg*.8 else 0)+n2(x, y, 1.7, seed)*.035*(1-k)
        s.fn = fn
        def cor(x, y, z, nz, r):
            if abs(y) < larg*1.02: return 'trilha' if alt < .8 else ('neve' if r < .93 else 'rochaq')
            if alt < .3: return ('grama' if r < .6 else 'grama2') if nz > .55 else ('rocha' if r < .6 else 'rochaq')
            if alt < .8: return ('rochaq' if r < .35 else 'rocha') if nz > .6 and r < .85 else ('rocha2' if r < .7 else 'rocha')
            return 'neve' if nz > .50 else ('rocha' if r < .6 else 'rocha2')
        ob = terreno(fn, (x0, x1), (y0, y1), res[0], res[1], cor, seed=seed); r = random.Random(seed); p = Peca()
        for i in range(46):
            x = r.uniform(x0+1, x1-1); sd = -1 if r.random() < .5 else 1; y = sd*(larg+r.uniform(.12, .5)); pedra(p, x, y, fn(x, y), r.uniform(.14, .42), seed*100+i, 'rocha' if alt < .8 or i % 3 else 'neve')
        if arvores and alt < .8:
            for i in range(26 if alt < .3 else 8):
                x = r.uniform(x0, x1); y = r.choice((-1, 1))*r.uniform(2.6, 9); y = -abs(y)-1.5 if not parede and y < 0 else y
                pinheiro(p, x, y, fn(x, y)-.1, r.uniform(.8, 1.5))
        p.obj('pedras', .015, 1)
    def h(s, x): return s.incl*x+.10*math.sin(x*.7+s.seed)
    def chao(s, x, y): return s.h(x)
    def pos(s, x0, y=0): return lambda d: (x0+d, y, s.h(x0+d))

# ---------- platô (acampamentos e mirantes) ----------
def plato(alt=.5, seed=3, raio=5.2, frente=1.0, fundo=0.0, res=80, ext=26):
    """chão plano em z=0 no centro; cai ao redor; fundo>0 ergue parede atrás (y+)"""
    def fn(x, y):
        r = math.hypot(x*.8, y*(1 if y > 0 else frente)); k = suave(r, raio*.85, raio*1.25); nz = n2(x, y, .3, seed)*1.4+n2(x, y, .8, seed)*.4
        z = -(r-raio)*.85+nz
        if fundo and y > 0: z = lerp(z, (r-raio)*fundo+nz+1.0, suave(y, 1.5, 4))
        return z*k+n2(x, y, 1.3, seed)*.04
    def cor(x, y, z, nz, r):
        if math.hypot(x*.8, y) < raio*.95: return ('trilha' if r < .75 else 'terra') if alt < .8 else ('neve' if r < .965 else 'rocha')
        if alt < .3: return 'grama' if nz > .55 else 'rocha'
        if alt < .8: return 'rocha' if r < .45 else ('rocha2' if r < .8 else 'rochaq')
        return 'neve' if nz > .5 else ('rocha' if r < .6 else 'rocha2')
    terreno(fn, (-ext, ext), (-ext, ext), res, res, cor, seed=seed); return fn

def parede(seed=6):
    """paredão vertical irregular (face para -Y), com ressaltos nevados"""
    def fn(x, y): return .30*n2(x, y, .55, seed)+.16*n2(x, y, 1.5, seed+2)+.10*math.sin(y*2.1+n2(x, 0, .5)*3)+.9*suave(abs(x-.3), 2.4, 6)*(.6+n2(x, y, .3, 9))-.05
    def cor(x, y, z, nz, r):
        return 'neve' if (fn(x, y+.35)-fn(x, y-.05)) < -.17 and r < .8 else ('rocha' if r < .5 else ('rocha2' if r < .8 else 'rochaq'))
    o = terreno(fn, (-9, 9), (-9, 15), 34, 44, cor, 'parede', seed=seed); o.matrix_basis = M.Rotation(math.pi/2, 4, 'X'); return o

# ---------- sala Veltro ----------
def sala():
    p = Peca(); ch = mat('sala_ch', (40, 42, 70), .4); pa = mat('sala_pa', (46, 54, 98), .8); pr = mat('sala_pr', (28, 32, 56), .5)
    p.add(caixa((0, 0, -.05), (14, 12, .1)), ch); p.add(caixa((0, 3.1, 4.5), (14, .2, 9.4)), pa)
    for x in range(-6, 7): p.add(caixa((x*1.0, 2.98, 4.5), (.06, .08, 9.4)), pr)
    p.add(caixa((-5, 0, 2.5), (.2, 12, 5.4)), pa); p.add(caixa((5, 0, 2.5), (.2, 12, 5.4)), pa)
    p.obj('sala', 0); q = Peca()
    q.add(caixa((0, 2.92, 4.42), (7.5, .05, .05)), mat('neon', (90, 130, 255), emit=5)); q.add(caixa((0, 2.92, .06), (9, .05, .05)), mat('neon2', (255, 160, 70), emit=4)); q.obj('neon', 0)
    d = Peca(); md = mat('mesa', (112, 78, 62), .5)
    d.add(caixa((0, 2.0, .80), (4.6, .85, .07)), md)
    for x in (-2.1, 2.1): d.add(caixa((x, 2.0, .39), (.08, .75, .78)), pr)
    d.add(caixa((-.0, 1.75, .85), (.7, .22, .03)), pr); d.add(caixa((.55, 1.75, .85), (.1, .16, .04)), pr)
    d.add(caixa((1.5, 1.85, .93), (.10, .10, .16)), mat('caneca', (240, 160, 60))); d.obj('mesa', .012)
    return [Monitor(-1.52, 2.62, 1.72, 1.42, .95, 11, .16), Monitor(0, 2.72, 1.80, 1.55, 1.08, 12), Monitor(1.52, 2.62, 1.72, 1.42, .95, 13, -.16),
            Monitor(-1.05, 2.78, 2.98, 2.0, 1.12, 14, .04), Monitor(1.05, 2.78, 2.98, 2.0, 1.12, 15, -.04)]

class Monitor:
    """monitor com velas que andam (deslocam) no tempo"""
    def __init__(s, x, y, z, w, h, seed, rumo=0):
        s.w, s.h, r = w, h, random.Random(seed); s.R = M.Translation((x, y, z)) @ M.Rotation(rumo, 4, 'Z')
        p = Peca(); p.add(caixa((0, .03, 0), (w+.07, .06, h+.07)), mat('moldura', (16, 16, 24), .4)); p.add(caixa((0, .10, -h*.5), (.12, .06, h*.4)), mat('moldura', (16, 16, 24), .4)); p.obj('mon', .012).matrix_basis = s.R
        g = Peca(); g.add(caixa((0, -.003, 0), (w, .004, h)), mat('tela', (13, 20, 40), emit=1.0))
        for k in range(1, 5): g.add(caixa((0, -.007, -h/2+h*k/5), (w, .002, .004)), mat('grade', (44, 58, 96), emit=.8))
        g.obj('tela', 0).matrix_basis = s.R
        v, s.v = r.uniform(-.1, .1), []
        for i in range(90):
            a = v; v = v*.985+r.gauss(.004, .07); s.v.append((a, v, max(a, v)+abs(r.gauss(0, .03)), min(a, v)-abs(r.gauss(0, .03))))
        s.n = 26; s.ob = []
        for c, k in (('alta', (46, 214, 140)), ('baixa', (246, 84, 92))):
            me = bpy.data.meshes.new(c); o = bpy.data.objects.new(c, me); me.materials.append(mat(c, k, emit=1.5)); bpy.context.scene.collection.objects.link(o); o.matrix_basis = s.R; s.ob.append(o)
        me = bpy.data.meshes.new('media'); s.med = bpy.data.objects.new('media', me); me.materials.append(mat('media', (255, 196, 80), emit=1.5)); bpy.context.scene.collection.objects.link(s.med); s.med.matrix_basis = s.R; s.k = -1
    def tempo(s, t):
        """rolagem contínua: nada de o gráfico inteiro pular uma vela de uma vez"""
        k = t*.75; i0 = int(k) % 50; f = k % 1; n = s.n; D = s.v[i0:i0+n+1]; dx = s.w*.94/n; e = s.w*.47; cres = suave(f, 0, .5)
        a, b, hi, lo = D[-1]; c = lerp(a, b, f)+.03*math.sin(t*5+s.w)*4*f*(1-f); D = D[:-1]+[(a, c, max(a, c, lerp(a, hi, f)), min(a, c, lerp(a, lo, f)))]
        faixa = lambda q: (min(v[3] for v in q), max(v[2] for v in q)); r0, r1 = faixa(s.v[i0:i0+n]), faixa(s.v[i0+1:i0+n+1]); mn, mx = lerp(r0, r1, suave(f))
        H = s.h*.80; Z = lambda v: max(-H*.56, min(H*.56, (v-mn)/(mx-mn+1e-6)*H-H/2)); g = [([], []), ([], [])]; med = []
        for i, (o, c, hi, lo) in enumerate(D):
            x = -e+(i+.5-f)*dx; lg = 1
            if i == 0: lg = 1-f; x = max(x, -e-.2*dx)
            if i == n: lg = cres; x = min(x, e+.2*dx)
            q = g[0 if c >= o else 1]; z0, z1 = sorted((Z(o), Z(c))); z1 = max(z1, z0+.008)
            if lg > .02:
                for cx in (caixa((x, -.012, (z0+z1)/2), (dx*.66*lg, .008, z1-z0)), caixa((x, -.010, (Z(hi)+Z(lo))/2), (dx*.12*lg, .006, Z(hi)-Z(lo)+.002))):
                    m = len(q[0]); q[0].extend(cx[0]); q[1].extend(tuple(j+m for j in f_) for f_ in cx[1])
            h = [v[1] for v in s.v[max(0, i0+i-6):i0+i]]+[c]; med.append((x, -.018, Z(sum(h)/len(h))))
        med[-1] = lerp(med[-2], med[-1], max(.01, cres)); med[0] = lerp(med[0], med[1], min(.99, f))
        for o, (v, f_) in zip(s.ob, g):
            o.data.clear_geometry(); o.data.from_pydata(v, [], f_)
        s.med.data.clear_geometry(); v, f_ = varre(med, [.012]*len(med), [.004]*len(med), up=(0, -1, 0)); s.med.data.from_pydata(v, [], f_)
