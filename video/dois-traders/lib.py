"""Base: malhas low-poly, materiais com névoa, céu e utilidades."""
import bpy, bmesh, math, random
from mathutils import Vector as V, Matrix as M, noise

def lin(c):
    c = [x/255 for x in c]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c) + (1,)

def reset(W=720, H=1280, amostras=8, threads=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; c = s.cycles
    c.device = 'CPU'; c.samples = amostras; c.use_adaptive_sampling = False
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_quality = 'FAST'; c.denoising_prefilter = 'ACCURATE'; c.sampling_pattern = 'TABULATED_SOBOL'  # blue noise + OIDN deixa textura de minhoca
    c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 1
    c.transparent_max_bounces = 4; c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 3
    s.render.resolution_x, s.render.resolution_y = W, H
    s.render.use_persistent_data = True
    if threads: s.render.threads_mode = 'FIXED'; s.render.threads = threads
    s.view_settings.view_transform = 'Standard'
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.compression = 15
    MATS.clear()
    g = bpy.data.node_groups.new('NEVOA', 'ShaderNodeTree')
    g.interface.new_socket('S', in_out='INPUT', socket_type='NodeSocketShader')
    g.interface.new_socket('S', in_out='OUTPUT', socket_type='NodeSocketShader')
    n, l = g.nodes, g.links
    i, o = n.new('NodeGroupInput'), n.new('NodeGroupOutput')
    cam = n.new('ShaderNodeCameraData'); lp = n.new('ShaderNodeLightPath')
    sub = n.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = 6; sub.use_clamp = False
    mx = n.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = 0
    mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.name = 'dens'; mul.inputs[1].default_value = -.004
    ex = n.new('ShaderNodeMath'); ex.operation = 'EXPONENT'
    inv = n.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1
    cr = n.new('ShaderNodeMath'); cr.operation = 'MULTIPLY'
    em = n.new('ShaderNodeEmission'); em.name = 'cor'
    mix = n.new('ShaderNodeMixShader')
    l.new(cam.outputs['View Distance'], sub.inputs[0]); l.new(sub.outputs[0], mx.inputs[0]); l.new(mx.outputs[0], mul.inputs[0])
    l.new(mul.outputs[0], ex.inputs[0]); l.new(ex.outputs[0], inv.inputs[1])
    l.new(inv.outputs[0], cr.inputs[0]); l.new(lp.outputs['Is Camera Ray'], cr.inputs[1])
    l.new(cr.outputs[0], mix.inputs[0]); l.new(i.outputs[0], mix.inputs[1]); l.new(em.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], o.inputs[0])
    return s

MATS = {}
def mat(nome, cor=None, rough=.8, emit=0, metal=0):
    if nome in MATS: return MATS[nome]
    m = bpy.data.materials.new(nome); MATS[nome] = m
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    out = n.new('ShaderNodeOutputMaterial'); g = n.new('ShaderNodeGroup'); g.node_tree = bpy.data.node_groups['NEVOA']
    if emit:
        b = n.new('ShaderNodeEmission'); b.inputs[0].default_value = lin(cor); b.inputs[1].default_value = emit
    else:
        b = n.new('ShaderNodeBsdfPrincipled')
        b.inputs['Base Color'].default_value = lin(cor); b.inputs['Roughness'].default_value = rough
        b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = .25
    l.new(b.outputs[0], g.inputs[0]); l.new(g.outputs[0], out.inputs[0])
    return m

def nevoa(dens, cor):
    n = bpy.data.node_groups['NEVOA'].nodes
    n['dens'].inputs[1].default_value = -dens; n['cor'].inputs[0].default_value = lin(cor)

