"""Texturas próprias, sem emenda (tileable), no espírito dos materiais de jogos de
blocos: tijolo, tábuas de madeira, telha de ardósia, pedra, paralelepípedo e neve.
Geradas por código (NumPy), sem fotos nem material de terceiros.

Uso: python ferramentas/texturas_blocos.py <pasta-de-saída>
Cada textura sai em PNG 256×256 já colorida (o Blender usa direto como Base Color).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

N = 256
rng = np.random.default_rng(2026)


def hexrgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def ruido(oct=4, base=4, seed=0, ax=1.0, ay=1.0):
    """Ruído espectral periódico (sem emenda) em [0, 1]: ruído branco filtrado na FFT.
    base controla a frequência mais baixa; ax/ay esticam o veio (ex.: madeira)."""
    r = np.random.default_rng(seed)
    w = r.standard_normal((N, N)).astype(np.float32)
    fy = np.fft.fftfreq(N)[:, None] * N * ay; fx = np.fft.fftfreq(N)[None, :] * N * ax
    f = np.hypot(fx, fy); f[0, 0] = 1
    filtro = (f >= base * 0.5) / f ** (0.6 + 0.25 * oct)
    out = np.real(np.fft.ifft2(np.fft.fft2(w) * filtro)).astype(np.float32)
    return (out - out.min()) / (out.max() - out.min() + 1e-6)


def colorir(lum, c1, c2):
    a, b = hexrgb(c1), hexrgb(c2)
    return np.clip(a[None, None] * (1 - lum[..., None]) + b[None, None] * lum[..., None], 0, 1)


def salvar(arr, pasta, nome):
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)).save(pasta / f'{nome}.png', optimize=True)


def tijolo(c_esc, c_cla, junta='#D9CFC0', linhas=8, cols=4):
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    h = N / linhas; w = N / cols
    row = (y // h).astype(int); xo = (x + (row % 2) * w / 2) % N
    ly, lx = y % h, xo % w
    junta_m = ((ly < 3) | (lx < 3)).astype(np.float32)
    bid = (row * 31 + (xo // w).astype(int) * 7) % 97
    var = np.random.default_rng(1).random(97)[bid]
    n = ruido(4, 8, 3)
    lum = np.clip(0.25 + var * 0.5 + (n - 0.5) * 0.35, 0, 1)
    cor = colorir(lum, c_esc, c_cla)
    # bisel claro em cima, sombra embaixo
    cor *= (1 + 0.12 * (ly < 6) - 0.12 * (ly > h - 6))[..., None]
    return cor * (1 - junta_m[..., None]) + hexrgb(junta)[None, None] * junta_m[..., None] * (0.9 + 0.1 * n[..., None])


def tabuas(c_esc, c_cla, n_tab=6):
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    h = N / n_tab; row = (y // h).astype(int); ly = y % h
    v = ruido(4, 2, 11, ax=6.0, ay=0.6)  # veio esticado na horizontal
    var = np.random.default_rng(5).random(n_tab)[row % n_tab]
    lum = np.clip(0.3 + var * 0.35 + (v - 0.5) * 0.6, 0, 1)
    cor = colorir(lum, c_esc, c_cla)
    sulco = (ly < 2).astype(np.float32)
    # emendas de topo alternadas
    corte = ((x + (row % 3) * N / 3) % N < 2).astype(np.float32)
    m = np.clip(sulco + corte, 0, 1)
    return cor * (1 - 0.55 * m[..., None])


def telha(c_esc, c_cla, linhas=8, cols=8):
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    h = N / linhas; w = N / cols
    row = (y // h).astype(int); xo = (x + (row % 2) * w / 2) % N
    ly, lx = y % h, xo % w
    var = np.random.default_rng(9).random(997)[(row * 13 + (xo // w).astype(int) * 5) % 997]
    n = ruido(3, 8, 21)
    # cada telha: mais clara em cima, sombra forte na borda de baixo
    grad = 1 - ly / h
    lum = np.clip(0.2 + var * 0.35 + grad * 0.35 + (n - 0.5) * 0.2, 0, 1)
    cor = colorir(lum, c_esc, c_cla)
    borda = ((ly > h - 3) | (lx < 2)).astype(np.float32)
    return cor * (1 - 0.45 * borda[..., None])


def pedra(c_esc, c_cla, junta='#8E887E'):
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    rows = [0, 70, 128, 200, 256]; out = np.zeros((N, N, 3), np.float32)
    n = ruido(5, 6, 31)
    for i in range(4):
        y0, y1 = rows[i], rows[i + 1]; widths = [96, 64, 96] if i % 2 else [64, 128, 64]
        xs = np.cumsum([0] + widths)
        for j in range(len(widths)):
            var = np.random.default_rng(i * 10 + j).random()
            sl = (slice(y0, y1), slice(xs[j], xs[j + 1]))
            lum = np.clip(0.3 + var * 0.4 + (n[sl] - 0.5) * 0.5, 0, 1)
            out[sl] = colorir(lum, c_esc, c_cla)
            out[y0:y0 + 3, xs[j]:xs[j + 1]] = hexrgb(junta); out[y0:y1, xs[j]:xs[j] + 3] = hexrgb(junta)
    return out


def paralelepipedo():
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    pts = np.random.default_rng(44).random((40, 2)) * N
    d1 = np.full((N, N), 1e9, np.float32); d2 = d1.copy(); idx = np.zeros((N, N), int)
    for k, (px, py) in enumerate(pts):
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                d = np.hypot(x - px - ox, y - py - oy)
                m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); idx = np.where(m, k, idx); d1 = np.where(m, d, d1)
    borda = np.clip((d2 - d1) / 6, 0, 1)
    var = np.random.default_rng(45).random(40)[idx]
    n = ruido(3, 8, 46)
    lum = np.clip(0.35 + var * 0.35 + (n - 0.5) * 0.3, 0, 1) * borda
    return colorir(lum, '#5F6B7A', '#C9D3DE')


def neve():
    n = ruido(5, 4, 77); g = np.random.default_rng(78).random((N, N)).astype(np.float32)
    brilho = (g > 0.996).astype(np.float32)
    lum = np.clip(0.75 + (n - 0.5) * 0.35 + brilho * 0.4, 0, 1)
    return colorir(lum, '#C9D9EA', '#FFFFFF')


def main():
    pasta = Path(sys.argv[1] if len(sys.argv) > 1 else 'texturas'); pasta.mkdir(parents=True, exist_ok=True)
    salvar(tijolo('#7E1A27', '#B83446'), pasta, 'tijolo_vermelho')
    salvar(tijolo('#C8B18E', '#F2E3C6', junta='#A99A84'), pasta, 'tijolo_creme')
    salvar(tabuas('#5E3A1C', '#A66E3A'), pasta, 'madeira')
    salvar(tabuas('#3E2614', '#74482A'), pasta, 'madeira_escura')
    salvar(telha('#6E1422', '#C23246'), pasta, 'telha_vermelha')
    salvar(telha('#174D33', '#2F8F5B'), pasta, 'telha_verde')
    salvar(telha('#1E3E73', '#3E73C2'), pasta, 'telha_azul')
    salvar(telha('#3A3F4A', '#6E7685'), pasta, 'telha_ardosia')
    salvar(pedra('#8C857A', '#D8D1C4'), pasta, 'pedra')
    salvar(paralelepipedo(), pasta, 'paralelepipedo')
    salvar(neve(), pasta, 'neve')
    print('ok', sorted(p.name for p in pasta.glob('*.png')))


if __name__ == '__main__':
    main()
