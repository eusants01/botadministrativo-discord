"""ROYAL CHRISTMAS WORLD 2026 · Biblioteca de peças em blocos (Blender 4.2+ / 5.x)

Usada por vila_royal_v3.py, lucky_block.py e quarto_itens_v2.py. Monta cada modelo
direto em BMesh (rápido mesmo com milhares de peças) e já faz:
  - chanfro nas peças maiores (as pequenas ficam retas, para poupar polígonos);
  - UV em projeção de caixa em metros reais, para as texturas próprias
    (ferramentas/texturas_blocos.py) repetirem sem esticar;
  - sombreamento plano, como as Parts de um jogo de blocos.

Uso dentro de outro script:  exec(open(<caminho>/blocos_lib.py).read(), globals())
"""
import math
import os

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

BASE = os.environ.get('RCW3D_BASE', r'C:\Users\danin\Documents\RoyalChristmasWorld3D')
TEX = os.path.join(BASE, 'textures')
TEXB = os.path.join(TEX, 'blocos')
FONTES = [r'C:\Windows\Fonts\georgiab.ttf', r'C:\Windows\Fonts\ariblk.ttf', r'C:\Windows\Fonts\arialbd.ttf',
          '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf']


def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


def _principled(m):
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
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); p = _principled(m)
    p.inputs['Base Color'].default_value = lin(color)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if emit:
        p.inputs['Emission Color'].default_value = lin(emit)
        p.inputs['Emission Strength'].default_value = strength
    m['rw_tile'] = 1.0
    return m