def ceu(topo, meio, horiz, sol_dir=None, brilho=(255, 190, 120), forca=1.0, sol_lamp=4.0, sol_cor=(255, 214, 170), glow=.9, lamp_dir=None):
    """Céu em gradiente + disco solar + lâmpada SUN. sol_dir aponta PARA o sol."""
    s = bpy.context.scene
    w = bpy.data.worlds.new('ceu'); s.world = w; w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links; n.clear()
    tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB')
    l.new(tc.outputs['Generated'], sp.inputs[0]); l.new(sp.outputs[2], r.inputs[0])
    e = r.color_ramp.elements; e[0].position = .0; e[0].color = lin(horiz); e[1].position = .75; e[1].color = lin(topo)
    k = e.new(.22); k.color = lin(meio)
    bg = n.new('ShaderNodeBackground'); bg.inputs[1].default_value = forca; out = n.new('ShaderNodeOutputWorld')
    cor = r.outputs[0]
    if sol_dir is not None:
        d = V(sol_dir).normalized()
        dot = n.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = d; dot.name = 'soldir'
        l.new(tc.outputs['Generated'], dot.inputs[0])
        mx = n.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = 0; l.new(dot.outputs['Value'], mx.inputs[0])
        for exp, amp in ((14, .45*glow), (220, .9*glow), (9000, 6)):
            p = n.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = exp; l.new(mx.outputs[0], p.inputs[0])
            q = n.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = amp; l.new(p.outputs[0], q.inputs[0])
            v = n.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs[0].default_value = lin(brilho)[:3]; l.new(q.outputs[0], v.inputs['Scale'])
            a = n.new('ShaderNodeVectorMath'); a.operation = 'ADD'; l.new(cor, a.inputs[0]); l.new(v.outputs[0], a.inputs[1]); cor = a.outputs[0]
        L = bpy.data.lights.new('sol', 'SUN'); L.energy = sol_lamp; L.angle = .03; L.color = lin(sol_cor)[:3]
        o = bpy.data.objects.new('sol', L); s.collection.objects.link(o); o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = (V(lamp_dir).normalized() if lamp_dir else d).to_track_quat('Z', 'Y')
        s['sol'] = tuple(d)
    l.new(cor, bg.inputs[0]); l.new(bg.outputs[0], out.inputs[0])

def luz_area(pos, alvo, energia, cor, tam=1.5):
    L = bpy.data.lights.new('area', 'AREA'); L.energy = energia; L.size = tam; L.color = lin(cor)[:3]
    o = bpy.data.objects.new('area', L); bpy.context.scene.collection.objects.link(o)
    o.location = pos; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (V(pos)-V(alvo)).to_track_quat('Z', 'Y'); return o

# ---------- malhas ----------
def octo(hw, hd, ch, ox=0, oy=0):
    ch = min(ch, hw*.95, hd*.95)
    p = [(-hw+ch, -hd), (hw-ch, -hd), (hw, -hd+ch), (hw, hd-ch), (hw-ch, hd), (-hw+ch, hd), (-hw, hd-ch), (-hw, -hd+ch)]
    return [(x+ox, y+oy) for x, y in p]

def loft(secs):
    """secs: [(z, meia_larg, meia_prof, chanfro[, ox, oy])] -> (verts, faces)"""
    vs, fs = [], []
    for s in secs:
        z, hw, hd, ch = s[:4]; ox, oy = (list(s[4:])+[0, 0])[:2]
        vs += [(x, y, z) for x, y in octo(hw, hd, ch, ox, oy)]
    for i in range(len(secs)-1):
        for j in range(8):
            a, b = i*8+j, i*8+(j+1) % 8; fs.append((a, b, b+8, a+8))
    fs.append(tuple(range(7, -1, -1))); n = len(vs); fs.append(tuple(range(n-8, n)))
    return vs, fs

def caixa(c, d, r=0):
    """caixa centrada em c, dimensões d, girada r (rad) em Z"""
    x, y, z = [k/2 for k in d]; co, si = math.cos(r), math.sin(r)
    vs = [(sx*x, sy*y, sz*z) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    vs = [(c[0]+a*co-b*si, c[1]+a*si+b*co, c[2]+e) for a, b, e in vs]
    return vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]

def prisma(poly, y0, y1, eixo='y'):
    """extruda polígono 2D: eixo y -> poly em (x,z); eixo x -> poly em (y,z)"""
    n = len(poly)
    f = (lambda a, b, t: (a, t, b)) if eixo == 'y' else (lambda a, b, t: (t, a, b))
    vs = [f(a, b, y0) for a, b in poly] + [f(a, b, y1) for a, b in poly]
    fs = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))] + [(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)]
    return vs, fs

