"""ROYAL CHRISTMAS WORLD 2026 · Vila v3 em blocos, detalhada e animada

Mesma planta, proporção e estilo em blocos da vila v2 (as construções ficam nos
mesmos lugares do mapa 2D), agora com muito mais acabamento:
  - texturas próprias sem emenda (tijolo, tábuas, telhas, pedra, paralelepípedo
    e neve, de ferramentas/texturas_blocos.py) em UV de caixa por metro;
  - janelas com caixilho, peitoril com neve, venezianas e floreiras; portas com
    almofadas, guirlanda e degrau; varais de lâmpadas, pingentes de gelo,
    chaminés, lanternas, cercas, bancos, placas com nome em português;
  - referência visual: arte conceitual gerada no ForgeGUI (blender/referencias).
Animações (loop de 10 s): estrela da árvore, Lucky Block, fumaça, trenó com rena,
antena e parabólica, luzes da praça, bandeira do conselho, boneco de neve acenando
e lanternas tremeluzindo. Cada construção continua sendo "rw_<área>".
"""
import math
import os
import random

import bpy
from mathutils import Vector

SCRIPTS = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.path.join(
    os.environ.get('RCW3D_BASE', r'C:\Users\danin\Documents\RoyalChristmasWorld3D'), 'scripts')
exec(open(os.path.join(SCRIPTS, 'blocos_lib.py'), encoding='utf-8').read(), globals())

FPS, FRAMES = 24, 240
limpar_cena()
scene = bpy.context.scene
scene.render.fps = FPS; scene.frame_start, scene.frame_end = 1, FRAMES
col = bpy.data.collections.new('RW_Export'); scene.collection.children.link(col)
aux = bpy.data.collections.new('RW_Preview'); scene.collection.children.link(aux)
M = biblioteca()
M['brasao'] = textured('Brasão oficial', None, 1.0, 0.5, alpha=True, path=os.path.join(TEX, 'crest-natal.png'))
M['bruna'] = textured('Retrato oficial da Bruna', None, 1.0, 0.5, path=os.path.join(TEX, 'bruna-card.png'))

S = 0.0285
def pos(px, py):
    return ((px - 500) * S * 1.25, (430 - py) * S * 1.6)


