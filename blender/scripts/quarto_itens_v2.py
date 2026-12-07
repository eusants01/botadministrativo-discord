"""ROYAL CHRISTMAS WORLD 2026 · Itens do “Meu quarto Royal”, versão 2 (mais detalhada)

Os mesmos 19 itens e a mesma projeção da v1 (quarto_itens.py), refeitos com a
biblioteca de blocos (blocos_lib.py): texturas próprias, mais peças e acabamento.
  - 1 ladrilho = 1 m; o centro da “pegada” do item fica na origem;
  - câmera ortográfica, rotação (60°, 0°, 45°), ortho_scale 7,54, 512×512 px:
    um ladrilho vira um losango de 96×48 px e a origem cai no centro da imagem;
  - a câmera vê as faces +X, −Y e +Z: encostos ficam em +Y (sofá, lareira) e a
    cabeceira da cama em −X, virados para as paredes do fundo do quarto.
Saída: <BASE>/quarto/sprites/<id>.png e <BASE>/scenes/quarto_itens_v2.blend
"""
import math
import os

import bpy

SCRIPTS = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.path.join(
    os.environ.get('RCW3D_BASE', r'C:\Users\danin\Documents\RoyalChristmasWorld3D'), 'scripts')
exec(open(os.path.join(SCRIPTS, 'blocos_lib.py'), encoding='utf-8').read(), globals())
OUT = os.path.join(BASE, 'quarto', 'sprites'); os.makedirs(OUT, exist_ok=True)
ARTE_CARGOS = os.environ.get('RCW3D_ARTE', os.path.join(os.path.expanduser('~'), 'OneDrive', 'Desktop', 'sitesmodels'))

limpar_cena()
scene = bpy.context.scene
M = biblioteca()
M['colcha'] = plastic('Colcha', '#C8323C', 0.7); M['colcha2'] = plastic('Colcha clara', '#F4E6D0', 0.7)
M['veludo'] = plastic('Veludo vermelho', '#A3202F', 0.75); M['veludo_v'] = plastic('Veludo verde', '#2C7A52', 0.75)
M['fogo'] = plastic('Fogo', '#FF7A2E', 0.4, emit='#FF8A3D', strength=6.0); M['brasa'] = plastic('Brasa', '#FFD27A', 0.4, emit='#FFC24D', strength=8.0)
M['pato'] = plastic('Patinho', '#FFD23F', 0.45); M['bico'] = plastic('Bico', '#F2842B', 0.45)


def cama(p):
    p.box((1.9, 0.98, 0.24), (0.05, 0, 0.3), M['madeira'], bevel=0.03)                       # estrado
    for x, y in ((-0.88, -0.44), (-0.88, 0.44), (0.95, -0.44), (0.95, 0.44)):
        p.box((0.1, 0.1, 0.3), (x, y, 0.15), M['madeira_esc'], bevel=0)
    p.box((0.14, 1.04, 0.95), (-0.96, 0, 0.6), M['madeira'], bevel=0.03)                     # cabeceira
    for y in (-0.3, 0.0, 0.3):
        p.box((0.16, 0.24, 0.55), (-0.96, y, 0.62), M['madeira_esc'], bevel=0)
    for y in (-0.5, 0.5):
        p.cyl(0.07, 1.15, (-0.96, y, 0.58), M['madeira_esc'], 8); p.ball(0.08, (-0.96, y, 1.2), M['ouro'], 1)
    p.box((0.12, 1.0, 0.45), (1.0, 0, 0.38), M['madeira'], bevel=0.02)                       # peseira
    p.box((1.82, 0.9, 0.2), (0.03, 0, 0.52), M['branco'], bevel=0.04)                        # colchão
    p.box((0.34, 0.36, 0.14), (-0.66, -0.2, 0.68), M['colcha2'], bevel=0.04); p.box((0.34, 0.36, 0.14), (-0.66, 0.22, 0.68), M['colcha2'], bevel=0.04)
    p.box((1.25, 0.96, 0.1), (0.32, 0, 0.66), M['colcha'], bevel=0.03)                       # colcha
    for k in range(5):                                                                     # listras da colcha
        p.box((0.08, 0.97, 0.11), (-0.18 + k * 0.25, 0, 0.665), M['colcha2'], bevel=0)
    p.box((0.3, 0.98, 0.12), (0.83, 0, 0.62), M['veludo_v'], bevel=0.02)                     # manta dobrada
    p.presente(M, 0.55, -0.15, 0.71, 0.18, M['verde'], M['ouro'])


