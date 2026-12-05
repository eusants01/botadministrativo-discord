"""ROYAL CHRISTMAS WORLD 2026 · Vila v2 em blocos (estilo low-poly de jogo, animada)

Mesma planta e proporção da vila v1 (vila_royal.py), refeita com peças em blocos
chanfrados, cores de plástico liso e sombreamento plano — visual inspirado em jogos
de construção por blocos, sem logotipos, personagens ou texturas de terceiros.

Animações em loop (240 quadros a 24 qps = 10 s), exportadas num único clipe glTF:
  estrela da árvore girando, Lucky Block flutuando, fumaça das chaminés, trenó dando
  a volta na praça, antena do estúdio, luzes da praça piscando, bandeira do conselho
  e boneco de neve acenando.
Cada construção continua sendo o objeto "rw_<área>" com a propriedade rw_area.
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

BASE = os.environ.get('RCW3D_BASE', r'C:\Users\danin\Documents\RoyalChristmasWorld3D')
TEX = os.path.join(BASE, 'textures')
FPS, FRAMES = 24, 240

# ------------------------------------------------------------------ cena limpa
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.images, bpy.data.actions):
    for d in list(coll):
        if d.users == 0:
            coll.remove(d)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
scene = bpy.context.scene
scene.render.fps = FPS; scene.frame_start, scene.frame_end = 1, FRAMES
col = bpy.data.collections.new('RW_Export'); scene.collection.children.link(col)
aux = bpy.data.collections.new('RW_Preview'); scene.collection.children.link(aux)


def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


def principled(m):
    try:
        m.use_nodes = True
    except AttributeError:
        pass
    nt = m.node_tree
    p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if p is None:
        p = nt.nodes.new('ShaderNodeBsdfPrincipled')
        out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None) or nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(p.outputs[0], out.inputs[0])
    return p


def plastic(name, color, rough=0.45, metal=0.0, emit=None, strength=0.0):
    m = bpy.data.materials.new(name); p = principled(m)
    p.inputs['Base Color'].default_value = lin(color)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if emit:
        p.inputs['Emission Color'].default_value = lin(emit)
        p.inputs['Emission Strength'].default_value = strength
    return m


def image_mat(name, path, alpha=False):
    m = bpy.data.materials.new(name); p = principled(m); nt = m.node_tree
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(tex.outputs['Color'], p.inputs['Base Color'])
    if alpha:
        nt.links.new(tex.outputs['Alpha'], p.inputs['Alpha'])
        try:
            m.surface_render_method = 'BLENDED'
        except AttributeError:
            m.blend_method = 'BLEND'
    p.inputs['Roughness'].default_value = 0.5
    return m


# Paleta própria em plástico liso (saturada, legível de longe)
M = {
    'creme': plastic('Bloco creme', '#F3E3C3'), 'pedra': plastic('Bloco pedra', '#C9C2B6'),
    'vermelho': plastic('Bloco vermelho Royal', '#B3263A'), 'verde': plastic('Bloco verde pinheiro', '#2E8B57'),
    'azul': plastic('Bloco azul', '#2F6DB5'), 'neve': plastic('Bloco neve', '#FFFFFF', 0.6),
    'madeira': plastic('Bloco madeira', '#8B5A2B'), 'ouro': plastic('Bloco ouro', '#F2C94C', 0.3, 0.35),
    'janela': plastic('Bloco janela acesa', '#FFE08A', 0.4, emit='#FFD060', strength=3.5),
    'base': plastic('Placa de neve', '#EEF3F8', 0.7), 'base2': plastic('Placa de neve 2', '#E2EAF2', 0.7),
    'caminho': plastic('Caminho', '#B9C7D6', 0.55), 'folha': plastic('Bloco folha', '#1F7A4A', 0.5),
    'folha2': plastic('Bloco folha clara', '#2FA061', 0.5), 'tronco': plastic('Bloco tronco', '#6B4226'),
    'escuro': plastic('Bloco tela', '#1B2333', 0.3, emit='#3A7BD5', strength=1.2),
    'laranja': plastic('Bloco cenoura', '#F2842B'), 'preto': plastic('Bloco carvão', '#22252B'),
    'luz_r': plastic('Luz vermelha', '#FF4D5E', 0.3, emit='#FF4D5E', strength=4.0),
    'luz_v': plastic('Luz verde', '#4DFF9A', 0.3, emit='#4DFF9A', strength=4.0),
    'luz_a': plastic('Luz amarela', '#FFD34D', 0.3, emit='#FFD34D', strength=4.0),
}
M['brasao'] = image_mat('Brasão oficial', os.path.join(TEX, 'crest-natal.png'), alpha=True)
M['bruna'] = image_mat('Retrato oficial da Bruna', os.path.join(TEX, 'bruna-card.png'))


def link(o, collection=col):
    for c in o.users_collection:
        c.objects.unlink(o)
    collection.objects.link(o); return o


def apply_bevel(o, width):
    if width <= 0:
        return o
    mod = o.modifiers.new('Chanfro', 'BEVEL'); mod.width = width; mod.segments = 1; mod.limit_method = 'ANGLE'
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return o


def block(name, size, loc, m, rot=(0, 0, 0), bevel=0.05):
    """Peça em bloco (equivalente a uma Part) com chanfro e sombreamento plano."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m); link(o)
    return apply_bevel(o, min(bevel, min(size) * 0.3))


