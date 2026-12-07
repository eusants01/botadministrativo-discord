"""ROYAL CHRISTMAS WORLD 2026 · Ícones 3D do cabeçalho (Fase H) — Blender 4.2+/5.x, EEVEE

Cada botão do menu vira um mini-objeto (paleta Noite Gelada + dourado), renderizado
com fundo transparente em 256 px. Silhuetas grossas e poucas peças para continuarem
legíveis a 24–40 px no site.

Uso: blender -b -P icones_3d.py      (ou Scripting → Executar)
Saída: <BASE>/renders/icones/<id>.png  e  <BASE>/scenes/icones_3d.blend
"""
import math
import os

import bmesh
import bpy
from mathutils import Vector

BASE = os.environ.get('RCW3D_BASE', r'C:\Users\danin\Documents\RoyalChristmasWorld3D')
OUT = os.path.join(BASE, 'renders', 'icones')
FONTES = [r'C:\Windows\Fonts\georgiab.ttf', r'C:\Windows\Fonts\ariblk.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf']
TAM = int(os.environ.get('RCW3D_ICON', '256'))
SO = os.environ.get('RCW3D_SO')  # renderizar só alguns ids, separados por vírgula


def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


# ------------------------------------------------------------------ materiais
def mat(nome, cor, rough=0.4, metal=0.0, emit=None, forca=0.0, coat=0.0, trans=0.0, alpha=1.0):
    m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
    try:
        m.use_nodes = True
    except AttributeError:
        pass
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = lin(cor)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if 'Coat Weight' in p.inputs:
        p.inputs['Coat Weight'].default_value = coat
    if emit:
        p.inputs['Emission Color'].default_value = lin(emit); p.inputs['Emission Strength'].default_value = forca
    if trans:
        p.inputs['Transmission Weight'].default_value = trans
    if alpha < 1:
        p.inputs['Alpha'].default_value = alpha
        try:
            m.surface_render_method = 'BLENDED'
        except AttributeError:
            m.blend_method = 'BLEND'
    return m


def paleta():
    return {
        'ouro': mat('RW Ouro', '#F2C96B', 0.28, 0.85),
        'ouro_esc': mat('RW Ouro velho', '#C99A45', 0.32, 0.85),
        'gelo': mat('RW Gelo', '#BFE3F5', 0.35, 0.0, coat=0.6),
        'azul': mat('RW Azul real', '#2F6FB3', 0.35, 0.0, coat=0.5),
        'noite': mat('RW Azul noite', '#16294A', 0.4, 0.0, coat=0.4),
        'neve': mat('RW Neve', '#F4F8FC', 0.6),
        'vermelho': mat('RW Vermelho', '#C8324A', 0.35, 0.0, coat=0.5),
        'verde': mat('RW Pinho', '#1F6B55', 0.45, 0.0, coat=0.3),
        'madeira': mat('RW Madeira', '#7A4A2B', 0.55),
        'luz': mat('RW Luz quente', '#FFD98A', 0.3, 0.0, '#FFC75A', 6.0),
        'luz_azul': mat('RW Luz gelo', '#CFF1FF', 0.3, 0.0, '#9FE3FF', 5.0),
        'vidro': mat('RW Vidro', '#E8F6FF', 0.03, 0.0, trans=1.0, alpha=0.35),
        'tela': mat('RW Tela', '#5FB8E8', 0.25, 0.0, '#6CC8FF', 2.5),
        'preto': mat('RW Grafite', '#1C2433', 0.5),
    }


# ------------------------------------------------------------------ peças
def _fin(o, m, bevel=0.0, smooth=True, segs=3):
    o.data.materials.clear(); o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new('Chanfro', 'BEVEL'); b.width = bevel; b.segments = segs; b.limit_method = 'ANGLE'
    if smooth and hasattr(o.data, 'polygons'):
        for p in o.data.polygons:
            p.use_smooth = True
        try:
            o.data.set_sharp_from_angle(angle=math.radians(40))
        except Exception:
            pass
    return o


def _malha(col, nome, construir, loc, rot=(0, 0, 0), esc=(1, 1, 1)):
    """Cria a peça direto em BMesh (sem bpy.ops: funciona no servidor MCP e em segundo plano)."""
    bm = bmesh.new(); construir(bm)
    bmesh.ops.scale(bm, vec=esc, verts=bm.verts)
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nome, me); col.objects.link(o); o.location = loc; o.rotation_euler = rot
    return o


def cubo(col, m, loc, esc, rot=(0, 0, 0), bevel=0.06):
    o = _malha(col, 'cubo', lambda bm: bmesh.ops.create_cube(bm, size=1), loc, rot, esc); return _fin(o, m, bevel)