def textured(name, png, tile=1.0, rough=0.7, metal=0.0, alpha=False, path=None):
    """Material com textura própria; tile = metros que uma repetição cobre."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); p = _principled(m); nt = m.node_tree
    tex = next((n for n in nt.nodes if n.type == 'TEX_IMAGE'), None) or nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(path or os.path.join(TEXB, png), check_existing=True)
    nt.links.new(tex.outputs['Color'], p.inputs['Base Color'])
    if alpha:
        nt.links.new(tex.outputs['Alpha'], p.inputs['Alpha'])
        try:
            m.surface_render_method = 'BLENDED'
        except AttributeError:
            m.blend_method = 'BLEND'
    p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    m['rw_tile'] = tile
    return m


def biblioteca():
    """Paleta e materiais compartilhados (cores saturadas, legíveis de longe)."""
    M = {
        'tijolo': textured('Tijolo vermelho', 'tijolo_vermelho.png', 1.4), 'tijolo_creme': textured('Tijolo creme', 'tijolo_creme.png', 1.4),
        'madeira': textured('Tábuas', 'madeira.png', 1.2), 'madeira_esc': textured('Tábuas escuras', 'madeira_escura.png', 1.2),
        'telha_v': textured('Telha vermelha', 'telha_vermelha.png', 1.2), 'telha_g': textured('Telha verde', 'telha_verde.png', 1.2),
        'telha_a': textured('Telha azul', 'telha_azul.png', 1.2), 'ardosia': textured('Ardósia', 'telha_ardosia.png', 1.2),
        'pedra': textured('Pedra', 'pedra.png', 2.2, 0.8), 'calcada': textured('Paralelepípedo', 'paralelepipedo.png', 2.4, 0.85),
        'neve_t': textured('Neve', 'neve.png', 4.0, 0.75),
        'creme': plastic('Creme', '#F3E3C3', 0.55), 'branco': plastic('Branco neve', '#FFFFFF', 0.6), 'gelo': plastic('Gelo', '#D6ECFF', 0.15),
        'vermelho': plastic('Vermelho Royal', '#B3263A', 0.45), 'vinho': plastic('Vinho', '#7A1426', 0.5),
        'verde': plastic('Verde pinheiro', '#2E8B57', 0.5), 'verde_esc': plastic('Verde escuro', '#1E5E3C', 0.55),
        'azul': plastic('Azul', '#2F6DB5', 0.45), 'azul_noite': plastic('Azul noite', '#1B2A4A', 0.5),
        'ouro': plastic('Ouro', '#F2C94C', 0.28, 0.6), 'bronze': plastic('Bronze', '#B9853B', 0.35, 0.55),
        'preto': plastic('Ferro', '#22252B', 0.45, 0.3), 'cinza': plastic('Cinza', '#8A919C', 0.6),
        'janela': plastic('Janela acesa', '#FFE08A', 0.4, emit='#FFC95A', strength=3.2),
        'vitral': plastic('Vitral', '#9FD3FF', 0.2, emit='#7FB8FF', strength=1.2),
        'tela': plastic('Tela', '#1B2333', 0.25, emit='#3A7BD5', strength=1.6),
        'luz_r': plastic('Luz vermelha', '#FF4D5E', 0.3, emit='#FF4D5E', strength=5.0),
        'luz_v': plastic('Luz verde', '#4DFF9A', 0.3, emit='#4DFF9A', strength=5.0),
        'luz_a': plastic('Luz amarela', '#FFD34D', 0.3, emit='#FFD34D', strength=5.0),
        'luz_b': plastic('Luz azul', '#6FB6FF', 0.3, emit='#6FB6FF', strength=5.0),
        'folha': plastic('Folha', '#1F7A4A', 0.6), 'folha2': plastic('Folha clara', '#2FA061', 0.6),
        'tronco': plastic('Tronco', '#6B4226', 0.7), 'laranja': plastic('Cenoura', '#F2842B', 0.5),
        'rosa': plastic('Rosa', '#E05A8A', 0.5), 'roxo': plastic('Roxo', '#6A3FB5', 0.5),
    }
    return M


class Peca:
    """Um objeto montado em BMesh com vários materiais (equivale a um Model com Parts)."""

    def __init__(self, name):
        self.name = name; self.bm = bmesh.new(); self.uv = self.bm.loops.layers.uv.new('UVMap')
        self.mats, self.idx = [], {}

    def _mi(self, m):
        if m.name not in self.idx:
            self.idx[m.name] = len(self.mats); self.mats.append(m)
        return self.idx[m.name]

    def _merge(self, t, m, mat=None, bevel=0.0):
        if mat is not None:
            bmesh.ops.transform(t, matrix=mat, verts=t.verts)
        if bevel > 0:
            try:
                bmesh.ops.bevel(t, geom=list(t.edges), offset=bevel, offset_type='OFFSET', segments=1, profile=0.5,
                                affect='EDGES', clamp_overlap=True)
            except TypeError:
                bmesh.ops.bevel(t, geom=list(t.edges), offset=bevel, segments=1, profile=0.5, vertex_only=False, clamp_overlap=True)
        mi = self._mi(m); tile = float(m.get('rw_tile', 1.0)) or 1.0
        t.normal_update()
        vmap = {v: self.bm.verts.new(v.co) for v in t.verts}
        for f in t.faces:
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts])
            except ValueError:
                continue
            nf.material_index = mi; nf.smooth = False
            n = f.normal; ax = max(range(3), key=lambda i: abs(n[i])); a, b = ((1, 2), (0, 2), (0, 1))[ax]
            for lo in nf.loops:
                co = lo.vert.co; lo[self.uv].uv = (co[a] / tile, co[b] / tile)
        t.free()

    # ------------------------------------------------------------ primitivas
    def box(self, size, loc, m, rot=(0, 0, 0), bevel=None):
        t = bmesh.new(); bmesh.ops.create_cube(t, size=1.0)
        bmesh.ops.scale(t, vec=Vector(size), verts=t.verts)
        if bevel is None:
            bevel = 0.035 if min(size) >= 0.14 else 0.0
        bevel = min(bevel, min(size) * 0.3)
        self._merge(t, m, Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4(), bevel)
        return self

    def wedge(self, w, d, h, loc, m, rot=(0, 0, 0), bevel=0.02):
        """Cunha (rampa) que sobe em direção a +Y; gire em Z para outras direções."""
        t = bmesh.new(); x, y = w / 2, d / 2
        pts = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, y, h), (x, y, h)]
        v = [t.verts.new(p) for p in pts]
        for f in ((0, 1, 5, 4), (1, 2, 5), (0, 4, 3), (2, 3, 4, 5), (0, 3, 2, 1)):
            t.faces.new([v[i] for i in f])
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        self._merge(t, m, Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4(), bevel if min(w, d, h) > 0.2 else 0)
        return self

    def prism(self, w, d, h, loc, m, rot=(0, 0, 0)):
        """Prisma triangular (oitão de telhado): base w em X, profundidade d em Y, altura h."""
        t = bmesh.new(); x, y = w / 2, d / 2
        pts = [(-x, -y, 0), (x, -y, 0), (0, -y, h), (-x, y, 0), (x, y, 0), (0, y, h)]
        v = [t.verts.new(p) for p in pts]
        for f in ((0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)):
            t.faces.new([v[i] for i in f])
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        self._merge(t, m, Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4())
        return self

    def cyl(self, r, h, loc, m, verts=12, r2=None, rot=(0, 0, 0), bevel=0.0):
        t = bmesh.new()
        bmesh.ops.create_cone(t, cap_ends=True, cap_tris=False, segments=verts, radius1=r, radius2=r if r2 is None else r2, depth=h)
        self._merge(t, m, Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4(), bevel)
        return self

    def ball(self, r, loc, m, sub=1, scale=(1, 1, 1)):
        t = bmesh.new()
        try:
            bmesh.ops.create_icosphere(t, subdivisions=sub, radius=r)
        except TypeError:
            bmesh.ops.create_icosphere(t, subdivisions=sub, diameter=r)
        bmesh.ops.scale(t, vec=Vector(scale), verts=t.verts)
        self._merge(t, m, Matrix.Translation(loc))
        return self

    def roof(self, w, d, h, loc, m, rot=0.0, overhang=0.22, thick=0.14, snow=None, gable=None, fascia=None):
        """Telhado de duas águas com placas texturizadas, oitões, neve e testeira.
        Cumeeira paralela a X (rot gira em Z)."""
        x0, y0, z0 = loc; R = Matrix.Translation(loc) @ Matrix.Rotation(rot, 4, 'Z')
        half = d / 2 + overhang; ang = math.atan2(h, d / 2); L = math.hypot(half, h * half / (d / 2))
        for s in (-1, 1):
            c = Vector((0, s * half / 2, h - h * (half / 2) / (d / 2) + thick / 2))
            t = bmesh.new(); bmesh.ops.create_cube(t, size=1.0); bmesh.ops.scale(t, vec=Vector((w + 2 * overhang, L, thick)), verts=t.verts)
            self._merge(t, m, R @ Matrix.Translation(c) @ Matrix.Rotation(-s * ang, 4, 'X'), 0.02)
            if snow:
                c2 = Vector((0, s * half * 0.28, h - h * (half * 0.28) / (d / 2) + thick + 0.05))
                t = bmesh.new(); bmesh.ops.create_cube(t, size=1.0); bmesh.ops.scale(t, vec=Vector((w + 2 * overhang + 0.06, L * 0.58, 0.12)), verts=t.verts)
                self._merge(t, snow, R @ Matrix.Translation(c2) @ Matrix.Rotation(-s * ang, 4, 'X'), 0.04)
        if gable:  # oitões (paredes triangulares)
            for sx in (-1, 1):
                t = bmesh.new(); xg, yg = 0.06, d / 2
                pts = [(-xg, -yg, 0), (xg, -yg, 0), (-xg, yg, 0), (xg, yg, 0), (-xg, 0, h), (xg, 0, h)]
                v = [t.verts.new(p) for p in pts]
                for f in ((0, 2, 4), (1, 5, 3), (0, 1, 3, 2), (0, 4, 5, 1), (2, 3, 5, 4)):
                    t.faces.new([v[i] for i in f])
                bmesh.ops.recalc_face_normals(t, faces=t.faces)
                self._merge(t, gable, R @ Matrix.Translation((sx * (w / 2 - 0.06), 0, 0)))
        if fascia:  # testeira no beiral + cumeeira
            self.box((w + 2 * overhang + 0.04, 0.18, 0.18), (R @ Vector((0, 0, h + thick * 0.6))), fascia, rot=(0, 0, rot), bevel=0.03)
        return self

    def text(self, txt, size, loc, m, depth=0.04, rot=(math.pi / 2, 0, 0), align='CENTER'):
        cu = bpy.data.curves.new('txt', 'FONT'); cu.body = txt; cu.size = size; cu.extrude = depth; cu.align_x = align; cu.align_y = 'CENTER'
        cu.resolution_u = 1  # letras com poucas curvas: placas legíveis sem gastar triângulos
        for fonte in FONTES:  # serifada em negrito (Georgia) ou, na falta dela, Arial Black/Bold
            if os.path.exists(fonte):
                cu.font = bpy.data.fonts.load(fonte, check_existing=True); break
        ob = bpy.data.objects.new('txt', cu); bpy.context.scene.collection.objects.link(ob)
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        t = bmesh.new(); t.from_mesh(me); bmesh.ops.remove_doubles(t, verts=t.verts, dist=1e-5)
        bpy.data.objects.remove(ob, do_unlink=True); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me)
        self._merge(t, m, Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4())
        return self

    # ------------------------------------------------------------ conjuntos
    def janela(self, M, x, z, y, w=0.46, h=0.56, eixo='y', lado=-1, venezianas=None, floreira=True, arco=False):
        """Janela completa na parede de frente para -Y (eixo y) ou ±X (eixo x)."""
        def P(a, b, c):  # a = ao longo da parede, b = profundidade (para fora), c = z
            return (a, y + lado * b, c) if eixo == 'y' else (y + lado * b, a, c)

        def S(a, b, c):
            return (a, b, c) if eixo == 'y' else (b, a, c)
        self.box(S(w + 0.16, 0.1, h + 0.16), P(x, 0.02, z), M['madeira_esc'], bevel=0.02)
        self.box(S(w, 0.1, h), P(x, 0.05, z), M['janela'], bevel=0)
        self.box(S(0.05, 0.12, h), P(x, 0.07, z), M['branco'], bevel=0)
        self.box(S(w, 0.12, 0.05), P(x, 0.07, z + h * 0.1), M['branco'], bevel=0)
        self.box(S(w + 0.26, 0.2, 0.07), P(x, 0.1, z - h / 2 - 0.09), M['pedra'], bevel=0)
        self.box(S(w + 0.2, 0.18, 0.05), P(x, 0.11, z - h / 2 - 0.035), M['branco'], bevel=0)  # neve no peitoril
        if arco:
            self.cyl(w / 2 + 0.06, 0.1, P(x, 0.02, z + h / 2), M['madeira_esc'], 12, rot=(math.pi / 2, 0, 0) if eixo == 'y' else (0, math.pi / 2, 0))
            self.cyl(w / 2 - 0.02, 0.11, P(x, 0.05, z + h / 2), M['janela'], 12, rot=(math.pi / 2, 0, 0) if eixo == 'y' else (0, math.pi / 2, 0))
        if venezianas is not None:
            for s in (-1, 1):
                a = x + s * (w / 2 + 0.17)
                self.box(S(0.2, 0.06, h + 0.06), P(a, 0.05, z), venezianas, bevel=0)
                for k in range(3):
                    self.box(S(0.16, 0.07, 0.03), P(a, 0.07, z - h / 3 + k * h / 3), M['madeira_esc'], bevel=0)
        if floreira:
            self.box(S(w + 0.1, 0.18, 0.14), P(x, 0.16, z - h / 2 - 0.22), M['madeira'], bevel=0.02)
            for k in range(4):
                cor = (M['luz_r'], M['folha2'], M['vermelho'], M['folha'])[k % 4]
                self.box(S(0.09, 0.09, 0.09), P(x - w / 2 + 0.1 + k * (w - 0.2) / 3, 0.18, z - h / 2 - 0.1), cor, bevel=0)
        return self

    def porta(self, M, x, y, w=0.7, h=1.2, cor=None, guirlanda=True, degrau=True, lado=-1):
        cor = cor or M['vermelho']
        self.box((w + 0.2, 0.12, h + 0.12), (x, y + lado * 0.02, h / 2 + 0.06), M['madeira_esc'], bevel=0.02)
        self.box((w, 0.12, h), (x, y + lado * 0.06, h / 2), cor, bevel=0.02)
        for k, zz in enumerate((h * 0.3, h * 0.68)):
            self.box((w * 0.7, 0.13, h * 0.26), (x, y + lado * 0.08, zz), M['vinho'] if cor is M['vermelho'] else M['madeira_esc'], bevel=0)
        self.ball(0.045, (x + w * 0.32, y + lado * 0.15, h * 0.48), M['ouro'], 1)
        if guirlanda:
            for k in range(12):
                a = k * math.pi / 6
                self.box((0.1, 0.06, 0.1), (x + math.cos(a) * 0.17, y + lado * 0.16, h * 0.72 + math.sin(a) * 0.17), M['folha'] if k % 3 else M['folha2'], rot=(0, -a, 0), bevel=0)
            self.box((0.16, 0.07, 0.07), (x, y + lado * 0.17, h * 0.72 - 0.17), M['vermelho'], bevel=0)
            for k in (0, 4, 8):
                a = k * math.pi / 6 + 0.4
                self.ball(0.03, (x + math.cos(a) * 0.17, y + lado * 0.19, h * 0.72 + math.sin(a) * 0.17), M['luz_r'], 0)
        if degrau:
            self.box((w + 0.5, 0.45, 0.12), (x, y + lado * 0.28, 0.06), M['pedra'], bevel=0.02)
            self.box((w + 0.46, 0.4, 0.04), (x, y + lado * 0.3, 0.14), M['branco'], bevel=0)
        return self

    def varal(self, M, p1, p2, n=12, flecha=0.12, folhagem=True):
        """Guirlanda com lâmpadas coloridas entre dois pontos (com caimento)."""
        p1, p2 = Vector(p1), Vector(p2); cores = (M['luz_r'], M['luz_a'], M['luz_v'], M['luz_b'])
        for k in range(n + 1):
            t = k / n; p = p1.lerp(p2, t); p.z -= math.sin(t * math.pi) * flecha
            if folhagem:
                self.box((0.13, 0.13, 0.11), p, M['folha'] if k % 2 else M['folha2'], rot=(0, 0, k * 0.7), bevel=0)
            if k % 2 == 0:
                self.ball(0.045, (p.x, p.y, p.z - 0.08), cores[(k // 2) % 4], 0)
        return self

    def pingentes(self, M, p1, p2, n=10, comp=0.28):
        p1, p2 = Vector(p1), Vector(p2)
        for k in range(n):
            p = p1.lerp(p2, (k + 0.5) / n); L = comp * (0.55 + 0.45 * ((k * 7) % 5) / 4)
            self.cyl(0.035, L, (p.x, p.y, p.z - L / 2), M['gelo'], 5, r2=0.004)
        return self

    def chamine(self, M, x, y, z0, h=1.0):
        self.box((0.5, 0.5, h), (x, y, z0 + h / 2), M['tijolo'], bevel=0.03)
        self.box((0.62, 0.62, 0.12), (x, y, z0 + h + 0.06), M['pedra'], bevel=0.02)
        self.box((0.5, 0.5, 0.08), (x, y, z0 + h + 0.16), M['branco'], bevel=0.02)
        return (x, y, z0 + h + 0.3)

    def lanterna(self, M, x, y, z, s=1.0):
        self.box((0.2 * s, 0.2 * s, 0.05 * s), (x, y, z - 0.16 * s), M['preto'], bevel=0)
        self.box((0.16 * s, 0.16 * s, 0.26 * s), (x, y, z), M['janela'], bevel=0)
        for sx in (-1, 1):
            for sy in (-1, 1):
                self.box((0.025 * s, 0.025 * s, 0.28 * s), (x + sx * 0.085 * s, y + sy * 0.085 * s, z), M['preto'], bevel=0)
        self.cyl(0.14 * s, 0.12 * s, (x, y, z + 0.19 * s), M['preto'], 4, r2=0.02, rot=(0, 0, math.pi / 4))
        return self

    def cerca(self, M, p1, p2, passo=0.55, h=0.55):
        p1, p2 = Vector(p1), Vector(p2); L = (p2 - p1).length; n = max(1, int(L / passo)); ang = math.atan2(p2.y - p1.y, p2.x - p1.x)
        for k in range(n + 1):
            p = p1.lerp(p2, k / n)
            self.box((0.1, 0.1, h), (p.x, p.y, h / 2), M['madeira'], bevel=0)
            self.box((0.12, 0.12, 0.06), (p.x, p.y, h + 0.03), M['branco'], bevel=0)
        mid = p1.lerp(p2, 0.5)
        for zz in (h * 0.4, h * 0.8):
            self.box((L, 0.06, 0.08), (mid.x, mid.y, zz), M['madeira'], rot=(0, 0, ang), bevel=0)
        self.box((L, 0.08, 0.04), (mid.x, mid.y, h * 0.8 + 0.06), M['branco'], rot=(0, 0, ang), bevel=0)
        return self

    def presente(self, M, x, y, z, s, cor, laco):
        self.box((s, s, s * 0.85), (x, y, z + s * 0.425), cor, bevel=0.02 if s > 0.2 else 0)
        self.box((s * 1.02, s * 0.18, s * 0.87), (x, y, z + s * 0.425), laco, bevel=0)
        self.box((s * 0.18, s * 1.02, s * 0.87), (x, y, z + s * 0.425), laco, bevel=0)
        self.box((s * 0.4, s * 0.12, s * 0.14), (x, y, z + s * 0.92), laco, rot=(0, 0, 0.6), bevel=0)
        return self

    # ------------------------------------------------------------ saída
    def objeto(self, collection, origem=(0, 0, 0)):
        me = bpy.data.meshes.new(self.name + '_mesh')
        if origem != (0, 0, 0):
            bmesh.ops.translate(self.bm, vec=-Vector(origem), verts=self.bm.verts)
        self.bm.to_mesh(me); self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me); ob.location = origem; collection.objects.link(ob)
        return ob


def limpar_cena():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.images, bpy.data.actions, bpy.data.curves):
        for d in list(coll):
            if d.users == 0:
                coll.remove(d)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)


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


def parent_to(child, parent):
    child.parent = parent; child.matrix_parent_inverse = parent.matrix_world.inverted()
    return child


def mundo_noite(cor='#1B2A4A', forca=0.8):
    scene = bpy.context.scene
    world = bpy.data.worlds.get('Noite azul') or bpy.data.worlds.new('Noite azul'); scene.world = world
    try:
        world.use_nodes = True
    except AttributeError:
        pass
    bg = next((n for n in world.node_tree.nodes if n.type == 'BACKGROUND'), None)
    if bg is None:
        bg = world.node_tree.nodes.new('ShaderNodeBackground')
        wo = next((n for n in world.node_tree.nodes if n.type == 'OUTPUT_WORLD'), None) or world.node_tree.nodes.new('ShaderNodeOutputWorld')
        world.node_tree.links.new(bg.outputs[0], wo.inputs[0])
    bg.inputs['Color'].default_value = lin(cor); bg.inputs['Strength'].default_value = forca
    return world