def sofa(p):
    p.box((1.9, 0.86, 0.28), (0, 0.04, 0.24), M['veludo'], bevel=0.05)
    for x in (-0.47, 0.47):
        p.box((0.9, 0.74, 0.16), (x, -0.02, 0.45), M['veludo'], bevel=0.05)                 # assentos
        p.box((0.88, 0.22, 0.52), (x, 0.36, 0.7), M['veludo'], bevel=0.06)                  # encostos
    for x in (-0.98, 0.98):
        p.box((0.2, 0.86, 0.45), (x, 0.04, 0.45), M['veludo'], bevel=0.05); p.cyl(0.13, 0.86, (x, 0.04, 0.7), M['veludo'], 10, rot=(math.pi / 2, 0, 0))
    for x, y in ((-0.9, -0.32), (0.9, -0.32), (-0.9, 0.4), (0.9, 0.4)):
        p.cyl(0.05, 0.14, (x, y, 0.06), M['ouro'], 8)
    p.box((0.36, 0.14, 0.34), (-0.5, 0.18, 0.66), M['ouro'], rot=(0.25, 0, 0.15), bevel=0.04)
    p.box((0.36, 0.14, 0.34), (0.45, 0.18, 0.66), M['veludo_v'], rot=(0.25, 0, -0.1), bevel=0.04)
    p.box((0.5, 0.6, 0.06), (0.62, 0.0, 0.55), M['colcha2'], rot=(0, 0.05, 0.3), bevel=0.02)


def poltrona(p):
    p.box((0.84, 0.8, 0.28), (0, 0.02, 0.24), M['veludo_v'], bevel=0.05); p.box((0.66, 0.62, 0.14), (0, -0.04, 0.45), M['veludo_v'], bevel=0.05)
    p.box((0.84, 0.2, 0.78), (0, 0.33, 0.62), M['veludo_v'], bevel=0.06)
    for x in (-0.4, 0.4):
        p.box((0.16, 0.8, 0.5), (x, 0.02, 0.46), M['veludo_v'], bevel=0.05); p.box((0.18, 0.3, 0.5), (x, 0.24, 0.8), M['veludo_v'], bevel=0.05)
    for x, y in ((-0.34, -0.3), (0.34, -0.3), (-0.34, 0.34), (0.34, 0.34)):
        p.cyl(0.04, 0.12, (x, y, 0.06), M['madeira_esc'], 8)
    p.box((0.32, 0.13, 0.3), (0, 0.18, 0.62), M['colcha'], rot=(0.2, 0, 0), bevel=0.04)


def mesa(p):
    p.box((0.9, 0.9, 0.08), (0, 0, 0.74), M['madeira'], bevel=0.02)
    p.box((0.94, 0.5, 0.012), (0, 0, 0.785), M['vermelho'], bevel=0)                          # trilho de mesa
    for x in (-0.36, 0.36):
        for y in (-0.36, 0.36):
            p.box((0.08, 0.08, 0.7), (x, y, 0.35), M['madeira_esc'], bevel=0)
    p.box((0.74, 0.06, 0.08), (0, -0.36, 0.62), M['madeira_esc'], bevel=0); p.box((0.06, 0.74, 0.08), (0.36, 0, 0.62), M['madeira_esc'], bevel=0)
    p.cyl(0.07, 0.24, (0.15, 0.15, 0.92), M['branco'], 10); p.cyl(0.02, 0.06, (0.15, 0.15, 1.07), M['brasa'], 6, r2=0.0)
    p.cyl(0.13, 0.02, (0.15, 0.15, 0.8), M['ouro'], 12)
    p.cyl(0.16, 0.02, (-0.15, -0.1, 0.8), M['branco'], 14)                                    # prato de biscoitos
    for k in range(4):
        a = k * 1.57
        p.cyl(0.045, 0.02, (-0.15 + math.cos(a) * 0.07, -0.1 + math.sin(a) * 0.07, 0.82), M['laranja'], 8)
    p.cyl(0.06, 0.12, (-0.2, 0.22, 0.86), M['vermelho'], 10); p.box((0.03, 0.06, 0.07), (-0.13, 0.22, 0.87), M['vermelho'], bevel=0)


