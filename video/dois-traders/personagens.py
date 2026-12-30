"""Bonecos: Thiago (referência), trader do capital próprio e equipe do acampamento.
Cada osso é um objeto rígido; a pose é calculada por cinemática direta/IK a cada quadro."""
import math
from lib import *

QUADRIL, PESCOCO = .72, 1.34
CABECA = .94
COXA, CANELA, TORNOZ = .25, .28, .19
BRACO, ANTEB = .27, .235

def _cabeca_secs(e=0):
    return [(.04-e, .15+e, .15+e, .05), (.09-e*.5, .205+e, .20+e, .055), (.16, .24+e, .232+e, .055),
            (.42, .24+e, .235+e, .055), (.50+e, .235+e, .23+e, .06), (.565+e, .19+e, .19+e, .06)]

class Boneco:
    def __init__(s, tipo='thiago', mochila=None):
        s.tipo = tipo; P = s.P = {}
        C = dict(
            thiago=dict(pele=(250, 192, 140), cabelo=(80, 51, 47), camisa=(72, 62, 76), calca=(90, 77, 86), manga=(82, 70, 82)),
            azul=dict(pele=(236, 178, 134), cabelo=(150, 98, 52), camisa=(38, 104, 214), calca=(58, 88, 140), manga=(38, 104, 214)),
            equipe1=dict(pele=(205, 142, 98), cabelo=(45, 34, 32), camisa=(232, 112, 36), calca=(74, 78, 88), manga=(232, 112, 36)),
            equipe2=dict(pele=(244, 192, 152), cabelo=(196, 132, 62), camisa=(232, 112, 36), calca=(74, 78, 88), manga=(232, 112, 36)),
        )[tipo]
        m = {k: mat(f'{tipo}_{k}', v, .75) for k, v in C.items()}
        branco = mat('tenis_branco', (238, 230, 226), .6); escuro = mat('tenis_escuro', (58, 50, 56), .6)
        olho = mat('olho', (26, 22, 26), .25); brilho = mat('olho_brilho', (255, 255, 255), .3, emit=.9)
        th = tipo == 'thiago'
        # ---- cabeça (origem no pescoço; frente = -Y)
        p = Peca(); p.add(loft(_cabeca_secs()), m['pele'])
        p.add(loft([(-.06, .075, .075, .02), (.08, .075, .075, .02)]), m['pele'])
        for sx in (-1, 1):
            p.add(loft([(.185, .025, .045, .015), (.205, .04, .062, .02), (.30, .045, .066, .02), (.325, .03, .05, .02)]), m['pele'], d=(sx*.268, .02, 0))
        p.add(loft([(.232, .038, .03, .008), (.275, .034, .02, .008)]), m['pele'], d=(0, -.245, 0))
        if th:
            jan = [(.180, .50), (.247, .43), (.247, .262), (.215, .230), (.140, .210), (.141, .235), (.115, .256)]
            jan = jan + [(-x, z) for x, z in reversed(jan)]
            boca = [(.1, .212), (.1, .168), (.082, .146), (.048, .146), (.048, .176)]
            boca = boca + [(-x, z) for x, z in reversed(boca)]
            nuca = [(.06, -.2), (.4, -.2), (.4, .20), (.09, .20), (.06, .10)]
            casca = corta(loft(_cabeca_secs(.012)), [prisma(jan, -.5, -.12), prisma(boca, -.5, -.12), prisma(nuca, -.5, .5, 'x'), loft(_cabeca_secs(-.004))])
            p.add(casca, m['cabelo'])
        else:
            cap = [(-.3, .47), (-.3, .8), (.4, .8), (.4, .22), (.12, .22), (.10, .36), (-.06, .36), (-.09, .47)]
            jan = [(-.5, -.3), (-.5, .465), (-.10, .465), (-.07, .30), (.09, .28), (.10, .19), (.5, .19), (.5, -.3)]
            p.add(corta(loft(_cabeca_secs(.014)), [prisma(jan, -.5, .5, 'x'), loft(_cabeca_secs(-.004))]), m['cabelo'])
        s._cabelo(p, m['cabelo'])
        P['cabeca'] = p.obj('cabeca', .009)
        # olhos, sobrancelhas, boca (móveis)
        for i, sx in enumerate((-1, 1)):
            q = Peca(); q.add(loft([(-.052, .016, .008, .005), (-.038, .031, .009, .006), (.038, .031, .009, .006), (.052, .016, .008, .005)]), olho)
            P[f'olho{i}'] = q.obj('olho', .003, 1)
            q = Peca(); q.add(prisma([(.013*math.cos(a*math.pi/4), .015*math.sin(a*math.pi/4)) for a in range(8)], -.004, .004), brilho)
            P[f'brilho{i}'] = q.obj('brilho', 0)
            q = Peca(); hh = .024 if th else .017
            pol = [(-.06, -hh), (.06, -hh), (.06, hh*.3), (.035, hh), (-.06, hh)]
            q.add(prisma([(sx*x, z) for x, z in pol], -.012, .012), m['cabelo'])
            P[f'sobr{i}'] = q.obj('sobr', .005)
        arco = [(-.052+.104*k/8) for k in range(9)]
        q = Peca(); esp = .0045 if th else .006
        pts = [(x, .16*0+5.2*x*x*.9-.012) for x in arco]
        q.add(prisma([(x, z-esp) for x, z in pts]+[(x, z+esp) for x, z in reversed(pts)], -.004, .004), mat('boca', (112, 58, 50), .7)); P['sorriso'] = q.obj('sorriso', 0)
        q = Peca(); q.add(prisma([(.040*math.cos(a*math.pi/6), .016*math.sin(a*math.pi/6)) for a in range(12)], -.004, .004), mat('boca_int', (92, 30, 32), .7)); P['fala'] = q.obj('fala', 0)
        # ---- tronco (origem no quadril)
        p = Peca()
        p.add(loft([(.06, .185, .115, .04), (.30, .195, .125, .045), (.50, .20, .125, .05), (.575, .15, .10, .05), (.60, .09, .085, .03)]), m['camisa'])
        p.add(loft([(-.075, .10, .10, .03), (-.02, .185, .125, .035), (.11, .19, .125, .035)]), m['calca'])
        if th: s._colete(p)
        elif tipo != 'azul':
            f = mat('faixa', (250, 220, 120), .6); p.add(loft([(.27, .2, .131, .045), (.31, .2, .131, .045)]), f)
            p.add(loft([(.56, .12, .115, .04), (.66, .13, .12, .04)]), m['camisa'])
        P['tronco'] = p.obj('tronco', .01)
        # ---- braços
        for i, sx in enumerate((-1, 1)):
            p = Peca()
            p.add(loft([(-.215, .092, .10, .03), (-.205, .097, .105, .03), (-.05, .078, .09, .035), (.045, .045, .06, .03)]), m['manga'])
            p.add(loft([(-BRACO-.035, .048, .052, .02), (-BRACO+.01, .062, .066, .022), (-.17, .066, .07, .022)]), m['pele']); P[f'braco{i}'] = p.obj('braco', .009)
            p = Peca(); p.add(loft([(-ANTEB+.02, .047, .052, .016), (-.12, .058, .062, .02), (.0, .062, .066, .022), (.045, .045, .05, .02)]), m['pele'])
            if th and sx == 1:
                r = mat('relogio', (38, 34, 40), .4); p.add(loft([(-.205, .056, .061, .018), (-.17, .056, .061, .018)]), r)
                p.add(caixa((.066, 0, -.188), (.026, .072, .07)), r); p.add(caixa((.081, 0, -.188), (.004, .052, .05)), mat('visor', (60, 66, 84), .2))
            P[f'anteb{i}'] = p.obj('anteb', .008)
            p = Peca(); p.add(loft([(-.115, .032, .036, .014), (-.09, .044, .05, .016), (-.02, .046, .052, .016), (.02, .036, .042, .014)]), m['pele'])
            p.add(loft([(-.075, .014, .017, .005), (-.01, .016, .019, .006)]), m['pele'], d=(-sx*.02, -.058, 0)); P[f'mao{i}'] = p.obj('mao', .008)
            p = Peca(); p.add(caixa((0, 0, -.045), (.030, .032, .13)), m['pele']); P[f'dedo{i}'] = p.obj('dedo', .006)
        # ---- pernas
        for i, sx in enumerate((-1, 1)):
            p = Peca(); p.add(loft([(-COXA-.03, .092, .098, .03), (-.12, .1, .112, .032), (.05, .096, .115, .035)]), m['calca'])
            if th: p.add(prisma([(-.075, -.03), (-.075, -.12), (.03, -.135), (.075, -.10), (.075, -.02)], -.118, -.095), m['calca'])
            P[f'coxa{i}'] = p.obj('coxa', .01)
            p = Peca(); p.add(loft([(-CANELA+.03, .080, .085, .028), (-.17, .096, .1, .03), (-.03, .097, .1, .03), (.03, .085, .09, .03)]), m['calca'])
            p.add(loft([(-CANELA-.01, .102, .105, .028), (-CANELA+.065, .104, .107, .028)]), m['calca']); P[f'canela{i}'] = p.obj('canela', .01)
            P[f'pe{i}'] = s._tenis(sx, branco, escuro if th else mat('tenis_cinza', (120, 74, 48) if tipo == 'azul' else (62, 54, 50), .7), th).obj('pe', .008)
        s.mochila = None
        if mochila: s.por_mochila(mochila)

    def _cabelo(s, p, m):
        if s.tipo == 'thiago':
            p.add(loft([(.44, .245, .22, .06, 0, .03), (.53, .245, .225, .07, 0, .03), (.60, .19, .18, .07, 0, .03)]), m)
            # mechas do topo: sobem da testa e varrem para trás
            for x, h, w, dx, y0 in ((-.185, .60, .115, -.02, -.20), (-.095, .625, .115, -.02, -.235), (.0, .665, .12, -.03, -.25), (.095, .65, .11, -.02, -.245), (.185, .61, .105, 0, -.21)):
                pts = [(x, y0+.01, .505), (x+dx*.3, y0-.022, .56), (x+dx, y0+.045, h), (x+dx*1.5, y0+.17, h+.008), (x+dx*1.5, .08, h-.02), (x+dx, .20, .52), (x, .25, .42)]
                p.add(varre(pts, [w*.9, w, w*1.02, w*1.05, w*1.08, w, w*.7], [.06, .085, .10, .11, .11, .10, .05], up=(0, -.6, .8)), m)
            # laterais varridas
            for sx in (-1, 1):
                p.add(varre([(sx*.225, -.19, .485), (sx*.265, -.10, .53), (sx*.275, .04, .515), (sx*.26, .17, .455), (sx*.21, .26, .38)], [.06, .09, .10, .09, .05], [.07, .11, .125, .12, .07], up=(0, 0, 1)), m)
                p.add(varre([(sx*.24, -.05, .44), (sx*.27, .05, .435), (sx*.262, .16, .37), (sx*.215, .25, .29)], [.03, .06, .07, .05], [.05, .10, .11, .06], up=(0, 0, 1)), m)
            for x in (-.12, 0, .12):
                p.add(varre([(x, .20, .52), (x, .275, .43), (x, .265, .32), (x, .235, .22)], [.12, .13, .125, .09], [.07, .08, .07, .04], up=(0, 1, .2)), m)
        elif s.tipo == 'azul':
            p.add(loft([(.45, .25, .235, .07, 0, .01), (.54, .25, .235, .08, 0, .01), (.60, .18, .17, .07, 0, .02)]), m)
            for x, y, w, a in ((-.15, -.23, .14, .06), (-.02, -.245, .15, .06), (.12, -.235, .15, .06)):
                p.add(varre([(x-.05, y+.10, .59), (x, y+.01, .57), (x+a, y-.02, .49), (x+a*1.4, y-.018, .445)], [w, w, w*.8, w*.3], [.07, .08, .06, .03], up=(0, -.8, .6)), m)
        elif s.tipo == 'equipe1':
            t = mat('gorro', (46, 60, 92), .9)
            p.add(loft([(.40, .262, .255, .07), (.47, .268, .262, .07), (.475, .25, .245, .07), (.57, .23, .225, .08), (.64, .13, .13, .06)]), t); p.add(loft([(.63, .05, .05, .02), (.70, .05, .05, .02)]), mat('pompom', (240, 230, 220)))
        else:
            t = mat('capacete', (250, 200, 60), .4)
            p.add(loft([(.44, .275, .27, .09), (.52, .27, .265, .09), (.60, .21, .21, .08), (.645, .11, .11, .05)]), t); p.add(caixa((0, -.28, .49), (.09, .03, .06)), mat('lanterna_cap', (255, 250, 220), emit=2))

    def _colete(s, p):
        c = mat('colete', (94, 80, 92), .7); L = (.085, .8)
        frente = prisma([(-.082, -.2), (.082, -.2), (.098, .9), (-.098, .9)], -.5, 0)
        zs = [-.005, .115, .225, .325, .425, .53]
        for a, b in zip(zs, zs[1:]):
            w = .238 if a > .1 else .228
            top = b > .5
            secs = [(a, w-.012, .143, .045), (a+.016, w+.004, .16, .05), (b-.016, w+.004-(.012 if top else 0), .16, .05), (b, w-.012-(.02 if top else 0), .143, .045)]
            p.add(corta(loft(secs), [frente]), c)
        p.add(corta(loft([(.51, .215, .148, .05), (.56, .20, .14, .05), (.595, .13, .12, .04)]), [frente]), c)
        for sx in (-1, 1):  # vivos da abertura
            p.add(varre([(sx*.088, -.158, .005), (sx*.092, -.166, .25), (sx*.098, -.160, .50), (sx*.108, -.135, .60)], [.02]*4, [.028]*4, up=(0, -1, 0)), c)
        ext = loft([(.545, .155, .135, .05), (.60, .16, .145, .05), (.69, .172, .155, .05), (.70, .165, .148, .05)])
        inte = loft([(.45, .11, .10, .035), (.60, .118, .105, .035), (.8, .14, .125, .04)])
        p.add(corta(ext, [inte, prisma([(-.085, .4), (.085, .4), (.14, .9), (-.14, .9)], -.5, 0)]), c)

    def _tenis(s, sx, br, es, th):
        p = Peca(); b = -TORNOZ
        p.add(loft([(b, .083, .155, .04, 0, -.045), (b+.055, .086, .158, .04, 0, -.045)]), br)
        p.add(loft([(b+.05, .076, .145, .035, 0, -.042), (b+.095, .074, .14, .035, 0, -.042), (b+.125, .07, .10, .03, 0, -.005), (b+.19, .062, .072, .025, 0, .025)]), es)
        def rampa(y0, z0, y1, z1, w, e):
            return varre([(0, y0, z0), (0, y1, z1)], [w, w], [e, e])
        p.add(prisma([(-.045, 0), (.045, 0), (.058, .001), (.05, .014), (-.05, .014), (-.058, .001)], -.03, .03), br, m=M.Translation((0, -.142, b+.108)) @ M.Rotation(.5, 4, 'X') @ M.Diagonal((1.05, 1.3, 1, 1)))
        for y, z in ((-.085, b+.142), (-.052, b+.172)):
            p.add(caixa((0, 0, 0), (.098, .042, .024)), br, m=M.Translation((0, y, z)) @ M.Rotation(.72, 4, 'X'))
        if th:
            for k in (-1, 1):
                x0, x1 = (.071, .079) if k > 0 else (-.079, -.071)
                p.add(prisma([(-.065, b+.055), (.035, b+.055), (.045, b+.10), (.068, b+.128), (.02, b+.122), (-.02, b+.140), (-.055, b+.105)], x0, x1, 'x'), br)
                x0, x1 = (.078, .083) if k > 0 else (-.083, -.078)
                p.add(prisma([(-.045, b+.112), (-.030, b+.082), (0, b+.072), (.03, b+.086), (.055, b+.114), (.018, b+.098), (-.012, b+.096), (-.028, b+.108)], x0, x1, 'x'), es)
        return p

    # ---------- mochilas ----------
    def por_mochila(s, tipo):
        s.tira_mochila(); p = Peca()
        def alcas(c):
            for sx in (-1, 1):
                p.add(varre([(sx*.13, .17, .56), (sx*.135, .02, .625), (sx*.135, -.13, .585), (sx*.14, -.185, .45), (sx*.155, -.175, .28), (sx*.21, -.06, .17), (sx*.18, .15, .13)], [.045]*7, [.022]*7, up=(1, 0, 0) if 0 else (0, 0, 1)), c)
        if tipo == 'pequena':
            c = mat('moch_p', (150, 96, 52), .85); d = mat('moch_p2', (104, 64, 38), .85); alcas(d)
            p.add(loft([(.16, .125, .055, .03), (.20, .14, .07, .03), (.42, .14, .07, .03), (.48, .11, .05, .03)]), c, d=(0, .21, 0))
            p.add(caixa((0, .295, .27), (.18, .04, .12)), d); p.add(caixa((0, .287, .40), (.05, .02, .05)), mat('fivela', (220, 180, 90), .4))
        else:
            c = mat('moch_g', (214, 92, 40), .8); d = mat('moch_g2', (58, 60, 74), .8); y = mat('corda', (246, 190, 70), .8); alcas(d)
            p.add(loft([(.02, .16, .075, .03), (.08, .19, .10, .04), (.55, .19, .10, .04), (.62, .15, .08, .04)]), c, d=(0, .265, 0))
            p.add(loft([(.61, .17, .09, .04), (.69, .175, .10, .04), (.73, .12, .06, .04)]), d, d=(0, .265, 0))
            p.add(caixa((0, .385, .24), (.25, .06, .22)), d)
            for sx in (-1, 1): p.add(caixa((sx*.21, .265, .20), (.06, .13, .22)), d)
            rolo = loft([(-.24, .062, .062, .03), (.24, .062, .062, .03)]); p.add(rolo, mat('isolante', (70, 150, 150), .9), m=M.Translation((0, .28, -.05)) @ M.Rotation(math.pi/2, 4, 'Y'))
            for k in range(3): p.add(aro(.085-.004*k, .016, 12), y, m=M.Translation((.245+.02*k, .27, .47)) @ M.Rotation(math.pi/2, 4, 'Y'))
            cb = mat('cabo', (120, 78, 46), .8); ac = mat('aco', (190, 200, 212), .3, metal=.6)
            p.add(caixa((-.13, .40, .42), (.028, .028, .50)), cb); p.add(prisma([(-.12, .64), (-.02, .68), (.10, .66), (.10, .70), (-.02, .72), (-.10, .69)], .388, .412), ac, d=(-.13, 0, 0))
            if tipo == 'mega':
                p.add(loft([(-.2, .05, .05, .02), (.2, .05, .05, .02)]), mat('saco', (84, 140, 220), .85), m=M.Translation((0, .28, .79)) @ M.Rotation(math.pi/2, 4, 'Y'))
                p.add(caixa((.15, .39, .52), (.05, .05, .11)), mat('garrafa', (90, 190, 235), .3))
        s.mochila = p.obj('mochila', .009); s.P['mochila'] = s.mochila
    def tira_mochila(s):
        if s.mochila: bpy.data.objects.remove(s.mochila); del s.P['mochila']; s.mochila = None

    # ---------- pose ----------
    def pose(s, pos=(0, 0, 0), rumo=0, agacha=0, inclina=0, tomba=0, gira=0, cab=(0, 0, 0), maos=(None, None), pes=(None, None),
             fala=0, pisca=0, sorriso=1, sobr=0, dedo=(0, 0), polo=(None, None), escala=1, resp=0, mao_rot=(None, None), olhar=(0, 0)):
        """rumo 0 = olha para -Y. maos: alvo no espaço do tronco (origem no quadril) ou None=solta, 'bolso', 'cintura', ou ('m', Vector) no mundo.
        pes: posição da sola no espaço da raiz (x,y,z[,pitch])."""
        R = M.Translation(pos) @ M.Rotation(rumo, 4, 'Z') @ M.Scale(escala, 4); Ri = R.inverted()
        def put(n, m): s.P[n].matrix_basis = R @ m
        T = M.Translation((0, 0, QUADRIL-agacha)) @ M.Rotation(gira, 4, 'Z') @ M.Rotation(inclina, 4, 'X') @ M.Rotation(tomba, 4, 'Y')
        put('tronco', T)
        if s.mochila: put('mochila', T)
        yaw, pit, rol = cab
        H = T @ M.Translation((0, 0, PESCOCO-QUADRIL+resp*.004)) @ M.Rotation(-inclina*.6, 4, 'X') @ M.Rotation(yaw, 4, 'Z') @ M.Rotation(pit, 4, 'X') @ M.Rotation(rol, 4, 'Y') @ M.Scale(CABECA, 4)
        put('cabeca', H); s.H = R @ H
        yf = -.237
        for i, sx in enumerate((-1, 1)):
            e = max(.08, 1-pisca); ox, oz = olhar
            put(f'olho{i}', H @ M.Translation((sx*.095+ox*.012, yf, .325+oz*.01)) @ M.Diagonal((1, 1, e, 1)))
            put(f'brilho{i}', H @ M.Translation((sx*.095+.012+ox*.016, yf-.011, .345+oz*.012)) @ M.Scale(1 if pisca < .5 else .01, 4))
            put(f'sobr{i}', H @ M.Translation((sx*.108, yf-.003, .413+sobr*.018)) @ M.Rotation(sx*sobr*.12, 4, 'Y'))
        zb = .192 if s.tipo == 'thiago' else .165
        k = min(1, max(0, fala)); esc = 1 if s.tipo == 'thiago' else 1.25
        put('sorriso', H @ M.Translation((0, yf, zb+.004)) @ M.Diagonal((esc, 1, max(.05, sorriso)*(1 if s.tipo != 'thiago' else .8), 1)) if k < .12 else M.Translation((0, 0, .9)) @ M.Scale(.01, 4))
        put('fala', H @ M.Translation((0, yf-.001, zb+.002)) @ M.Diagonal((esc*(1-.2*k), 1, .25+.75*k, 1)) if k >= .12 else M.Translation((0, 0, .9)) @ M.Scale(.01, 4))
        Tr = T.to_3x3(); bx, by = Tr.col[0].copy(), Tr.col[1].copy()
        for i, sx in enumerate((-1, 1)):
            S = T @ V((sx*.272, 0, .50)); a = maos[i]; po = polo[i]
            if a is None: a = (sx*.32, -.03, .02)
            elif a == 'bolso': a = (sx*.268, -.07, .085); po = po or (sx*1.6, .5, 0)
            elif a == 'cintura': a = (sx*.235, -.08, .10); po = po or (sx*1.6, .5, 0)
            A = Ri @ V(a[1]) if a[0] == 'm' else T @ V(a)
            po = Tr @ V(po or (sx*.45, 1, -.25))
            E, W = ik(S, A, BRACO, ANTEB, po)
            put(f'braco{i}', osso(S, E, bx, by)); put(f'anteb{i}', osso(E, W, bx, by))
            d = (W-E).normalized()
            mr = mao_rot[i]
            w = 0 if mr is None else (mr[3] if len(mr) > 3 else 1)  # 4º valor = peso, para a mão girar aos poucos
            hm = osso(W, W+(d if w <= 0 else d*(1-w)+(Tr @ V(mr[:3])).normalized()*w), bx, by)
            esconde = a and maos[i] == 'bolso'
            put(f'mao{i}', hm)
            put(f'dedo{i}', hm @ M.Translation((0, -.02, -.10)) @ M.Scale(max(.01, dedo[i]), 4))
        fr = V((0, -1, 0))
        for i, sx in enumerate((-1, 1)):
            q = V((sx*.108, 0, QUADRIL-agacha)); q = M.Rotation(gira*.5, 3, 'Z') @ q
            f = pes[i] or (sx*.115, 0, 0); pit = f[3] if len(f) > 3 else 0; yw = f[4] if len(f) > 4 else sx*.12
            F = M.Translation(f[:3]) @ M.Rotation(yw, 4, 'Z') @ M.Rotation(pit, 4, 'X') @ M.Translation((0, 0, TORNOZ))
            K, A = ik(q, F.translation, COXA, CANELA, fr)
            put(f'coxa{i}', osso(q, K, V((1, 0, 0)), V((0, 1, 0)))); put(f'canela{i}', osso(K, A, V((1, 0, 0)), V((0, 1, 0))))
            put(f'pe{i}', M.Translation(A-F.translation) @ F)

    def anda(s, pos_fn, d, passo=.42, rumo=None, balanco=1.0, chao=None, pare=0, **k):
        """Caminhada: d = distância percorrida; pos_fn(d) -> (x,y,z); chao(x,y)->z apoia os pés."""
        p = V(pos_fn(d)); q = V(pos_fn(d+.05)); dirv = (q-p); h = math.atan2(dirv.x, -dirv.y) if rumo is None else rumo
        incl = dirv.z/max(1e-4, math.hypot(dirv.x, dirv.y))
        fase = d/(2*passo); R = M.Translation(p) @ M.Rotation(h, 4, 'Z'); Ri = R.inverted(); pes = []
        for i, sx in enumerate((-1, 1)):
            u = (fase+.5*i) % 1
            if u < .55: y = lerp(-passo*.55, passo*.55, u/.55); z = 0; pit = lerp(-.18, .30, u/.55)*balanco*.6
            else:
                w = (u-.55)/.45; y = lerp(passo*.55, -passo*.55, suave(w)); z = math.sin(w*math.pi)*(.09+.12*abs(incl)); pit = lerp(.45, -.25, w)*balanco*.6
            pw = R @ V((sx*.105, y, 0)); gz = chao(pw.x, pw.y) if chao else p.z-y*incl
            pes.append((sx*.105, y, gz-p.z+z, pit))
        b = abs(math.sin(fase*2*math.pi)); sw = math.cos(fase*2*math.pi)*balanco
        kw = dict(agacha=.045+.03*b+.12*abs(incl)*.4, inclina=.10+.30*max(0, incl), gira=.10*sw, pes=pes,
                  maos=((-.31, -.06+.17*sw, .06+.05*abs(sw)), (.31, -.06-.17*sw, .06+.05*abs(sw))))
        kw.update({a: b for a, b in k.items() if a != 'maos'})
        if 'maos' in k: kw['maos'] = tuple(n if n is not None else o for n, o in zip(k['maos'], kw['maos']))
        if pare > 0:  # assenta do passo para a pose parada, sem estalo
            kw['pes'] = [tuple(lerp(a, (sx*.115, 0, 0, 0), pare)) for sx, a in zip((-1, 1), pes)]
            kw['maos'] = tuple(lerp(a, (sx*.32, -.03, .02), pare) if a[0] != 'm' else a for sx, a in zip((-1, 1), kw['maos']))
            for c in ('agacha', 'inclina', 'gira'): kw[c] *= 1-pare
        s.pose(tuple(p), h, **kw)