def cil(col, m, loc, r, h, rot=(0, 0, 0), v=40, bevel=0.03):
    o = _malha(col, 'cil', lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=v, radius1=r, radius2=r, depth=h), loc, rot)
    return _fin(o, m, bevel)


def cone(col, m, loc, r1, r2, h, v=40, rot=(0, 0, 0), esc=(1, 1, 1), bevel=0.02, smooth=True):
    o = _malha(col, 'cone', lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=v, radius1=r1, radius2=max(r2, 0.0), depth=h), loc, rot, esc)
    return _fin(o, m, bevel, smooth=smooth)


def telhado(col, m, loc, lx, ly, h, beiral=0.0):
    """Telhado de duas águas (prisma triangular ao longo de X)."""
    def construir(bm):
        x, y = lx / 2, ly / 2
        v = [bm.verts.new(p) for p in ((-x, -y, 0), (-x, y, 0), (-x, 0, h), (x, -y, 0), (x, y, 0), (x, 0, h))]
        for f in ((0, 2, 1), (3, 4, 5), (0, 3, 5, 2), (1, 2, 5, 4), (0, 1, 4, 3)):
            bm.faces.new([v[i] for i in f])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _malha(col, 'telhado', construir, loc); return _fin(o, m, 0.03, smooth=False)


def bola(col, m, loc, r, esc=(1, 1, 1)):
    o = _malha(col, 'bola', lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=r), loc, (0, 0, 0), esc)
    return _fin(o, m)


def toro(col, m, loc, R, r, rot=(0, 0, 0), seg=48, mseg=14):
    def construir(bm):
        anel = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            anel.append([bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
                         for b in (2 * math.pi * j / mseg for j in range(mseg))])
        for i in range(seg):
            for j in range(mseg):
                a, b = anel[i], anel[(i + 1) % seg]
                bm.faces.new((a[j], b[j], b[(j + 1) % mseg], a[(j + 1) % mseg]))
    o = _malha(col, 'toro', construir, loc, rot); return _fin(o, m)


def texto(col, m, s, loc, tam, rot=(math.radians(90), 0, 0), prof=0.05):
    cu = bpy.data.curves.new('txt', 'FONT'); cu.body = s; cu.size = tam; cu.extrude = prof; cu.bevel_depth = 0.01
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    for f in FONTES:
        if os.path.exists(f):
            cu.font = bpy.data.fonts.load(f, check_existing=True); break
    o = bpy.data.objects.new('txt', cu); col.objects.link(o); o.location = loc; o.rotation_euler = rot
    o.data.materials.append(m); return o


def estrela(col, m, loc, r, pontas=5, prof=0.08, rot=(math.radians(90), 0, 0), interno=0.45):
    import bmesh
    me = bpy.data.meshes.new('estrela'); bm = bmesh.new(); vs = []
    for i in range(pontas * 2):
        a = math.pi / 2 + i * math.pi / pontas; rr = r if i % 2 == 0 else r * interno
        vs.append(bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, 0)))
    f = bm.faces.new(vs); ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z += prof
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, -prof / 2))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('estrela', me); col.objects.link(o); o.location = loc; o.rotation_euler = rot
    return _fin(o, m, 0.015, smooth=False)


def _mv(o, col):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)


# ------------------------------------------------------------------ ícones
def neve_topo(col, M, loc, esc):
    return bola(col, M['neve'], loc, 1.0, esc)


def ic_inicio(c, M):  # mansão com telhado nevado e janelas acesas
    cubo(c, M['gelo'], (0, 0, 0.55), (1.5, 1.1, 1.1))
    cubo(c, M['noite'], (0, 0, 1.38), (1.7, 1.25, 0.12), bevel=0.04)
    telhado(c, M['azul'], (0, 0, 1.42), 1.9, 1.45, 0.75)
    cubo(c, M['neve'], (0, 0, 2.16), (1.92, 0.22, 0.1), bevel=0.04)
    cubo(c, M['ouro'], (0, -0.56, 0.42), (0.42, 0.06, 0.74), bevel=0.03)        # porta
    cubo(c, M['luz'], (0, -0.6, 0.45), (0.28, 0.04, 0.56), bevel=0.02)
    for x in (-0.5, 0.5):
        cubo(c, M['luz'], (x, -0.56, 0.75), (0.3, 0.04, 0.34), bevel=0.02)
        cubo(c, M['ouro'], (x, -0.57, 0.56), (0.4, 0.06, 0.06), bevel=0.015)
    cubo(c, M['noite'], (0.55, 0.3, 1.85), (0.24, 0.24, 0.8))                       # chaminé
    neve_topo(c, M, (0.55, 0.3, 2.27), (0.17, 0.17, 0.07))
    for x in (-0.95, 0.95):                                                           # alas laterais
        cubo(c, M['gelo'], (x, 0.1, 0.4), (0.5, 0.8, 0.8))
        cubo(c, M['azul'], (x, 0.1, 0.86), (0.58, 0.9, 0.12), bevel=0.03)
        cubo(c, M['luz'], (x, -0.31, 0.45), (0.22, 0.04, 0.3), bevel=0.02)
    cubo(c, M['neve'], (0, 0, 0.03), (1.9, 1.5, 0.1), bevel=0.04)


