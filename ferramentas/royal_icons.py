"""Ícones ROYAL CHRISTMAS WORLD — fonte única.

Gera:
  * assets/royal-world/icons/<nome>.svg  (arquivos avulsos, cores fixas)
  * assets/royal-world/icons/sprite.svg  (símbolos com currentColor + --ic-accent)

Grade 24×24, traço 1.6 com pontas arredondadas, um detalhe de destaque
(preenchido com --ic-accent) por ícone. Uso:  python ferramentas/royal_icons.py
Os PNG transparentes são exportados por ferramentas/exportar_icones_png.py.
"""
from __future__ import annotations

from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / 'assets' / 'royal-world' / 'icons'

# Cada ícone: (rótulo, traços, detalhe em destaque). Traços usam stroke,
# o detalhe usa fill. Discord usa a marca oficial apenas para levar ao servidor.
ICONS: dict[str, tuple[str, str, str]] = {
    'inicio': ('Início',
        '<path d="M3.5 11.2 12 4.2l8.5 7"/><path d="M5.5 10v9.5h13V10"/><path d="M10 19.5v-5h4v5"/><path d="M15.6 6.6V4.3h2.2v4.1"/>',
        '<circle cx="12" cy="10.6" r="1.4"/>'),
    'mundo': ('Mundo Royal',
        '<path d="M3.5 6.6 8.7 4.6l6.6 2.4 5.2-2v13.4l-5.2 2-6.6-2.4-5.2 2z"/><path d="M8.7 4.6v13.4M15.3 7v13.4"/>',
        '<path d="m12 8.2.9 1.9 2 .3-1.5 1.4.4 2L12 12.8l-1.8 1 .4-2-1.5-1.4 2-.3z"/>'),
    'familia': ('Família',
        '<circle cx="8.3" cy="10.3" r="2.6"/><circle cx="15.7" cy="10.3" r="2.6"/><path d="M3.6 19.6c.6-2.9 2.4-4.4 4.7-4.4 1.5 0 2.8.6 3.7 1.8.9-1.2 2.2-1.8 3.7-1.8 2.3 0 4.1 1.5 4.7 4.4"/>',
        '<path d="m9.6 6.2 1-2.3 1.4 1.4 1.4-1.4 1 2.3z"/>'),
    'lucky': ('Lucky Blocks',
        '<path d="M12 3.4 19.8 7.6v8.8L12 20.6l-7.8-4.2V7.6z"/><path d="M4.2 7.6 12 11.8l7.8-4.2M12 11.8v8.8"/><path d="M8.1 5.5 15.9 9.7"/>',
        '<path d="M15.3 13.2c0-.9.7-1.6 1.5-1.6s1.4.6 1.4 1.4c0 1-1.4 1.2-1.4 2.2" stroke-width="1.3" fill="none" stroke="var(--ic-accent,currentColor)"/><circle cx="16.8" cy="16.6" r=".75"/>'),
    'correio': ('Correio',
        '<rect x="3.4" y="5.8" width="17.2" height="12.4" rx="2.2"/><path d="m3.9 7 8.1 6.2L20.1 7"/>',
        '<circle cx="12" cy="13.6" r="2.3"/>'),
    'eventos': ('Eventos',
        '<path d="M4 7h16v3.1a1.9 1.9 0 0 0 0 3.8V17H4v-3.1a1.9 1.9 0 0 0 0-3.8z"/><path d="M15 7.4v1.4M15 11.3v1.4M15 15.2v1.4"/>',
        '<path d="m9.4 9 .9 1.8 2 .3-1.5 1.4.4 2-1.8-1-1.8 1 .4-2-1.5-1.4 2-.3z"/>'),
    'arvore': ('Árvore',
        '<path d="M12 4.6 16.6 10h-2.4l3.9 5H15l2.9 3.8H6.1L9 15H5.9l3.9-5H7.4z"/><path d="M12 18.8v2.4"/>',
        '<path d="m12 1.6.7 1.4 1.5.2-1.1 1 .3 1.5L12 5l-1.4.7.3-1.5-1.1-1 1.5-.2z"/>'),
    'jogos': ('Jogos',
        '<path d="M7.2 7.8h9.6a4.2 4.2 0 0 1 4.1 4.6l-.4 3.6a2.5 2.5 0 0 1-4.5 1.3l-1.4-2.1H9.4L8 17.3a2.5 2.5 0 0 1-4.5-1.3l-.4-3.6a4.2 4.2 0 0 1 4.1-4.6z"/><path d="M7.6 10.6v3.4M5.9 12.3h3.4"/>',
        '<circle cx="15.6" cy="11.4" r="1.05"/><circle cx="17.6" cy="13.4" r="1.05"/>'),
    'royal-tv': ('Royal TV',
        '<rect x="3.4" y="7.4" width="17.2" height="12" rx="2.6"/><path d="m8.6 3.4 3.4 4 3.4-4"/>',
        '<path d="M10.4 10.9v5l4.2-2.5z"/>'),
    'galeria': ('Galeria',
        '<rect x="3.4" y="4.6" width="17.2" height="14.8" rx="2"/><path d="m6.6 16.4 3.9-4.4 2.9 2.9 1.9-1.9 2.4 3.4"/>',
        '<circle cx="15.6" cy="8.9" r="1.7"/>'),
    'colecao': ('Coleção',
        '<circle cx="12" cy="14.2" r="6.4"/><path d="M10.6 5.4h2.8v2.4h-2.8zM12 5.4V3.6"/><path d="M5.8 12.9c2.1 1.3 4.1 1.3 6.2 0s4.1-1.3 6.2 0"/>',
        '<path d="m12 14.6.7 1.3 1.4.2-1 1 .2 1.4-1.3-.7-1.3.7.2-1.4-1-1 1.4-.2z"/>'),
    'quarto': ('Meu quarto',
        '<path d="M12 3.6 20.4 8v8.4L12 20.8l-8.4-4.4V8z"/><path d="M3.6 8 12 12.4 20.4 8M12 12.4v8.4"/>',
        '<path d="m6.2 12.8 3.6 1.9v2.6l-3.6-1.9zM14.4 14.3l3.4-1.8v3.1l-3.4 1.8z"/>'),
    'equipe': ('Equipe',
        '<path d="m12 3.4 7.2 2.6v5.6c0 4.5-3 7.7-7.2 9.1-4.2-1.4-7.2-4.6-7.2-9.1V6z"/>',
        '<path d="m8.4 14.2 1-3.9 2.6 2.1 2.6-2.1 1 3.9z"/>'),
    'perfil': ('Perfil',
        '<circle cx="12" cy="9.3" r="3.3"/><path d="M5.8 19.6c.9-3.1 3.3-4.8 6.2-4.8s5.3 1.7 6.2 4.8"/>',
        '<path d="m18.6 3.2.6 1.3 1.4.2-1 1 .2 1.4-1.2-.7-1.3.7.3-1.4-1-1 1.4-.2z"/>'),
    'notificacoes': ('Notificações',
        '<path d="M6.2 16.4v-5.1a5.8 5.8 0 0 1 11.6 0v5.1l1.6 2H4.6z"/><path d="M10 20.6a2.2 2.2 0 0 0 4 0"/>',
        '<circle cx="17.6" cy="5.6" r="2.2"/>'),
    'radio': ('Rádio',
        '<rect x="3.4" y="8.4" width="17.2" height="11.2" rx="2.4"/><path d="m6.6 8.4 9.6-4.6"/><circle cx="9.2" cy="14" r="2.8"/>',
        '<path d="M14.6 12.4h3.4v1.2h-3.4zM14.6 15h3.4v1.2h-3.4z"/>'),
    'configuracoes': ('Configurações',
        '<circle cx="12" cy="12" r="5.6"/><path d="M12 2.8v3.6M12 17.6v3.6M2.8 12h3.6M17.6 12h3.6M5.5 5.5l2.5 2.5M16 16l2.5 2.5M5.5 18.5 8 16M16 8l2.5-2.5"/>',
        '<circle cx="12" cy="12" r="2.3"/>'),
    'discord': ('Discord',
        '',
        '<path d="M19.3 5.3A16.6 16.6 0 0 0 15.2 4l-.5 1a15.4 15.4 0 0 0-5.4 0l-.5-1a16.6 16.6 0 0 0-4.1 1.3C2.1 9.2 1.4 13 1.7 16.8a16.7 16.7 0 0 0 5 2.5l1.1-1.7c-.6-.2-1.2-.5-1.7-.8l.4-.3a11.9 11.9 0 0 0 11 0l.4.3c-.5.3-1.1.6-1.7.8l1.1 1.7a16.6 16.6 0 0 0 5-2.5c.4-4.4-.7-8.2-3-11.5ZM8.7 14.5c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2Zm6.6 0c-1 0-1.8-.9-1.8-2s.8-2 1.8-2 1.8.9 1.8 2-.8 2-1.8 2Z"/>'),
}

