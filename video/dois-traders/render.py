"""python render.py <plano> <pasta> [--passo N] [--amostras N] [--escala 0-1] [--threads N] [--so u1,u2]"""
import sys, os, json, argparse, time
a = argparse.ArgumentParser(); a.add_argument('planos'); a.add_argument('saida'); a.add_argument('--passo', type=int, default=1); a.add_argument('--amostras', type=int, default=2); a.add_argument('--larg', type=int, default=2160)
a.add_argument('--escala', type=float, default=1); a.add_argument('--threads', type=int, default=0); a.add_argument('--so', default=''); a.add_argument('--env', default=''); A = a.parse_args()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cenas; from cenas import *
if A.env: cenas.ENV[:] = json.load(open(A.env))
os.makedirs(A.saida, exist_ok=True)
for nome in A.planos.split(','):
    f0, f1 = PLANOS[nome]; n = f1-f0; tot = n+(CAUDA if nome in FIM_CENA else 0)
    fr = [int(float(x)*(n-1)) for x in A.so.split(',')] if A.so else list(range(0, tot, A.passo))
    fr = [i for i in fr if not os.path.exists(f'{A.saida}/{nome}_{i:04d}.png')]
    if not fr: continue
    t0 = time.time(); s = reset(int(A.larg*A.escala), int(A.larg*A.escala)*16//9, A.amostras, A.threads); q = getattr(cenas, nome)(); t1 = time.time()
    from bpy_extras.object_utils import world_to_camera_view as wcv
    SJ = f'{A.saida}/{nome}_sol.json'; sol = json.load(open(SJ)) if os.path.exists(SJ) else {}
    for i in fr:
        q(i/FPS, i/(n-1), f0+i); s.cycles.seed = 0  # semente fixa: ruído diferente a cada quadro faz as bordas tremerem
        if 'sol' in s.keys():
            bpy.context.view_layer.update(); c = wcv(s, s.camera, s.camera.location+V(s['sol'])*3000); sol[i] = [c.x, 1-c.y, c.z > 0]
        s.render.filepath = f'{A.saida}/tmp_{nome}.png'; bpy.ops.render.render(write_still=True); os.replace(f'{A.saida}/tmp_{nome}.png', f'{A.saida}/{nome}_{i:04d}.png')
        json.dump(sol, open(SJ+'~', 'w')); os.replace(SJ+'~', SJ)
    print('OK', nome, len(fr), 'set %.1fs' % (t1-t0), 'quadro %.2fs' % ((time.time()-t1)/len(fr)), flush=True)