def ic_mundo(c, M):  # globo de neve com mansão e pinheiro
    cil(c, M['ouro'], (0, 0, 0.22), 0.95, 0.44, v=64, bevel=0.05)
    cil(c, M['noite'], (0, 0, 0.47), 0.85, 0.08, v=64)
    bola(c, M['vidro'], (0, 0, 1.3), 0.95)
    cil(c, M['neve'], (0, 0, 0.55), 0.78, 0.08, v=48)
    cubo(c, M['gelo'], (-0.15, 0.05, 0.85), (0.5, 0.4, 0.5), bevel=0.03)
    telhado(c, M['azul'], (-0.15, 0.05, 1.1), 0.62, 0.52, 0.3)
    cubo(c, M['luz'], (-0.15, -0.16, 0.85), (0.14, 0.03, 0.18), bevel=0.01)
    for i, (z, r) in enumerate(((0.95, 0.3), (1.2, 0.22), (1.42, 0.14))):
        cone(c, M['verde'], (0.42, -0.05, z), r, 0, 0.36)
    estrela(c, M['ouro'], (0.42, -0.05, 1.62), 0.1, prof=0.04)
    for (x, y, z) in ((-0.5, -0.3, 1.7), (0.3, 0.4, 1.9), (0.0, -0.5, 1.5), (-0.3, 0.3, 2.0), (0.55, -0.3, 1.45)):
        bola(c, M['neve'], (x, y, z), 0.045)


def ic_familia(c, M):  # coroa
    cil(c, M['ouro'], (0, 0, 0.35), 0.95, 0.5, v=64, bevel=0.04)
    cil(c, M['vermelho'], (0, 0, 0.35), 0.97, 0.18, v=64, bevel=0.02)
    for i in range(5):
        a = i * 2 * math.pi / 5 + math.pi / 2
        x, y = math.cos(a) * 0.82, math.sin(a) * 0.82
        cone(c, M['ouro'], (x, y, 0.95), 0.26, 0.04, 0.85, v=24)
        bola(c, M['ouro'], (x * 1.0, y * 1.0, 1.42), 0.11)
        bola(c, M['gelo'] if i % 2 else M['azul'], (math.cos(a) * 0.98, math.sin(a) * 0.98, 0.35), 0.1)
    bola(c, M['vermelho'], (0, 0, 0.72), 0.38, (1, 1, 0.85))
    estrela(c, M['ouro'], (0, 0, 1.55), 0.22, prof=0.08)


def ic_temporada(c, M):  # presente
    cubo(c, M['azul'], (0, 0, 0.6), (1.3, 1.3, 1.1), bevel=0.05)
    cubo(c, M['azul'], (0, 0, 1.25), (1.45, 1.45, 0.28), bevel=0.05)
    for esc in ((0.24, 1.48, 1.4), (1.48, 0.24, 1.4)):
        cubo(c, M['ouro'], (0, 0, 0.72), esc, bevel=0.02)
    for a in (35, -35):
        bola(c, M['ouro'], (math.sin(math.radians(a)) * 0.3, 0, 1.55), 0.32, (1.0, 0.35, 0.55)).rotation_euler = (0, math.radians(a), 0)
    bola(c, M['ouro'], (0, 0, 1.48), 0.14)


def ic_memorias(c, M):  # moldura dourada no cavalete com paisagem
    for x in (-0.55, 0.55):
        cubo(c, M['madeira'], (x, 0.25, 0.75), (0.1, 0.1, 1.6), rot=(math.radians(-10), 0, 0), bevel=0.02)
    cubo(c, M['madeira'], (0, 0.55, 0.7), (0.1, 0.1, 1.5), rot=(math.radians(25), 0, 0), bevel=0.02)
    cubo(c, M['ouro'], (0, 0, 1.15), (1.5, 0.14, 1.1), rot=(math.radians(-10), 0, 0), bevel=0.05)
    cubo(c, M['noite'], (0, -0.07, 1.16), (1.22, 0.06, 0.84), rot=(math.radians(-10), 0, 0), bevel=0.01)
    cone(c, M['gelo'], (-0.15, -0.12, 1.12), 0.42, 0, 0.04, v=3, rot=(math.radians(80), 0, math.radians(30)), bevel=0, smooth=False)
    cone(c, M['azul'], (0.3, -0.12, 1.06), 0.3, 0, 0.04, v=3, rot=(math.radians(80), 0, math.radians(30)), bevel=0, smooth=False)
    bola(c, M['luz'], (0.35, -0.12, 1.38), 0.1)
    cubo(c, M['madeira'], (0, 0.05, 0.6), (1.3, 0.14, 0.08), bevel=0.02)