def aro(r, e, n=12):
    vs, fs = [], []
    for i in range(n):
        a = 2*math.pi*i/n
        for j in range(4):
            b = math.pi/2*j; q = r+e*math.cos(b); vs.append((q*math.cos(a), q*math.sin(a), e*math.sin(b)))
    for i in range(n):
        for j in range(4):
            fs.append((i*4+j, ((i+1) % n)*4+j, ((i+1) % n)*4+(j+1) % 4, i*4+(j+1) % 4))
    return vs, fs

def ik(S, A, a, b, polo):
    d = A-S; L = max(1e-4, d.length); u = d/L; L = min(max(L, abs(a-b)+.02), (a+b)*.999); A = S+u*L
    x = (a*a-b*b+L*L)/(2*L); h = math.sqrt(max(0, a*a-x*x)); p = polo-u*polo.dot(u)
    p = p.normalized() if p.length > 1e-4 else V((0, 0, 1)); return S+u*x+p*h, A

def osso(A, B, bx, by):
    z = (A-B).normalized(); x = bx-z*bx.dot(z)
    if x.length < .35: y = by-z*by.dot(z); y.normalize(); x = y.cross(z)
    x.normalize(); y = z.cross(x); m = M((x, y, z)).transposed().to_4x4(); m.translation = A; return m