def plano_img(nome, w, h, loc, mat):
    """Plano com UV 0–1 (para as artes oficiais), virado para -Y."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=(math.pi / 2, 0, 0))
    o = bpy.context.active_object; o.name = nome; o.scale = (w, h, 1); bpy.ops.object.transform_apply(scale=True)
    o.data.uv_layers[0].name = 'UVMap'  # o Blender em português chama de “Mapa UV”; precisa casar com a UV das peças
    o.data.materials.append(mat)
    for c in o.users_collection:
        c.objects.unlink(o)
    col.objects.link(o); return o


def juntar(base, extras):
    for o in extras:
        o.select_set(False)
    with bpy.context.temp_override(active_object=base, selected_editable_objects=[base] + extras, selected_objects=[base] + extras):
        bpy.ops.object.join()
    return base


chimneys, lanterns = [], []


# =============================================================== construções
def mansao():
    b = Peca('rw_inicio')
    # base e corpo principal (2 andares) com alas
    b.box((7.0, 3.3, 0.36), (0, 0, 0.18), M['pedra'])
    b.box((6.6, 3.0, 2.7), (0, 0.05, 1.71), M['tijolo_creme'])
    b.box((6.7, 3.1, 0.14), (0, 0.05, 1.62), M['pedra'])               # cinta entre andares
    for sx in (-1, 1):                                                  # cunhais de pedra
        for k in range(6):
            b.box((0.34 if k % 2 else 0.26, 0.34 if k % 2 else 0.26, 0.42), (sx * 3.28, -1.45, 0.58 + k * 0.45), M['pedra'], bevel=0.02)
    b.roof(6.9, 3.2, 1.25, (0, 0.05, 3.06), M['telha_v'], snow=M['neve_t'], gable=M['tijolo_creme'], fascia=M['vinho'])
    for dx in (-2.2, 2.2):                                              # águas-furtadas
        b.box((0.9, 0.9, 0.75), (dx, -0.75, 3.55), M['tijolo_creme'], bevel=0.02)
        b.roof(1.0, 0.95, 0.45, (dx, -0.75, 3.92), M['telha_v'], overhang=0.1, thick=0.08, snow=M['branco'], gable=M['tijolo_creme'], rot=math.pi / 2)
        b.janela(M, dx, 3.55, -1.2, 0.4, 0.42, venezianas=None, floreira=False)
    # torre central com sino, relógio e brasão oficial
    b.box((2.4, 2.4, 2.4), (0, -0.25, 4.15), M['tijolo_creme'])
    b.box((2.55, 2.55, 0.16), (0, -0.25, 5.4), M['pedra'])
    b.box((1.7, 1.7, 0.9), (0, -0.25, 5.95), M['tijolo_creme'])
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((0.2, 0.2, 0.95), (sx * 0.72, -0.25 + sy * 0.72, 5.95), M['pedra'], bevel=0)
    b.cyl(0.32, 0.45, (0, -0.25, 6.0), M['bronze'], 10, r2=0.18)        # sino
    b.cyl(1.35, 1.4, (0, -0.25, 7.1), M['telha_v'], 4, r2=0.05, rot=(0, 0, math.pi / 4))
    b.cyl(0.9, 0.5, (0, -0.25, 6.62), M['branco'], 4, r2=0.55, rot=(0, 0, math.pi / 4))
    b.cyl(0.05, 0.6, (0, -0.25, 8.0), M['ouro'], 6); b.ball(0.12, (0, -0.25, 8.32), M['ouro'], 1)
    b.janela(M, -0.5, 3.75, -1.45, 0.36, 0.6, floreira=False, arco=True)
    b.janela(M, 0.5, 3.75, -1.45, 0.36, 0.6, floreira=False, arco=True)
    b.pingentes(M, (-1.2, -1.5, 5.32), (1.2, -1.5, 5.32), 12)
    # janelas dos dois andares
    for x in (-2.85, -2.2, 2.2, 2.85):
        b.janela(M, x, 1.0, -1.45, 0.4, 0.62)
    for x in (-2.7, -1.85, 1.85, 2.7):
        b.janela(M, x, 2.35, -1.45, 0.46, 0.62, venezianas=M['verde_esc'])
    # pórtico com colunas, frontão e porta dupla
    b.box((2.2, 1.0, 0.16), (0, -2.0, 0.08), M['pedra']); b.box((2.0, 0.6, 0.16), (0, -1.9, 0.24), M['pedra'])
    for sx in (-1, 1):
        b.cyl(0.13, 1.8, (sx * 0.85, -2.25, 1.2), M['branco'], 12)
        b.box((0.34, 0.34, 0.12), (sx * 0.85, -2.25, 0.36), M['pedra'], bevel=0); b.box((0.34, 0.34, 0.12), (sx * 0.85, -2.25, 2.14), M['pedra'], bevel=0)
    b.box((2.1, 1.1, 0.18), (0, -1.95, 2.28), M['pedra'])
    b.roof(2.1, 1.1, 0.55, (0, -1.95, 2.37), M['telha_v'], overhang=0.12, thick=0.1, snow=M['branco'], gable=M['tijolo_creme'], rot=math.pi / 2)
    b.porta(M, -0.26, -1.45, 0.5, 1.35, M['vermelho'], guirlanda=False, degrau=False)
    b.porta(M, 0.26, -1.45, 0.5, 1.35, M['vermelho'], guirlanda=False, degrau=False)
    b.cyl(0.34, 0.1, (0, -1.5, 1.68), M['ouro'], 14, rot=(math.pi / 2, 0, 0)); b.cyl(0.27, 0.11, (0, -1.52, 1.68), M['vitral'], 14, rot=(math.pi / 2, 0, 0))
    for k in range(14):                                                 # guirlanda grande no frontão
        a = k * math.pi / 7
        b.box((0.14, 0.08, 0.14), (math.cos(a) * 0.28, -2.52, 2.85 + math.sin(a) * 0.28), M['folha'] if k % 2 else M['folha2'], bevel=0)
    b.box((0.22, 0.09, 0.1), (0, -2.55, 2.55), M['vermelho'], bevel=0)
    b.box((1.5, 0.1, 0.34), (0, -2.52, 2.08), M['vinho'], bevel=0); b.text('MANSÃO ROYAL', 0.16, (0, -2.58, 2.08), M['ouro'], 0.02)
    # retrato oficial da Bruna (moldura dourada) e lanternas
    b.box((0.82, 0.1, 0.74), (-1.38, -1.5, 1.05), M['ouro'], bevel=0.02)
    b.box((0.82, 0.1, 0.74), (1.38, -1.5, 1.05), M['ouro'], bevel=0.02)   # quadro com o brasão
    b.box((0.7, 0.11, 0.62), (1.38, -1.52, 1.05), M['vinho'], bevel=0)
    for sx in (-1, 1):
        b.lanterna(M, sx * 0.85, -2.25, 2.55, 0.9); lanterns.append((sx * 0.85, -2.25, 2.55))
    # varais de lâmpadas e pingentes no beiral
    b.varal(M, (-3.4, -1.75, 3.0), (-1.25, -1.75, 3.0), 14); b.varal(M, (1.25, -1.75, 3.0), (3.4, -1.75, 3.0), 14)
    b.pingentes(M, (-3.4, -1.78, 2.95), (-1.3, -1.78, 2.95), 14); b.pingentes(M, (1.3, -1.78, 2.95), (3.4, -1.78, 2.95), 14)
    chim = [b.chamine(M, -2.6, 0.7, 3.4, 1.2), b.chamine(M, 2.6, 0.7, 3.4, 1.2)]
    # arbustos com neve diante da casa
    for x in (-2.7, -1.9, 1.9, 2.7):
        b.ball(0.32, (x, -1.85, 0.32), M['folha'], 1, (1.2, 0.9, 0.85)); b.ball(0.24, (x, -1.85, 0.55), M['branco'], 1, (1.1, 0.9, 0.5))
    o = b.objeto(col)
    extras = [plano_img('m_brasao', 1.05, 1.12, (0, -1.47, 4.75), M['brasao']), plano_img('m_bruna', 0.7, 0.62, (-1.38, -1.56, 1.05), M['bruna']),
              plano_img('m_brasao_quadro', 0.5, 0.53, (1.38, -1.58, 1.05), M['brasao'])]
    return juntar(o, extras), chim


def correio():
    b = Peca('rw_cartoes')
    b.box((3.1, 2.5, 0.3), (0, 0, 0.15), M['pedra'])
    b.box((2.9, 2.3, 1.9), (0, 0, 1.25), M['tijolo_creme'])
    for sx in (-1, 1):
        b.box((0.22, 0.22, 1.9), (sx * 1.45, -1.15, 1.25), M['madeira_esc'], bevel=0.02)
    b.box((3.0, 0.2, 0.16), (0, -1.15, 2.22), M['madeira_esc'])
    b.roof(3.0, 2.4, 1.0, (0, 0, 2.2), M['telha_g'], snow=M['neve_t'], gable=M['tijolo_creme'], fascia=M['verde_esc'])
    # vitrine com toldo listrado
    b.box((1.5, 0.12, 0.95), (-0.55, -1.16, 1.05), M['madeira_esc'], bevel=0.02); b.box((1.36, 0.14, 0.82), (-0.55, -1.18, 1.05), M['janela'], bevel=0)
    for k in range(3):
        b.box((0.04, 0.16, 0.82), (-1.0 + k * 0.45, -1.2, 1.05), M['branco'], bevel=0)
    for k in range(7):
        b.box((0.23, 0.55, 0.06), (-1.24 + k * 0.23, -1.42, 1.66), M['verde'] if k % 2 else M['branco'], rot=(0.35, 0, 0), bevel=0)
    for k in range(7):
        b.cyl(0.11, 0.05, (-1.24 + k * 0.23, -1.66, 1.56), M['verde'] if k % 2 else M['branco'], 8, r2=0.0, rot=(0, 0, 0))
    b.porta(M, 0.85, -1.15, 0.6, 1.15, M['verde_esc'])
    b.janela(M, 0.0, 2.75, -1.15, 0.5, 0.36, floreira=False, arco=True)
    # letreiro com envelope e nome
    b.box((2.0, 0.12, 0.42), (0, -1.28, 2.1), M['verde_esc'], bevel=0.02); b.box((2.1, 0.1, 0.06), (0, -1.3, 2.33), M['ouro'], bevel=0)
    b.text('CORREIO', 0.26, (0.15, -1.36, 2.1), M['ouro'], 0.03)
    b.box((0.36, 0.06, 0.24), (-0.72, -1.36, 2.1), M['branco'], bevel=0); b.box((0.1, 0.07, 0.1), (-0.72, -1.38, 2.08), M['vermelho'], bevel=0)
    # caixa de correio, pacotes e lanterna
    b.box((0.5, 0.45, 0.75), (1.75, -1.25, 0.6), M['vermelho'], bevel=0.04); b.cyl(0.25, 0.45, (1.75, -1.25, 0.98), M['vermelho'], 10, rot=(math.pi / 2, 0, 0))
    b.box((0.28, 0.48, 0.04), (1.75, -1.25, 0.8), M['preto'], bevel=0); b.box((0.12, 0.5, 0.9), (1.75, -1.25, 0.12), M['preto'], bevel=0)
    b.box((0.4, 0.42, 0.08), (1.75, -1.25, 1.24), M['branco'], bevel=0)
    for k, (x, y, s, c, l) in enumerate(((-1.7, -1.1, 0.4, M['vermelho'], M['ouro']), (-1.75, -0.6, 0.32, M['azul'], M['branco']), (-1.68, -0.85, 0.24, M['verde'], M['vermelho']))):
        b.presente(M, x, y, 0.3 if k < 2 else 0.68, s, c, l)
    b.lanterna(M, 1.35, -1.32, 1.9); lanterns.append((1.35, -1.32, 1.9))
    b.varal(M, (-1.6, -1.35, 2.3), (1.6, -1.35, 2.3), 14); b.pingentes(M, (-1.6, -1.38, 2.24), (1.6, -1.38, 2.24), 12)
    chim = [b.chamine(M, 0.9, 0.5, 2.6, 0.9)]
    return b.objeto(col), chim


def camara():
    b = Peca('rw_lucky')
    for k, (w, d) in enumerate(((3.6, 3.1), (3.3, 2.85), (3.05, 2.6))):   # degraus
        b.box((w, d, 0.16), (0, 0.05 * k, 0.08 + 0.16 * k), M['pedra'], bevel=0.02)
    b.box((2.8, 2.3, 1.9), (0, 0.15, 1.43), M['pedra'])
    b.box((3.1, 2.6, 0.26), (0, 0.15, 2.5), M['ouro'])
    b.box((3.0, 2.5, 0.12), (0, 0.15, 2.69), M['pedra'])
    for x in (-1.15, -0.4, 0.4, 1.15):                                  # colunata dourada
        b.box((0.34, 0.34, 0.12), (x, -1.15, 0.54), M['pedra'], bevel=0); b.cyl(0.13, 1.8, (x, -1.15, 1.48), M['creme'], 12)
        b.box((0.36, 0.36, 0.14), (x, -1.15, 2.42), M['ouro'], bevel=0)
    b.prism(3.0, 0.5, 0.55, (0, -1.15, 2.63), M['pedra']); b.cyl(0.18, 0.1, (0, -1.42, 2.86), M['ouro'], 12, rot=(math.pi / 2, 0, 0))
    # cúpula dourada com nervuras e lanternim
    for k, (r, z, h) in enumerate(((1.25, 2.95, 0.32), (1.15, 3.25, 0.3), (0.98, 3.52, 0.26), (0.75, 3.76, 0.22), (0.45, 3.95, 0.18))):
        b.cyl(r, h, (0, 0.15, z), M['ouro'], 16)
    for k in range(8):
        a = k * math.pi / 4
        b.box((0.08, 0.08, 1.15), (math.cos(a) * 0.95, 0.15 + math.sin(a) * 0.95, 3.4), M['bronze'], rot=(math.sin(a) * 0.5, -math.cos(a) * 0.5, 0), bevel=0)
    b.cyl(0.22, 0.4, (0, 0.15, 4.25), M['bronze'], 8); b.cyl(0.3, 0.18, (0, 0.15, 4.52), M['ouro'], 8, r2=0.05); b.ball(0.1, (0, 0.15, 4.7), M['ouro'], 1)
    b.box((2.7, 2.2, 0.08), (0, 0.15, 2.82), M['branco'])
    # porta-cofre redonda com raios
    b.cyl(0.62, 0.16, (0, -0.95, 1.12), M['bronze'], 20, rot=(math.pi / 2, 0, 0))
    b.cyl(0.52, 0.18, (0, -0.98, 1.12), M['ouro'], 20, rot=(math.pi / 2, 0, 0))
    for k in range(6):
        a = k * math.pi / 3
        b.box((0.06, 0.08, 0.5), (math.cos(a) * 0.22, -1.1, 1.12 + math.sin(a) * 0.22), M['bronze'], rot=(0, -a + math.pi / 2, 0), bevel=0)
    b.cyl(0.1, 0.12, (0, -1.1, 1.12), M['bronze'], 10, rot=(math.pi / 2, 0, 0))
    b.box((1.6, 0.1, 0.32), (0, -1.42, 2.25), M['vinho'], bevel=0); b.text('TESOUROS', 0.17, (0, -1.48, 2.25), M['ouro'], 0.02)
    # pilhas de moedas e baús
    rnd = random.Random(7)
    for (cx, cy) in ((-1.55, -1.55), (1.55, -1.6)):
        for k in range(14):
            a = rnd.uniform(0, 6.28); r = rnd.uniform(0, 0.28)
            b.cyl(0.09, 0.03, (cx + math.cos(a) * r, cy + math.sin(a) * r, 0.03 + (k % 5) * 0.035), M['ouro'], 10)
    b.box((0.55, 0.38, 0.32), (-1.55, -1.0, 0.32), M['madeira_esc'], bevel=0.03); b.box((0.57, 0.4, 0.06), (-1.55, -1.0, 0.45), M['ouro'], bevel=0)
    b.cyl(0.19, 0.55, (-1.55, -1.0, 0.5), M['madeira_esc'], 10, rot=(0, math.pi / 2, 0))
    b.lanterna(M, -1.15, -1.45, 2.05, 0.8); b.lanterna(M, 1.15, -1.45, 2.05, 0.8); lanterns.extend([(-1.15, -1.45, 2.05), (1.15, -1.45, 2.05)])
    b.varal(M, (-1.5, -1.3, 2.34), (1.5, -1.3, 2.34), 12, folhagem=True)
    return b.objeto(col), []


def conselho():
    b = Peca('rw_equipe')
    b.box((3.7, 2.7, 0.3), (0, 0, 0.15), M['pedra'])
    b.box((3.5, 2.5, 1.8), (0, 0, 1.2), M['tijolo'])
    for sx in (-1, 1):
        for k in range(4):
            b.box((0.3, 0.3, 0.42), (sx * 1.72, -1.22, 0.52 + k * 0.45), M['pedra'], bevel=0.02)
    b.roof(3.7, 2.6, 0.85, (0, 0, 2.1), M['ardosia'], snow=M['neve_t'], gable=M['tijolo'], fascia=M['preto'])
    # torre do relógio
    b.box((1.2, 1.2, 2.3), (0, 0, 3.0), M['pedra'])
    b.box((1.35, 1.35, 0.14), (0, 0, 4.2), M['tijolo'])
    for face, (dx, dy, rot) in enumerate(((0, -0.61, (math.pi / 2, 0, 0)), (0.61, 0, (0, math.pi / 2, 0)))):
        b.cyl(0.42, 0.06, (dx, dy, 3.55), M['ouro'], 20, rot=rot); b.cyl(0.36, 0.07, (dx * 1.05, dy * 1.05, 3.55), M['branco'], 20, rot=rot)
        for k in range(12):
            a = k * math.pi / 6
            off = (math.cos(a) * 0.3, 0, math.sin(a) * 0.3) if face == 0 else (0, math.cos(a) * 0.3, math.sin(a) * 0.3)
            b.box((0.04, 0.04, 0.04), (dx * 1.1 + off[0], dy * 1.1 + off[1], 3.55 + off[2]), M['preto'], bevel=0)
    b.box((0.04, 0.09, 0.24), (0, -0.7, 3.62), M['preto'], bevel=0); b.box((0.18, 0.09, 0.04), (0.08, -0.7, 3.55), M['preto'], bevel=0)
    b.cyl(1.0, 1.2, (0, 0, 4.85), M['ardosia'], 4, r2=0.04, rot=(0, 0, math.pi / 4)); b.cyl(0.66, 0.4, (0, 0, 4.45), M['branco'], 4, r2=0.42, rot=(0, 0, math.pi / 4))
    b.cyl(0.04, 1.3, (0, 0, 6.05), M['preto'], 6)
    # janelas em arco, porta dupla e colunas
    for x in (-1.25, -0.6, 0.6, 1.25):
        b.janela(M, x, 1.1, -1.25, 0.34, 0.6, floreira=False, arco=True)
    b.porta(M, 0, -1.25, 0.8, 1.2, M['madeira_esc'])
    for sx in (-1, 1):
        b.cyl(0.11, 1.5, (sx * 0.62, -1.45, 0.9), M['branco'], 10)
    b.box((1.6, 0.6, 0.12), (0, -1.45, 1.7), M['pedra'], bevel=0.02)
    b.box((1.5, 0.1, 0.3), (0, -1.78, 1.98), M['vinho'], bevel=0); b.text('CONSELHO', 0.16, (0, -1.84, 1.98), M['ouro'], 0.02)
    # estandartes vermelhos nas laterais
    for sx in (-1, 1):
        b.box((0.36, 0.05, 0.8), (sx * 1.0, -1.27, 1.45), M['vermelho'], bevel=0); b.box((0.36, 0.06, 0.08), (sx * 1.0, -1.28, 1.2), M['ouro'], bevel=0)
    b.varal(M, (-1.8, -1.45, 2.22), (1.8, -1.45, 2.22), 16); b.pingentes(M, (-1.8, -1.48, 2.15), (1.8, -1.48, 2.15), 14)
    b.lanterna(M, -0.95, -1.55, 1.85, 0.8); lanterns.append((-0.95, -1.55, 1.85))
    chim = [b.chamine(M, 1.3, 0.6, 2.5, 0.8)]
    return b.objeto(col), chim


def casas():
    b = Peca('rw_membros'); chim = []
    cfg = ((-1.75, 1.3, M['telha_v'], plastic('Parede menta', '#BFE3D0', 0.6)), (0, 1.75, M['telha_g'], plastic('Parede pêssego', '#F6CDA9', 0.6)),
           (1.75, 1.3, M['telha_a'], plastic('Parede lavanda', '#D9CFF0', 0.6)))
    for i, (dx, h, telha, parede) in enumerate(cfg):
        b.box((1.5, 1.6, 0.2), (dx, 0, 0.1), M['pedra'], bevel=0.02)
        b.box((1.4, 1.5, h), (dx, 0, 0.2 + h / 2), parede)
        for sx in (-1, 1):
            b.box((0.12, 0.12, h), (dx + sx * 0.7, -0.75, 0.2 + h / 2), M['madeira'], bevel=0)
        b.box((1.46, 0.12, 0.12), (dx, -0.76, 0.2 + h), M['madeira'], bevel=0)
        b.roof(1.5, 1.6, 0.8, (dx, 0, 0.2 + h), telha, overhang=0.16, thick=0.1, snow=M['neve_t'], gable=parede, fascia=M['madeira_esc'])
        b.porta(M, dx - 0.3, -0.75, 0.4, 0.78, (M['vermelho'], M['azul'], M['verde_esc'])[i])
        b.janela(M, dx + 0.3, 0.2 + h * 0.55, -0.75, 0.34, 0.36, venezianas=(M['verde_esc'], M['vermelho'], M['azul'])[i])
        b.cyl(0.14, 0.06, (dx, -0.82, 0.2 + h + 0.4), M['madeira_esc'], 12, rot=(math.pi / 2, 0, 0)); b.cyl(0.1, 0.07, (dx, -0.84, 0.2 + h + 0.4), M['janela'], 12, rot=(math.pi / 2, 0, 0))
        b.varal(M, (dx - 0.75, -0.95, 0.2 + h + 0.02), (dx + 0.75, -0.95, 0.2 + h + 0.02), 8)
        b.pingentes(M, (dx - 0.75, -0.98, 0.2 + h), (dx + 0.75, -0.98, 0.2 + h), 6, 0.22)
        if i != 1:
            chim.append(b.chamine(M, dx + 0.4, 0.35, 0.2 + h + 0.3, 0.55))
        # caixinha de correio e presentes
        b.box((0.06, 0.06, 0.55), (dx + 0.6, -1.25, 0.28), M['madeira'], bevel=0); b.box((0.22, 0.3, 0.16), (dx + 0.6, -1.25, 0.6), (M['vermelho'], M['azul'], M['verde'])[i], bevel=0)
        b.presente(M, dx - 0.55, -1.15, 0.0, 0.22, (M['vermelho'], M['ouro'], M['roxo'])[i], M['branco'])
    b.cerca(M, (-2.55, -1.55), (-0.3, -1.55)); b.cerca(M, (0.3, -1.55), (2.55, -1.55))
    return b.objeto(col), chim


def estudio():
    b = Peca('rw_royal-tv')
    b.box((3.2, 2.4, 0.3), (0, 0, 0.15), M['pedra'])
    b.box((3.0, 2.2, 2.0), (0, 0, 1.3), M['madeira_esc'])
    b.box((3.0, 0.12, 2.0), (0, -1.06, 1.3), M['pedra'])
    b.box((3.3, 2.5, 0.22), (0, 0, 2.4), M['azul_noite']); b.box((3.3, 2.5, 0.1), (0, 0, 2.56), M['branco'])
    for sx in (-1, 1):                                                  # parapeito
        b.box((0.12, 2.5, 0.3), (sx * 1.6, 0, 2.65), M['azul_noite'], bevel=0)
    b.box((3.3, 0.12, 0.3), (0, -1.2, 2.65), M['azul_noite'], bevel=0)
    # telão com moldura e “play”
    b.box((1.9, 0.14, 1.15), (-0.45, -1.16, 1.35), M['preto'], bevel=0.03); b.box((1.7, 0.15, 0.97), (-0.45, -1.18, 1.35), M['tela'], bevel=0)
    b.prism(0.42, 0.03, 0.36, (-0.4, -1.27, 1.17), M['branco'], rot=(0, -math.pi / 2, 0))  # símbolo de play
    b.box((0.9, 0.12, 0.3), (0.95, -1.2, 2.0), M['vermelho'], bevel=0.02); b.box((0.82, 0.13, 0.22), (0.95, -1.22, 2.0), M['luz_r'], bevel=0)
    b.text('AO VIVO', 0.13, (0.95, -1.3, 2.0), M['branco'], 0.02)
    b.porta(M, 0.95, -1.12, 0.6, 1.1, M['azul'])
    b.box((1.6, 0.1, 0.3), (-0.45, -1.26, 2.12), M['vinho'], bevel=0); b.text('ROYAL TV', 0.16, (-0.45, -1.32, 2.12), M['ouro'], 0.02)
    # holofotes e câmera de gravação na frente
    for x in (-1.3, 0.4):
        b.cyl(0.03, 0.8, (x, -1.75, 0.4), M['preto'], 6); b.cyl(0.14, 0.22, (x, -1.72, 0.85), M['preto'], 8, rot=(1.2, 0, 0)); b.cyl(0.11, 0.05, (x, -1.82, 0.88), M['janela'], 8, rot=(1.2, 0, 0))
    b.box((0.36, 0.22, 0.24), (-0.5, -2.0, 0.95), M['preto'], bevel=0.02); b.cyl(0.08, 0.2, (-0.5, -2.16, 0.95), M['cinza'], 10, rot=(math.pi / 2, 0, 0))
    for a in (0, 2.1, 4.2):
        b.box((0.03, 0.03, 0.85), (-0.5 + math.cos(a) * 0.12, -2.0 + math.sin(a) * 0.12, 0.42), M['preto'], rot=(math.sin(a) * 0.2, -math.cos(a) * 0.2, 0), bevel=0)
    b.box((0.2, 0.2, 0.7), (0.8, 0.4, 3.05), M['cinza'], bevel=0)      # base da antena
    b.varal(M, (-1.55, -1.25, 2.3), (1.55, -1.25, 2.3), 14, folhagem=False)
    return b.objeto(col), []


def praca():
    b = Peca('rw_eventos')
    b.cyl(2.5, 0.2, (0, 0, 0.1), M['pedra'], 8); b.cyl(2.25, 0.2, (0, 0, 0.3), M['calcada'], 8)
    b.box((1.2, 0.5, 0.2), (0, -2.45, 0.1), M['pedra'])
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        x, y = 1.95 * math.cos(a), 1.95 * math.sin(a)
        b.cyl(0.11, 1.8, (x, y, 1.3), M['branco'], 10); b.box((0.28, 0.28, 0.1), (x, y, 0.45), M['pedra'], bevel=0)
        b.box((0.26, 0.26, 0.12), (x, y, 2.24), M['ouro'], bevel=0)
        if k != 6:                                                      # guarda-corpo (abertura na frente)
            a2 = a + math.pi / 4; x2, y2 = 1.95 * math.cos(a2), 1.95 * math.sin(a2)
            mx, my = (x + x2) / 2, (y + y2) / 2; L = math.hypot(x2 - x, y2 - y); ang = math.atan2(y2 - y, x2 - x)
            b.box((L, 0.08, 0.08), (mx, my, 0.95), M['madeira'], rot=(0, 0, ang), bevel=0); b.box((L, 0.08, 0.06), (mx, my, 0.6), M['madeira'], rot=(0, 0, ang), bevel=0)
            for t in (0.25, 0.5, 0.75):
                b.box((0.05, 0.05, 0.4), (x + (x2 - x) * t, y + (y2 - y) * t, 0.75), M['madeira'], bevel=0)
    b.cyl(2.55, 1.15, (0, 0, 2.85), M['telha_v'], 8, r2=0.2); b.cyl(2.6, 0.12, (0, 0, 2.3), M['vinho'], 8)
    b.cyl(1.4, 0.45, (0, 0, 3.0), M['branco'], 8, r2=0.6); b.cyl(0.06, 0.6, (0, 0, 3.6), M['ouro'], 6)
    # bancos ao redor
    for a in (math.pi * 0.15, math.pi * 0.85, math.pi * 1.25, math.pi * 1.75):
        x, y = 3.2 * math.cos(a), 3.2 * math.sin(a)
        b.box((1.0, 0.36, 0.08), (x, y, 0.45), M['madeira'], rot=(0, 0, a + math.pi / 2), bevel=0)
        b.box((1.0, 0.06, 0.3), (x + 0.18 * math.cos(a), y + 0.18 * math.sin(a), 0.65), M['madeira'], rot=(0, 0, a + math.pi / 2), bevel=0)
        for s in (-1, 1):
            b.box((0.06, 0.34, 0.45), (x + s * 0.42 * math.cos(a + math.pi / 2), y + s * 0.42 * math.sin(a + math.pi / 2), 0.22), M['preto'], rot=(0, 0, a + math.pi / 2), bevel=0)
    return b.objeto(col), []


def museu():
    b = Peca('rw_galeria')
    for k, (w, d) in enumerate(((4.0, 2.7), (3.7, 2.45), (3.4, 2.2))):
        b.box((w, d, 0.18), (0, 0.06 * k, 0.09 + 0.18 * k), M['pedra'], bevel=0.02)
    b.box((3.0, 1.6, 1.75), (0, 0.3, 1.42), M['tijolo_creme'])
    b.box((3.5, 2.1, 0.3), (0, 0.1, 2.45), M['pedra']); b.box((3.5, 0.1, 0.12), (0, -0.96, 2.36), M['ouro'], bevel=0)
    for k in range(6):
        x = -1.45 + k * 0.58
        b.box((0.32, 0.32, 0.14), (x, -0.72, 0.61), M['pedra'], bevel=0); b.cyl(0.13, 1.6, (x, -0.72, 1.48), M['branco'], 12)
        b.box((0.34, 0.34, 0.14), (x, -0.72, 2.32), M['pedra'], bevel=0)
    b.prism(3.5, 2.1, 0.75, (0, 0.1, 2.6), M['pedra']); b.roof(3.5, 2.1, 0.75, (0, 0.1, 2.6), M['ardosia'], overhang=0.1, thick=0.1, snow=M['neve_t'])
    b.cyl(0.24, 0.08, (0, -0.97, 2.9), M['ouro'], 16, rot=(math.pi / 2, 0, 0)); b.ball(0.08, (0, -1.02, 2.9), M['luz_r'], 1)
    b.box((1.8, 0.1, 0.24), (0, -0.98, 2.46), M['vinho'], bevel=0); b.text('MUSEU ROYAL', 0.14, (0, -1.04, 2.46), M['ouro'], 0.02)
    b.box((0.8, 0.12, 1.25), (0, -0.52, 1.25), M['bronze'], bevel=0.02); b.box((0.04, 0.13, 1.2), (0, -0.54, 1.25), M['preto'], bevel=0)
    for sx in (-1, 1):                                                  # flâmulas entre colunas
        b.box((0.3, 0.04, 0.9), (sx * 0.87, -0.68, 1.6), M['vermelho'], bevel=0); b.box((0.3, 0.05, 0.08), (sx * 0.87, -0.69, 1.2), M['ouro'], bevel=0)
        b.janela(M, sx * 1.25, 1.35, -0.52, 0.3, 0.5, floreira=False, arco=True)
    b.lanterna(M, -1.8, -1.1, 0.95); b.lanterna(M, 1.8, -1.1, 0.95); lanterns.extend([(-1.8, -1.1, 0.95), (1.8, -1.1, 0.95)])
    b.varal(M, (-1.7, -1.0, 2.25), (1.7, -1.0, 2.25), 14)
    return b.objeto(col), []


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
buildings = {}
for area, px, py, fn, label, desc in PLACES:
    lan0 = len(lanterns)
    o, chim = fn()
    x, y = pos(px, py)
    o.location = (x, y, 0); o['rw_area'] = area; o['rw_nome'] = label; o['rw_desc'] = desc
    buildings[area] = o
    chimneys += [(area, (cx + x, cy + y, cz)) for cx, cy, cz in chim]
    lanterns[lan0:] = [(area, (lx + x, ly + y, lz)) for lx, ly, lz in lanterns[lan0:]]

# ======================================================= chão, caminhos e entorno
g = Peca('rw_placa')
g.box((34.0, 26.0, 0.3), (0, 1.0, -0.15), M['neve_t'], bevel=0.1)
rnd = random.Random(12)
for k in range(18):                                                     # montes de neve nas bordas
    a = rnd.uniform(0, 6.28); r = rnd.uniform(0.6, 1.4)
    x = rnd.choice((-1, 1)) * rnd.uniform(13.5, 16.5) if k % 2 else rnd.uniform(-16, 16)
    y = rnd.uniform(-11.5, 13.5) if k % 2 else rnd.choice((-11.2, 13.4))
    g.ball(r, (x, y, 0), M['branco'], 1, (1.4, 1.1, 0.45))
g.objeto(col)
c = Peca('rw_caminhos')
for i, (a, b2) in enumerate([((500, 195), (500, 515)), ((165, 205), (835, 205)), ((265, 362), (735, 362)), ((140, 515), (860, 515))]):
    (x1, y1), (x2, y2) = pos(*a), pos(*b2)
    L = math.hypot(x2 - x1, y2 - y1); ang = math.atan2(y2 - y1, x2 - x1); mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    c.box((L + 1.2, 1.3, 0.06), (mx, my, 0.03), M['calcada'], rot=(0, 0, ang), bevel=0)
    for s in (-1, 1):                                                   # meio-fio
        c.box((L + 1.2, 0.12, 0.1), (mx - s * 0.7 * math.sin(ang), my + s * 0.7 * math.cos(ang), 0.05), M['pedra'], rot=(0, 0, ang), bevel=0)
tx, ty = pos(500, 385)
c.cyl(3.3, 0.07, (tx, ty, 0.035), M['calcada'], 20); c.cyl(3.42, 0.1, (tx, ty, 0.05), M['pedra'], 20); c.cyl(3.2, 0.08, (tx, ty, 0.06), M['calcada'], 20)
c.objeto(col)

# cercas ao longo dos caminhos e da praça da árvore
f = Peca('rw_cercas')
for (a, b2) in (((-0.95, 5.7), (-0.95, 7.7)), ((0.95, 5.7), (0.95, 7.7)), ((-6.2, 3.95), (-3.7, 3.95)), ((3.7, 3.95), (6.2, 3.95)),
                ((-6.2, 2.25), (-3.7, 2.25)), ((3.7, 2.25), (6.2, 2.25))):
    f.cerca(M, a, b2)
f.objeto(col)


# ============================================================ árvores e postes
def pinheiro(nome, s, enfeites=False):
    p = Peca(nome)
    p.cyl(0.18 * s, 0.7 * s, (0, 0, 0.35 * s), M['tronco'], 8)
    for k, (r, z, h) in enumerate(((1.05, 0.65, 1.0), (0.82, 1.25, 0.9), (0.6, 1.8, 0.8), (0.38, 2.3, 0.7))):
        p.cyl(r * s, h * s, (0, 0, (z + h / 2) * s), M['folha'] if k % 2 == 0 else M['folha2'], 8, r2=0.05 * s, rot=(0, 0, k * 0.4))
        p.cyl(r * s * 0.72, 0.12 * s, (0, 0, (z + h * 0.48) * s), M['branco'], 8, r2=r * s * 0.5, rot=(0, 0, k * 0.4))
    return p


central = pinheiro('rw_arvore_central', 1.75)
cores = (M['luz_r'], M['luz_a'], M['luz_v'], M['luz_b'], M['ouro'])
for k in range(46):                                                     # espiral de luzes e bolas
    t = k / 46; h = 0.7 + t * 2.4; r = (1.05 - t * 0.78) * 1.75 + 0.06; a = t * 6.28 * 3.2
    central.ball(0.085 if k % 3 else 0.12, (r * math.cos(a), r * math.sin(a), h * 1.75 + 0.05), cores[k % 5], 1)
for k in range(30):                                                     # fita dourada
    t = k / 30; h = 0.9 + t * 2.2; r = (1.0 - t * 0.78) * 1.75 + 0.03; a = t * 6.28 * 2.2 + 1.5
    central.box((0.2, 0.06, 0.06), (r * math.cos(a), r * math.sin(a), h * 1.75), M['ouro'], rot=(0, 0.3, a + math.pi / 2), bevel=0)
for k, (x, y, s_, c1, c2) in enumerate(((0.9, -0.9, 0.42, M['vermelho'], M['ouro']), (-0.95, -0.7, 0.34, M['azul'], M['branco']), (0.2, -1.25, 0.3, M['verde'], M['vermelho']),
                                        (-0.4, -1.15, 0.26, M['roxo'], M['ouro']), (1.25, -0.2, 0.3, M['ouro'], M['vermelho']), (-1.2, 0.2, 0.36, M['vermelho'], M['verde']))):
    central.presente(M, x, y, 0.0, s_, c1, c2)
central = central.objeto(col); central.location = (tx, ty, 0)
star = Peca('rw_anim_estrela')
pts = [(math.cos(math.pi / 2 + i * math.pi / 5) * (0.42 if i % 2 == 0 else 0.18), math.sin(math.pi / 2 + i * math.pi / 5) * (0.42 if i % 2 == 0 else 0.18)) for i in range(10)]
import bmesh as _bm
t = _bm.new(); vs = [t.verts.new((x, -0.07, z)) for x, z in pts] + [t.verts.new((x, 0.07, z)) for x, z in pts]
t.faces.new(vs[:10][::-1]); t.faces.new(vs[10:])
for i in range(10):
    j = (i + 1) % 10; t.faces.new((vs[i], vs[j], vs[10 + j], vs[10 + i]))
_bm.ops.recalc_face_normals(t, faces=t.faces); star._merge(t, M['ouro'])
star.ball(0.1, (0, 0, 0), M['luz_a'], 1)
estrela = star.objeto(col); sz = 1.75 * 3.05
estrela.location = (tx, ty, sz)
for fr, rz, z in ((1, 0, 0), (120, math.pi, 0.15), (240, 2 * math.pi, 0)):
    key(estrela, fr, rotation_euler=(0, 0, rz), location=(tx, ty, sz + z))
linear(estrela)

base_tree = pinheiro('rw_pinheiro', 0.85).objeto(col)
rnd = random.Random(26); spots = []
while len(spots) < 28:
    x, y = rnd.uniform(-16, 16), rnd.uniform(-10, 12.5)
    if all(math.hypot(x - pos(px, py)[0], y - pos(px, py)[1]) > 3.6 for _, px, py, *_ in PLACES) and abs(x) > 1.5 and math.hypot(x - tx, y - ty) > 4.0:
        spots.append((x, y))
for i, (x, y) in enumerate(spots):
    o = base_tree if i == 0 else base_tree.copy()
    if i:
        col.objects.link(o)
    o.name = f'rw_pinheiro_{i:02d}'; o.location = (x, y, 0); s = rnd.uniform(0.75, 1.35); o.scale = (s, s, s); o.rotation_euler = (0, 0, rnd.uniform(0, 6.28))

L = Peca('rw_postes')
for i, (px, py) in enumerate([(330, 205), (670, 205), (500, 300), (380, 470), (620, 470), (320, 515), (680, 515)]):
    x, y = pos(px, py); y -= 0.85
    L.cyl(0.2, 0.18, (x, y, 0.09), M['preto'], 8); L.cyl(0.07, 2.0, (x, y, 1.15), M['preto'], 8)
    for k in range(5):                                                  # fita de bengala
        L.cyl(0.075, 0.12, (x, y, 0.5 + k * 0.32), M['vermelho'], 8)
    L.box((0.5, 0.05, 0.05), (x + 0.2, y, 2.05), M['preto'], bevel=0)
    L.lanterna(M, x, y, 2.3, 1.2); lanterns.append(('', (x, y, 2.3)))
    L.box((0.32, 0.32, 0.06), (x, y, 2.52), M['branco'], bevel=0)
    for k in range(6):                                                  # guirlanda no poste
        a = k * math.pi / 3
        L.box((0.1, 0.1, 0.1), (x + 0.1 * math.cos(a), y + 0.1 * math.sin(a), 1.75), M['folha'], bevel=0)
    L.box((0.12, 0.06, 0.14), (x, y - 0.12, 1.62), M['vermelho'], bevel=0)
L.objeto(col)

# ================================================================== animações
lx, ly = pos(835, 205)
lb = Peca('rw_anim_lucky'); s_ = 0.62
lb.box((s_, s_, s_), (0, 0, 0), M['ouro'], bevel=0.06)
for k in range(4):                                                      # “?” em todas as faces + fita
    a = k * math.pi / 2
    lb.text('?', 0.46, (math.sin(a) * (s_ / 2 + 0.005), -math.cos(a) * (s_ / 2 + 0.005), -0.02), M['branco'], 0.025, rot=(math.pi / 2, 0, a))
lb.box((s_ + 0.02, 0.12, s_ + 0.02), (0, 0, 0), M['vermelho'], bevel=0); lb.box((0.12, s_ + 0.02, s_ + 0.02), (0, 0, 0), M['vermelho'], bevel=0)
lb.box((0.3, 0.1, 0.16), (-0.1, 0, s_ / 2 + 0.06), M['vermelho'], rot=(0, 0.5, 0.3), bevel=0); lb.box((0.3, 0.1, 0.16), (0.1, 0, s_ / 2 + 0.06), M['vermelho'], rot=(0, -0.5, -0.3), bevel=0)
lb = lb.objeto(col); pz = (lx + 2.0, ly - 1.25)
lbase = Peca('rw_lucky_pedestal'); lbase.box((0.8, 0.8, 0.5), (pz[0], pz[1], 0.25), M['pedra']); lbase.box((0.9, 0.9, 0.1), (pz[0], pz[1], 0.52), M['ouro'])
lbase.objeto(col)
for fr, z, rz in ((1, 1.0, 0), (60, 1.32, math.pi / 2), (120, 1.0, math.pi), (180, 1.32, 1.5 * math.pi), (240, 1.0, 2 * math.pi)):
    key(lb, fr, location=(pz[0], pz[1], z), rotation_euler=(0, 0, rz))
linear(lb); parent_to(lb, buildings['lucky'])

for ci, (area, (cx, cy, cz)) in enumerate(chimneys):                    # fumaça
    for k in range(3):
        pf = Peca(f'rw_anim_fumaca_{ci}_{k}'); pf.ball(0.2, (0, 0, 0), M['branco'], 1)
        puff = pf.objeto(col); puff.location = (cx, cy, cz)
        for fr in range(1, FRAMES + 1, 10):
            t = ((fr - 1 - k * 80) % 240) / 240
            puff.location = (cx + math.sin(t * 6) * 0.15, cy, cz + t * 2.2); s = max(0.02, 1.2 - t)
            puff.scale = (s, s, s); puff.keyframe_insert('location', frame=fr); puff.keyframe_insert('scale', frame=fr)
        linear(puff); parent_to(puff, buildings[area])

px_, py_ = pos(500, 515)                                                # trenó com rena
pivo = bpy.data.objects.new('rw_anim_treno_pivo', None); pivo.location = (px_, py_, 0); col.objects.link(pivo)
tr = Peca('rw_anim_treno')
tr.box((1.1, 0.66, 0.42), (0, -3.6, 0.5), M['vermelho'], bevel=0.05); tr.box((0.5, 0.66, 0.42), (-0.4, -3.6, 0.88), M['vermelho'], bevel=0.05)
tr.box((1.14, 0.7, 0.06), (0, -3.6, 0.72), M['ouro'], bevel=0)
for s in (-1, 1):
    tr.box((1.4, 0.07, 0.07), (0.05, -3.6 + s * 0.28, 0.14), M['ouro'], bevel=0)
    tr.cyl(0.12, 0.07, (0.75, -3.6 + s * 0.28, 0.24), M['ouro'], 10, rot=(math.pi / 2, 0, 0))
    for xx in (-0.35, 0.35):
        tr.box((0.06, 0.06, 0.3), (xx, -3.6 + s * 0.28, 0.3), M['ouro'], bevel=0)
tr.ball(0.3, (0.15, -3.6, 0.95), plastic('Saco', '#8B5A2B', 0.8), 1, (1, 1, 1.15)); tr.presente(M, 0.35, -3.45, 0.75, 0.26, M['verde'], M['ouro'])
tr.box((0.85, 0.34, 0.38), (1.5, -3.6, 0.62), M['madeira'], bevel=0.05); tr.box((0.32, 0.28, 0.32), (2.0, -3.6, 0.98), M['madeira'], bevel=0.04)
tr.ball(0.07, (2.18, -3.6, 0.98), M['luz_r'], 1); tr.box((0.04, 0.3, 0.04), (2.12, -3.6, 1.04), M['preto'], bevel=0)
for s in (-1, 1):
    tr.box((0.05, 0.05, 0.3), (1.92, -3.6 + s * 0.1, 1.27), M['tronco'], rot=(s * 0.3, 0, 0), bevel=0); tr.box((0.05, 0.2, 0.05), (1.92, -3.6 + s * 0.17, 1.38), M['tronco'], bevel=0)
for xx in (1.25, 1.75):
    for s in (-1, 1):
        tr.box((0.08, 0.08, 0.45), (xx, -3.6 + s * 0.12, 0.22), M['madeira'], bevel=0)
tr.box((0.7, 0.04, 0.04), (1.0, -3.6, 0.62), M['ouro'], bevel=0)
t_obj = tr.objeto(col); t_obj.parent = pivo
for fr, rz in ((1, 0), (240, 2 * math.pi)):
    key(pivo, fr, rotation_euler=(0, 0, rz))
linear(pivo)

sx_, sy_ = pos(140, 515)                                                # parabólica girando
an = Peca('rw_anim_antena'); an.cyl(0.45, 0.12, (0, 0, 0), M['cinza'], 14, r2=0.1, rot=(-0.9, 0, 0)); an.cyl(0.03, 0.45, (0, -0.18, 0.12), M['preto'], 6, rot=(-0.9, 0, 0))
an.ball(0.05, (0, -0.35, 0.28), M['luz_r'], 1)
antena = an.objeto(col); antena.location = (sx_ + 0.8, sy_ + 0.4, 3.45)
for fr, rz in ((1, -0.7), (120, 0.7), (240, -0.7)):
    key(antena, fr, rotation_euler=(0, 0, rz))
parent_to(antena, buildings['royal-tv'])

for k in range(16):                                                     # luzes da praça
    a = k * math.pi / 8
    bl = Peca(f'rw_anim_luz_{k}'); bl.ball(0.09, (0, 0, 0), (M['luz_r'], M['luz_a'], M['luz_v'], M['luz_b'])[k % 4], 1)
    bulb = bl.objeto(col); bulb.location = (px_ + 2.5 * math.cos(a), py_ + 2.5 * math.sin(a), 2.28)
    for fr in range(1, FRAMES + 1, 30):
        on = ((fr // 30) + k) % 2 == 0
        bulb.scale = (1.35, 1.35, 1.35) if on else (0.6, 0.6, 0.6); bulb.keyframe_insert('scale', frame=fr)
    parent_to(bulb, buildings['eventos'])

ex_, ey_ = pos(265, 362)                                                # bandeira do conselho
bd = Peca('rw_anim_bandeira'); bd.box((0.8, 0.04, 0.48), (0.4, 0, 0), M['vermelho'], bevel=0); bd.box((0.8, 0.05, 0.08), (0.4, 0, 0), M['ouro'], bevel=0)
bd.ball(0.07, (0.4, -0.03, 0.0), M['ouro'], 1)
band = bd.objeto(col); band.location = (ex_ + 0.04, ey_, 6.4)
for fr, rz in ((1, -0.25), (60, 0.25), (120, -0.25), (180, 0.25), (240, -0.25)):
    key(band, fr, rotation_euler=(0, 0, rz))
parent_to(band, buildings['equipe'])

bx, by = tx + 2.9, ty - 1.6                                             # boneco de neve
bn = Peca('rw_boneco_neve')
bn.ball(0.5, (bx, by, 0.45), M['branco'], 1); bn.ball(0.38, (bx, by, 1.12), M['branco'], 1); bn.ball(0.28, (bx, by, 1.65), M['branco'], 1)
bn.cyl(0.32, 0.05, (bx, by, 1.9), M['preto'], 12); bn.cyl(0.2, 0.38, (bx, by, 2.1), M['preto'], 12); bn.cyl(0.21, 0.08, (bx, by, 1.97), M['vermelho'], 12)
bn.cyl(0.05, 0.28, (bx, by - 0.36, 1.65), M['laranja'], 8, r2=0.0, rot=(math.pi / 2, 0, 0))
for sx in (-1, 1):
    bn.ball(0.04, (bx + sx * 0.1, by - 0.25, 1.74), M['preto'], 0)
for k in range(3):
    bn.ball(0.045, (bx, by - 0.37, 1.0 + k * 0.16), M['preto'], 0)
bn.cyl(0.33, 0.12, (bx, by, 1.4), M['vermelho'], 12); bn.box((0.12, 0.06, 0.42), (bx + 0.18, by - 0.3, 1.2), M['vermelho'], rot=(0.2, 0, 0.2), bevel=0)
bn.box((0.06, 0.06, 0.6), (bx - 0.45, by, 1.25), M['tronco'], rot=(0, 0.9, 0), bevel=0)
boneco = bn.objeto(col)
br = Peca('rw_anim_braco'); br.box((0.65, 0.06, 0.06), (0.32, 0, 0), M['tronco'], bevel=0)
for s in (-1, 1):
    br.box((0.18, 0.04, 0.04), (0.6, 0, s * 0.06), M['tronco'], rot=(0, s * 0.7, 0), bevel=0)
braco = br.objeto(col); braco.location = (bx + 0.32, by, 1.25)
for fr, ry in ((1, -0.4), (30, -1.0), (60, -0.4), (90, -1.0), (120, -0.4), (150, -0.4), (240, -0.4)):
    key(braco, fr, rotation_euler=(0, ry, 0))
parent_to(braco, boneco)

for k, (area, (x, y, z)) in enumerate(lanterns):                        # lanternas tremeluzindo
    lp = Peca(f'rw_anim_chama_{k}'); lp.box((0.07, 0.07, 0.14), (0, 0, 0), M['luz_a'], bevel=0)
    fl = lp.objeto(col); fl.location = (x, y, z)
    for fr in range(1, FRAMES + 1, 12):
        s = 1.0 + 0.35 * math.sin(fr * 0.9 + k) * math.sin(fr * 0.37 + k * 2)
        fl.scale = (s, s, s); fl.keyframe_insert('scale', frame=fr)
    if area:
        parent_to(fl, buildings[area])

# ============================================================ luz, câmeras, salvar
mundo_noite()
sun = bpy.data.lights.new('Sol de inverno', 'SUN'); sun.energy = 3.0; sun.color = (0.9, 0.93, 1.0)
so = bpy.data.objects.new('Sol de inverno', sun); so.rotation_euler = (math.radians(50), 0, math.radians(-35)); aux.objects.link(so)
cam = bpy.data.cameras.new('Camera vila'); cam.lens = 30
co = bpy.data.objects.new('Camera vila', cam); co.location = (0, -23, 16); aux.objects.link(co)
co.rotation_euler = (Vector((0, 1.5, 0)) - co.location).to_track_quat('-Z', 'Y').to_euler(); scene.camera = co
cam2 = bpy.data.cameras.new('Camera mansao'); cam2.lens = 38
c2 = bpy.data.objects.new('Camera mansao', cam2); mx, my = pos(500, 195); c2.location = (mx + 5, my - 9.5, 3.6); aux.objects.link(c2)
c2.rotation_euler = (Vector((mx, my, 2.8)) - c2.location).to_track_quat('-Z', 'Y').to_euler()
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
os.makedirs(os.path.join(BASE, 'scenes'), exist_ok=True); os.makedirs(os.path.join(BASE, 'exports'), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, 'scenes', 'vila_royal_v3.blend'))


def exportar(path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in col.objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_extras=True, export_yup=True,
                              export_apply=True, export_cameras=False, export_lights=False, export_animations=True,
                              export_animation_mode='SCENE', export_frame_range=True, export_force_sampling=True,
                              export_materials='EXPORT', export_image_format='AUTO')
    return path


exportar(os.path.join(BASE, 'exports', 'vila_royal_v3.glb'))