def ic_lucky(c, M):
    cubo(c, M['ouro'], (0, 0, 0.75), (1.4, 1.4, 1.4), bevel=0.1)
    for e in ((1.42, 0.22, 1.42), (0.22, 1.42, 1.42)):
        cubo(c, M['vermelho'], (0, 0, 0.75), e, bevel=0.02)
    for (loc, rot) in (((0, -0.72, 0.78), (math.radians(90), 0, 0)), ((0.72, 0, 0.78), (math.radians(90), 0, math.radians(90)))):
        texto(c, M['neve'], '?', loc, 0.9, rot=rot, prof=0.04)
    bola(c, M['vermelho'], (0, 0, 1.55), 0.18)


def ic_correio(c, M):  # envelope com selo de cera
    cubo(c, M['neve'], (0, 0, 0.75), (1.7, 0.16, 1.15), rot=(math.radians(-12), 0, 0), bevel=0.05)
    def aba(bm):  # aba do envelope: triângulo fino
        v = [bm.verts.new(p) for p in ((-0.8, 0, 0.52), (0.8, 0, 0.52), (0, 0, -0.12), (-0.8, 0.03, 0.52), (0.8, 0.03, 0.52), (0, 0.03, -0.12))]
        for f in ((0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)):
            bm.faces.new([v[i] for i in f])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _fin(_malha(c, 'aba', aba, (0, -0.1, 0.8), (math.radians(-12), 0, 0)), M['gelo'], 0.01, smooth=False)
    cil(c, M['vermelho'], (0, -0.16, 0.82), 0.3, 0.12, rot=(math.radians(78), 0, 0), v=12, bevel=0.03)
    estrela(c, M['ouro'], (0, -0.24, 0.84), 0.15, prof=0.03, rot=(math.radians(78), 0, 0))
    cubo(c, M['azul'], (0.6, -0.1, 1.15), (0.3, 0.04, 0.34), rot=(math.radians(-12), 0, 0), bevel=0.01)


def ic_eventos(c, M):  # ingresso dourado
    cubo(c, M['ouro'], (0, 0, 0.8), (1.8, 0.14, 1.0), rot=(math.radians(-10), 0, math.radians(-12)), bevel=0.05)
    cubo(c, M['vermelho'], (0.62, 0.05, 0.8), (0.5, 0.16, 1.0), rot=(math.radians(-10), 0, math.radians(-12)), bevel=0.05)
    for z in (0.45, 0.65, 0.85, 1.05):
        bola(c, M['neve'], (0.36, -0.05, z), 0.045)
    estrela(c, M['vermelho'], (-0.25, -0.1, 0.82), 0.32, prof=0.06, rot=(math.radians(80), 0, math.radians(-12)))


def ic_arvore(c, M):
    cil(c, M['madeira'], (0, 0, 0.18), 0.18, 0.36)
    cil(c, M['ouro'], (0, 0, 0.08), 0.45, 0.16)
    for (z, r, h) in ((0.65, 0.95, 0.9), (1.15, 0.72, 0.8), (1.6, 0.48, 0.7)):
        cone(c, M['verde'], (0, 0, z), r, 0.02, h)
        neve_topo(c, M, (0, 0, z + h * 0.25), (r * 0.45, r * 0.45, 0.06))
    for i, (z, r) in enumerate(((0.45, 0.82), (0.95, 0.6), (1.4, 0.4), (0.7, 0.7), (1.2, 0.5))):
        a = i * 2.2
        bola(c, M['vermelho'] if i % 2 else M['ouro'], (math.cos(a) * r, math.sin(a) * r - 0.1, z), 0.11)
    estrela(c, M['ouro'], (0, 0, 2.08), 0.28, prof=0.1)


def ic_jogos(c, M):  # controle
    cubo(c, M['azul'], (0, 0, 0.8), (2.0, 0.55, 0.9), bevel=0.26)
    for s in (-1, 1):
        cubo(c, M['azul'], (s * 0.72, 0.0, 0.42), (0.55, 0.5, 0.75), rot=(0, s * math.radians(-18), 0), bevel=0.22)
    cubo(c, M['neve'], (-0.52, -0.3, 0.86), (0.42, 0.1, 0.13), bevel=0.04)
    cubo(c, M['neve'], (-0.52, -0.3, 0.86), (0.13, 0.1, 0.42), bevel=0.04)
    for (x, z, m) in ((0.52, 1.04, 'ouro'), (0.7, 0.86, 'vermelho'), (0.52, 0.68, 'gelo'), (0.34, 0.86, 'ouro')):
        bola(c, M[m], (x, -0.3, z), 0.1)
    for x in (-0.12, 0.12):
        cubo(c, M['noite'], (x, -0.29, 1.0), (0.14, 0.06, 0.06), bevel=0.02)


