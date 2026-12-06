"""Anima os ícones e banners dos cargos (arte enviada pela Família Royal).

Pipeline: NumPy + OpenCV geram os quadros a partir da arte original, sem
redesenhar nada; o ffmpeg codifica os loops.
  - brilho metálico: uma faixa de luz passa só pelas áreas douradas;
  - faíscas: estrelas de 4 pontas piscam nos pontos dourados mais claros;
  - brilho pulsante (bloom) nas luzes e gemas de cada arte;
  - poeira luminosa subindo, na cor do cargo.
O loop é perfeito (o quadro final emenda no primeiro).

Saída (assets/royal-world/cosmeticos/):
  banners/<id>.webm (VP9) + banners/<id>.mp4 (H.264) + banners/<id>.webp (pôster)
  icones/<id>.webp (animado, com transparência) + icones/<id>-estatico.webp
Uso: python ferramentas/animar_cosmeticos.py <pasta-da-arte> [--previa]
"""
from __future__ import annotations

import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / 'assets' / 'royal-world' / 'cosmeticos'
FPS, SEG = 24, 4.0                       # loop de 4 s
N = int(FPS * SEG)
BANNER_W, ICON_W = 1200, 192
ICON_ANIM = 128                          # ícone animado: 2× o maior uso no site (64 px)

# arquivo enviado → (id no site, cor da poeira RGB, “luzes” que pulsam)
ARTE = {
    'booster': ('booster', (255, 90, 220), 'magenta'),
    'corregedoria': ('cgex', (255, 214, 120), 'ouro'),
    'influenciador': ('influenciador', (140, 255, 170), 'luz'),
    'poder_judiciario': ('judiciario', (255, 120, 110), 'rubi'),
}


def rgb_float(img: Image.Image) -> tuple[np.ndarray, np.ndarray | None]:
    a = np.asarray(img.convert('RGBA')).astype(np.float32) / 255.0
    return a[..., :3], (a[..., 3] if img.mode == 'RGBA' else None)


