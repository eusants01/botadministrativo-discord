"""Mapa 2D da vila (Mundo Royal) — gera o SVG embutido em royal_site.html.

É também o fallback oficial do futuro modo 3D. Cada construção é um botão
acessível (role=button, tabindex=0) com data-go = área de destino.
Uso: python ferramentas/royal_mapa_vila.py   (reescreve o bloco entre marcadores)
"""
from __future__ import annotations

import html
import random
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PAGE = BASE / 'royal_site.html'
START, END = '<!-- rw:mapa:inicio -->', '<!-- rw:mapa:fim -->'

PLACES = [
    # (tipo, x, y, escala, área, nome do lugar, descrição)
    ('mansao', 500, 195, 1.15, 'inicio', 'Mansão Royal', 'A casa onde Bruna recebe a Família. Ponto de partida de toda visita.'),
    ('correio', 165, 205, 1.0, 'cartoes', 'Agência do Correio', 'Escreva cartinhas e envie para quem você gosta, no canal ou na DM.'),
    ('camara', 835, 205, 1.0, 'lucky', 'Câmara dos Tesouros', 'Conquistas recentes das Lucky Blocks abertas no Discord.'),
    ('conselho', 265, 362, 1.0, 'equipe', 'Salão do Conselho', 'Quem cuida da organização da Família e de cada cargo.'),
    ('casas', 735, 362, 1.0, 'membros', 'Casas da Família', 'Equipe, membros oficiais e contribuidores, direto do Discord.'),
    ('estudio', 140, 515, 1.0, 'royal-tv', 'Estúdio Royal TV', 'Vídeos, recaps e bastidores da temporada.'),
    ('praca', 500, 515, 1.05, 'eventos', 'Praça Central', 'Eventos publicados pela equipe, com confirmação de presença.'),
    ('museu', 860, 515, 1.0, 'galeria', 'Museu Royal', 'Banners e ilustrações oficiais da temporada.'),
]

WALL, WALL2, ROOF, SNOW, WOOD = '#e9dcc6', '#cbbba2', '#831F35', '#FFF3DF', '#5a3622'


def windows(coords):
    return ''.join(f'<rect class="rw-win" x="{x}" y="{y}" width="{w}" height="{h}" rx="2"/>' for x, y, w, h in coords)