def ic_royal_tv(c, M):
    cubo(c, M['madeira'], (0, 0, 0.75), (1.6, 0.9, 1.2), bevel=0.12)
    cubo(c, M['tela'], (-0.2, -0.43, 0.78), (0.95, 0.06, 0.8), bevel=0.08)
    for z in (0.95, 0.6):
        cil(c, M['ouro'], (0.55, -0.46, z), 0.09, 0.08, rot=(math.radians(90), 0, 0))
    for s in (-1, 1):
        cil(c, M['ouro'], (s * 0.3, 0, 1.68), 0.03, 0.8, rot=(0, s * math.radians(28), 0))
        bola(c, M['ouro'], (s * 0.5, 0, 2.03), 0.07)
    for x in (-0.6, 0.6):
        cubo(c, M['noite'], (x, 0, 0.08), (0.12, 0.5, 0.18))


def ic_galeria(c, M):  # fachada de museu
    cubo(c, M['gelo'], (0, 0, 0.1), (1.8, 1.0, 0.2))
    for x in (-0.6, -0.2, 0.2, 0.6):
        cil(c, M['neve'], (x, -0.15, 0.75), 0.11, 1.1, v=16)
    cubo(c, M['gelo'], (0, 0, 1.38), (1.8, 1.0, 0.18))
    telhado(c, M['azul'], (0, 0, 1.47), 1.9, 1.0, 0.5)
    estrela(c, M['ouro'], (0, -0.52, 1.72), 0.14, prof=0.04)


def ic_colecao(c, M):  # bola de Natal
    bola(c, M['azul'], (0, 0, 0.9), 0.85)
    toro(c, M['ouro'], (0, 0, 0.9), 0.85, 0.06, rot=(0, 0, 0))
    cil(c, M['ouro'], (0, 0, 1.78), 0.2, 0.22)
    toro(c, M['ouro'], (0, 0, 1.98), 0.12, 0.035, rot=(math.radians(90), 0, 0))
    for a in range(0, 360, 60):
        bola(c, M['neve'], (math.cos(math.radians(a)) * 0.55, math.sin(math.radians(a)) * 0.55 - 0.3, 1.25), 0.06)
    estrela(c, M['ouro'], (0, -0.84, 0.9), 0.24, prof=0.05)


def ic_quarto(c, M):  # poltrona
    cubo(c, M['vermelho'], (0, 0, 0.45), (1.3, 1.1, 0.4), bevel=0.12)
    cubo(c, M['vermelho'], (0, 0.42, 1.0), (1.3, 0.3, 1.1), bevel=0.14)
    for s in (-1, 1):
        cubo(c, M['vermelho'], (s * 0.62, 0, 0.75), (0.26, 1.1, 0.55), bevel=0.11)
    cubo(c, M['neve'], (0, -0.05, 0.72), (0.9, 0.8, 0.16), bevel=0.07)
    for (x, y) in ((-0.55, -0.45), (0.55, -0.45), (-0.55, 0.45), (0.55, 0.45)):
        cil(c, M['ouro'], (x, y, 0.12), 0.07, 0.24)
    bola(c, M['ouro'], (0, -0.1, 0.95), 0.18, (1.3, 1, 0.8))


def ic_equipe(c, M):  # escudo com coroa
    import bmesh
    me = bpy.data.meshes.new('escudo'); bm = bmesh.new()
    pts = [(-0.85, 1.0), (0.85, 1.0), (0.85, 0.2), (0.6, -0.45), (0.0, -0.9), (-0.6, -0.45), (-0.85, 0.2)]
    vs = [bm.verts.new((x, 0, z)) for x, z in pts]; f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]:
        v.co.y += 0.22
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('escudo', me); c.objects.link(o); o.location = (0, -0.11, 1.0); _fin(o, M['azul'], 0.06, smooth=False)
    s = bpy.data.objects.new('borda', me.copy()); c.objects.link(s); s.location = (0, -0.05, 1.0); s.scale = (1.12, 0.6, 1.1); _fin(s, M['ouro'], 0.05, smooth=False)
    cubo(c, M['ouro'], (0, -0.25, 1.4), (0.7, 0.08, 0.22), bevel=0.03)
    for x in (-0.28, 0, 0.28):
        cone(c, M['ouro'], (x, -0.25, 1.65), 0.1, 0.02, 0.3, v=16)
    estrela(c, M['neve'], (0, -0.27, 0.85), 0.3, prof=0.05)


