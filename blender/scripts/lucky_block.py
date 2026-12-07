"""ROYAL CHRISTMAS WORLD 2026 · Lucky Block e Câmara dos Tesouros (diorama 3D)

Modelo próprio da Lucky Block em blocos (placas douradas, “?” em relevo, fita e laço)
dentro de uma câmara de pedra com arcos, tochas, moedas e baús. Referência visual:
arte conceitual gerada no ForgeGUI (blender/referencias/conceito-lucky-forgegui.webp).

Linha do tempo (24 qps), exportada como clipes por objeto e recortada no site:
  quadros   1–120  “parado”: o bloco flutua e gira devagar, faíscas e tochas piscam;
  quadros 121–240  “abrir”: o bloco treme, a tampa salta, sai um clarão e confetes.
A abertura é só ilustrativa: o site a identifica como demonstração (não é sorteio).
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

SCRIPTS = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.path.join(
    os.environ.get('RCW3D_BASE', r'C:\Users\danin\Documents\RoyalChristmasWorld3D'), 'scripts')
exec(open(os.path.join(SCRIPTS, 'blocos_lib.py'), encoding='utf-8').read(), globals())

FPS, FRAMES = 24, 240
limpar_cena()
scene = bpy.context.scene; scene.render.fps = FPS; scene.frame_start, scene.frame_end = 1, FRAMES
col = bpy.data.collections.new('LB_Export'); scene.collection.children.link(col)
aux = bpy.data.collections.new('LB_Preview'); scene.collection.children.link(aux)
M = biblioteca()
M['ouro2'] = plastic('Ouro claro', '#FFD966', 0.25, 0.6)
M['clarao'] = plastic('Clarão', '#FFF4C2', 0.3, emit='#FFE9A0', strength=6.0)
_pc = next(n for n in M['clarao'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); _pc.inputs['Alpha'].default_value = 0.4
try:
    M['clarao'].surface_render_method = 'BLENDED'
except AttributeError:
    M['clarao'].blend_method = 'BLEND'

# ------------------------------------------------------------------ câmara
c = Peca('lb_camara')
c.box((7.0, 5.0, 0.3), (0, 0.8, -0.15), M['pedra'], bevel=0.05)
c.cyl(1.25, 0.18, (0, 0, 0.09), M['pedra'], 16); c.cyl(1.05, 0.1, (0, 0, 0.23), M['vinho'], 16)
for k in range(3):                                                      # arcos do fundo
    x = (k - 1) * 2.3
    for sx in (-1, 1):
        c.box((0.45, 0.45, 2.6), (x + sx * 0.9, 2.9, 1.3), M['pedra'], bevel=0.04)
    for j in range(9):                                                  # aduelas do arco
        a = math.pi * j / 8; r = 0.9
        c.box((0.42, 0.45, 0.36), (x + math.cos(a) * r, 2.9, 2.6 + math.sin(a) * r * 0.75), M['pedra'], rot=(0, -a + math.pi / 2, 0), bevel=0.02)
    c.box((1.35, 0.2, 3.5), (x, 3.25, 1.75), M['tijolo_creme'], bevel=0)
c.box((7.0, 0.5, 0.4), (0, 2.9, 3.75), M['pedra'], bevel=0.03)
for sx in (-1, 1):                                                      # paredes laterais
    c.box((0.5, 4.0, 3.8), (sx * 3.4, 1.0, 1.9), M['pedra'], bevel=0.04)
tochas = []
for x in (-1.15, 1.15):                                                 # tochas
    c.box((0.12, 0.2, 0.5), (x, 3.0, 1.75), M['preto'], bevel=0); c.cyl(0.12, 0.25, (x, 2.9, 2.05), M['bronze'], 8, r2=0.07)
    tochas.append((x, 2.9, 2.28))
rnd = random.Random(11)
for (cx, cy, n) in ((-2.0, 0.6, 60), (2.1, 0.9, 70), (-1.4, 1.9, 40), (1.6, 2.0, 45), (0.0, 1.7, 35)):   # moedas
    for k in range(n):
        a = rnd.uniform(0, 6.28); r = abs(rnd.gauss(0, 0.38)); h = max(0, 0.5 - r) * 0.9
        c.cyl(0.1, 0.035, (cx + math.cos(a) * r, cy + math.sin(a) * r, 0.02 + rnd.uniform(0, h)), M['ouro'], 10, rot=(rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 0))
for (x, y, rz) in ((-2.4, 1.6, 0.3), (2.5, 1.5, -0.25)):                # baús
    c.box((0.8, 0.5, 0.42), (x, y, 0.21), M['madeira_esc'], rot=(0, 0, rz), bevel=0.03)
    c.cyl(0.25, 0.8, (x, y, 0.42), M['madeira_esc'], 10, rot=(0, math.pi / 2, rz))
    for sx in (-1, 1):
        c.box((0.06, 0.54, 0.7), (x + sx * 0.3 * math.cos(rz), y + sx * 0.3 * math.sin(rz), 0.33), M['ouro'], rot=(0, 0, rz), bevel=0)
    c.box((0.12, 0.06, 0.14), (x - 0.27 * math.sin(rz), y - 0.27 * math.cos(rz), 0.36), M['ouro'], rot=(0, 0, rz), bevel=0)
for k, (x, y) in enumerate(((-0.9, -0.9), (1.0, -0.8), (-1.7, -0.3))):  # presentes e gemas
    c.presente(M, x, y, 0, 0.32, (M['vermelho'], M['verde'], M['azul'])[k], M['ouro'])
for k in range(7):
    a = rnd.uniform(0, 6.28)
    c.ball(0.07, (math.cos(a) * 1.7, 0.6 + math.sin(a) * 1.0, 0.06), (M['luz_r'], M['luz_v'], M['luz_b'])[k % 3], 1)
c.box((0.9, 0.9, 0.55), (0, 0, 0.5), M['pedra'], bevel=0.05)           # pedestal
c.box((1.0, 1.0, 0.1), (0, 0, 0.82), M['ouro'], bevel=0.02)
c.box((1.6, 0.08, 0.32), (0, -0.53, 0.5), M['vinho'], bevel=0); c.text('SORTE DE NATAL', 0.13, (0, -0.58, 0.5), M['ouro'], 0.02)
camara = c.objeto(col)

# ------------------------------------------------------------------ o bloco
S_ = 0.9; Z0 = 1.45


def corpo_bloco(p, s):
    p.box((s, s, s * 0.82), (0, 0, -s * 0.09), M['ouro'], bevel=0.05)
    for k in range(4):                                                  # placas e “?” em cada lado
        a = k * math.pi / 2; nx, ny = math.sin(a), -math.cos(a)
        for (u, v) in ((-0.22, 0.2), (0.22, 0.2), (-0.22, -0.18), (0.22, -0.18)):
            p.box((s * 0.4, 0.04, s * 0.32), (nx * (s / 2 + 0.01) + math.cos(a) * u * s, ny * (s / 2 + 0.01) + math.sin(a) * u * s, -s * 0.09 + v * s * 0.82), M['ouro2'], rot=(0, 0, a), bevel=0)
        p.text('?', s * 0.78, (nx * (s / 2 + 0.035), ny * (s / 2 + 0.035), -s * 0.12), M['branco'], 0.06, rot=(math.pi / 2, 0, a))
    p.box((s + 0.03, s * 0.16, s * 0.84), (0, 0, -s * 0.09), M['vermelho'], bevel=0)
    p.box((s * 0.16, s + 0.03, s * 0.84), (0, 0, -s * 0.09), M['vermelho'], bevel=0)


def tampa_bloco(p, s):
    p.box((s + 0.04, s + 0.04, s * 0.2), (0, 0, 0), M['ouro'], bevel=0.04)
    p.box((s + 0.06, s * 0.16, s * 0.22), (0, 0, 0), M['vermelho'], bevel=0); p.box((s * 0.16, s + 0.06, s * 0.22), (0, 0, 0), M['vermelho'], bevel=0)
    for sgn in (-1, 1):                                                 # laço
        p.box((s * 0.42, s * 0.13, s * 0.24), (sgn * s * 0.2, 0, s * 0.2), M['vermelho'], rot=(0, sgn * 0.55, 0), bevel=0.02)
        p.box((s * 0.12, s * 0.1, s * 0.3), (sgn * s * 0.12, -s * 0.06, s * 0.06), M['vermelho'], rot=(0.3, sgn * 0.3, 0), bevel=0)
    p.ball(s * 0.08, (0, 0, s * 0.19), M['vermelho'], 1)


pivo = bpy.data.objects.new('lb_bloco', None); col.objects.link(pivo); pivo.location = (0, 0, Z0)
cb = Peca('lb_bloco_corpo'); corpo_bloco(cb, S_); corpo = cb.objeto(col); corpo.parent = pivo
tb = Peca('lb_bloco_tampa'); tampa_bloco(tb, S_); tampa = tb.objeto(col); tampa.parent = pivo; tampa.location = (0, 0, S_ * 0.41)
cl = Peca('lb_clarao'); cl.ball(0.5, (0, 0, 0), M['clarao'], 2); clarao = cl.objeto(col); clarao.parent = pivo; clarao.location = (0, 0, S_ * 0.3)

# parado (1–120): flutua e gira; a mesma pose em 1 e 120 para o loop fechar
for fr, z, rz in ((1, 0.0, 0), (30, 0.12, math.pi / 4), (60, 0.0, math.pi / 2), (90, 0.12, 3 * math.pi / 4), (120, 0.0, math.pi)):
    key(pivo, fr, location=(0, 0, Z0 + z), rotation_euler=(0, 0, rz))
# abrir (121–240): treme, tampa salta e gira, clarão cresce, volta ao lugar
for fr, dx in ((121, 0), (126, 0.05), (131, -0.05), (136, 0.05), (141, -0.05), (146, 0), (240, 0)):
    key(pivo, fr, location=(dx, 0, Z0), rotation_euler=(0, 0, math.pi))
for fr, z, rx in ((1, S_ * 0.41, 0), (146, S_ * 0.41, 0), (160, S_ * 1.5, 0.6), (200, S_ * 1.35, 0.35), (225, S_ * 0.41, 0), (240, S_ * 0.41, 0)):
    key(tampa, fr, location=(0, 0, z), rotation_euler=(rx, 0, 0))
for fr, s in ((1, 0.01), (148, 0.01), (160, 1.15), (185, 0.8), (215, 0.01), (240, 0.01)):
    key(clarao, fr, scale=(s, s, s))

# confetes (cubinhos) que saem na abertura
rnd = random.Random(4)
for k in range(28):
    pc = Peca(f'lb_confete_{k}'); pc.box((0.07, 0.07, 0.02), (0, 0, 0), (M['luz_r'], M['luz_a'], M['luz_v'], M['luz_b'], M['ouro'])[k % 5], bevel=0)
    o = pc.objeto(col); o.parent = pivo
    a = rnd.uniform(0, 6.28); v = rnd.uniform(0.6, 1.4); up = rnd.uniform(1.2, 2.2)
    for fr in (1, 150):
        key(o, fr, location=(0, 0, S_ * 0.3), scale=(0.01, 0.01, 0.01), rotation_euler=(0, 0, 0))
    for fr in range(152, 241, 8):
        t = (fr - 150) / 90
        loc = (math.cos(a) * v * t * 1.6, math.sin(a) * v * t * 1.6, S_ * 0.3 + up * t * 1.6 - 2.6 * t * t)
        s = 1.0 if fr < 232 else 0.01
        key(o, fr, location=loc, scale=(s, s, s), rotation_euler=(t * 9, t * 7, t * 5))

# faíscas ao redor (o ano todo) e chamas das tochas
for k in range(10):
    pf = Peca(f'lb_faisca_{k}'); pf.box((0.05, 0.05, 0.05), (0, 0, 0), M['luz_a'], bevel=0)
    o = pf.objeto(col); a = k * 0.63; r = 0.85 + (k % 3) * 0.12
    o.location = (math.cos(a) * r, math.sin(a) * r, Z0 + 0.1 + (k % 4) * 0.18)
    for fr in range(1, FRAMES + 1, 10):
        s = max(0.01, math.sin((fr / 120 + k * 0.13) * math.pi * 2)) * 1.4
        o.scale = (s, s, s); o.keyframe_insert('scale', frame=fr)
for k, (x, y, z) in enumerate(tochas):
    pf = Peca(f'lb_chama_{k}'); pf.cyl(0.09, 0.26, (0, 0, 0.06), M['luz_a'], 6, r2=0.0); pf.cyl(0.06, 0.18, (0, 0, 0.03), M['luz_r'], 6, r2=0.0)
    o = pf.objeto(col); o.location = (x, y, z)
    for fr in range(1, FRAMES + 1, 6):
        s = 1.0 + 0.25 * math.sin(fr * 1.3 + k) * math.sin(fr * 0.45)
        o.scale = (s, s, 1.0 + 0.4 * (s - 1)); o.keyframe_insert('scale', frame=fr)

# ------------------------------------------------------- luz, câmera e saída
mundo_noite('#2A1D12', 0.6)
sun = bpy.data.lights.new('Luz da câmara', 'SUN'); sun.energy = 2.2; sun.color = (1.0, 0.88, 0.7)
so = bpy.data.objects.new('Luz da câmara', sun); so.rotation_euler = (math.radians(55), 0, math.radians(-25)); aux.objects.link(so)
pt = bpy.data.lights.new('Brilho do bloco', 'POINT'); pt.energy = 220; pt.color = (1.0, 0.8, 0.4)
po = bpy.data.objects.new('Brilho do bloco', pt); po.location = (0, -1.2, 2.6); aux.objects.link(po)
cam = bpy.data.cameras.new('Camera lucky'); cam.lens = 40
co = bpy.data.objects.new('Camera lucky', cam); co.location = (2.2, -6.0, 3.0); aux.objects.link(co)
co.rotation_euler = (Vector((0, 0.6, 1.4)) - co.location).to_track_quat('-Z', 'Y').to_euler(); scene.camera = co
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
os.makedirs(os.path.join(BASE, 'scenes'), exist_ok=True); os.makedirs(os.path.join(BASE, 'exports'), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, 'scenes', 'lucky_block.blend'))
bpy.ops.object.select_all(action='DESELECT')
for o in col.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(BASE, 'exports', 'lucky_block.glb'), export_format='GLB', use_selection=True, export_extras=True,
                          export_yup=True, export_apply=True, export_cameras=False, export_lights=False, export_animations=True,
                          export_animation_mode='SCENE', export_frame_range=True, export_force_sampling=True, export_materials='EXPORT')
