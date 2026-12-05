"""Exporta os ícones SVG de assets/royal-world/icons como PNG transparente (128 px).
Requer Playwright + Chromium. Uso: python ferramentas/exportar_icones_png.py [caminho-do-chrome]"""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright

ICONS = Path(__file__).resolve().parent.parent / 'assets' / 'royal-world' / 'icons'

async def main():
    exe = sys.argv[1] if len(sys.argv) > 1 else None
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=exe) if exe else await p.chromium.launch()
        page = await b.new_page(viewport={'width': 128, 'height': 128})
        (ICONS / 'png').mkdir(exist_ok=True)
        for svg in sorted(ICONS.glob('*.svg')):
            if svg.stem == 'sprite':
                continue
            markup = svg.read_text(encoding='utf-8').replace('width="96" height="96"', 'width="128" height="128"')
            await page.set_content(f'<html><body style="margin:0;background:transparent">{markup}</body></html>')
            await page.locator('svg').screenshot(path=str(ICONS / 'png' / f'{svg.stem}.png'), omit_background=True)
        await b.close()

asyncio.run(main())