def ic_perfil(c, M):  # busto com coroinha
    cone(c, M['azul'], (0, 0, 0.45), 0.95, 0.42, 0.9, v=48, bevel=0.12)
    bola(c, M['gelo'], (0, 0, 1.38), 0.5)
    cil(c, M['ouro'], (0, 0, 1.9), 0.3, 0.14)
    for i in range(5):
        a = i * 2 * math.pi / 5
        cone(c, M['ouro'], (math.cos(a) * 0.25, math.sin(a) * 0.25, 2.07), 0.08, 0.01, 0.22, v=12)
    toro(c, M['ouro'], (0, 0, 0.86), 0.44, 0.05)
    estrela(c, M['ouro'], (0, -0.72, 0.55), 0.17, prof=0.04, rot=(math.radians(70), 0, 0))


def ic_notificacoes(c, M):  # sino
    cone(c, M['ouro'], (0, 0, 0.85), 0.85, 0.35, 1.15, v=48, bevel=0.04)
    bola(c, M['ouro'], (0, 0, 1.45), 0.36)
    toro(c, M['ouro_esc'], (0, 0, 0.3), 0.82, 0.08)
    bola(c, M['ouro_esc'], (0.1, -0.1, 0.12), 0.17)
    for s in (-1, 1):
        bola(c, M['vermelho'], (s * 0.3, -0.3, 1.75), 0.26, (1.0, 0.4, 0.55))
    bola(c, M['vermelho'], (0, -0.32, 1.72), 0.12)


def ic_radio(c, M):
    cubo(c, M['madeira'], (0, 0, 0.7), (1.7, 0.8, 1.15), bevel=0.18)
    cil(c, M['ouro'], (-0.35, -0.4, 0.68), 0.36, 0.06, rot=(math.radians(90), 0, 0), v=48)
    cil(c, M['noite'], (-0.35, -0.42, 0.68), 0.3, 0.06, rot=(math.radians(90), 0, 0), v=48)
    cubo(c, M['luz'], (0.45, -0.4, 0.88), (0.5, 0.04, 0.2), bevel=0.02)
    for x in (0.3, 0.6):
        cil(c, M['ouro'], (x, -0.43, 0.5), 0.09, 0.08, rot=(math.radians(90), 0, 0))
    cil(c, M['ouro'], (0.5, 0, 1.6), 0.03, 0.9, rot=(0, math.radians(30), 0))
    bola(c, M['ouro'], (0.72, 0, 2.0), 0.07)


def ic_configuracoes(c, M):  # engrenagem com floco
    cil(c, M['ouro'], (0, 0, 0.9), 0.75, 0.32, rot=(math.radians(90), 0, 0), v=48, bevel=0.04)
    for i in range(8):
        a = i * math.pi / 4
        cubo(c, M['ouro'], (math.cos(a) * 0.85, 0, 0.9 + math.sin(a) * 0.85), (0.32, 0.32, 0.3), rot=(0, -a, 0), bevel=0.04)
    cil(c, M['azul'], (0, -0.1, 0.9), 0.48, 0.2, rot=(math.radians(90), 0, 0), v=48)
    for i in range(6):
        a = i * math.pi / 3
        cubo(c, M['neve'], (math.cos(a) * 0.2, -0.22, 0.9 + math.sin(a) * 0.2), (0.4, 0.04, 0.07), rot=(0, -a, 0), bevel=0.01)


def ic_mais(c, M):  # floco de neve
    cil(c, M['gelo'], (0, 0, 0.95), 0.22, 0.14, rot=(math.radians(90), 0, 0), v=6)
    for i in range(6):
        a = i * math.pi / 3
        cubo(c, M['gelo'], (math.cos(a) * 0.5, 0, 0.95 + math.sin(a) * 0.5), (0.95, 0.14, 0.16), rot=(0, -a, 0), bevel=0.05)
        for s in (-1, 1):
            b = a + s * math.radians(40)
            px, pz = math.cos(a) * 0.72, math.sin(a) * 0.72
            cubo(c, M['gelo'], (px + math.cos(b) * 0.16, 0, 0.95 + pz + math.sin(b) * 0.16), (0.34, 0.12, 0.12), rot=(0, -b, 0), bevel=0.04)
    bola(c, M['ouro'], (0, -0.08, 0.95), 0.16)