def mascaras(rgb: np.ndarray, tipo: str):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / (mx + 1e-4)
    # dourado: matiz entre 22° e 58°, saturado e claro (HSV do OpenCV: H em graus/2)
    hsv = cv2.cvtColor((np.clip(rgb, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
    hue, s_, v_ = hsv[..., 0] * 2, hsv[..., 1] / 255, hsv[..., 2] / 255
    ouro = np.clip(1 - np.abs(hue - 40) / 20, 0, 1) * np.clip((s_ - 0.22) * 4, 0, 1) * np.clip((v_ - 0.42) * 3, 0, 1)
    if tipo == 'magenta':
        luz = np.clip((r - g - 0.25) * 3, 0, 1) * np.clip((b - g - 0.15) * 3, 0, 1) * np.clip((lum - 0.15) * 3, 0, 1)
    elif tipo == 'rubi':
        luz = np.clip((r - g - 0.35) * 3, 0, 1) * np.clip((lum - 0.18) * 4, 0, 1) * np.clip((r - b - 0.3) * 3, 0, 1)
    elif tipo == 'luz':
        luz = np.clip((lum - 0.72) * 5, 0, 1) + np.clip((g - r - 0.05) * 3, 0, 1) * np.clip((lum - 0.25) * 3, 0, 1) * 0.7
    else:
        luz = np.clip((lum - 0.7) * 4, 0, 1)
    k = max(3, int(min(rgb.shape[:2]) / 160) | 1)
    return cv2.GaussianBlur(ouro, (k, k), 0), np.clip(luz, 0, 1), lum


def pontos_brilho(ouro: np.ndarray, lum: np.ndarray, n: int, rng, alpha=None) -> list[tuple[int, int]]:
    score = ouro * lum
    if alpha is not None:
        score *= alpha > 0.9
    dil = cv2.dilate(score, np.ones((15, 15), np.uint8))
    ys, xs = np.where((score >= dil) & (score > np.percentile(score[score > 0], 85) if (score > 0).any() else score > 1))
    if len(xs) == 0:
        return []
    idx = rng.choice(len(xs), size=min(n, len(xs)), replace=False)
    return [(int(xs[i]), int(ys[i])) for i in idx]


def estrela(tam: int) -> np.ndarray:
    """Faísca de 4 pontas (cruz suave + núcleo)."""
    c = tam // 2; y, x = np.mgrid[-c:c + 1, -c:c + 1].astype(np.float32) / c
    braco = np.exp(-(np.abs(x) * 9) ** 1.2) * np.exp(-np.abs(y) * 2.2) + np.exp(-(np.abs(y) * 9) ** 1.2) * np.exp(-np.abs(x) * 2.2)
    nucleo = np.exp(-(x * x + y * y) * 30)
    return np.clip(braco * 0.9 + nucleo, 0, 1)


def quadros(rgb: np.ndarray, alpha, tipo: str, poeira_cor, seed: int, icone=False):
    h, w = rgb.shape[:2]
    rng = np.random.default_rng(seed)
    ouro, luz, lum = mascaras(rgb, tipo)
    if alpha is not None:
        ouro *= alpha; luz *= alpha
    escala = w / 1200 if not icone else w / 160
    bloom_k = int(41 * escala) | 1
    bloom_base = cv2.GaussianBlur(rgb * luz[..., None], (bloom_k, bloom_k), 0)
    pts = pontos_brilho(ouro, lum, 7 if icone else 16, rng, alpha)
    fases = rng.random(len(pts))
    tam = int((34 if icone else 46) * max(escala, 0.6)) | 1
    spr = estrela(tam)
    # poeira (só banners): partículas que sobem em loop
    npart = 0 if icone else 70
    px, py0, pv, pr, pf = rng.random(npart) * w, rng.random(npart) * h, 0.4 + rng.random(npart) * 0.9, 1 + rng.random(npart) * 2.2 * escala, rng.random(npart)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    diag = (xx / w) * (1 if icone else 0.75) + (yy / h) * (0.55 if not icone else 1.0)
    poeira_cor = np.array(poeira_cor, np.float32) / 255
    for f in range(N):
        t = f / N
        out = rgb.copy()
        # 1) faixa de brilho metálico (passa em ~1,6 s e espera; loop contínuo)
        pos = -0.35 + (t / 0.42) * (diag.max() + 0.7) if t < 0.42 else 99
        faixa = np.exp(-((diag - pos) / (0.07 if icone else 0.055)) ** 2)
        out += (faixa * ouro)[..., None] * np.array([1.0, 0.93, 0.72], np.float32) * 1.15
        # 2) bloom pulsante nas luzes/gemas
        pulso = 0.55 + 0.45 * math.sin(2 * math.pi * t) ** 2
        out += bloom_base * (0.9 * pulso) + (rgb * luz[..., None]) * (0.25 * pulso)
        # 3) faíscas
        for (x, y), ph in zip(pts, fases):
            v = max(0.0, math.sin(2 * math.pi * (t * 2 + ph))) ** 6
            if v < 0.02:
                continue
            s = spr * v; c = tam // 2
            x0, y0, x1, y1 = max(0, x - c), max(0, y - c), min(w, x + c + 1), min(h, y + c + 1)
            out[y0:y1, x0:x1] += s[y0 - (y - c):y1 - (y - c), x0 - (x - c):x1 - (x - c), None] * np.array([1, 0.96, 0.85], np.float32)
        # 4) poeira subindo
        if npart:
            pl = np.zeros((h, w), np.float32)
            for i in range(npart):
                y = (py0[i] - t * h * pv[i]) % h
                x = px[i] + math.sin(2 * math.pi * (t + pf[i])) * 6 * escala
                a = 0.35 + 0.65 * math.sin(math.pi * ((t + pf[i]) % 1)) ** 2
                cv2.circle(pl, (int(x * 4), int(y * 4)), int(pr[i] * 4), a, -1, cv2.LINE_AA, shift=2)
            pl = cv2.GaussianBlur(pl, (0, 0), 1.2 * escala + 0.4)
            out += pl[..., None] * poeira_cor * 0.8
        out = np.clip(out, 0, 1)
        if alpha is not None:
            yield np.dstack([out, alpha])
        else:
            yield out


def salvar_frames(gen, pasta: Path) -> int:
    n = 0
    for i, fr in enumerate(gen):
        im = (fr * 255 + 0.5).astype(np.uint8)
        Image.fromarray(im, 'RGBA' if im.shape[2] == 4 else 'RGB').save(pasta / f'{i:04d}.png', compress_level=1)
        n += 1
    return n


def ff(*args):
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *args], check=True)


def banner(src: Path, sid: str, poeira, tipo, seed):
    img = Image.open(src).convert('RGB')
    h = round(img.height * BANNER_W / img.width) // 2 * 2
    img = img.resize((BANNER_W, h), Image.LANCZOS)
    rgb, _ = rgb_float(img)
    (OUT / 'banners').mkdir(parents=True, exist_ok=True)
    img.save(OUT / 'banners' / f'{sid}.webp', 'WEBP', quality=86, method=6)
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); salvar_frames(quadros(rgb, None, tipo, poeira, seed), d)
        ff('-framerate', str(FPS), '-i', str(d / '%04d.png'), '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '36', '-row-mt', '1',
           '-deadline', 'good', '-cpu-used', '2', '-pix_fmt', 'yuv420p', '-an', str(OUT / 'banners' / f'{sid}.webm'))
        ff('-framerate', str(FPS), '-i', str(d / '%04d.png'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '25', '-pix_fmt', 'yuv420p',
           '-movflags', '+faststart', '-an', str(OUT / 'banners' / f'{sid}.mp4'))
        if '--previa' in sys.argv:
            shutil.copy(d / '0010.png', BASE / 'docs' / 'royal-world' / 'previews' / f'_tmp_{sid}.png')


def icone(src: Path, sid: str, poeira, tipo, seed):
    img = Image.open(src).convert('RGBA')
    img = img.crop(img.getbbox()); side = max(img.size)
    sq = Image.new('RGBA', (side, side)); sq.paste(img, ((side - img.width) // 2, (side - img.height) // 2))
    sq = sq.resize((ICON_W, ICON_W), Image.LANCZOS)
    (OUT / 'icones').mkdir(parents=True, exist_ok=True)
    sq.save(OUT / 'icones' / f'{sid}-estatico.webp', 'WEBP', quality=90, method=6)
    sq.resize((128, 128), Image.LANCZOS).save(OUT / f'{sid}.png', optimize=True)  # PNG usado pelo título/editor
    rgb, alpha = rgb_float(sq.resize((ICON_ANIM, ICON_ANIM), Image.LANCZOS))
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); salvar_frames(quadros(rgb, alpha, tipo, poeira, seed, icone=True), d)
        # 12 fps no ícone animado: metade do peso e o mesmo loop de 4 s
        ff('-framerate', str(FPS), '-i', str(d / '%04d.png'), '-vf', 'fps=12', '-c:v', 'libwebp_anim', '-lossless', '0', '-q:v', '78',
           '-compression_level', '6', '-loop', '0', '-pix_fmt', 'yuva420p', str(OUT / 'icones' / f'{sid}.webp'))


def main():
    pasta = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else BASE / 'ferramentas' / 'arte-cargos'
    for i, (nome, (sid, poeira, tipo)) in enumerate(ARTE.items()):
        b, ic = pasta / f'{nome}_banner.png', pasta / f'{nome}_icon.png'
        if not b.exists():
            b, ic = pasta / f'{nome}_banner.webp', pasta / f'{nome}_icon.webp'
        banner(b, sid, poeira, tipo, 100 + i)
        icone(ic, sid, poeira, tipo, 200 + i)
        print('ok', sid)


if __name__ == '__main__':
    main()
