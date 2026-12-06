"""ROYAL CHRISTMAS WORLD 2026 · Itens do “Meu quarto Royal” (Blender 4.2+ / 5.x)

Modela os móveis e lembranças do quarto no mesmo estilo em blocos da vila v2 e
renderiza cada um como sprite isométrico (dimétrico 2:1) com fundo transparente.

Convenção (usada pelo site em assets/royal-world/js/royal-quarto.js):
  - 1 ladrilho = 1 m; o item fica com o centro da “pegada” na origem;
  - câmera ortográfica, rotação (60°, 0°, 45°), ortho_scale 7.54, 512×512 px:
    um ladrilho vira um losango de 96×48 px e a origem cai no centro da imagem.
Saída: <BASE>/quarto/sprites/<id>.png e <BASE>/scenes/quarto_itens.blend
"""
import math
import os

import bmesh
import bpy

BASE = os.environ.get('RCW3D_BASE', r'C:\Users\danin\Documents\RoyalChristmasWorld3D')
OUT = os.path.join(BASE, 'quarto', 'sprites')
ARTE_CARGOS = os.environ.get('RCW3D_ARTE', os.path.join(os.path.expanduser('~'), 'OneDrive', 'Desktop', 'sitesmodels'))
os.makedirs(OUT, exist_ok=True)

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
    for d in list(coll):
        if d.users == 0:
            coll.remove(d)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
scene = bpy.context.scene


def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


def plastic(name, color, rough=0.45, metal=0.0, emit=None, strength=0.0):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except AttributeError:
        pass
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = lin(color); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if emit:
        p.inputs['Emission Color'].default_value = lin(emit); p.inputs['Emission Strength'].default_value = strength
    return m


M = {k: plastic(k, *v) if isinstance(v, tuple) else plastic(k, v) for k, v in {
    'madeira': '#8B5A2B', 'madeira2': '#A9713A', 'vermelho': '#B3263A', 'verde': '#2E8B57', 'azul': '#2F6DB5',
    'creme': '#F3E3C3', 'branco': '#FFFFFF', 'ouro': ('#F2C94C', 0.3, 0.35), 'preto': '#22252B', 'cinza': '#8A93A3',
    'folha': '#1F7A4A', 'folha2': '#2FA061', 'luz': ('#FFE08A', 0.4, 0.0, '#FFD060', 3.0), 'laranja': '#F2842B',
    'rosa': '#E86A92', 'roxo': '#7B4FD1', 'fogo': ('#FF7A2E', 0.4, 0.0, '#FF8A3D', 4.0), 'tijolo': '#9C4A3A',
    'oliva': '#5B6B2E', 'bandeira_verde': '#1E8E4E', 'amarelo': '#F5C518', 'bronze': ('#C9955A', 0.35, 0.4),
}.items()}


def block(parts, size, loc, m, rot=0.0, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=(0, 0, rot))
    o = bpy.context.active_object; o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    if bevel:
        mod = o.modifiers.new('b', 'BEVEL'); mod.width = min(bevel, min(size) * 0.3); mod.segments = 1
    parts.append(o); return o


def cyl(parts, r, h, loc, m, verts=10, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=loc)
    o = bpy.context.active_object; o.data.materials.append(m); parts.append(o); return o


# --------------------------------------------------------------- catálogo
def cama(p):
    block(p, (1.9, 0.95, 0.35), (0, 0, 0.25), M['madeira']); block(p, (1.8, 0.88, 0.18), (0.05, 0, 0.5), M['branco'])
    block(p, (0.12, 0.95, 0.8), (-0.95, 0, 0.45), M['madeira']); block(p, (0.35, 0.7, 0.14), (-0.65, 0, 0.66), M['creme'])
    block(p, (1.0, 0.92, 0.08), (0.42, 0, 0.62), M['vermelho'])


def sofa(p):
    block(p, (1.9, 0.85, 0.4), (0, 0.05, 0.25), M['vermelho']); block(p, (1.9, 0.25, 0.55), (0, 0.38, 0.6), M['vermelho'])
    for x in (-0.95, 0.95):
        block(p, (0.2, 0.85, 0.55), (x, 0.05, 0.4), M['vermelho'])
    block(p, (0.4, 0.15, 0.3), (-0.4, 0.2, 0.62), M['ouro']); block(p, (0.4, 0.15, 0.3), (0.4, 0.2, 0.62), M['verde'])


def poltrona(p):
    block(p, (0.8, 0.8, 0.4), (0, 0.02, 0.25), M['verde']); block(p, (0.8, 0.22, 0.6), (0, 0.32, 0.6), M['verde'])
    for x in (-0.38, 0.38):
        block(p, (0.16, 0.8, 0.5), (x, 0.02, 0.4), M['verde'])