# ---- peças dos jogos (Fase I): trenó, chaminé e enfeites escondidos
def ic_treno(c, M):
    for s in (-1, 1):  # esquis curvos
        cubo(c, M['ouro'], (0, s * 0.55, 0.12), (2.0, 0.1, 0.1), bevel=0.04)
        cil(c, M['ouro'], (1.05, s * 0.55, 0.32), 0.22, 0.1, rot=(math.radians(90), 0, 0), v=24, bevel=0.02)
        for x in (-0.5, 0.4):
            cubo(c, M['ouro'], (x, s * 0.55, 0.32), (0.08, 0.08, 0.36), bevel=0.02)
    cubo(c, M['vermelho'], (-0.1, 0, 0.75), (1.7, 1.25, 0.6), bevel=0.14)
    cubo(c, M['vermelho'], (-0.75, 0, 1.15), (0.4, 1.25, 0.9), bevel=0.14)
    cubo(c, M['ouro'], (-0.1, -0.64, 0.75), (1.5, 0.04, 0.12), bevel=0.02)
    cubo(c, M['azul'], (0.25, 0.1, 1.25), (0.55, 0.55, 0.5), bevel=0.05)
    cubo(c, M['ouro'], (0.25, 0.1, 1.25), (0.12, 0.57, 0.52), bevel=0.01)
    cubo(c, M['verde'], (-0.25, -0.2, 1.2), (0.42, 0.42, 0.42), bevel=0.05)


def ic_chamine(c, M):
    cubo(c, M['vermelho'], (0, 0, 0.75), (1.1, 1.1, 1.5), bevel=0.04)
    for z in (0.35, 0.75, 1.15):
        cubo(c, M['neve'], (0, 0, z), (1.12, 1.12, 0.04), bevel=0.0)
    cubo(c, M['noite'], (0, 0, 1.6), (1.35, 1.35, 0.25), bevel=0.05)
    bola(c, M['neve'], (0, 0, 1.78), 1.0, (0.62, 0.62, 0.16))
    for k, z in enumerate((2.1, 2.45, 2.75)):
        bola(c, M['gelo'], (0.1 * k, 0.05, z), 0.18 + 0.06 * k)


def ic_estrela(c, M):
    estrela(c, M['ouro'], (0, 0, 1.0), 0.95, prof=0.32, interno=0.5)
    bola(c, M['luz'], (0, -0.2, 1.0), 0.16)


def ic_boneco(c, M):
    bola(c, M['neve'], (0, 0, 0.55), 0.6); bola(c, M['neve'], (0, 0, 1.35), 0.42)
    cil(c, M['noite'], (0, 0, 1.78), 0.42, 0.06); cil(c, M['noite'], (0, 0, 2.0), 0.26, 0.45)
    cil(c, M['vermelho'], (0, 0, 1.82), 0.27, 0.08)
    cone(c, M['ouro'], (0, -0.48, 1.38), 0.07, 0.0, 0.3, rot=(math.radians(90), 0, 0))
    toro(c, M['vermelho'], (0, 0, 1.02), 0.36, 0.08)
    for z in (0.45, 0.7):
        bola(c, M['noite'], (0, -0.58, z), 0.06)


def ic_bengala(c, M):
    import bmesh as _b
    def construir(bm):
        pts = [(0, 0, z) for z in (0.0, 0.5, 1.0, 1.5)] + [(0.45 * (1 - math.cos(a)), 0, 1.5 + 0.45 * math.sin(a)) for a in (math.radians(x) for x in (30, 60, 90, 120, 150, 180))]
        anel = []
        for (x, y, z) in pts:
            anel.append([bm.verts.new((x + 0.14 * math.cos(b), y + 0.14 * math.sin(b), z)) for b in (2 * math.pi * j / 12 for j in range(12))])
        for i in range(len(anel) - 1):
            for j in range(12):
                bm.faces.new((anel[i][j], anel[i][(j + 1) % 12], anel[i + 1][(j + 1) % 12], anel[i + 1][j]))
    o = _malha(c, 'bengala', construir, (-0.2, 0, 0.1)); _fin(o, M['neve'], 0.0)
    for k in range(5):
        toro(c, M['vermelho'], (-0.2, 0, 0.3 + k * 0.3), 0.15, 0.05, rot=(math.radians(18), 0, 0))


def ic_meia(c, M):
    cubo(c, M['vermelho'], (0, 0, 1.15), (0.7, 0.5, 1.2), bevel=0.2)
    cubo(c, M['vermelho'], (0.35, 0, 0.5), (1.2, 0.5, 0.55), bevel=0.22)
    cubo(c, M['neve'], (0, 0, 1.82), (0.85, 0.6, 0.35), bevel=0.15)
    estrela(c, M['ouro'], (0.0, -0.27, 1.15), 0.22, prof=0.04)


