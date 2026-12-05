"""ROYAL CHRISTMAS WORLD 2026 · Vila de inverno (Blender 4.2+ / 5.x)

Gera a cena da vila usada no modo 3D do Mundo Royal:
  - 8 construções selecionáveis (cada uma é um objeto "rw_<área>" com a
    propriedade customizada rw_area, exportada como extras no glTF);
  - árvore central, pinheiros (instâncias), postes de luz, caminhos e terreno;
  - brasão oficial aplicado como textura num medalhão (o desenho não é alterado);
  - retrato oficial da Bruna como estandarte na fachada da mansão (arte 2D oficial,
    sem modelar a personagem).
Uso no Blender:  execute este arquivo (Scripting > Run) com BASE apontando para a pasta
de trabalho. Ele salva scenes/vila_royal.blend, exporta exports/vila_royal.glb e gera
renders/vila_*.png.
"""
import math
import os

import bmesh
import bpy
from mathutils import Vector

BASE = os.environ.get('RCW3D_BASE', r'C:\Users\danin\Documents\RoyalChristmasWorld3D')
TEX = os.path.join(BASE, 'textures')

# ---------------------------------------------------------------- cena limpa
# Não usa read_factory_settings: isso desligaria add-ons (inclusive o MCP).
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.images):
    for d in list(coll):
        if d.users == 0:
            coll.remove(d)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
col = bpy.data.collections.new('RW_Export'); scene.collection.children.link(col)
aux = bpy.data.collections.new('RW_Preview'); scene.collection.children.link(aux)


def hexrgb(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    # sRGB -> linear (Principled usa linear)
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*c, a)


def principled(m):
    """Nó Principled por tipo (o nome pode vir traduzido na interface)."""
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


def mat(name, color, rough=0.7, metal=0.0, emit=None, strength=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    p = principled(m)
    p.inputs['Base Color'].default_value = hexrgb(color)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if emit:
        p.inputs['Emission Color'].default_value = hexrgb(emit)
        p.inputs['Emission Strength'].default_value = strength
    return m


def image_mat(name, path, alpha=False, rough=0.6):
    m = bpy.data.materials.new(name)
    p = principled(m); nt = m.node_tree
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = 'Linear'
    nt.links.new(tex.outputs['Color'], p.inputs['Base Color'])
    if alpha:
        nt.links.new(tex.outputs['Alpha'], p.inputs['Alpha'])
        try:
            m.surface_render_method = 'BLENDED'
        except AttributeError:
            m.blend_method = 'BLEND'
    p.inputs['Roughness'].default_value = rough
    return m


M = {
    'wall': mat('Parede creme', '#E9DCC6', 0.85), 'wall2': mat('Parede pedra', '#CBBBA2', 0.9),
    'red': mat('Telhado vermelho Royal', '#831F35', 0.6), 'pine': mat('Telhado verde pinheiro', '#214D3B', 0.6),
    'blue': mat('Telhado azul inverno', '#2C4A6E', 0.6), 'snow': mat('Neve', '#F4F7FA', 0.95),
    'wood': mat('Madeira', '#5A3622', 0.7), 'gold': mat('Ouro imperial', '#DDB66C', 0.35, 0.85),
    'win': mat('Janela acesa', '#FFD88A', 0.4, emit='#FFC870', strength=3.0),
    'ground': mat('Terreno nevado', '#E6EEF5', 0.95), 'path': mat('Caminho gelado', '#C8D5E2', 0.6),
    'leaf': mat('Pinheiro', '#1E4A36', 0.8), 'trunk': mat('Tronco', '#4A2E1C', 0.8),
    'dark': mat('Tela escura', '#0C111C', 0.3, emit='#2C4A6E', strength=0.6),
    'berry': mat('Enfeite vermelho', '#D22A47', 0.3, emit='#D22A47', strength=1.2),
}
M['crest'] = image_mat('Brasão oficial', os.path.join(TEX, 'crest-natal.png'), alpha=True)
M['bruna'] = image_mat('Retrato oficial da Bruna', os.path.join(TEX, 'bruna-card.png'), rough=0.5)


def link(o, collection=col):
    for c in o.users_collection:
        c.objects.unlink(o)
    collection.objects.link(o)
    return o


def box(name, size, loc, m, rot=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=(0, 0, rot))
    o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m); return link(o)


def cyl(name, r, h, loc, m, verts=16, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=loc)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(m); return link(o)