def building(kind: str) -> str:
    """Silhuetas próprias, desenhadas para o mapa (origem no centro da base)."""
    if kind == 'mansao':
        return (f'<rect x="-120" y="-70" width="240" height="70" fill="{WALL}"/>'
                f'<rect x="-48" y="-118" width="96" height="118" fill="{WALL2}"/>'
                f'<path d="M-132 -68 -96 -104h192l36 36z" fill="{ROOF}"/><path d="M-60 -116 0 -160l60 44z" fill="{ROOF}"/>'
                f'<path d="M-132 -68 -96 -104h192l36 36" fill="none" stroke="{SNOW}" stroke-width="5" stroke-linejoin="round"/>'
                f'<path d="M-60 -116 0 -160l60 44" fill="none" stroke="{SNOW}" stroke-width="5" stroke-linejoin="round"/>'
                f'<rect x="-16" y="-40" width="32" height="40" rx="14" fill="{WOOD}"/>'
                + windows([(-104, -52, 16, 20), (-76, -52, 16, 20), (60, -52, 16, 20), (88, -52, 16, 20), (-30, -96, 14, 20), (16, -96, 14, 20)])
                + '<circle cx="0" cy="-130" r="9" fill="#214D3B" stroke="#DDB66C" stroke-width="2"/>')
    if kind == 'correio':
        return (f'<rect x="-52" y="-58" width="104" height="58" fill="{WALL}"/><path d="M-62 -56 0 -96l62 40z" fill="#214D3B"/>'
                f'<path d="M-62 -56 0 -96l62 40" fill="none" stroke="{SNOW}" stroke-width="5" stroke-linejoin="round"/>'
                f'<rect x="-14" y="-34" width="28" height="34" fill="{WOOD}"/>'
                + windows([(-42, -42, 18, 16), (24, -42, 18, 16)])
                + '<rect x="-17" y="-82" width="34" height="20" rx="3" fill="#FFF3DF"/><path d="m-17 -82 17 11 17-11" fill="none" stroke="#831F35" stroke-width="2"/>')
    if kind == 'camara':
        return (f'<rect x="-56" y="-56" width="112" height="56" fill="{WALL2}"/><path d="M-56 -56a56 44 0 0 1 112 0z" fill="#DDB66C"/>'
                f'<path d="M-56 -56a56 44 0 0 1 112 0" fill="none" stroke="{SNOW}" stroke-width="5"/>'
                f'<rect x="-18" y="-40" width="36" height="40" rx="18" fill="#3a2a12"/><circle cx="0" cy="-22" r="5" fill="#DDB66C"/>'
                + windows([(-44, -40, 14, 18), (30, -40, 14, 18)])
                + '<path d="M0 -112v12" stroke="#DDB66C" stroke-width="3"/><path d="m0 -120 4 8h-8z" fill="#DDB66C"/>')
    if kind == 'conselho':
        return (f'<rect x="-60" y="-54" width="120" height="54" fill="{WALL}"/><rect x="-18" y="-112" width="36" height="60" fill="{WALL2}"/>'
                f'<path d="M-24 -110 0 -140l24 30z" fill="{ROOF}"/><path d="M-68 -52h136l-12 -18h-112z" fill="{ROOF}"/>'
                f'<path d="M-68 -52h136" stroke="{SNOW}" stroke-width="4"/><path d="M-24 -110 0 -140l24 30" fill="none" stroke="{SNOW}" stroke-width="4"/>'
                f'<circle cx="0" cy="-88" r="8" fill="#FFF3DF" stroke="#831F35" stroke-width="2"/>'
                + windows([(-48, -40, 14, 22), (-26, -40, 14, 22), (12, -40, 14, 22), (34, -40, 14, 22)]))
    if kind == 'casas':
        out = ''
        for dx, h, roof in ((-48, 44, ROOF), (0, 56, '#214D3B'), (48, 44, '#2c4a6e')):
            out += (f'<rect x="{dx - 22}" y="{-h}" width="44" height="{h}" fill="{WALL}"/>'
                    f'<path d="M{dx - 28} {-h + 2} {dx} {-h - 26}l28 28z" fill="{roof}"/>'
                    f'<path d="M{dx - 28} {-h + 2} {dx} {-h - 26}l28 28" fill="none" stroke="{SNOW}" stroke-width="4" stroke-linejoin="round"/>'
                    f'<rect x="{dx - 7}" y="-20" width="14" height="20" fill="{WOOD}"/>'
                    + windows([(dx - 6, -h + 10, 12, 12)]))
        return out
    if kind == 'estudio':
        return (f'<rect x="-56" y="-60" width="112" height="60" fill="{WALL2}"/><rect x="-62" y="-66" width="124" height="10" fill="#2c4a6e"/>'
                f'<rect x="-62" y="-70" width="124" height="6" rx="3" fill="{SNOW}"/>'
                f'<path d="M22 -70v-26m0 0-12-12m12 12 12-12" stroke="#DDB66C" stroke-width="3" fill="none" stroke-linecap="round"/>'
                f'<rect x="-40" y="-48" width="52" height="30" rx="4" fill="#0C111C" stroke="#DDB66C" stroke-width="2"/><path d="m-20 -40v14l12-7z" fill="#DDB66C"/>'
                f'<rect x="22" y="-36" width="24" height="36" fill="{WOOD}"/>')
    if kind == 'praca':
        return ('<ellipse cx="0" cy="-4" rx="96" ry="18" fill="#dfe7ef"/>'
                f'<path d="M-50 -10v-44M50 -10v-44M-18 -10v-44M18 -10v-44" stroke="{WALL2}" stroke-width="7"/>'
                f'<path d="M-66 -52 0 -92l66 40z" fill="{ROOF}"/><path d="M-66 -52 0 -92l66 40" fill="none" stroke="{SNOW}" stroke-width="5" stroke-linejoin="round"/>'
                '<path d="M-60 -50q15 10 30 0t30 0 30 0 30 0" fill="none" stroke="#DDB66C" stroke-width="2"/>'
                '<circle cx="-30" cy="-44" r="3" fill="#ff6b6b"/><circle cx="0" cy="-44" r="3" fill="#ffd88a"/><circle cx="30" cy="-44" r="3" fill="#7cf2cf"/>')
    if kind == 'museu':
        cols = ''.join(f'<rect x="{x}" y="-58" width="10" height="50" fill="{WALL}"/>' for x in (-50, -28, -6, 16, 38))
        return (f'<rect x="-62" y="-10" width="124" height="10" fill="{WALL2}"/>{cols}'
                f'<rect x="-64" y="-66" width="128" height="10" fill="{WALL2}"/><path d="M-68 -64 0 -100l68 36z" fill="{WALL}"/>'
                f'<path d="M-68 -64 0 -100l68 36" fill="none" stroke="{SNOW}" stroke-width="5" stroke-linejoin="round"/>'
                '<circle cx="0" cy="-76" r="7" fill="#DDB66C"/>')
    raise ValueError(kind)


