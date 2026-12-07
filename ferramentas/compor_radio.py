"""Royal Radio — 8 faixas lofi de Natal ORIGINAIS, sintetizadas do zero (sem samples, sem melodias de terceiros).

Cada faixa tem tom, andamento, progressão, instrumento principal e textura próprios. As melodias são
compostas por regras (motivo de 2 compassos, repetição com variação, notas do acorde nos tempos fortes)
a partir de uma semente fixa: rodar de novo gera exatamente as mesmas faixas.

Direitos: composição, arranjo e gravação feitos por este script para a Família Royal. Não há trechos de
obras de terceiros. Ver assets/royal26/audio/radio/LICENCAS.md.

Uso:  python ferramentas/compor_radio.py [pasta_saida]
Saída: <pasta>/<id>.mp3 (96 kbps, estéreo) e faixas.json
Requer: numpy, scipy, ffmpeg.
"""
import json
import os
import subprocess
import sys

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 44100

FAIXAS = [
    dict(id='lareira-da-royal', titulo='Lareira da Royal', tom=5, modo='maior', bpm=72, lead='caixinha', textura='jingle', prog='I vi ii V I vi IV V', semente=11),
    dict(id='neve-na-janela', titulo='Neve na Janela', tom=2, modo='maior', bpm=66, lead='celesta', textura='leve', prog='I iii vi IV I V vi V', semente=23),
    dict(id='cartinhas-a-meia-noite', titulo='Cartinhas à Meia-Noite', tom=9, modo='menor', bpm=76, lead='flauta', textura='padrao', prog='i VI III VII i iv VII III', semente=37),
    dict(id='cafe-com-canela', titulo='Café com Canela', tom=10, modo='maior', bpm=84, lead='rhodes', textura='swing', prog='ii V I vi ii V I I', semente=41),
    dict(id='inverno-imperial', titulo='Inverno Imperial', tom=4, modo='menor', bpm=68, lead='cordas', textura='pad', prog='i iv VI V i VI iv V', semente=53),
    dict(id='aurora-da-familia', titulo='Aurora da Família', tom=7, modo='maior', bpm=78, lead='flauta', textura='jingle', prog='I V vi iii IV I IV V', semente=67),
    dict(id='estrelas-sobre-a-mansao', titulo='Estrelas sobre a Mansão', tom=3, modo='maior', bpm=64, lead='celesta', textura='ambiente', prog='I IV vi IV I IV ii V', semente=79),
    dict(id='ultima-noite-de-dezembro', titulo='Última Noite de Dezembro', tom=0, modo='maior', bpm=74, lead='caixinha', textura='padrao', prog='I vi IV V iii vi ii V', semente=97),
]

MAIOR = [0, 2, 4, 5, 7, 9, 11]
MENOR = [0, 2, 3, 5, 7, 8, 10]
GRAUS = {'i': 0, 'ii': 1, 'iii': 2, 'iv': 3, 'v': 4, 'vi': 5, 'vii': 6}


def mf(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def lp(x, fc, o=2):
    return sosfilt(butter(o, fc, 'low', fs=SR, output='sos'), x)


def hp(x, fc, o=2):
    return sosfilt(butter(o, fc, 'high', fs=SR, output='sos'), x)


def bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)