def gable(name, w, d, h, loc, m, overhang=0.25):
    """Telhado de duas águas ao longo do eixo X (cumeeira em X)."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    x, y = w / 2 + overhang, d / 2 + overhang
    v = [bm.verts.new(p) for p in [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, 0, h), (x, 0, h)]]
    for f in [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]:
        bm.faces.new([v[i] for i in f])
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; me.materials.append(m)
    return link(o)


def snowcap(name, w, d, h, loc):
    """Neve cobrindo o telhado, deixando a beirada colorida aparecer."""
    return gable(name, w + 0.1, d * 0.78, h * 0.93, (loc[0], loc[1], loc[2] + h * 0.1), M['snow'], overhang=0.3)


def windows(prefix, xs, z, y, w=0.38, h=0.5):
    return [box(f'{prefix}_janela_{i}', (w, 0.06, h), (x, y, z), M['win']) for i, x in enumerate(xs)]


def join(name, parts, area, label, desc):
    for o in parts:
        o.select_set(False)
    with bpy.context.temp_override(active_object=parts[0], selected_editable_objects=parts, selected_objects=parts):
        bpy.ops.object.join()
    o = parts[0]; o.name = f'rw_{area}'; o.data.name = f'rw_{area}_mesh'
    o['rw_area'] = area; o['rw_nome'] = label; o['rw_desc'] = desc
    return o


def place(o, x, y):
    # centro da construção em (x, y), base em z=0
    for v in o.data.vertices:
        v.co.x += x; v.co.y += y
    return o


S = 0.0285  # escala do mapa 2D (px) para metros
def pos(px, py):
    return ((px - 500) * S * 1.25, (430 - py) * S * 1.6)


# ------------------------------------------------------------------ construções
def mansao():
    p = [box('m_corpo', (6.4, 2.8, 2.6), (0, 0, 1.3), M['wall']), box('m_torre', (2.4, 2.6, 4.4), (0, -0.1, 2.2), M['wall2'])]
    p += [gable('m_telhado', 6.4, 2.8, 1.3, (0, 0, 2.6), M['red']), snowcap('m_neve', 6.4, 2.8, 1.3, (0, 0, 2.6))]
    p += [gable('m_telhado_torre', 2.4, 2.6, 1.4, (0, -0.1, 4.4), M['red']), snowcap('m_neve_torre', 2.4, 2.6, 1.4, (0, -0.1, 4.4))]
    p += [box('m_porta', (0.9, 0.12, 1.5), (0, -1.46, 0.75), M['wood'])]
    p += windows('m', (-2.6, -1.8, 1.8, 2.6), 1.6, -1.43) + windows('m_t', (-0.55, 0.55), 3.1, -1.43)
    p += [box('m_degrau', (2.0, 0.7, 0.18), (0, -1.75, 0.09), M['wall2'])]
    # medalhão do brasão (textura oficial num plano à frente da torre)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -1.48, 4.0), rotation=(math.pi / 2, 0, 0))
    c = bpy.context.active_object; c.name = 'm_brasao'; c.scale = (1.15, 1.23, 1); bpy.ops.object.transform_apply(scale=True)
    c.data.materials.append(M['crest']); p.append(link(c))
    # estandarte com o retrato oficial da Bruna ao lado da porta
    bpy.ops.mesh.primitive_plane_add(size=1, location=(-1.25, -1.5, 1.55), rotation=(math.pi / 2, 0, 0))
    b = bpy.context.active_object; b.name = 'm_retrato_bruna'; b.scale = (0.9, 0.77, 1); bpy.ops.object.transform_apply(scale=True)
    b.data.materials.append(M['bruna']); p.append(link(b))
    p += [box('m_moldura', (1.02, 0.05, 0.9), (-1.25, -1.47, 1.55), M['gold'])]
    p += [cyl('m_lanterna_e', 0.12, 0.3, (-0.75, -1.55, 1.7), M['win'], 8), cyl('m_lanterna_d', 0.12, 0.3, (0.75, -1.55, 1.7), M['win'], 8)]
    return p


def correio():
    p = [box('c_corpo', (2.8, 2.2, 1.8), (0, 0, 0.9), M['wall']), gable('c_telhado', 2.8, 2.2, 1.1, (0, 0, 1.8), M['pine']),
         snowcap('c_neve', 2.8, 2.2, 1.1, (0, 0, 1.8)), box('c_porta', (0.7, 0.1, 1.1), (0, -1.12, 0.55), M['wood'])]
    p += windows('c', (-0.9, 0.9), 1.1, -1.12)
    p += [box('c_envelope', (0.9, 0.08, 0.55), (0, -1.16, 2.25), M['snow']), box('c_selo', (0.22, 0.1, 0.22), (0, -1.2, 2.2), M['berry'])]
    p += [cyl('c_caixa', 0.22, 0.9, (1.7, -1.0, 0.45), M['red'], 12)]
    return p


def camara():
    p = [box('l_corpo', (3.0, 2.6, 1.6), (0, 0, 0.8), M['wall2']), cyl('l_base_domo', 1.25, 0.25, (0, 0, 1.72), M['gold'], 24)]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.2, location=(0, 0, 1.85))
    d = bpy.context.active_object; d.name = 'l_domo'
    bm = bmesh.new(); bm.from_mesh(d.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.01], context='VERTS'); bm.to_mesh(d.data); bm.free()
    d.data.materials.append(M['gold']); p.append(link(d))
    p += [cyl('l_ponta', 0.06, 0.8, (0, 0, 3.4), M['gold'], 8), cyl('l_porta', 0.5, 0.12, (0, -1.32, 0.6), M['wood'], 20)]
    p[-1].rotation_euler = (math.pi / 2, 0, 0)
    p += windows('l', (-1.0, 1.0), 0.9, -1.32, 0.3, 0.45)
    p += [box('l_bloco_sorte', (0.5, 0.5, 0.5), (1.9, -0.9, 0.25), M['gold'])]
    return p


def conselho():
    p = [box('e_corpo', (3.4, 2.4, 1.6), (0, 0, 0.8), M['wall']), box('e_torre', (1.0, 1.0, 3.2), (0, 0, 1.6), M['wall2']),
         gable('e_telhado', 3.4, 2.4, 0.7, (0, 0, 1.6), M['red']), snowcap('e_neve', 3.4, 2.4, 0.7, (0, 0, 1.6))]
    p += [cyl('e_cupula', 0.75, 1.0, (0, 0, 3.7), M['red'], 4, r2=0.0), cyl('e_relogio', 0.32, 0.08, (0, -0.52, 2.6), M['snow'], 20)]
    p[-1].rotation_euler = (math.pi / 2, 0, 0)
    p += windows('e', (-1.2, -0.6, 0.6, 1.2), 0.9, -1.22, 0.3, 0.6) + [box('e_porta', (0.6, 0.1, 1.0), (0, -1.22, 0.5), M['wood'])]
    return p


def casas():
    p = []
    for i, (dx, h, roof) in enumerate(((-1.6, 1.2, M['red']), (0, 1.6, M['pine']), (1.6, 1.2, M['blue']))):
        p += [box(f'f_casa{i}', (1.3, 1.4, h), (dx, 0, h / 2), M['wall']), gable(f'f_tel{i}', 1.3, 1.4, 0.8, (dx, 0, h), roof),
              snowcap(f'f_neve{i}', 1.3, 1.4, 0.8, (dx, 0, h)), box(f'f_porta{i}', (0.4, 0.08, 0.7), (dx, -0.72, 0.35), M['wood'])]
        p += windows(f'f{i}', (dx,), h - 0.35, -0.72, 0.3, 0.3)
    return p


def estudio():
    p = [box('t_corpo', (3.0, 2.2, 1.8), (0, 0, 0.9), M['wall2']), box('t_teto', (3.3, 2.5, 0.2), (0, 0, 1.9), M['blue']),
         box('t_neve', (3.3, 2.5, 0.12), (0, 0, 2.06), M['snow']), box('t_tela', (1.5, 0.08, 0.85), (-0.5, -1.12, 1.1), M['dark']),
         box('t_porta', (0.6, 0.1, 1.0), (1.0, -1.12, 0.5), M['wood'])]
    p += [cyl('t_antena', 0.04, 1.0, (0.8, 0.4, 2.6), M['gold'], 6), cyl('t_prato', 0.4, 0.1, (0.8, 0.4, 3.05), M['gold'], 16, r2=0.15)]
    return p


def praca():
    p = [cyl('p_base', 2.2, 0.2, (0, 0, 0.1), M['wall2'], 32)]
    for k in range(6):
        a = k * math.pi / 3
        p.append(cyl(f'p_coluna{k}', 0.1, 1.6, (1.6 * math.cos(a), 1.6 * math.sin(a), 1.0), M['wall'], 8))
    p += [cyl('p_telhado', 2.2, 1.1, (0, 0, 2.35), M['red'], 6, r2=0.05), cyl('p_neve', 2.25, 0.4, (0, 0, 2.1), M['snow'], 6, r2=1.5)]
    for k in range(12):
        a = k * math.pi / 6
        p.append(cyl(f'p_luz{k}', 0.07, 0.12, (1.75 * math.cos(a), 1.75 * math.sin(a), 1.75), M['win'], 6))
    return p


def museu():
    p = [box('g_degrau1', (3.8, 2.4, 0.2), (0, 0, 0.1), M['wall2']), box('g_degrau2', (3.4, 2.1, 0.2), (0, 0.05, 0.3), M['wall2']),
         box('g_corpo', (3.0, 1.6, 1.6), (0, 0.25, 1.2), M['wall']), box('g_viga', (3.4, 2.0, 0.3), (0, 0.05, 2.15), M['wall2'])]
    for k in range(5):
        p.append(cyl(f'g_coluna{k}', 0.13, 1.6, (-1.4 + k * 0.7, -0.75, 1.2), M['wall'], 12))
    p += [gable('g_frontao', 3.4, 2.0, 0.7, (0, 0.05, 2.3), M['wall'], 0.05), snowcap('g_neve', 3.4, 2.0, 0.7, (0, 0.05, 2.3))]
    p += [cyl('g_medalha', 0.2, 0.06, (0, -0.98, 2.62), M['gold'], 16)]
    p[-1].rotation_euler = (math.pi / 2, 0, 0)
    return p


def pinheiro(name, s, loc, ornaments=False):
    parts = [cyl(f'{name}_tronco', 0.12 * s, 0.5 * s, (0, 0, 0.25 * s), M['trunk'], 8)]
    for k, (r, z) in enumerate(((1.0, 0.9), (0.8, 1.5), (0.55, 2.05))):
        parts.append(cyl(f'{name}_copa{k}', r * s, 1.0 * s, (0, 0, z * s), M['leaf'], 10, r2=0.05))
        parts.append(cyl(f'{name}_neve{k}', r * s * 0.55, 0.3 * s, (0, 0, (z + 0.3) * s), M['snow'], 10, r2=0.05))
    if ornaments:
        for k in range(14):
            a = k * 2.4; h = 0.7 + (k % 5) * 0.32
            r = (1.05 - h * 0.33) * s
            parts.append(cyl(f'{name}_bola{k}', 0.09 * s, 0.14 * s, (r * math.cos(a), r * math.sin(a), h * s), M['berry'] if k % 2 else M['win'], 8))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.22 * s, location=(0, 0, 2.75 * s))
        st = bpy.context.active_object; st.data.materials.append(M['gold']); parts.append(link(st))
    for o in parts:
        o.select_set(False)
    with bpy.context.temp_override(active_object=parts[0], selected_editable_objects=parts, selected_objects=parts):
        bpy.ops.object.join()
    o = parts[0]; o.name = name; o.location = loc
    return o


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
for area, px, py, fn, label, desc in PLACES:
    o = join(area, fn(), area, label, desc)
    x, y = pos(px, py)
    place(o, x, y)
    o.data.update()

# ------------------------------------------------------------ terreno e caminhos
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1.0, 0))
g = bpy.context.active_object; g.name = 'rw_terreno'; g.scale = (34, 26, 1); bpy.ops.object.transform_apply(scale=True)
g.data.materials.append(M['ground']); link(g)
for i, (a, b) in enumerate([((500, 195), (500, 515)), ((165, 205), (835, 205)), ((265, 362), (735, 362)), ((140, 515), (860, 515))]):
    (x1, y1), (x2, y2) = pos(*a), pos(*b)
    L = math.hypot(x2 - x1, y2 - y1); ang = math.atan2(y2 - y1, x2 - x1)
    box(f'rw_caminho{i}', (L + 1.0, 1.1, 0.04), ((x1 + x2) / 2, (y1 + y2) / 2, 0.02), M['path'], rot=ang)

# árvore central (decorativa, não navegável)
tx, ty = pos(500, 385)
pinheiro('rw_arvore_central', 1.6, (tx, ty, 0), ornaments=True)

# pinheiros ao redor: uma malha, várias instâncias (glTF reaproveita a malha)
base_tree = pinheiro('rw_pinheiro', 0.9, (0, 0, 0))
import random
rnd = random.Random(26)
spots = []
while len(spots) < 26:
    x, y = rnd.uniform(-16, 16), rnd.uniform(-10, 12)
    if all(math.hypot(x - pos(px, py)[0], y - pos(px, py)[1]) > 3.4 for _, px, py, *_ in PLACES) and abs(x) > 1.2 and math.hypot(x - tx, y - ty) > 2.5:
        spots.append((x, y))
for i, (x, y) in enumerate(spots):
    o = base_tree.copy() if i else base_tree
    if i:
        link(o)
    o.name = f'rw_pinheiro_{i:02d}'; o.location = (x, y, 0); s = rnd.uniform(0.7, 1.3); o.scale = (s, s, s)

# postes de luz
for i, (px, py) in enumerate([(330, 205), (670, 205), (500, 300), (380, 470), (620, 470), (320, 515), (680, 515)]):
    x, y = pos(px, py)
    parts = [cyl(f'poste{i}', 0.06, 1.8, (x, y - 0.8, 0.9), M['wood'], 6), cyl(f'poste_luz{i}', 0.14, 0.26, (x, y - 0.8, 1.9), M['win'], 8)]
    for o in parts:
        o.select_set(False)
    with bpy.context.temp_override(active_object=parts[0], selected_editable_objects=parts, selected_objects=parts):
        bpy.ops.object.join()
    parts[0].name = f'rw_poste_{i}'

# --------------------------------------------------------- luz e câmeras de prévia
world = bpy.data.worlds.new('Noite'); scene.world = world
try:
    world.use_nodes = True
except AttributeError:
    pass
bg = next((n for n in world.node_tree.nodes if n.type == 'BACKGROUND'), None)
if bg is None:
    bg = world.node_tree.nodes.new('ShaderNodeBackground')
    wo = next((n for n in world.node_tree.nodes if n.type == 'OUTPUT_WORLD'), None) or world.node_tree.nodes.new('ShaderNodeOutputWorld')
    world.node_tree.links.new(bg.outputs[0], wo.inputs[0])
bg.inputs['Color'].default_value = hexrgb('#0C111C')
bg.inputs['Strength'].default_value = 0.6
sun = bpy.data.lights.new('Lua', 'SUN'); sun.energy = 2.2; sun.color = (0.75, 0.82, 1.0)
so = bpy.data.objects.new('Lua', sun); so.rotation_euler = (math.radians(55), 0, math.radians(-30)); link(so, aux)
fill = bpy.data.lights.new('Brilho quente', 'AREA'); fill.energy = 1800; fill.size = 30; fill.color = (1.0, 0.82, 0.6)
fo = bpy.data.objects.new('Brilho quente', fill); fo.location = (0, -6, 14); link(fo, aux)
cam = bpy.data.cameras.new('Camera vila'); cam.lens = 32
co = bpy.data.objects.new('Camera vila', cam); co.location = (0, -22, 15); link(co, aux)
co.rotation_euler = (Vector((0, 1.5, 0)) - co.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = co
cam2 = bpy.data.cameras.new('Camera mansao'); cam2.lens = 40
c2 = bpy.data.objects.new('Camera mansao', cam2); mx, my = pos(500, 195); c2.location = (mx + 4.5, my - 9, 3.2); link(c2, aux)
c2.rotation_euler = (Vector((mx, my, 2.4)) - c2.location).to_track_quat('-Z', 'Y').to_euler()

scene.render.resolution_x, scene.render.resolution_y = 1600, 900
scene.render.film_transparent = False
try:
    scene.eevee.taa_render_samples = 32
except AttributeError:
    pass
scene.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in scene.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'

# ----------------------------------------------------------- salvar e exportar
os.makedirs(os.path.join(BASE, 'scenes'), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, 'scenes', 'vila_royal.blend'))

# ------------------------------------------------------------------ exportação GLB
def exportar(path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in col.objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_extras=True,
                              export_yup=True, export_apply=True, export_cameras=False, export_lights=False,
                              export_materials='EXPORT', export_image_format='AUTO')
    return path


exportar(os.path.join(BASE, 'exports', 'vila_royal.glb'))