ICONES = {
    'inicio': ic_inicio, 'mundo': ic_mundo, 'familia': ic_familia, 'temporada': ic_temporada, 'memorias': ic_memorias,
    'lucky': ic_lucky, 'correio': ic_correio, 'eventos': ic_eventos, 'arvore': ic_arvore, 'jogos': ic_jogos,
    'royal-tv': ic_royal_tv, 'galeria': ic_galeria, 'colecao': ic_colecao, 'quarto': ic_quarto, 'equipe': ic_equipe,
    'perfil': ic_perfil, 'notificacoes': ic_notificacoes, 'radio': ic_radio, 'configuracoes': ic_configuracoes, 'mais': ic_mais,
    'treno': ic_treno, 'chamine': ic_chamine, 'estrela': ic_estrela, 'boneco': ic_boneco, 'bengala': ic_bengala, 'meia': ic_meia,
}


# ------------------------------------------------------------------ cena
def preparar():
    # limpa a cena sem reiniciar o Blender (reiniciar desliga o complemento MCP)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.curves, bpy.data.worlds):
        for d in list(coll):
            if d.users == 0:
                coll.remove(d)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x = sc.render.resolution_y = TAM; sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    try:
        sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
    except TypeError:
        pass
    ee = sc.eevee
    for a, v in (('taa_render_samples', 48), ('use_shadows', True), ('use_raytracing', True)):
        if hasattr(ee, a):
            setattr(ee, a, v)
    w = bpy.data.worlds.new('Noite'); sc.world = w
    try:
        w.use_nodes = True
    except AttributeError:
        pass
    nt = w.node_tree
    bg = next((n for n in nt.nodes if n.type == 'BACKGROUND'), None) or nt.nodes.new('ShaderNodeBackground')
    out = next((n for n in nt.nodes if n.type == 'OUTPUT_WORLD'), None) or nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs[0].default_value = lin('#A9C8F0'); bg.inputs[1].default_value = 0.9
    cam = bpy.data.cameras.new('Cam'); cam.type = 'ORTHO'; cam.ortho_scale = 3.0
    co = bpy.data.objects.new('Cam', cam); sc.collection.objects.link(co); sc.camera = co
    co.location = (3.6, -4.4, 3.2)
    alvo = bpy.data.objects.new('Alvo', None); sc.collection.objects.link(alvo); alvo.location = (0, 0, 0.95)
    t = co.constraints.new('TRACK_TO'); t.target = alvo; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'

    def luz(nome, tipo, loc, energia, cor, tam=2.0):
        d = bpy.data.lights.new(nome, tipo); d.energy = energia; d.color = lin(cor)[:3]
        if tipo == 'AREA':
            d.size = tam
        o = bpy.data.objects.new(nome, d); sc.collection.objects.link(o); o.location = loc
        tr = o.constraints.new('TRACK_TO'); tr.target = alvo; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
    luz('Chave', 'AREA', (3.5, -3.0, 5.0), 1300, '#FFE2B0', 3.0)
    luz('Recorte', 'AREA', (-3.5, 3.5, 3.5), 1100, '#8FD3FF', 3.0)
    luz('Preenchimento', 'AREA', (-4.0, -3.0, 1.5), 260, '#C9DCFF', 4.0)
    return sc


def main():
    os.makedirs(OUT, exist_ok=True)
    sc = preparar(); M = paleta(); cols = {}
    for nome, fn in ICONES.items():
        col = bpy.data.collections.new('ic_' + nome); sc.collection.children.link(col); cols[nome] = col
        fn(col, M)
        # enquadra: centraliza pela caixa e escala para caber
        objs = [o for o in col.objects]
        bpy.context.view_layer.update()
        pts = [o.matrix_world @ Vector(v) for o in objs for v in o.bound_box]
        mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        raiz = bpy.data.objects.new('raiz_' + nome, None); col.objects.link(raiz)
        for o in objs:
            if o.parent is None:
                o.parent = raiz
        cen = (mn + mx) / 2; maior = max(mx - mn)
        k = 2.3 / maior
        raiz.scale = (k, k, k); raiz.location = (-cen.x * k, -cen.y * k, 0.95 - cen.z * k)
    ids = SO.split(',') if SO else list(ICONES)
    feitos = []
    for nome in ids:
        for n, col in cols.items():
            col.hide_render = n != nome
        sc.render.filepath = os.path.join(OUT, nome + '.png')
        bpy.ops.render.render(write_still=True); feitos.append(nome)
    for col in cols.values():
        col.hide_render = False
    # vitrine na cena salva: ícones lado a lado
    for i, (n, col) in enumerate(cols.items()):
        r = bpy.data.objects.get('raiz_' + n); r.location.x += (i % 5) * 3.0 - 6; r.location.y += (i // 5) * 3.0
    os.makedirs(os.path.join(BASE, 'scenes'), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, 'scenes', 'icones_3d.blend'))
    return feitos


if __name__ == '__main__':
    print('ícones:', main())
