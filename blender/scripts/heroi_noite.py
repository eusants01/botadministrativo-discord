"""ROYAL CHRISTMAS WORLD 2026 · Herói "Noite Gelada" e intro do Portal de Inverno (Fase H)

Parte da cena da vila v3 (scenes/vila_royal_v3.blend) e monta uma noite de inverno cinematográfica:
céu em degradê com estrelas, lua, montanhas e floresta ao redor, luar azul e janelas quentes.

Gera:
  renders/heroi/heroi-desktop.png   (2400×1350, a mansão à direita e céu livre à esquerda para o título)
  renders/heroi/heroi-mobile.png    (1080×1700, mansão embaixo e céu em cima)
  renders/heroi/intro/####.png      (intro: a câmera chega, as janelas acendem e as portas se abrem)
  scenes/heroi_noite.blend

Uso (no Blender já aberto com vila_royal_v3.blend):
  exec(open(<este arquivo>).read()); preparar(); render_herois(); render_intro(1, 66)
Não reinicia o Blender nem usa operadores de malha (funciona pelo complemento MCP).
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

BASE = os.environ.get('RCW3D_BASE', r'C:\Users\danin\Documents\RoyalChristmasWorld3D')
OUT = os.path.join(BASE, 'renders', 'heroi')
INTRO_FIM = 66  # 2,75 s a 24 qps
PORTA = dict(x=0.51, z=1.35, y=8.97)  # vão da porta da mansão (medido na malha rw_inicio)


def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


def principled(nome, cor, rough=0.6, emit=None, forca=0.0, metal=0.0):
    m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
    try:
        m.use_nodes = True
    except AttributeError:
        pass
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = lin(cor); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if emit:
        p.inputs['Emission Color'].default_value = lin(emit); p.inputs['Emission Strength'].default_value = forca
    return m


def bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def malha(nome, construir, col, loc=(0, 0, 0), rot=(0, 0, 0), mat=None):
    bm = bmesh.new(); construir(bm); me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nome, me); col.objects.link(o); o.location = loc; o.rotation_euler = rot
    if mat:
        me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = False
    return o


def colecao(nome):
    c = bpy.data.collections.get(nome)
    if c is None:
        c = bpy.data.collections.new(nome); bpy.context.scene.collection.children.link(c)
    for o in list(c.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    return c


# ------------------------------------------------------------------ céu
def ceu(sc):
    w = bpy.data.worlds.get('Noite gelada') or bpy.data.worlds.new('Noite gelada'); sc.world = w
    try:
        w.use_nodes = True
    except AttributeError:
        pass
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    N = nt.nodes.new; L = nt.links.new
    tc = N('ShaderNodeTexCoord'); sep = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sep.inputs[0])
    rampa = N('ShaderNodeValToRGB'); L(sep.outputs['Z'], rampa.inputs[0])
    e = rampa.color_ramp.elements
    e[0].position = 0.47; e[0].color = lin('#365A8C'); e[1].position = 1.0; e[1].color = lin('#050B1C')
    meio = e.new(0.56); meio.color = lin('#1B3462')
    # estrelas: Voronoi fino, só acima do horizonte
    vor = N('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 180.0; L(tc.outputs['Generated'], vor.inputs['Vector'])
    est = N('ShaderNodeMapRange'); est.inputs['From Min'].default_value = 0.0; est.inputs['From Max'].default_value = 0.06
    est.inputs['To Min'].default_value = 1.0; est.inputs['To Max'].default_value = 0.0; est.clamp = True
    L(vor.outputs['Distance'], est.inputs['Value'])
    mask = N('ShaderNodeMapRange'); mask.inputs['From Min'].default_value = 0.53; mask.inputs['From Max'].default_value = 0.62; mask.clamp = True
    L(sep.outputs['Z'], mask.inputs['Value'])
    mul = N('ShaderNodeMath'); mul.operation = 'MULTIPLY'; L(est.outputs[0], mul.inputs[0]); L(mask.outputs[0], mul.inputs[1])
    mul2 = N('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; mul2.inputs[1].default_value = 6.0; L(mul.outputs[0], mul2.inputs[0])
    add = N('ShaderNodeMix'); add.data_type = 'RGBA'; add.blend_type = 'ADD'; add.inputs['Factor'].default_value = 1.0
    L(rampa.outputs['Color'], add.inputs[6]); L(mul2.outputs[0], add.inputs[7])
    bg = N('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 1.0; L(add.outputs[2], bg.inputs['Color'])
    out = N('ShaderNodeOutputWorld'); L(bg.outputs[0], out.inputs['Surface'])


# ------------------------------------------------------------------ cenário
def cenario(sc):
    col = colecao('Noite · cenário'); rnd = random.Random(1225)
    neve = bpy.data.materials.get('Neve') or principled('Neve', '#EEF4FA', 0.7)
    malha('chao_neve', lambda bm: bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=160), col, (0, 0, -0.03), mat=neve)
    monte = principled('Montanha noturna', '#2A4270', 0.85); topo = principled('Neve azulada', '#C7D9F0', 0.7)
    for i in range(22):
        a = math.radians(15 + i * 150 / 21 + rnd.uniform(-3, 3)); r = rnd.uniform(95, 130); h = rnd.uniform(10, 22); rb = h * rnd.uniform(1.1, 1.6)
        x, y = math.cos(a) * r, math.sin(a) * r
        malha('montanha', lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=rb, radius2=0, depth=h), col, (x, y, h / 2 - 1), (0, 0, rnd.uniform(0, 6)), monte)
        malha('montanha_neve', lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=rb * 0.32, radius2=0, depth=h * 0.32), col,
              (x, y, h - 1 - h * 0.16 + 0.05), (0, 0, rnd.uniform(0, 6)), topo)
    # floresta: cópias ligadas dos pinheiros da vila em volta da placa
    base = [o for o in bpy.data.objects if o.name.startswith('rw_pinheiro_')]
    for i in range(140):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(21, 52)
        x, y = math.cos(a) * r, math.sin(a) * r * 0.9 + 4
        if y < -14 and abs(x) < 14:
            continue
        b = rnd.choice(base); o = bpy.data.objects.new('floresta', b.data); col.objects.link(o)
        bb = [Vector(c) for c in b.bound_box]; cen = sum(bb, Vector()) / 8
        k = rnd.uniform(1.0, 2.2); o.scale = (k, k, k); o.location = (x - cen.x * k, y - cen.y * k, 0); o.rotation_euler.z = rnd.uniform(0, 6.28)
    # lua
    lua = principled('Lua', '#FFF6E0', 0.5, '#FFF2D6', 6.0)
    malha('lua', lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=4.5), col, (-27, 120, 30), mat=lua)
    for p in bpy.data.objects['lua'].data.polygons:
        p.use_smooth = True
    return col


def luzes(sc):
    sol = next((o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN'), None)
    if sol is None:
        sol = bpy.data.objects.new('Luar', bpy.data.lights.new('Luar', 'SUN')); sc.collection.objects.link(sol)
    sol.data.color = lin('#9DBDFF')[:3]; sol.data.energy = 1.6; sol.data.angle = math.radians(3)
    sol.rotation_euler = (math.radians(58), 0, math.radians(200))  # luar vindo de trás, à esquerda (recorte nos telhados)
    col = colecao('Noite · luzes')
    for nome, loc, cor, e in (('Porta quente', (0, 7.9, 1.6), '#FFB766', 120), ('Varanda', (0, 6.2, 3.2), '#FFC37A', 220),
                              ('Praça', (0, -3.8, 3.0), '#FFD08A', 260), ('Preenchimento frio', (-12, -14, 9), '#7FA6FF', 900)):
        d = bpy.data.lights.new(nome, 'POINT'); d.energy = e; d.color = lin(cor)[:3]; d.shadow_soft_size = 0.6
        o = bpy.data.objects.new(nome, d); col.objects.link(o); o.location = loc
    for nome, f in (('Janela acesa', 7.0), ('Luz amarela', 9.0), ('Luz azul', 8.0), ('Luz verde', 8.0), ('Luz vermelha', 8.0), ('Vitral', 3.0)):
        m = bpy.data.materials.get(nome)
        if m:
            bsdf(m).inputs['Emission Strength'].default_value = f


def portas(sc):
    """Duas folhas de porta novas (articuladas) na frente da porta original, com a luz quente atrás."""
    col = colecao('Noite · portas'); x, z, y = PORTA['x'], PORTA['z'], PORTA['y']
    mad = principled('Porta Royal', '#6E1B2C', 0.5); ouro = bpy.data.materials.get('Ouro') or principled('Ouro', '#E9C46A', 0.25, metal=1.0)
    luz = principled('Luz do salão', '#FFE2A8', 0.4, '#FFC873', 0.0)
    malha('luz_salao', lambda bm: bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5), col, (0, y + 0.02, z / 2), (math.radians(90), 0, 0), luz)
    bpy.data.objects['luz_salao'].scale = (x * 2.02, z * 1.01, 1)
    folhas = []
    for lado in (-1, 1):
        piv = bpy.data.objects.new(f'dobradica_{lado}', None); col.objects.link(piv); piv.location = (lado * x, y - 0.035, 0)

        def folha(bm, lado=lado):
            bmesh.ops.create_cube(bm, size=1)
            bmesh.ops.scale(bm, vec=(x * 0.99, 0.06, z * 0.99), verts=bm.verts)
            bmesh.ops.translate(bm, vec=(-lado * x / 2, 0, z / 2), verts=bm.verts)
        f = malha(f'folha_{lado}', folha, col, mat=mad); f.parent = piv
        mac = malha(f'macaneta_{lado}', lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.045), col, (-lado * x * 0.82, -0.05, z * 0.5), mat=ouro)
        mac.parent = piv
        folhas.append(piv)
    return folhas


# ------------------------------------------------------------------ render
def motor(sc, amostras=64):
    sc.render.engine = 'BLENDER_EEVEE'
    sc.eevee.taa_render_samples = amostras
    for a, v in (('use_raytracing', True), ('use_shadows', True), ('use_gtao', True)):
        if hasattr(sc.eevee, a):
            setattr(sc.eevee, a, v)
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except TypeError:
        pass
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'


def camera(nome, loc, alvo, lente):
    c = bpy.data.objects.get(nome)
    if c is None:
        c = bpy.data.objects.new(nome, bpy.data.cameras.new(nome)); bpy.context.scene.collection.objects.link(c)
    c.location = loc; c.data.lens = lente; c.data.clip_end = 400
    c.rotation_euler = (Vector(alvo) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return c


def preparar():
    sc = bpy.context.scene
    ceu(sc); cenario(sc); luzes(sc); portas(sc); motor(sc)
    camera('Heroi desktop', (-15.5, -11.0, 5.6), (-5.0, 12.0, 5.2), 30)
    camera('Heroi mobile', (-3.0, -17.0, 8.5), (0.0, 10.0, 5.0), 40)
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, 'scenes', 'heroi_noite.blend'), copy=True)
    return 'ok'


def render_herois(escala=100, so=None):
    sc = bpy.context.scene; sc.frame_set(1)
    for nome, cam, (w, h) in (('heroi-desktop', 'Heroi desktop', (2400, 1350)), ('heroi-mobile', 'Heroi mobile', (1080, 1700))):
        if so and nome not in so:
            continue
        sc.camera = bpy.data.objects[cam]; sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = escala
        sc.render.filepath = os.path.join(OUT, nome + '.png'); bpy.ops.render.render(write_still=True)
    return 'ok'


def animar_intro():
    """Quadros 1–66: aproximação; janelas acendem (6–30); portas abrem (38–58); luz do salão cresce (36–66)."""
    sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = INTRO_FIM; sc.render.fps = 24
    cam = camera('Intro', (-5.0, -12.0, 6.5), (0, 9, 3.2), 30)
    cam.animation_data_clear()
    # contorna a árvore central pela esquerda e termina diante da porta
    caminho = [(1, (-5.0, -12.0, 6.5), (0, 9, 3.2)), (26, (-3.2, -1.6, 3.4), (0, 9, 2.2)), (46, (-1.3, 5.2, 1.6), (0, 9, 0.95)), (INTRO_FIM, (0.0, 6.6, 0.95), (0, 9, 0.75))]
    alvo = bpy.data.objects.get('Intro alvo') or bpy.data.objects.new('Intro alvo', None)
    if alvo.name not in sc.collection.objects:
        sc.collection.objects.link(alvo)
    alvo.animation_data_clear()
    for f, loc, a in caminho:
        cam.location = loc; cam.keyframe_insert('location', frame=f)
        alvo.location = a; alvo.keyframe_insert('location', frame=f)
    cam.constraints.clear(); t = cam.constraints.new('TRACK_TO'); t.target = alvo; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
    # janelas acendendo
    for nome, ini, fim, forte in (('Janela acesa', 6, 22, 7.0), ('Luz amarela', 10, 26, 9.0), ('Luz vermelha', 14, 28, 8.0), ('Luz verde', 16, 30, 8.0), ('Luz azul', 18, 30, 8.0)):
        m = bpy.data.materials.get(nome)
        if not m:
            continue
        s = bsdf(m).inputs['Emission Strength']; m.node_tree.animation_data_clear()
        s.default_value = 0.0; s.keyframe_insert('default_value', frame=ini)
        s.default_value = forte; s.keyframe_insert('default_value', frame=fim)
    # portas
    for lado in (-1, 1):
        piv = bpy.data.objects[f'dobradica_{lado}']; piv.animation_data_clear()
        piv.rotation_euler = (0, 0, 0); piv.keyframe_insert('rotation_euler', frame=38)
        piv.rotation_euler = (0, 0, lado * math.radians(-105)); piv.keyframe_insert('rotation_euler', frame=58)
    luz = bpy.data.materials['Luz do salão']; s = bsdf(luz).inputs['Emission Strength']; luz.node_tree.animation_data_clear()
    for f, v in ((1, 0.0), (36, 0.4), (50, 2.5), (58, 7.0), (INTRO_FIM, 22.0)):
        s.default_value = v; s.keyframe_insert('default_value', frame=f)
    pl = bpy.data.objects['Porta quente'].data; pl.animation_data_clear()
    for f, v in ((1, 0.0), (38, 20.0), (60, 600.0), (INTRO_FIM, 1400.0)):
        pl.energy = v; pl.keyframe_insert('energy', frame=f)
    return 'ok'


def render_intro(ini, fim, largura=960, altura=540, amostras=24):
    sc = bpy.context.scene; motor(sc, amostras); sc.camera = bpy.data.objects['Intro']
    sc.render.resolution_x = largura; sc.render.resolution_y = altura; sc.render.resolution_percentage = 100
    pasta = os.path.join(OUT, 'intro'); os.makedirs(pasta, exist_ok=True)
    for f in range(ini, fim + 1):
        sc.frame_set(f); sc.render.filepath = os.path.join(pasta, f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
    return f'{ini}-{fim}'


# ------------------------------------------------------------------ capas do Royal Radio
CAPAS = [  # (faixa, câmera, alvo, lente)
    ('lareira-da-royal', (1.6, 5.7, 2.1), (0, 9, 3.3), 30),
    ('neve-na-janela', (-9.6, 5.2, 2.2), (-12, 10, 1.9), 40),
    ('cartinhas-a-meia-noite', (-14.6, 4.4, 1.5), (-11.8, 10, 2.6), 30),
    ('cafe-com-canela', (8.2, -3.5, 2.2), (8.4, 3, 1.4), 32),
    ('inverno-imperial', (-4.6, -4.5, 0.9), (-8.4, 3, 5.2), 24),
    ('aurora-da-familia', (0, -26, 15), (0, 4, 0), 35),
    ('estrelas-sobre-a-mansao', (-2.6, -1.8, 0.7), (-0.8, 10, 8.0), 22),
    ('ultima-noite-de-dezembro', (2.8, -2.4, 0.9), (0, 2, 4.2), 24),
]


def render_capas(tam=512):
    """Uma capa quadrada por faixa, com as janelas acesas e as portas fechadas."""
    sc = bpy.context.scene; motor(sc, 48); sc.frame_set(30)
    for nome in ('Janela acesa', 'Luz amarela', 'Luz vermelha', 'Luz verde', 'Luz azul'):
        m = bpy.data.materials.get(nome)
        if m:
            if m.node_tree.animation_data:
                m.node_tree.animation_data.action = None
            bsdf(m).inputs['Emission Strength'].default_value = 7.0
    pasta = os.path.join(BASE, 'renders', 'capas'); os.makedirs(pasta, exist_ok=True)
    sc.render.resolution_x = sc.render.resolution_y = tam; sc.render.resolution_percentage = 100
    for nome, loc, alvo, lente in CAPAS:
        sc.camera = camera('Capa', loc, alvo, lente)
        sc.render.filepath = os.path.join(pasta, nome + '.png'); bpy.ops.render.render(write_still=True)
    return 'ok'


# ------------------------------------------------------------------ cartões "Destinos da vila" (home)
DESTINOS = [  # (área do site, câmera, alvo, lente)
    ('mundo', (0, -26, 15), (0, 4, 0), 32),
    ('inicio', (-3.5, -1.5, 6.5), (0, 10, 4.0), 30),
    ('cartoes', (-6.0, 2.0, 6.0), (-11.8, 10, 1.5), 32),
    ('lucky', (6.0, 2.0, 6.0), (12.0, 10, 1.5), 32),
    ('eventos', (6.0, -12.0, 6.0), (0, -4, 1.0), 32),
    ('arvore', (5.5, -6.5, 4.0), (0, 2, 2.6), 30),
    ('membros', (3.0, -5.0, 5.0), (8.4, 2.8, 1.2), 32),
    ('equipe', (-2.0, -5.0, 6.0), (-8.4, 2.9, 2.5), 32),
    ('royal-tv', (-5.0, -11.0, 5.0), (-12.8, -4.3, 1.5), 32),
    ('galeria', (6.0, -11.0, 5.0), (12.8, -3.8, 1.5), 32),
]


def render_destinos(w=640, h=420):
    sc = bpy.context.scene; motor(sc, 32); sc.frame_set(30)
    for nome in ('Janela acesa', 'Luz amarela', 'Luz vermelha', 'Luz verde', 'Luz azul'):
        m = bpy.data.materials.get(nome)
        if m:
            if m.node_tree.animation_data:
                m.node_tree.animation_data.action = None
            bsdf(m).inputs['Emission Strength'].default_value = 7.0
    pasta = os.path.join(BASE, 'renders', 'destinos'); os.makedirs(pasta, exist_ok=True)
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    for nome, loc, alvo, lente in DESTINOS:
        sc.camera = camera('Destino', loc, alvo, lente)
        sc.render.filepath = os.path.join(pasta, nome + '.png'); bpy.ops.render.render(write_still=True)
    return 'ok'