def estante(p):
    p.box((0.92, 0.42, 1.95), (0, 0.18, 0.98), M['madeira'], bevel=0.03)
    p.box((0.8, 0.36, 1.78), (0, 0.13, 0.98), M['madeira_esc'], bevel=0)
    cores = (M['vermelho'], M['azul'], M['verde'], M['ouro'], M['roxo'], M['creme'])
    for i, z in enumerate((0.24, 0.72, 1.2)):
        p.box((0.8, 0.38, 0.05), (0, 0.13, z - 0.06), M['madeira'], bevel=0)
        x = -0.34
        for k in range(5 if i != 1 else 3):
            h = 0.26 + ((k * 7 + i * 3) % 4) * 0.035; w = 0.08 + (k % 2) * 0.03
            p.box((w, 0.26, h), (x + w / 2, 0.08, z + h / 2 - 0.035), cores[(k + i) % 6], bevel=0)
            p.box((w + 0.005, 0.265, 0.025), (x + w / 2, 0.08, z + h * 0.7 - 0.035), M['ouro'], bevel=0); x += w + 0.015
        if i == 1:
            p.cyl(0.09, 0.16, (0.25, 0.08, z + 0.05), M['vermelho'], 10); p.ball(0.12, (0.25, 0.08, z + 0.22), M['folha'], 1)
    p.box((0.8, 0.38, 0.05), (0, 0.13, 1.64), M['madeira'], bevel=0)
    p.cyl(0.08, 0.04, (-0.2, 0.1, 1.69), M['madeira_esc'], 10); p.cyl(0.05, 0.16, (-0.2, 0.1, 1.79), M['ouro'], 10, r2=0.09)
    p.presente(M, 0.2, 0.08, 1.665, 0.18, M['verde'], M['vermelho'])
    p.varal(M, (-0.46, -0.05, 1.95), (0.46, -0.05, 1.95), 6, 0.08)