def place(kind, x, y, s, area, name, desc) -> str:
    label = html.escape(name)
    w = max(120, len(name) * 9 + 26)
    return (f'<g class="rw-b" role="button" tabindex="0" aria-pressed="false" aria-label="{label}: {html.escape(desc)}" '
            f'data-go="{area}" data-place="{label}" data-desc="{html.escape(desc)}" transform="translate({x} {y})">'
            f'<ellipse class="rw-b__glow" cx="0" cy="-40" rx="{110 * s:.0f}" ry="{78 * s:.0f}" fill="url(#rw-glow)"/>'
            f'<ellipse cx="0" cy="2" rx="{80 * s:.0f}" ry="10" fill="#000" opacity=".22"/>'
            f'<g transform="scale({s})">{building(kind)}</g>'
            f'<rect class="rw-b__plate" x="{-w / 2:.0f}" y="12" width="{w}" height="28" rx="14" fill="#0C111C" stroke="#DDB66C" stroke-width="1.5"/>'
            f'<text class="rw-b__label" x="0" y="31" text-anchor="middle">{label}</text></g>')


def tree(x, y):
    desc = 'Pendure seu enfeite na árvore comunitária da Família.'
    return (f'<g class="rw-b" role="button" tabindex="0" aria-pressed="false" aria-label="Árvore central: {desc}" '
            f'data-go="arvore" data-place="Árvore central" data-desc="{desc}" transform="translate({x} {y})">'
            '<ellipse class="rw-b__glow" cx="0" cy="-60" rx="90" ry="90" fill="url(#rw-glow)"/>'
            '<path d="M0 -120 34 -70h-16l28 40h-18l30 40h-116l30-40h-18l28-40h-16z" fill="#214D3B"/>'
            '<path d="M-26 -70h52M-40 -30h80" stroke="#FFF3DF" stroke-width="3" opacity=".6"/>'
            '<rect x="-7" y="10" width="14" height="16" fill="#5a3622"/>'
            '<path d="m0 -138 5 10 11 1.6-8 7.7 1.9 11L0 -113l-9.9 5.3 1.9-11-8-7.7 11-1.6z" fill="#DDB66C"/>'
            + ''.join(f'<circle class="rw-win" cx="{cx}" cy="{cy}" r="4"/>' for cx, cy in ((-14, -78), (12, -58), (-22, -40), (20, -22), (-6, -12), (30, -6)))
            + '</g>')


def svg() -> str:
    rnd = random.Random(26)
    stars = ''.join(f'<circle cx="{rnd.randint(0, 1000)}" cy="{rnd.randint(0, 150)}" r="{rnd.choice((0.8, 1, 1.3))}" fill="#fff" opacity="{rnd.uniform(.3, .9):.2f}"/>' for _ in range(70))
    flakes = ''.join(f'<circle cx="{rnd.randint(0, 1000)}" cy="{rnd.randint(180, 600)}" r="{rnd.choice((1.2, 1.6, 2))}" fill="#fff" opacity="{rnd.uniform(.25, .6):.2f}"/>' for _ in range(40))
    return (
        '<svg viewBox="0 0 1000 600" role="group" aria-labelledby="rw-map-title" focusable="false">'
        '<title id="rw-map-title">Mapa ilustrado da vila de inverno Royal</title>'
        '<defs><linearGradient id="rw-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0C111C"/><stop offset="1" stop-color="#1d2c44"/></linearGradient>'
        '<radialGradient id="rw-glow"><stop offset="0" stop-color="#ffd88a" stop-opacity=".45"/><stop offset="1" stop-color="#ffd88a" stop-opacity="0"/></radialGradient></defs>'
        f'<rect width="1000" height="600" fill="url(#rw-sky)"/>{stars}'
        '<circle cx="880" cy="70" r="30" fill="#FFF3DF" opacity=".9"/><circle cx="868" cy="62" r="30" fill="#0f1726"/>'
        '<path d="M0 220 120 150l110 60 140-90 150 90 120-70 160 80 200-90v470H0z" fill="#8CA8C4" opacity=".22"/>'
        '<path d="M0 250c160-40 300-50 500-40s340 10 500-20v410H0z" fill="#e6eef5"/>'
        '<path d="M0 330c200-30 330-10 500-10s300-20 500 10v270H0z" fill="#f4f7fa"/>'
        '<path d="M165 230C260 300 400 300 500 300s240 0 335-70M500 190v330M265 380c100 60 160 80 235 140M735 380c-100 60-160 80-235 140M140 535c120-30 240-20 360-20s240-10 360 20" '
        'fill="none" stroke="#c8d5e2" stroke-width="16" stroke-linecap="round" opacity=".9"/>'
        + tree(500, 385) + ''.join(place(*p) for p in PLACES) + flakes + '</svg>'
    )


def main():
    page = PAGE.read_text(encoding='utf-8')
    a, b = page.index(START) + len(START), page.index(END)
    PAGE.write_text(page[:a] + svg() + page[b:], encoding='utf-8')
    print('Mapa da vila atualizado em', PAGE.name)


if __name__ == '__main__':
    main()