def wedge(name, w, d, h, loc, m, facing=-1, bevel=0.04):
    """Peça em cunha (rampa). Sobe em direção a +Y (facing=1) ou -Y (facing=-1)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    x, y = w / 2, d / 2
    if facing > 0:
        pts = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, y, h), (x, y, h)]
        faces = [(0, 1, 5, 4), (1, 2, 5), (0, 4, 3), (2, 3, 4, 5), (0, 3, 2, 1)]
    else:
        pts = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, h), (x, -y, h)]
        faces = [(0, 1, 5, 4), (1, 2, 5), (0, 4, 3), (3, 2, 5, 4), (0, 3, 2, 1)]
    v = [bm.verts.new(p) for p in pts]
    for f in faces:
        bm.faces.new([v[i] for i in f])
    bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; me.materials.append(m); link(o)
    return apply_bevel(o, bevel)


def roof(prefix, w, d, h, loc, m, snow=True):
    """Telhado de duas águas feito com duas cunhas, como num jogo de blocos."""
    x, y, z = loc
    parts = [wedge(f'{prefix}_agua_frente', w, d / 2, h, (x, y - d / 4, z), m, facing=1),
             wedge(f'{prefix}_agua_fundo', w, d / 2, h, (x, y + d / 4, z), m, facing=-1)]
    if snow:
        parts.append(block(f'{prefix}_neve', (w + 0.1, d * 0.28, 0.16), (x, y, z + h - 0.02), M['neve'], bevel=0.04))
    return parts


def cylinder(name, r, h, loc, m, verts=12, r2=None, rot=(0, 0, 0)):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(m); link(o)
    return apply_bevel(o, 0.03)


def windows(prefix, xs, z, y, w=0.42, h=0.48):
    out = []
    for i, x in enumerate(xs):
        out.append(block(f'{prefix}_moldura_{i}', (w + 0.14, 0.08, h + 0.14), (x, y + 0.02, z), M['madeira'], bevel=0.02))
        out.append(block(f'{prefix}_janela_{i}', (w, 0.1, h), (x, y - 0.02, z), M['janela'], bevel=0.01))
    return out


def join(parts, area, label, desc):
    for o in parts:
        o.select_set(False)
    with bpy.context.temp_override(active_object=parts[0], selected_editable_objects=parts, selected_objects=parts):
        bpy.ops.object.join()
    o = parts[0]; o.name = f'rw_{area}'; o.data.name = f'rw_{area}_mesh'
    o['rw_area'] = area; o['rw_nome'] = label; o['rw_desc'] = desc
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def merge(parts, name):
    for o in parts:
        o.select_set(False)
    with bpy.context.temp_override(active_object=parts[0], selected_editable_objects=parts, selected_objects=parts):
        bpy.ops.object.join()
    parts[0].name = name; return parts[0]


def shift(o, x, y):
    for v in o.data.vertices:
        v.co.x += x; v.co.y += y
    o.data.update(); return o


S = 0.0285
def pos(px, py):
    return ((px - 500) * S * 1.25, (430 - py) * S * 1.6)


# ------------------------------------------------------------------- animação
def key(o, frame, **props):
    for attr, val in props.items():
        setattr(o, attr, val); o.keyframe_insert(data_path=attr, frame=frame)


def linear(o):
    ad = o.animation_data
    if ad and ad.action:
        try:
            fcs = ad.action.fcurves
        except AttributeError:  # Blender 4.4+: ações em camadas
            fcs = [fc for layer in ad.action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'


def centered(o, loc):
    """block() aplica a posição na malha (origem no 0); peças animadas precisam
    girar/subir em torno do próprio centro."""
    from mathutils import Matrix
    o.data.transform(Matrix.Translation(-Vector(loc))); o.location = loc
    return o


def parent_to(child, parent):
    child.parent = parent; child.matrix_parent_inverse = parent.matrix_world.inverted()
    return child


# ---------------------------------------------------------------- construções
def mansao():
    p = [block('m_base', (6.6, 3.0, 0.3), (0, 0, 0.15), M['pedra']), block('m_corpo', (6.4, 2.8, 2.5), (0, 0, 1.55), M['creme']),
         block('m_torre', (2.4, 2.6, 2.0), (0, -0.1, 3.8), M['pedra'])]
    p += roof('m_tel', 6.8, 3.2, 1.1, (0, 0, 2.8), M['vermelho']) + roof('m_tel_torre', 2.8, 3.0, 1.1, (0, -0.1, 4.8), M['vermelho'])
    p += [block('m_porta', (1.0, 0.16, 1.5), (0, -1.45, 1.05), M['madeira']), block('m_porta_arco', (1.3, 0.14, 0.22), (0, -1.47, 1.85), M['ouro']),
          block('m_degrau', (2.2, 0.8, 0.2), (0, -1.8, 0.1), M['pedra'])]
    p += windows('m', (-2.6, -1.7, 1.7, 2.6), 1.9, -1.45) + windows('m_t', (-0.55, 0.55), 3.6, -1.42)
    p += [block('m_chamine', (0.5, 0.5, 1.4), (2.2, 0.6, 3.5), M['pedra'])]
    # brasão oficial e retrato oficial da Bruna (artes 2D preservadas)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -1.44, 4.25), rotation=(math.pi / 2, 0, 0))
    c = bpy.context.active_object; c.name = 'm_brasao'; c.scale = (1.0, 1.07, 1); bpy.ops.object.transform_apply(scale=True)
    c.data.materials.append(M['brasao']); p.append(link(c))
    p += [block('m_moldura', (1.1, 0.1, 0.98), (-1.4, -1.47, 1.75), M['ouro'])]
    bpy.ops.mesh.primitive_plane_add(size=1, location=(-1.4, -1.53, 1.75), rotation=(math.pi / 2, 0, 0))
    b = bpy.context.active_object; b.name = 'm_retrato_bruna'; b.scale = (0.92, 0.8, 1); bpy.ops.object.transform_apply(scale=True)
    b.data.materials.append(M['bruna']); p.append(link(b))
    p += [block('m_lanterna_e', (0.24, 0.24, 0.34), (-0.8, -1.56, 1.6), M['janela']), block('m_lanterna_d', (0.24, 0.24, 0.34), (0.8, -1.56, 1.6), M['janela'])]
    return p, [(2.2, 0.6, 4.3)]  # chaminé


def correio():
    p = [block('c_corpo', (2.8, 2.2, 1.9), (0, 0, 0.95), M['creme']), block('c_porta', (0.7, 0.14, 1.15), (0, -1.1, 0.6), M['madeira'])]
    p += roof('c_tel', 3.1, 2.5, 1.0, (0, 0, 1.9), M['verde']) + windows('c', (-0.9, 0.9), 1.2, -1.1)
    p += [block('c_placa', (1.2, 0.12, 0.55), (0, -1.2, 2.35), M['neve']), block('c_selo', (0.3, 0.14, 0.3), (0.35, -1.24, 2.35), M['vermelho']),
          block('c_caixa', (0.45, 0.45, 0.8), (1.75, -1.0, 0.4), M['vermelho']), block('c_caixa_topo', (0.5, 0.5, 0.14), (1.75, -1.0, 0.86), M['ouro'])]
    return p, []


def camara():
    p = [block('l_corpo', (3.0, 2.6, 1.8), (0, 0, 0.9), M['pedra']), block('l_borda', (3.2, 2.8, 0.25), (0, 0, 1.9), M['ouro'])]
    for i, (s, z) in enumerate(((2.2, 2.2), (1.6, 2.55), (0.9, 2.85))):  # domo em degraus de blocos
        p.append(block(f'l_domo{i}', (s, s, 0.38), (0, 0, z), M['ouro'], rot=(0, 0, math.pi / 4 * (i % 2))))
    p += [block('l_porta', (0.9, 0.16, 1.2), (0, -1.3, 0.6), M['madeira'])] + windows('l', (-1.0, 1.0), 1.0, -1.3, 0.34, 0.5)
    return p, []


def conselho():
    p = [block('e_corpo', (3.4, 2.4, 1.7), (0, 0, 0.85), M['creme']), block('e_torre', (1.1, 1.1, 2.0), (0, 0, 2.6), M['pedra'])]
    p += roof('e_tel', 3.7, 2.7, 0.8, (0, 0, 1.7), M['vermelho'])
    p += [block('e_relogio', (0.6, 0.12, 0.6), (0, -0.6, 2.9), M['neve']), block('e_ponteiro', (0.06, 0.13, 0.26), (0, -0.62, 2.95), M['preto']),
          block('e_topo', (1.3, 1.3, 0.3), (0, 0, 3.75), M['vermelho']), block('e_mastro', (0.08, 0.08, 1.2), (0, 0, 4.5), M['madeira'])]
    p += windows('e', (-1.2, -0.6, 0.6, 1.2), 0.95, -1.2, 0.3, 0.6) + [block('e_porta', (0.6, 0.14, 1.0), (0, -1.2, 0.5), M['madeira'])]
    return p, []


def casas():
    p, chim = [], []
    for i, (dx, h, roofm) in enumerate(((-1.6, 1.2, M['vermelho']), (0, 1.6, M['verde']), (1.6, 1.2, M['azul']))):
        p += [block(f'f_casa{i}', (1.3, 1.4, h), (dx, 0, h / 2), M['creme']), block(f'f_porta{i}', (0.4, 0.12, 0.7), (dx, -0.7, 0.35), M['madeira'])]
        p += roof(f'f_tel{i}', 1.5, 1.6, 0.7, (dx, 0, h), roofm) + windows(f'f{i}', (dx,), h - 0.35, -0.7, 0.3, 0.3)
        if i != 1:
            p.append(block(f'f_chamine{i}', (0.25, 0.25, 0.6), (dx + 0.35, 0.3, h + 0.6), M['pedra'])); chim.append((dx + 0.35, 0.3, h + 1.0))
    return p, chim


def estudio():
    p = [block('t_corpo', (3.0, 2.2, 1.9), (0, 0, 0.95), M['pedra']), block('t_teto', (3.3, 2.5, 0.25), (0, 0, 2.0), M['azul']),
         block('t_neve', (3.3, 2.5, 0.12), (0, 0, 2.18), M['neve']), block('t_tela', (1.6, 0.14, 0.9), (-0.5, -1.1, 1.15), M['escuro']),
         block('t_porta', (0.6, 0.14, 1.0), (1.0, -1.1, 0.5), M['madeira']), block('t_base_antena', (0.2, 0.2, 0.7), (0.8, 0.4, 2.6), M['ouro'])]
    return p, []


def praca():
    p = [cylinder('p_base', 2.3, 0.3, (0, 0, 0.15), M['pedra'], 8)]
    for k in range(6):
        a = k * math.pi / 3
        p.append(block(f'p_coluna{k}', (0.24, 0.24, 1.6), (1.65 * math.cos(a), 1.65 * math.sin(a), 1.1), M['creme']))
    p += [cylinder('p_teto', 2.3, 1.0, (0, 0, 2.4), M['vermelho'], 6, r2=0.2), cylinder('p_neve', 1.0, 0.4, (0, 0, 2.85), M['neve'], 6, r2=0.15)]
    return p, []


def museu():
    p = [block('g_degrau1', (3.8, 2.4, 0.22), (0, 0, 0.11), M['pedra']), block('g_degrau2', (3.4, 2.1, 0.22), (0, 0.05, 0.33), M['pedra']),
         block('g_corpo', (3.0, 1.6, 1.6), (0, 0.25, 1.24), M['creme']), block('g_viga', (3.4, 2.0, 0.3), (0, 0.05, 2.2), M['pedra'])]
    for k in range(5):
        p.append(block(f'g_coluna{k}', (0.26, 0.26, 1.6), (-1.4 + k * 0.7, -0.75, 1.24), M['creme']))
    p += roof('g_front', 3.5, 2.1, 0.6, (0, 0.05, 2.35), M['pedra']) + [block('g_medalha', (0.42, 0.12, 0.42), (0, -1.0, 2.55), M['ouro'])]
    return p, []


PLACES = [
    ('inicio', 500, 195, mansao, 'Mansão Royal', 'A casa onde Bruna recebe a Família.'),
    ('cartoes', 165, 205, correio, 'Agência do Correio', 'Cartinhas no canal ou na DM.'),
    ('lucky', 835, 205, camara, 'Câmara dos Tesouros', 'Conquistas recentes das Lucky Blocks.'),
    ('equipe', 265, 362, conselho, 'Salão do Conselho', 'Quem organiza a Família.'),
    ('membros', 735, 362, casas, 'Casas da Família', 'Membros direto do Discord.'),
    ('royal-tv', 140, 515, estudio, 'Estúdio Royal TV', 'Vídeos e bastidores.'),
    ('eventos', 500, 515, praca, 'Praça Central', 'Eventos com confirmação de presença.'),
    ('galeria', 860, 515, museu, 'Museu Royal', 'Artes e memórias da temporada.'),
]
buildings, chimneys = {}, []
for area, px, py, fn, label, desc in PLACES:
    parts, chim = fn()
    o = shift(join(parts, area, label, desc), *pos(px, py))
    buildings[area] = o
    x, y = pos(px, py); chimneys += [(area, (cx + x, cy + y, cz)) for cx, cy, cz in chim]

# ------------------------------------------------------------- placa e caminhos
tiles = []
for i in range(-8, 9):
    for j in range(-6, 7):
        tiles.append(block(f'placa_{i}_{j}', (2.0, 2.0, 0.2), (i * 2.0, 1.0 + j * 2.0, -0.1), M['base'] if (i + j) % 2 else M['base2'], bevel=0.02))
merge(tiles, 'rw_placa')
paths = []
for i, (a, b) in enumerate([((500, 195), (500, 515)), ((165, 205), (835, 205)), ((265, 362), (735, 362)), ((140, 515), (860, 515))]):
    (x1, y1), (x2, y2) = pos(*a), pos(*b)
    L = math.hypot(x2 - x1, y2 - y1); ang = math.atan2(y2 - y1, x2 - x1)
    paths.append(block(f'caminho{i}', (L + 1.0, 1.2, 0.06), ((x1 + x2) / 2, (y1 + y2) / 2, 0.03), M['caminho'], rot=(0, 0, ang), bevel=0.02))
merge(paths, 'rw_caminhos')


# ------------------------------------------------------- árvores em blocos
def pine(name, s, ornaments=False):
    parts = [block(f'{name}_tronco', (0.3 * s, 0.3 * s, 0.6 * s), (0, 0, 0.3 * s), M['tronco'])]
    for k, (w, z) in enumerate(((1.8, 0.85), (1.35, 1.45), (0.9, 2.0), (0.45, 2.45))):
        parts.append(block(f'{name}_copa{k}', (w * s, w * s, 0.55 * s), (0, 0, z * s), M['folha'] if k % 2 == 0 else M['folha2'], rot=(0, 0, math.pi / 4 * (k % 2))))
        parts.append(block(f'{name}_neve{k}', (w * s * 0.6, w * s * 0.6, 0.12 * s), (0, 0, (z + 0.3) * s), M['neve'], rot=(0, 0, math.pi / 4 * (k % 2))))
    if ornaments:
        rnd = random.Random(3)
        for k in range(16):
            a = k * 2.3; h = 0.8 + (k % 4) * 0.45; r = (0.95 - (h - 0.8) * 0.35) * s
            parts.append(block(f'{name}_bola{k}', (0.16 * s, 0.16 * s, 0.16 * s), (r * math.cos(a), r * math.sin(a), h * s), (M['luz_r'], M['luz_a'], M['luz_v'])[k % 3]))
    return merge(parts, name)


tx, ty = pos(500, 385)
central = pine('rw_arvore_central', 1.7, ornaments=True); central.location = (tx, ty, 0)
estrela = block('rw_anim_estrela', (0.55, 0.18, 0.55), (tx, ty, 1.7 * 2.95), M['ouro'], rot=(0, 0, 0))
centered(estrela, (tx, ty, 1.7 * 2.95))
for f, rz, z in ((1, 0, 0), (120, math.pi, 0.15), (240, 2 * math.pi, 0)):
    key(estrela, f, rotation_euler=(0, 0, rz), location=(tx, ty, 1.7 * 2.95 + z))
linear(estrela)

base_tree = pine('rw_pinheiro', 0.85)
rnd = random.Random(26); spots = []
while len(spots) < 24:
    x, y = rnd.uniform(-16, 16), rnd.uniform(-10, 12)
    if all(math.hypot(x - pos(px, py)[0], y - pos(px, py)[1]) > 3.4 for _, px, py, *_ in PLACES) and abs(x) > 1.4 and math.hypot(x - tx, y - ty) > 3.8:
        spots.append((x, y))
for i, (x, y) in enumerate(spots):
    o = base_tree if i == 0 else link(base_tree.copy())
    o.name = f'rw_pinheiro_{i:02d}'; o.location = (x, y, 0); s = rnd.uniform(0.75, 1.3); o.scale = (s, s, s)

# postes de luz em blocos
lamps = []
for i, (px, py) in enumerate([(330, 205), (670, 205), (500, 300), (380, 470), (620, 470), (320, 515), (680, 515)]):
    x, y = pos(px, py)
    lamps += [block(f'poste{i}', (0.14, 0.14, 1.8), (x, y - 0.8, 0.9), M['preto']), block(f'poste_luz{i}', (0.32, 0.32, 0.32), (x, y - 0.8, 1.95), M['janela'])]
merge(lamps, 'rw_postes')

# -------------------------------------------------------------- animações
# Lucky Block dourado flutuando e girando diante da Câmara dos Tesouros
lx, ly = pos(835, 205)
lb = block('rw_anim_lucky', (0.55, 0.55, 0.55), (lx + 1.9, ly - 1.1, 0.9), M['ouro'])
q = block('rw_anim_lucky_q', (0.18, 0.6, 0.18), (lx + 1.9, ly - 1.1, 0.9), M['vermelho'])  # faixa do “?”
lb = centered(merge([lb, q], 'rw_anim_lucky'), (lx + 1.9, ly - 1.1, 0.9))
for f, z, rz in ((1, 0.9, 0), (60, 1.25, math.pi / 2), (120, 0.9, math.pi), (180, 1.25, 1.5 * math.pi), (240, 0.9, 2 * math.pi)):
    key(lb, f, location=(lx + 1.9, ly - 1.1, z), rotation_euler=(0, 0, rz))
linear(lb); parent_to(lb, buildings['lucky'])

# fumaça das chaminés: 3 blocos por chaminé subindo em fila
for ci, (area, (cx, cy, cz)) in enumerate(chimneys):
    for k in range(3):
        puff = centered(block(f'rw_anim_fumaca_{ci}_{k}', (0.3, 0.3, 0.3), (cx, cy, cz), M['neve'], bevel=0.06), (cx, cy, cz))
        off = k * 80
        # ciclo de 240 quadros: sobe 2,2 m e encolhe; volta ao início instantaneamente
        start = 1 + off
        for f in range(1, FRAMES + 1, 10):
            t = ((f - start) % 240) / 240
            puff.location = (cx + math.sin(t * 6) * 0.15, cy, cz + t * 2.2); s = max(0.02, 1.0 - t)
            puff.scale = (s, s, s)
            puff.keyframe_insert('location', frame=f); puff.keyframe_insert('scale', frame=f)
        linear(puff); parent_to(puff, buildings[area])

# trenó dando a volta na praça (pivô girando)
px_, py_ = pos(500, 515)
pivo = bpy.data.objects.new('rw_anim_treno_pivo', None); pivo.location = (px_, py_, 0); link(pivo)
treno = [block('treno_corpo', (1.1, 0.6, 0.45), (0, -3.2, 0.45), M['vermelho']), block('treno_assento', (0.5, 0.6, 0.35), (-0.35, -3.2, 0.8), M['vermelho']),
         block('treno_esqui_a', (1.4, 0.08, 0.08), (0, -2.95, 0.12), M['ouro']), block('treno_esqui_b', (1.4, 0.08, 0.08), (0, -3.45, 0.12), M['ouro']),
         block('treno_presente', (0.4, 0.4, 0.4), (0.25, -3.2, 0.85), M['verde']), block('treno_laco', (0.44, 0.1, 0.44), (0.25, -3.2, 0.86), M['ouro']),
         block('rena_corpo', (0.8, 0.3, 0.35), (1.3, -3.2, 0.55), M['madeira']), block('rena_cabeca', (0.3, 0.26, 0.3), (1.8, -3.2, 0.85), M['madeira']),
         block('rena_nariz', (0.1, 0.1, 0.1), (1.98, -3.2, 0.85), M['luz_r'])]
for leg in ((1.05, -3.1), (1.05, -3.3), (1.55, -3.1), (1.55, -3.3)):
    treno.append(block(f'rena_pata_{leg}', (0.08, 0.08, 0.4), (leg[0], leg[1], 0.2), M['madeira']))
t_obj = merge(treno, 'rw_anim_treno'); t_obj.parent = pivo
for f, rz in ((1, 0), (240, 2 * math.pi)):
    key(pivo, f, rotation_euler=(0, 0, rz))
linear(pivo)

# antena do estúdio balançando
sx_, sy_ = pos(140, 515)
antena = block('rw_anim_antena', (0.9, 0.12, 0.6), (0, 0, 0), M['ouro']); antena.location = (sx_ + 0.8, sy_ + 0.4, 3.05)
for f, rz in ((1, -0.6), (120, 0.6), (240, -0.6)):
    key(antena, f, rotation_euler=(0.35, 0, rz))
parent_to(antena, buildings['royal-tv'])

# luzes da praça piscando (escala), alternadas
for k in range(12):
    a = k * math.pi / 6
    bulb = block(f'rw_anim_luz_{k}', (0.16, 0.16, 0.16), (0, 0, 0), (M['luz_r'], M['luz_a'], M['luz_v'])[k % 3])
    bulb.location = (px_ + 2.0 * math.cos(a), py_ + 2.0 * math.sin(a), 1.95)
    for f in range(1, FRAMES + 1, 30):
        on = ((f // 30) + k) % 2 == 0
        bulb.scale = (1.25, 1.25, 1.25) if on else (0.55, 0.55, 0.55); bulb.keyframe_insert('scale', frame=f)
    parent_to(bulb, buildings['eventos'])

# bandeira do conselho
ex_, ey_ = pos(265, 362)
band = block('rw_anim_bandeira', (0.7, 0.05, 0.42), (0, 0, 0), M['vermelho']); band.data.transform(__import__('mathutils').Matrix.Translation(Vector((0.35, 0, 0))))
band.location = (ex_ + 0.04, ey_, 4.85)
for f, rz in ((1, -0.25), (60, 0.25), (120, -0.25), (180, 0.25), (240, -0.25)):
    key(band, f, rotation_euler=(0, 0, rz))
parent_to(band, buildings['equipe'])

# boneco de neve acenando, perto da árvore
bx, by = tx + 2.6, ty - 1.4
neve = [block('bn_corpo', (0.9, 0.9, 0.8), (bx, by, 0.4), M['neve']), block('bn_meio', (0.7, 0.7, 0.6), (bx, by, 1.08), M['neve']),
        block('bn_cabeca', (0.55, 0.55, 0.5), (bx, by, 1.63), M['neve']), block('bn_cartola', (0.5, 0.5, 0.08), (bx, by, 1.92), M['preto']),
        block('bn_cartola_topo', (0.34, 0.34, 0.36), (bx, by, 2.1), M['preto']), block('bn_faixa', (0.36, 0.36, 0.08), (bx, by, 1.99), M['vermelho']),
        block('bn_nariz', (0.1, 0.24, 0.1), (bx, by - 0.38, 1.63), M['laranja']), block('bn_olho_e', (0.08, 0.04, 0.08), (bx - 0.12, by - 0.28, 1.73), M['preto']),
        block('bn_olho_d', (0.08, 0.04, 0.08), (bx + 0.12, by - 0.28, 1.73), M['preto']), block('bn_cachecol', (0.62, 0.62, 0.12), (bx, by, 1.4), M['vermelho'])]
boneco = merge(neve, 'rw_boneco_neve')
braco = block('rw_anim_braco', (0.7, 0.08, 0.08), (0, 0, 0), M['madeira']); braco.data.transform(__import__('mathutils').Matrix.Translation(Vector((0.35, 0, 0))))
braco.location = (bx + 0.33, by, 1.2)
for f, ry in ((1, -0.4), (30, -0.9), (60, -0.4), (90, -0.9), (120, -0.4), (150, -0.4), (240, -0.4)):
    key(braco, f, rotation_euler=(0, ry, 0))
parent_to(braco, boneco)

# --------------------------------------------------------- luz, câmeras, salvar
world = bpy.data.worlds.new('Noite azul'); scene.world = world
try:
    world.use_nodes = True
except AttributeError:
    pass
bg = next((n for n in world.node_tree.nodes if n.type == 'BACKGROUND'), None)
if bg is None:
    bg = world.node_tree.nodes.new('ShaderNodeBackground')
    wo = next((n for n in world.node_tree.nodes if n.type == 'OUTPUT_WORLD'), None) or world.node_tree.nodes.new('ShaderNodeOutputWorld')
    world.node_tree.links.new(bg.outputs[0], wo.inputs[0])
bg.inputs['Color'].default_value = lin('#1B2A4A'); bg.inputs['Strength'].default_value = 0.8
sun = bpy.data.lights.new('Sol de inverno', 'SUN'); sun.energy = 3.0; sun.color = (0.9, 0.93, 1.0)
so = bpy.data.objects.new('Sol de inverno', sun); so.rotation_euler = (math.radians(50), 0, math.radians(-35)); link(so, aux)
cam = bpy.data.cameras.new('Camera vila'); cam.lens = 30
co = bpy.data.objects.new('Camera vila', cam); co.location = (0, -23, 16); link(co, aux)
co.rotation_euler = (Vector((0, 1.5, 0)) - co.location).to_track_quat('-Z', 'Y').to_euler(); scene.camera = co
cam2 = bpy.data.cameras.new('Camera mansao'); cam2.lens = 38
c2 = bpy.data.objects.new('Camera mansao', cam2); mx, my = pos(500, 195); c2.location = (mx + 5, my - 9.5, 3.6); link(c2, aux)
c2.rotation_euler = (Vector((mx, my, 2.6)) - c2.location).to_track_quat('-Z', 'Y').to_euler()
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
os.makedirs(os.path.join(BASE, 'scenes'), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, 'scenes', 'vila_royal_blocos.blend'))


def exportar(path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in col.objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_extras=True, export_yup=True,
                              export_apply=True, export_cameras=False, export_lights=False, export_animations=True,
                              export_animation_mode='SCENE', export_frame_range=True, export_force_sampling=True,
                              export_materials='EXPORT', export_image_format='AUTO')
    return path


exportar(os.path.join(BASE, 'exports', 'vila_royal_blocos.glb'))