STROKE = 'fill="none" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'


def symbol(name: str) -> str:
    _, lines, accent = ICONS[name]
    body = ''
    if lines:
        body += f'<g {STROKE} stroke="currentColor">{lines}</g>'
    if accent:
        fill = 'currentColor' if name == 'discord' else 'var(--ic-accent,currentColor)'
        body += f'<g fill="{fill}">{accent}</g>'
    return f'<symbol id="rw-{name}" viewBox="0 0 24 24">{body}</symbol>'


def standalone(name: str, line='#FFF3DF', gold='#DDB66C') -> str:
    label, lines, accent = ICONS[name]
    acc = accent.replace('var(--ic-accent,currentColor)', gold)
    body = ''
    if lines:
        body += f'<g {STROKE} stroke="{line}">{lines}</g>'
    if accent:
        body += f'<g fill="{line if name == "discord" else gold}">{acc}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="96" height="96" '
            f'role="img" aria-label="{label}"><title>{label}</title>{body}</svg>\n')


def sprite() -> str:
    return ('<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
            + ''.join(symbol(n) for n in ICONS) + '</svg>\n')


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name in ICONS:
        (OUT / f'{name}.svg').write_text(standalone(name), encoding='utf-8')
    (OUT / 'sprite.svg').write_text(sprite(), encoding='utf-8')
    print(f'{len(ICONS)} ícones gerados em {OUT}')


if __name__ == '__main__':
    main()