def mesa(p):
    block(p, (0.9, 0.9, 0.1), (0, 0, 0.75), M['madeira2'])
    for x in (-0.36, 0.36):
        for y in (-0.36, 0.36):
            block(p, (0.1, 0.1, 0.7), (x, y, 0.35), M['madeira'])
    cyl(p, 0.1, 0.25, (0.15, 0.1, 0.92), M['vermelho']); cyl(p, 0.05, 0.08, (0.15, 0.1, 1.08), M['luz'])


def estante(p):
    block(p, (0.9, 0.45, 1.9), (0, 0.15, 0.95), M['madeira'])
    for i, z in enumerate((0.45, 0.95, 1.45)):
        block(p, (0.8, 0.05, 0.08), (0, -0.08, z), M['madeira2'], bevel=0)
        for k in range(4):
            block(p, (0.12, 0.3, 0.32), (-0.3 + k * 0.18, 0.0, z + 0.2), (M['vermelho'], M['azul'], M['verde'], M['ouro'])[(k + i) % 4], bevel=0.02)


def tapete(p):
    block(p, (1.9, 1.9, 0.04), (0, 0, 0.02), M['vermelho'], bevel=0.02); block(p, (1.6, 1.6, 0.05), (0, 0, 0.03), M['ouro'], bevel=0.02)
    block(p, (1.4, 1.4, 0.06), (0, 0, 0.035), M['vermelho'], bevel=0.02)


def abajur(p):
    block(p, (0.3, 0.3, 0.08), (0, 0, 0.04), M['ouro']); block(p, (0.06, 0.06, 1.1), (0, 0, 0.6), M['ouro'])
    cyl(p, 0.32, 0.4, (0, 0, 1.3), M['creme'], 8, r2=0.2); cyl(p, 0.12, 0.12, (0, 0, 1.12), M['luz'])


def arvore(p):
    block(p, (0.3, 0.3, 0.3), (0, 0, 0.15), M['vermelho'])
    for k, (w, z) in enumerate(((0.9, 0.55), (0.68, 0.95), (0.45, 1.3), (0.22, 1.6))):
        block(p, (w, w, 0.38), (0, 0, z), M['folha'] if k % 2 == 0 else M['folha2'], rot=math.pi / 4 * (k % 2))
    block(p, (0.22, 0.08, 0.22), (0, 0, 1.88), M['ouro'])
    for k in range(8):
        a = k * 2.4; h = 0.55 + (k % 4) * 0.3; r = 0.46 - (h - 0.55) * 0.3
        block(p, (0.09, 0.09, 0.09), (r * math.cos(a), r * math.sin(a), h), M['luz'] if k % 2 else M['vermelho'])


def lareira(p):
    block(p, (1.9, 0.6, 1.3), (0, 0.15, 0.65), M['tijolo']); block(p, (2.1, 0.75, 0.14), (0, 0.12, 1.36), M['madeira'])
    block(p, (1.0, 0.1, 0.75), (0, -0.16, 0.45), M['preto']); block(p, (0.7, 0.12, 0.35), (0, -0.18, 0.3), M['fogo'])
    for x in (-0.6, 0.6):
        block(p, (0.22, 0.08, 0.35), (x, -0.18, 1.05), M['vermelho'])


def presentes(p):
    block(p, (0.5, 0.5, 0.45), (-0.12, 0.05, 0.23), M['vermelho']); block(p, (0.52, 0.1, 0.47), (-0.12, 0.05, 0.24), M['ouro'], bevel=0.01)
    block(p, (0.35, 0.35, 0.3), (0.25, -0.18, 0.15), M['azul']); block(p, (0.1, 0.37, 0.32), (0.25, -0.18, 0.16), M['branco'], bevel=0.01)
    block(p, (0.3, 0.3, 0.55), (0.25, 0.25, 0.28), M['verde'])


def boneco(p):
    block(p, (0.6, 0.6, 0.55), (0, 0, 0.28), M['branco']); block(p, (0.46, 0.46, 0.4), (0, 0, 0.75), M['branco'])
    block(p, (0.36, 0.36, 0.32), (0, 0, 1.1), M['branco']); block(p, (0.34, 0.34, 0.06), (0, 0, 1.29), M['preto'])
    block(p, (0.24, 0.24, 0.26), (0, 0, 1.44), M['preto']); block(p, (0.07, 0.18, 0.07), (0, -0.25, 1.1), M['laranja'])
    block(p, (0.5, 0.5, 0.08), (0, 0, 0.95), M['vermelho'])


def trofeu(p, cor):
    block(p, (0.5, 0.5, 0.15), (0, 0, 0.08), M['madeira']); block(p, (0.36, 0.36, 0.12), (0, 0, 0.21), M['preto'])
    cyl(p, 0.06, 0.3, (0, 0, 0.42), cor); cyl(p, 0.28, 0.4, (0, 0, 0.77), cor, 10, r2=0.18)
    for x in (-0.3, 0.3):
        block(p, (0.08, 0.06, 0.22), (x, 0, 0.8), cor)