def compor(cfg):
    rng = np.random.default_rng(cfg['semente'])
    escala = MAIOR if cfg['modo'] == 'maior' else MENOR
    BEAT = 60 / cfg['bpm']; BAR = 4 * BEAT
    prog = cfg['prog'].split()
    # forma: intro(4) A(8) A'(8) B(8) A''(8) outro(4)  -> 40 compassos
    forma = ['intro'] * 4 + ['A'] * 8 + ['A2'] * 8 + ['B'] * 8 + ['A3'] * 8 + ['outro'] * 4
    BARS = len(forma)
    TOTAL = BARS * BAR + 6
    N = int(TOTAL * SR)
    dry = np.zeros((2, N)); wet = np.zeros((2, N)); duck = np.zeros(N)
    raiz = 48 + cfg['tom']  # Dó3 + tom

    def put(sig, t0, pan=0.0, gain=1.0, send=0.0):
        i = int(max(0, t0) * SR); j = min(N, i + len(sig))
        if j <= i:
            return
        s = sig[:j - i] * gain; a = (pan + 1) * np.pi / 4; l, r = np.cos(a), np.sin(a)
        dry[0, i:j] += s * l; dry[1, i:j] += s * r
        if send:
            wet[0, i:j] += s * l * send; wet[1, i:j] += s * r * send

    # ---------------------------------------------------------- instrumentos
    def rhodes(m, dur, vel=0.6, det=0.0, brilho=1.0):
        f = mf(m) * 2 ** (det / 1200); L = dur + 1.2; t = np.arange(int(L * SR)) / SR
        I = (1.4 * brilho) * np.exp(-t * 4.5) * vel + 0.2
        y = np.sin(2 * np.pi * f * t + I * np.sin(2 * np.pi * f * t))
        y += 0.1 * vel * np.sin(2 * np.pi * f * 7.02 * t) * np.exp(-t * 14)
        env = (1 - np.exp(-t / 0.004)) * np.exp(-t * 0.85) * np.where(t > dur, np.exp(-(t - dur) / 0.18), 1.0)
        return y * env * (1 + 0.05 * np.sin(2 * np.pi * 4.2 * t)) * vel

    def caixinha(m, dur, vel=0.6):
        f = mf(m); t = np.arange(int(2.6 * SR)) / SR
        y = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t * 6) + 0.18 * np.sin(2 * np.pi * f * 5.43 * t) * np.exp(-t * 11)
        return y * (1 - np.exp(-t / 0.002)) * np.exp(-t * 1.6) * vel

    def celesta(m, dur, vel=0.6):
        f = mf(m); t = np.arange(int(2.2 * SR)) / SR
        y = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 9) + 0.2 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 3)
        return y * (1 - np.exp(-t / 0.003)) * np.exp(-t * 2.2) * vel

    def flauta(m, dur, vel=0.5):
        f = mf(m); L = dur + 0.35; t = np.arange(int(L * SR)) / SR
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.25) / 0.4, 0, 1)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        y = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph) + lp(rng.standard_normal(len(t)), 2500) * 0.05
        env = np.clip(t / 0.07, 0, 1) * np.where(t > dur, np.exp(-(t - dur) / 0.12), 1.0)
        return y * env * vel

    def cordas(m, dur, vel=0.45):
        f = mf(m); L = dur + 0.6; t = np.arange(int(L * SR)) / SR; y = np.zeros(len(t))
        for d in (-7, 0, 6):
            ph = 2 * np.pi * f * 2 ** (d / 1200) * t + rng.uniform(0, 6)
            y += 2 * (ph / (2 * np.pi) % 1) - 1
        y = lp(y / 3, 1800 + 600 * vel)
        env = np.clip(t / 0.25, 0, 1) * np.where(t > dur, np.exp(-(t - dur) / 0.35), 1.0)
        return y * env * vel

    def pad(m, dur, vel=0.3):
        return cordas(m, dur, vel) * 0.8

    def baixo(m, dur, vel=0.8):
        f = mf(m); L = dur + 0.15; t = np.arange(int(L * SR)) / SR
        y = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t) * np.exp(-t * 3)
        env = np.clip(t / 0.012, 0, 1) * np.exp(-t * 0.9) * np.where(t > dur, np.exp(-(t - dur) / 0.05), 1.0)
        return np.tanh(1.6 * y * env) * vel

    def bumbo(vel=1.0):
        t = np.arange(int(0.45 * SR)) / SR; f = 46 + 70 * np.exp(-t * 28)
        return lp(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5), 2500) * vel

    def caixa(vel=0.6):
        t = np.arange(int(0.35 * SR)) / SR
        return lp(bp(rng.standard_normal(len(t)), 900, 5500) * np.exp(-t * 16) * 0.7 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 28) * 0.6, 4200) * vel

    def chimbal(vel=0.3, aberto=False):
        t = np.arange(int((0.25 if aberto else 0.07) * SR)) / SR
        return lp(hp(rng.standard_normal(len(t)), 7000) * np.exp(-t * (14 if aberto else 70)), 11000) * vel

    def guizo(vel=0.25):
        t = np.arange(int(0.22 * SR)) / SR; y = np.zeros(len(t))
        for _ in range(5):
            off = int(rng.uniform(0, 0.025) * SR); fb = rng.uniform(2600, 4200); tt = t[:len(t) - off]
            y[off:] += sum(np.sin(2 * np.pi * fb * k * tt) / k for k in (1, 1.49, 2.31, 3.17)) * np.exp(-tt * rng.uniform(22, 34))
        return y * vel / 3

    LEAD = {'caixinha': (caixinha, 12, 0.5), 'celesta': (celesta, 12, 0.45), 'flauta': (flauta, 12, 0.5), 'rhodes': (rhodes, 12, 0.5), 'cordas': (cordas, 12, 0.5)}

    # ---------------------------------------------------------- harmonia
    def acorde(simbolo):
        g = GRAUS[simbolo.lower()]
        notas = [escala[(g + k) % 7] + 12 * ((g + k) // 7) for k in (0, 2, 4, 6, 8)]  # 1 3 5 7 9
        return g, [raiz + n for n in notas]

    def voicing(ns):
        v = sorted(n for n in (ns[1], ns[2], ns[3], ns[4]))
        out = []
        for n in v:
            while n < 55:
                n += 12
            while n > 70:
                n -= 12
            out.append(n)
        return sorted(set(out))

    swing = 0.16 if cfg['textura'] == 'swing' else 0.11

    def T(bar, beat):
        b = beat + (swing if abs(beat % 1 - 0.5) < 1e-6 else 0)
        return bar * BAR + b * BEAT

    # ---------------------------------------------------------- melodia (motivos)
    RITMOS = [[(0, 1), (1, 1), (2, 2)], [(0, 1.5), (1.5, .5), (2, 1), (3, 1)], [(0, .5), (.5, .5), (1, 1), (2, 2)],
              [(0, 2), (2, 1), (3, 1)], [(0, 1), (1, .5), (1.5, .5), (2, 2)], [(0, 3), (3, 1)], [(.5, .5), (1, 1), (2, 1.5), (3.5, .5)]]

    def grau_para_nota(gr):
        return raiz + 12 + escala[gr % 7] + 12 * (gr // 7)

    def motivo(n_bars, inicio_grau):
        frases = []; gr = inicio_grau
        for b in range(n_bars):
            rit = RITMOS[rng.integers(len(RITMOS))]; notas = []
            for pos, d in rit:
                passo = rng.choice([-2, -1, -1, 0, 1, 1, 2, 3, -3], p=[.08, .2, .1, .08, .2, .12, .1, .06, .06])
                gr = int(np.clip(gr + passo, 0, 11)); notas.append([pos, d, gr])
            frases.append(notas)
        return frases

    def ajustar(frase, idx_bar):
        """Notas longas e tempos fortes caem em nota do acorde do compasso."""
        g, _ = acorde(prog[idx_bar % len(prog)])
        tons = {(g + k) % 7 for k in (0, 2, 4)}
        out = []
        for pos, d, gr in frase:
            if (pos in (0, 2) or d >= 1.5) and gr % 7 not in tons:
                gr = min((x for x in range(gr - 2, gr + 3) if x % 7 in tons), key=lambda x: abs(x - gr))
            out.append((pos, d, max(0, gr)))
        return out

    m1 = motivo(2, 4); m2 = motivo(2, 2); mB = motivo(4, 5)

    def frase_A(var):
        base = m1 + m2 + m1 + motivo(2, 3 if var else 0)
        return base

    melodia = {}
    for sec, base in (('A', frase_A(False)), ('A2', frase_A(True)), ('A3', frase_A(False))):
        for i, f in enumerate(base):
            melodia[(sec, i)] = f
    for i, f in enumerate(mB + mB[:2] + motivo(2, 4)):
        melodia[('B', i)] = f

    # ---------------------------------------------------------- render
    lead_fn, oit, lvel = LEAD[cfg['lead']]
    sec_ini = {}
    for b, s in enumerate(forma):
        sec_ini.setdefault(s, b)
    for b, sec in enumerate(forma):
        simb = prog[b % len(prog)]
        g, ns = acorde(simb)
        voi = voicing(ns); dur = BAR + (1.5 * BEAT if b == BARS - 1 else 0)
        # acordes
        for k, m in enumerate(voi):
            t0 = T(b, 0) + k * 0.02 + rng.uniform(0, 0.008)
            if cfg['textura'] in ('pad', 'ambiente'):
                put(pad(m, dur, 0.28), t0, pan=-0.4 + k * 0.25, gain=0.55, send=0.5)
            else:
                v = 0.4 + rng.uniform(-0.05, 0.05)
                put(rhodes(m, dur, v, -4, 0.9), t0, pan=-0.35 + k * 0.08, gain=0.45, send=0.35)
                put(rhodes(m, dur, v, 4, 0.9), t0 + 0.006, pan=0.35 - k * 0.08, gain=0.45, send=0.35)
        if cfg['textura'] not in ('pad', 'ambiente') and sec in ('A2', 'B', 'A3') and b % 2:
            for k, m in enumerate(voi[1:]):
                put(rhodes(m, 1.4 * BEAT, 0.22), T(b, 2.5) + k * 0.012, pan=0.1 * k, gain=0.45, send=0.4)
        # baixo
        if not (sec == 'intro' and b < 2):
            r = ns[0] - 12
            while r > 50:
                r -= 12
            if cfg['textura'] == 'swing':
                for q in range(4):
                    nota = r + [0, 4 if cfg['modo'] == 'maior' else 3, 7, 9][q]
                    put(baixo(nota, 0.9 * BEAT, 0.6), T(b, q), gain=0.4)
            else:
                put(baixo(r, 2.4 * BEAT, 0.7), T(b, 0), gain=0.42)
                put(baixo(r + 7 if r + 7 <= 50 else r - 5, 1.2 * BEAT, 0.5), T(b, 2.5), gain=0.34)
        # bateria
        tocar = sec not in ('intro', 'outro') and not (cfg['textura'] == 'leve' and sec == 'A') and not (cfg['textura'] == 'ambiente' and sec in ('A', 'A3'))
        for e in range(8):
            if tocar or (e % 2 == 0 and sec != 'outro'):
                put(chimbal((0.2 if e % 2 == 0 else 0.12) + rng.uniform(0, 0.05) if tocar else 0.1, aberto=(tocar and e == 7 and b % 4 == 3)), T(b, e / 2), pan=0.3)
        if tocar:
            for kk in ([0, 2.5] if b % 2 == 0 else [0, 1.75, 2.5]):
                put(bumbo(0.9 if kk == 0 else 0.7), T(b, kk), gain=0.6)
                i = int(T(b, kk) * SR); duck[i:i + 3000] = np.maximum(duck[i:i + 3000], np.linspace(1, 0, 3000))
            for s in (1, 3):
                put(caixa(0.5 + rng.uniform(-0.05, 0.05)), T(b, s) + 0.012, pan=-0.05, gain=0.55, send=0.25)
            if cfg['textura'] == 'jingle' and sec in ('A2', 'A3'):
                for e in range(8):
                    put(guizo(0.3 if e % 2 == 0 else 0.18), T(b, e / 2), pan=0.55, gain=0.5, send=0.3)
        # melodia
        if (sec, b - sec_ini[sec]) in melodia:
            frase = ajustar(melodia[(sec, b - sec_ini[sec])], b)
            for pos, d, gr in frase:
                m = grau_para_nota(gr) + (oit - 12)
                v = lvel + rng.uniform(-0.05, 0.05) + (0.06 if pos == 0 else 0)
                put(lead_fn(m, d * BEAT * 0.95, v), T(b, pos) + rng.uniform(-0.01, 0.01), pan=0.12, gain=0.62, send=0.5)
                if sec == 'A3':  # segunda voz em terças
                    put(caixinha(grau_para_nota(gr - 2) + (oit - 12), d * BEAT, v * 0.35), T(b, pos) + 0.01, pan=-0.25, gain=0.4, send=0.6)
        # intro/outro: arpejo de caixinha
        if sec in ('intro', 'outro'):
            for q, m in enumerate(voi + [voi[0] + 12]):
                put(caixinha(m + 12, BEAT, 0.28), T(b, q * 0.75), pan=-0.3 + q * 0.15, gain=0.35, send=0.7)

    # ---------------------------------------------------------- mixagem
    d = 1 - 0.18 * lp(duck, 30); dry *= d
    irL = int(2.8 * SR); ti = np.arange(irL) / SR
    ir = np.stack([lp(rng.standard_normal(irL), 6000) * np.exp(-ti * 2.3) for _ in range(2)]); ir[:, :int(0.012 * SR)] = 0
    w = np.stack([fftconvolve(hp(wet[c], 200), ir[c])[:N] for c in range(2)]); w /= np.max(np.abs(w)) + 1e-9
    mix = dry / (np.max(np.abs(dry)) + 1e-9) + w * 0.34
    hiss = np.stack([lp(hp(rng.standard_normal(N), 1500), 7000) for _ in range(2)]) * 0.01
    crack = np.zeros(N); idx = rng.choice(N, size=int(TOTAL * 7), replace=False); crack[idx] = rng.uniform(-1, 1, len(idx)) ** 3
    mix += hiss + np.stack([bp(crack, 800, 6000) * 0.5] * 2)
    t = np.arange(N) / SR
    atraso = (0.002 * (1 + np.sin(2 * np.pi * 0.5 * t)) + 0.00025 * np.sin(2 * np.pi * 6.1 * t)) * SR
    src = np.clip(np.arange(N) - atraso, 0, N - 1)
    mix = np.stack([np.interp(src, np.arange(N), mix[c]) for c in range(2)])
    mix = np.stack([lp(hp(mix[c], 40), 8200) for c in range(2)])
    mix = np.tanh(mix * 1.25) / np.tanh(1.25)
    fi = int(1.5 * SR); mix[:, :fi] *= np.linspace(0, 1, fi) ** 2
    fim = int((BARS * BAR + 4.5) * SR); mix = mix[:, :fim]
    fo = int(5 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.6
    mix /= np.max(np.abs(mix)); mix *= 0.89
    return mix


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else 'assets/royal26/audio/radio'
    os.makedirs(out, exist_ok=True)
    so = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
    meta = []
    for cfg in FAIXAS:
        dest = os.path.join(out, cfg['id'] + '.mp3')
        if so is None or cfg['id'] in so:
            mix = compor(cfg)
            pcm = (mix.T * 32767).astype('<i2').tobytes()
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-',
                            '-codec:a', 'libmp3lame', '-b:a', '96k', '-metadata', f"title={cfg['titulo']}",
                            '-metadata', 'artist=Royal Radio', '-metadata', 'album=Natal Royal 2026', dest], input=pcm, check=True)
            dur = mix.shape[1] / SR
        else:
            dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', dest],
                                       capture_output=True, text=True).stdout or 0)
        meta.append({'id': cfg['id'], 'titulo': cfg['titulo'], 'arquivo': cfg['id'] + '.mp3', 'capa': cfg['id'] + '.webp',
                     'duracao': round(dur, 1), 'bpm': cfg['bpm']})
        print('ok', cfg['id'], round(dur, 1), 's')
    with open(os.path.join(out, 'faixas.json'), 'w', encoding='utf-8') as f:
        json.dump({'faixas': meta, 'licenca': 'Composições e gravações originais da Família Royal (ver LICENCAS.md).'}, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