def tapete(p):
    p.box((1.94, 1.94, 0.03), (0, 0, 0.015), M['vinho'], bevel=0.01)
    p.box((1.76, 1.76, 0.035), (0, 0, 0.02), M['ouro'], bevel=0.01)
    p.box((1.62, 1.62, 0.04), (0, 0, 0.025), M['vermelho'], bevel=0.01)
    p.box((0.3, 0.3, 0.045), (0, 0, 0.03), M['ouro'], rot=(0, 0, math.pi / 4), bevel=0)  # losango central
    p.box((0.18, 0.18, 0.05), (0, 0, 0.032), M['verde_esc'], rot=(0, 0, math.pi / 4), bevel=0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box((0.16, 0.16, 0.045), (sx * 0.6, sy * 0.6, 0.03), M['ouro'], rot=(0, 0, math.pi / 4), bevel=0)
    for k in range(18):                                                                    # franjas
        t = -0.9 + k * 0.106
        for s in (-1, 1):
            p.box((0.03, 0.08, 0.01), (t, s * 1.0, 0.006), M['colcha2'], bevel=0)


def abajur(p):
    p.cyl(0.18, 0.06, (0, 0, 0.03), M['ouro'], 12); p.cyl(0.03, 1.1, (0, 0, 0.6), M['ouro'], 8)
    p.ball(0.06, (0, 0, 0.6), M['ouro'], 1)
    p.cyl(0.33, 0.4, (0, 0, 1.3), M['colcha2'], 12, r2=0.2); p.cyl(0.335, 0.05, (0, 0, 1.12), M['vermelho'], 12)
    p.ball(0.09, (0, 0, 1.18), M['brasa'], 1)


def arvore(p):
    p.box((0.32, 0.32, 0.22), (0, 0, 0.11), M['vermelho'], bevel=0.03); p.box((0.34, 0.34, 0.05), (0, 0, 0.22), M['ouro'], bevel=0)
    p.cyl(0.06, 0.2, (0, 0, 0.3), M['tronco'], 8)
    for k, (r, z, h) in enumerate(((0.55, 0.35, 0.55), (0.45, 0.72, 0.5), (0.34, 1.05, 0.45), (0.22, 1.35, 0.38))):
        p.cyl(r, h, (0, 0, z + h / 2), M['folha'] if k % 2 == 0 else M['folha2'], 8, r2=0.03, rot=(0, 0, k * 0.4))
        p.cyl(r * 0.7, 0.06, (0, 0, z + h * 0.45), M['branco'], 8, r2=r * 0.5, rot=(0, 0, k * 0.4))
    cores = (M['luz_r'], M['luz_a'], M['luz_v'], M['luz_b'], M['ouro'])
    for k in range(16):
        t = k / 16; h = 0.45 + t * 1.15; r = 0.5 - t * 0.38; a = t * 6.28 * 2.4
        p.ball(0.045, (r * math.cos(a), r * math.sin(a), h), cores[k % 5], 0)
    star = [(math.cos(math.pi / 2 + i * math.pi / 5) * (0.16 if i % 2 == 0 else 0.07), math.sin(math.pi / 2 + i * math.pi / 5) * (0.16 if i % 2 == 0 else 0.07)) for i in range(10)]
    import bmesh as _bm
    t = _bm.new(); vs = [t.verts.new((x, -0.03, 1.86 + z)) for x, z in star] + [t.verts.new((x, 0.03, 1.86 + z)) for x, z in star]
    t.faces.new(vs[:10][::-1]); t.faces.new(vs[10:])
    for i in range(10):
        j = (i + 1) % 10; t.faces.new((vs[i], vs[j], vs[10 + j], vs[10 + i]))
    _bm.ops.recalc_face_normals(t, faces=t.faces); p._merge(t, M['ouro'], Matrix.Rotation(math.pi / 4, 4, 'Z'))


def lareira(p):
    p.box((1.9, 0.6, 1.25), (0, 0.15, 0.63), M['tijolo'], bevel=0.03)
    p.box((2.1, 0.75, 0.12), (0, 0.12, 1.31), M['madeira'], bevel=0.03)                     # cornija
    p.box((2.0, 0.66, 0.08), (0, 0.15, 0.04), M['pedra'], bevel=0.02)
    p.box((1.1, 0.12, 0.85), (0, -0.16, 0.5), M['pedra'], bevel=0.03)                        # moldura
    p.box((0.9, 0.14, 0.7), (0, -0.17, 0.42), M['preto'], bevel=0)
    for x in (-0.12, 0.12):                                                                # lenha e fogo
        p.cyl(0.06, 0.6, (x, -0.17, 0.14), M['madeira_esc'], 8, rot=(0, math.pi / 2, 0.4 * (1 if x > 0 else -1)))
    p.cyl(0.18, 0.4, (0, -0.2, 0.36), M['fogo'], 6, r2=0.0); p.cyl(0.1, 0.28, (0.12, -0.21, 0.32), M['brasa'], 6, r2=0.0)
    p.cyl(0.09, 0.24, (-0.13, -0.21, 0.3), M['brasa'], 6, r2=0.0)
    for k, x in enumerate((-0.6, 0.0, 0.6)):                                               # meias
        cor = (M['vermelho'], M['verde'], M['vermelho'])[k]
        p.box((0.16, 0.06, 0.3), (x, -0.25, 1.06), cor, bevel=0); p.box((0.2, 0.06, 0.1), (x + 0.04, -0.25, 0.9), cor, bevel=0)
        p.box((0.17, 0.07, 0.06), (x, -0.26, 1.2), M['branco'], bevel=0)
    p.varal(M, (-1.0, -0.22, 1.37), (1.0, -0.22, 1.37), 12, 0.03)
    for x in (-0.85, 0.85):
        p.cyl(0.05, 0.22, (x, 0.12, 1.48), M['branco'], 8); p.cyl(0.015, 0.05, (x, 0.12, 1.62), M['brasa'], 6, r2=0.0)


def presentes(p):
    p.presente(M, -0.12, 0.05, 0.0, 0.48, M['vermelho'], M['ouro'])
    p.presente(M, 0.25, -0.18, 0.0, 0.32, M['azul'], M['branco'])
    p.presente(M, 0.25, 0.25, 0.0, 0.3, M['verde'], M['vermelho'])
    p.presente(M, -0.1, 0.05, 0.41, 0.26, M['roxo'], M['ouro'])


def boneco(p):
    p.ball(0.3, (0, 0, 0.28), M['branco'], 2, (1, 1, 0.95)); p.ball(0.23, (0, 0, 0.72), M['branco'], 2); p.ball(0.18, (0, 0, 1.08), M['branco'], 2)
    p.cyl(0.21, 0.03, (0, 0, 1.25), M['preto'], 14); p.cyl(0.13, 0.24, (0, 0, 1.38), M['preto'], 14); p.cyl(0.135, 0.05, (0, 0, 1.29), M['vermelho'], 14)
    p.cyl(0.035, 0.18, (0, -0.24, 1.08), M['laranja'], 8, r2=0.0, rot=(math.pi / 2, 0, 0))
    for sx in (-1, 1):
        p.ball(0.025, (sx * 0.07, -0.16, 1.13), M['preto'], 0)
    for k in range(3):
        p.ball(0.03, (0, -0.22, 0.6 + k * 0.1), M['preto'], 0)
    p.cyl(0.2, 0.08, (0, 0, 0.9), M['vermelho'], 14); p.box((0.08, 0.05, 0.28), (0.1, -0.18, 0.78), M['vermelho'], rot=(0.15, 0, 0.2), bevel=0)
    for sx in (-1, 1):
        p.box((0.04, 0.04, 0.4), (sx * 0.32, 0, 0.82), M['tronco'], rot=(0, sx * 0.9, 0), bevel=0)


def _base_trofeu(p, cor_placa):
    p.box((0.46, 0.46, 0.14), (0, 0, 0.07), M['madeira_esc'], bevel=0.02); p.box((0.36, 0.36, 0.1), (0, 0, 0.19), M['preto'], bevel=0.01)
    p.box((0.2, 0.02, 0.07), (0, -0.235, 0.08), cor_placa, bevel=0)


def taca_arvore(p):
    _base_trofeu(p, M['ouro'])
    p.cyl(0.05, 0.22, (0, 0, 0.35), M['ouro'], 8); p.cyl(0.1, 0.04, (0, 0, 0.27), M['ouro'], 10)
    p.cyl(0.2, 0.32, (0, 0, 0.62), M['ouro'], 12, r2=0.13); p.cyl(0.21, 0.03, (0, 0, 0.78), M['ouro'], 12)
    for sx in (-1, 1):
        p.box((0.08, 0.04, 0.2), (sx * 0.22, 0, 0.62), M['ouro'], rot=(0, sx * 0.2, 0), bevel=0)
    p.cyl(0.11, 0.2, (0, 0, 0.9), M['folha'], 8, r2=0.0); p.ball(0.03, (0, 0, 1.01), M['luz_a'], 0)


def trofeu_memoria(p):  # Patinho Natalino (jogo da memória)
    _base_trofeu(p, M['ouro'])
    p.cyl(0.05, 0.2, (0, 0, 0.34), M['ouro'], 8); p.cyl(0.18, 0.05, (0, 0, 0.47), M['ouro'], 12)
    p.ball(0.13, (0, 0.02, 0.6), M['pato'], 1, (1.1, 1.3, 0.85)); p.ball(0.09, (0, -0.1, 0.75), M['pato'], 1)
    p.box((0.08, 0.06, 0.03), (0, -0.19, 0.74), M['bico'], bevel=0)
    for sx in (-1, 1):
        p.ball(0.015, (sx * 0.04, -0.17, 0.78), M['preto'], 0)
    p.cyl(0.06, 0.04, (0, -0.1, 0.84), M['vermelho'], 8); p.cyl(0.04, 0.07, (0, -0.1, 0.89), M['vermelho'], 8, r2=0.0)


def trofeu_correio(p):  # Memórias do Golgos (três cartinhas)
    _base_trofeu(p, M['bronze'])
    p.cyl(0.05, 0.2, (0, 0, 0.34), M['bronze'], 8); p.cyl(0.18, 0.05, (0, 0, 0.47), M['bronze'], 12)
    p.box((0.34, 0.06, 0.24), (0, 0, 0.62), M['branco'], rot=(0, 0, 0.2), bevel=0)
    p.wedge(0.34, 0.03, 0.12, (0, -0.04, 0.62), M['colcha2'], rot=(math.pi, 0, 0.2), bevel=0)
    p.cyl(0.04, 0.02, (0.02, -0.04, 0.62), M['vermelho'], 10, rot=(math.pi / 2, 0, 0.2))


def estandarte(p, cor, emblema=None):
    p.box((0.4, 0.4, 0.12), (0, 0, 0.06), M['preto'], bevel=0.02); p.box((0.3, 0.3, 0.06), (0, 0, 0.15), M['ouro'], bevel=0)
    p.cyl(0.035, 1.8, (0, 0, 1.0), M['ouro'], 8); p.ball(0.07, (0, 0, 1.95), M['ouro'], 1)
    p.box((0.04, 0.76, 0.96), (0.02, -0.4, 1.35), cor, bevel=0.01)
    p.box((0.05, 0.76, 0.1), (0.02, -0.4, 0.89), M['ouro'], bevel=0); p.box((0.05, 0.76, 0.06), (0.02, -0.4, 1.8), M['ouro'], bevel=0)
    for k in range(4):
        p.box((0.045, 0.06, 0.12), (0.02, -0.1 - k * 0.2, 0.8), M['ouro'], bevel=0)   # franjas
    p.box((0.05, 0.1, 0.05), (0.02, -0.02, 1.82), M['ouro'], bevel=0)
    return emblema


ITENS = {
    'cama': cama, 'sofa': sofa, 'poltrona': poltrona, 'mesa': mesa, 'estante': estante, 'tapete': tapete, 'abajur': abajur,
    'arvore': arvore, 'lareira': lareira, 'presentes': presentes, 'boneco': boneco,
    'taca-arvore': taca_arvore, 'trofeu-memoria': trofeu_memoria, 'trofeu-correio': trofeu_correio,
    'estandarte-afex': lambda p: estandarte(p, plastic('flag_afex', '#1E8E4E', 0.6)),
    'estandarte-cgex': lambda p: estandarte(p, plastic('flag_cgex', '#12351F', 0.6), 'corregedoria_icon.png'),
    'estandarte-judiciario': lambda p: estandarte(p, plastic('flag_judiciario', '#5A0F1C', 0.6), 'poder_judiciario_icon.png'),
    'estandarte-influenciador': lambda p: estandarte(p, plastic('flag_influenciador', '#0F3A24', 0.6), 'influenciador_icon.png'),
    'estandarte-booster': lambda p: estandarte(p, plastic('flag_booster', '#4A0A3E', 0.6), 'booster_icon.png'),
}

# ---------------------------------------------------------- câmera e luz (iguais à v1)
cam = bpy.data.cameras.new('Iso'); cam.type = 'ORTHO'; cam.ortho_scale = 7.54
co = bpy.data.objects.new('Iso', cam); scene.collection.objects.link(co); scene.camera = co
co.rotation_euler = (math.radians(60), 0, math.radians(45))
d = 30; co.location = (d * math.sin(math.radians(60)) * math.sin(math.radians(45)), -d * math.sin(math.radians(60)) * math.cos(math.radians(45)), d * math.cos(math.radians(60)))
sun = bpy.data.lights.new('Sol', 'SUN'); sun.energy = 3.2
so = bpy.data.objects.new('Sol', sun); so.rotation_euler = (math.radians(50), 0, math.radians(20)); scene.collection.objects.link(so)
fill = bpy.data.lights.new('Preenchimento', 'SUN'); fill.energy = 0.8; fill.color = (0.8, 0.85, 1.0)
fo = bpy.data.objects.new('Preenchimento', fill); fo.rotation_euler = (math.radians(65), 0, math.radians(200)); scene.collection.objects.link(fo)
mundo_noite('#C9D4E6', 0.9)
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = 512
scene.render.image_settings.file_format = 'PNG'; scene.render.image_settings.color_mode = 'RGBA'

cols = {}
for key, fn in ITENS.items():
    c = bpy.data.collections.new(f'item_{key}'); scene.collection.children.link(c); cols[key] = c
    p = Peca(key); emblema = fn(p); p.objeto(c)
    if emblema and os.path.exists(os.path.join(ARTE_CARGOS, emblema)):   # emblema oficial no tecido (face +X)
        bpy.ops.mesh.primitive_plane_add(size=0.6, location=(0.045, -0.4, 1.38), rotation=(math.radians(90), 0, math.radians(90)))
        pl = bpy.context.active_object; pl.name = f'{key}_emblema'
        for cc in pl.users_collection:
            cc.objects.unlink(pl)
        c.objects.link(pl)
        pl.data.materials.append(textured(f'Emblema {key}', None, 1.0, 0.45, alpha=True, path=os.path.join(ARTE_CARGOS, emblema)))

feitos = []
for key, c in cols.items():
    for k2, c2 in cols.items():
        c2.hide_render = (k2 != key)
    scene.render.filepath = os.path.join(OUT, f'{key}.png')
    bpy.ops.render.render(write_still=True); feitos.append(key)
for c in cols.values():
    c.hide_render = False
os.makedirs(os.path.join(BASE, 'scenes'), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, 'scenes', 'quarto_itens_v2.blend'))