def varre(pts, larg, alt, up=(0, 0, 1), tw=0):
    """fita grossa ao longo de pts; larg/alt por ponto"""
    vs, fs = [], []; n = len(pts); P = [V(p) for p in pts]
    for i, p in enumerate(P):
        t = (P[min(i+1, n-1)]-P[max(i-1, 0)]).normalized(); s = t.cross(V(up))
        s = s.normalized() if s.length > 1e-4 else V((1, 0, 0)); u = s.cross(t)
        a, b = larg[i]/2, alt[i]/2
        vs += [tuple(p+s*x+u*y) for x, y in ((-a, -b), (a, -b), (a*.8, b), (-a*.8, b))]
    for i in range(n-1):
        for j in range(4):
            a, b = i*4+j, i*4+(j+1) % 4; fs.append((a, b, b+4, a+4))
    fs += [(3, 2, 1, 0), tuple(range(4*n-4, 4*n))]
    return vs, fs

def _tmp(vf):
    me = bpy.data.meshes.new('t'); me.from_pydata(vf[0], [], vf[1])
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); return o

def corta(a, cortes):
    """a menos cada corte (booleano exato)"""
    A = _tmp(a); Bs = [_tmp(c) for c in cortes]
    for b in Bs:
        m = A.modifiers.new('b', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = b; m.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get(); ev = A.evaluated_get(dg); me = ev.to_mesh()
    vs = [tuple(v.co) for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; ev.to_mesh_clear()
    for o in [A]+Bs: bpy.data.objects.remove(o)
    return vs, fs

def move(vf, d=(0, 0, 0), m=None, espelha=False):
    vs, fs = vf; vs = [V(v) for v in vs]
    if m is not None: vs = [m @ v for v in vs]
    if espelha: vs = [V((-v.x, v.y, v.z)) for v in vs]; fs = [tuple(reversed(f)) for f in fs]
    return [tuple(v+V(d)) for v in vs], fs

class Peca:
    def __init__(s): s.v, s.f, s.m, s.mats = [], [], [], []
    def add(s, vf, material, **k):
        if k: vf = move(vf, **k)
        n = len(s.v); s.v += vf[0]; s.f += [tuple(i+n for i in f) for f in vf[1]]
        if material not in s.mats: s.mats.append(material)
        s.m += [s.mats.index(material)]*len(vf[1]); return s
    def obj(s, nome, bevel=.008, seg=2, recalc=True):
        me = bpy.data.meshes.new(nome); me.from_pydata(s.v, [], s.f)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.m)
        if recalc:
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o)
        if bevel:
            b = o.modifiers.new('bv', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = .5
            b.use_clamp_overlap = True
        o.rotation_mode = 'QUATERNION'
        return o

def texto(txt, pos, tam, material, rot=(math.pi/2, 0, 0), fonte=None, prof=.01, alinh='CENTER'):
    c = bpy.data.curves.new('tx', 'FONT'); c.body = txt; c.size = tam; c.extrude = prof; c.align_x = alinh; c.align_y = 'CENTER'
    if fonte: c.font = bpy.data.fonts.load(fonte, check_existing=True)
    c.materials.append(material); o = bpy.data.objects.new('tx', c); bpy.context.scene.collection.objects.link(o)
    o.location = pos; o.rotation_euler = rot; return o

def suave(x, a=0, b=1):
    x = max(0, min(1, (x-a)/(b-a))) if b != a else float(x >= a); return x*x*(3-2*x)
def lerp(a, b, t):
    if hasattr(a, '__len__'): return tuple(x+(y-x)*t for x, y in zip(a, b))
    return a+(b-a)*t

def camera(pos, alvo, lente=35, foco=None, f=2.8, rolar=0):
    s = bpy.context.scene
    if s.camera is None:
        c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s.collection.objects.link(o); s.camera = o
        o.rotation_mode = 'QUATERNION'; c.clip_end = 5000; c.clip_start = .05; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36
    o = s.camera; o.location = pos; o.data.lens = lente
    q = (V(alvo)-V(pos)).to_track_quat('-Z', 'Y')
    if rolar: q = q @ M.Rotation(rolar, 3, 'Z').to_quaternion()
    o.rotation_quaternion = q
    if foco is not None:
        o.data.dof.use_dof = True; o.data.dof.focus_distance = (V(foco)-V(pos)).length; o.data.dof.aperture_fstop = f