def taca(p):
    block(p, (0.5, 0.5, 0.15), (0, 0, 0.08), M['madeira']); cyl(p, 0.06, 0.35, (0, 0, 0.32), M['ouro'])
    cyl(p, 0.18, 0.5, (0, 0, 0.75), M['ouro'], 8, r2=0.32); block(p, (0.16, 0.06, 0.16), (0, -0.28, 0.82), M['folha2'])


def estandarte(p, c1, c2, emblema=None):
    block(p, (0.4, 0.4, 0.12), (0, 0, 0.06), M['preto']); cyl(p, 0.035, 1.8, (0, 0, 1.0), M['ouro'])
    block(p, (0.08, 0.08, 0.08), (0, 0, 1.94), M['ouro']); block(p, (0.04, 0.75, 0.95), (0.02, -0.4, 1.35), c1, bevel=0.02)
    block(p, (0.05, 0.75, 0.12), (0.02, -0.4, 0.92), c2, bevel=0.01)
    if emblema and os.path.exists(emblema):
        # emblema oficial do cargo na face +x (a que a câmera vê)
        bpy.ops.mesh.primitive_plane_add(size=0.6, location=(0.044, -0.4, 1.39), rotation=(math.radians(90), 0, math.radians(90)))
        pl = bpy.context.active_object
        m = bpy.data.materials.new('emblema'); m.use_nodes = True; nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(emblema, check_existing=True)
        nt.links.new(tex.outputs['Color'], b.inputs['Base Color']); nt.links.new(tex.outputs['Alpha'], b.inputs['Alpha'])
        nt.links.new(tex.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.35
        pl.data.materials.append(m); p.append(pl)


ITENS = {
    'cama': cama, 'sofa': sofa, 'poltrona': poltrona, 'mesa': mesa, 'estante': estante, 'tapete': tapete, 'abajur': abajur,
    'arvore': arvore, 'lareira': lareira, 'presentes': presentes, 'boneco': boneco,
    'trofeu-memoria': lambda p: trofeu(p, M['ouro']), 'trofeu-correio': lambda p: trofeu(p, M['bronze']), 'taca-arvore': taca,
    'estandarte-afex': lambda p: estandarte(p, M['bandeira_verde'], M['amarelo']),
    # Fase E+: cores e emblemas da arte nova dos cargos (pasta ARTE_CARGOS, PNG 512 px)
    'estandarte-cgex': lambda p: estandarte(p, plastic('flag_cgex', '#12351F', 0.6), M['ouro'], os.path.join(ARTE_CARGOS, 'corregedoria_icon.png')),
    'estandarte-judiciario': lambda p: estandarte(p, plastic('flag_judiciario', '#5A0F1C', 0.6), M['ouro'], os.path.join(ARTE_CARGOS, 'poder_judiciario_icon.png')),
    'estandarte-influenciador': lambda p: estandarte(p, plastic('flag_influenciador', '#0F3A24', 0.6), M['ouro'], os.path.join(ARTE_CARGOS, 'influenciador_icon.png')),
    'estandarte-booster': lambda p: estandarte(p, plastic('flag_booster', '#4A0A3E', 0.6), M['ouro'], os.path.join(ARTE_CARGOS, 'booster_icon.png')),
}

# ---------------------------------------------------------- câmera e luz
cam = bpy.data.cameras.new('Iso'); cam.type = 'ORTHO'; cam.ortho_scale = 7.54
co = bpy.data.objects.new('Iso', cam); scene.collection.objects.link(co); scene.camera = co
co.rotation_euler = (math.radians(60), 0, math.radians(45))
d = 30; co.location = (d * math.sin(math.radians(60)) * math.sin(math.radians(45)), -d * math.sin(math.radians(60)) * math.cos(math.radians(45)), d * math.cos(math.radians(60)))
sun = bpy.data.lights.new('Sol', 'SUN'); sun.energy = 3.2
so = bpy.data.objects.new('Sol', sun); so.rotation_euler = (math.radians(50), 0, math.radians(20)); scene.collection.objects.link(so)
world = bpy.data.worlds.new('Quarto'); scene.world = world
try:
    world.use_nodes = True
except AttributeError:
    pass
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs['Color'].default_value = lin('#C9D4E6'); bg.inputs['Strength'].default_value = 0.9
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = 512
scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGBA'

# --------------------------------------------------- um item por coleção
cols = {}
for key, fn in ITENS.items():
    c = bpy.data.collections.new(f'item_{key}'); scene.collection.children.link(c); cols[key] = c
    parts = []; fn(parts)
    for o in parts:
        for cc in o.users_collection:
            cc.objects.unlink(o)
        c.objects.link(o); o.name = f'{key}_{o.name}'

feitos = []
for key, c in cols.items():
    for k2, c2 in cols.items():
        c2.hide_render = (k2 != key)
    scene.render.filepath = os.path.join(OUT, f'{key}.png')
    bpy.ops.render.render(write_still=True); feitos.append(key)
for c in cols.values():
    c.hide_render = False

os.makedirs(os.path.join(BASE, 'scenes'), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, 'scenes', 'quarto_itens.blend'))
