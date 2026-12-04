"""Lofi de Natal da Família Royal — sintetizado do zero (sem samples).
Melodias de domínio público: Jingle Bells (refrão) e Deck the Halls (1ª frase), rearmonizadas."""
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
import subprocess, sys

SR = 44100
BPM = 74
BEAT = 60 / BPM
BAR = 4 * BEAT
BARS = 32
rng = np.random.default_rng(1225)
TOTAL = BARS * BAR + 5.0
N = int(TOTAL * SR)
dry = np.zeros((2, N)); wet_send = np.zeros((2, N)); duck_src = np.zeros(N)

def mf(m): return 440.0 * 2 ** ((m - 69) / 12)
def pan_gains(p):  # -1..1
    a = (p + 1) * np.pi / 4
    return np.cos(a), np.sin(a)
def put(sig, t0, pan=0.0, gain=1.0, send=0.0):
    i = int(max(0, t0) * SR); j = min(N, i + len(sig))
    if j <= i: return
    s = sig[: j - i] * gain; l, r = pan_gains(pan)
    dry[0, i:j] += s * l; dry[1, i:j] += s * r
    if send:
        wet_send[0, i:j] += s * l * send; wet_send[1, i:j] += s * r * send
def lp(x, fc, order=2):
    return sosfilt(butter(order, fc, 'low', fs=SR, output='sos'), x)
def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)

# ---------------------------------------------------------------- instrumentos
def rhodes(m, dur, vel=0.7, detune=0.0):
    f = mf(m) * 2 ** (detune / 1200)
    L = dur + 1.2; t = np.arange(int(L * SR)) / SR
    I = 1.6 * np.exp(-t * 4.5) * vel + 0.22
    y = np.sin(2 * np.pi * f * t + I * np.sin(2 * np.pi * f * t))
    y += 0.12 * vel * np.sin(2 * np.pi * f * 7.02 * t) * np.exp(-t * 14)  # tine
    env = (1 - np.exp(-t / 0.004)) * np.exp(-t * 0.85)
    rel = np.where(t > dur, np.exp(-(t - dur) / 0.18), 1.0)
    trem = 1 + 0.06 * np.sin(2 * np.pi * 4.2 * t)
    return y * env * rel * trem * vel

def musicbox(m, vel=0.6):
    f = mf(m); L = 2.6; t = np.arange(int(L * SR)) / SR
    y = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 3.0 * t) * np.exp(-t * 6) \
        + 0.18 * np.sin(2 * np.pi * f * 5.43 * t) * np.exp(-t * 11) + 0.08 * np.sin(2 * np.pi * f * 9.1 * t) * np.exp(-t * 20)
    env = (1 - np.exp(-t / 0.002)) * np.exp(-t * 1.6)
    return y * env * vel

def flute(m, dur, vel=0.55):
    f = mf(m); L = dur + 0.35; t = np.arange(int(L * SR)) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.25) / 0.4, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    y = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    breath = lp(rng.standard_normal(len(t)), 2500) * 0.05
    env = np.clip(t / 0.07, 0, 1) * np.where(t > dur, np.exp(-(t - dur) / 0.12), 1.0) * (0.92 + 0.08 * np.exp(-t * 2))
    return (y + breath) * env * vel

def bass(m, dur, vel=0.8):
    f = mf(m); L = dur + 0.15; t = np.arange(int(L * SR)) / SR
    y = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t) * np.exp(-t * 3)
    env = np.clip(t / 0.012, 0, 1) * np.exp(-t * 0.9) * np.where(t > dur, np.exp(-(t - dur) / 0.05), 1.0)
    return np.tanh(1.6 * y * env) * vel

def kick(vel=1.0):
    L = 0.45; t = np.arange(int(L * SR)) / SR
    f = 46 + 70 * np.exp(-t * 28)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)
    y += 0.15 * lp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 80)
    return lp(y, 2500) * vel

def snare(vel=0.7):
    L = 0.35; t = np.arange(int(L * SR)) / SR
    n = bp(rng.standard_normal(len(t)), 900, 5500) * np.exp(-t * 16)
    body = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 28) * 0.6
    return lp(n * 0.7 + body, 4200) * vel

def hat(vel=0.3, open_=False):
    L = 0.25 if open_ else 0.07; t = np.arange(int(L * SR)) / SR
    y = hp(rng.standard_normal(len(t)), 7000) * np.exp(-t * (14 if open_ else 70))
    return lp(y, 11000) * vel

def jingle(vel=0.25):
    """Guizos de trenó: grupo de sinos metálicos inarmônicos com leve espalhamento."""
    L = 0.22; t = np.arange(int(L * SR)) / SR; y = np.zeros(len(t))
    for _ in range(5):
        off = int(rng.uniform(0, 0.025) * SR); fb = rng.uniform(2600, 4200)
        tt = t[: len(t) - off]
        s = sum(np.sin(2 * np.pi * fb * k * tt) / k for k in (1, 1.49, 2.31, 3.17)) * np.exp(-tt * rng.uniform(22, 34))
        y[off:] += s
    y += hp(rng.standard_normal(len(t)), 6000) * np.exp(-t * 45) * 0.3
    return y * vel / 3

# ---------------------------------------------------------------- harmonia
CH = {  # (baixo, voicing)
    'Fmaj9': (41, [57, 60, 64, 67]), 'Dm9': (38, [53, 57, 60, 64]), 'Gm9': (43, [58, 62, 65, 69]),
    'C13': (36, [58, 62, 64, 69]), 'Bbmaj9': (34, [57, 60, 62, 65]), 'C9sus': (36, [58, 62, 65, 67]),
    'Am7': (33, [55, 60, 64, 67]), 'Bbm6': (34, [56, 61, 65, 67]), 'Fmaj7': (41, [57, 60, 64, 69]),
}
# cada compasso: lista de (acorde, início em tempos, duração em tempos)
def whole(c): return [(c, 0, 4)]
def halves(a, b): return [(a, 0, 2), (b, 2, 2)]
intro = [whole('Fmaj9'), whole('Dm9'), whole('Bbmaj9'), whole('Bbm6')]
A = [whole('Fmaj9'), whole('Dm9'), whole('Gm9'), whole('C13'), whole('Bbmaj9'), whole('C9sus'), whole('Gm9'), whole('C13'),
     whole('Fmaj9'), whole('Dm9'), whole('Gm9'), whole('C13'), whole('Bbmaj9'), halves('Bbmaj9', 'Am7'), halves('Gm9', 'C13'), whole('Fmaj9')]
B = [whole('Bbmaj9'), whole('Am7'), whole('Gm9'), whole('C13'), whole('Dm9'), whole('Bbmaj9'), whole('Gm9'), halves('C9sus', 'C13')]
outro = [whole('Bbmaj9'), whole('Bbm6'), whole('Fmaj9'), whole('Fmaj7')]
SONG = intro + A + B + outro
SEC = ['intro'] * 4 + ['A'] * 16 + ['B'] * 8 + ['outro'] * 4

def swing(beatpos):
    """Desloca as colcheias do contratempo (swing leve)."""
    frac = beatpos % 1
    return beatpos + (0.13 if abs(frac - 0.5) < 1e-6 else 0)

def T(bar, beat): return bar * BAR + swing(beat) * BEAT

# acordes, baixo
for b, bar in enumerate(SONG):
    for name, st, du in bar:
        root, voi = CH[name]
        last_bar = b == BARS - 1
        dur = (du + (1.5 if last_bar else 0)) * BEAT
        for k, m in enumerate(voi):
            v = 0.42 + rng.uniform(-0.05, 0.05)
            t0 = T(b, st) + k * 0.018 + rng.uniform(0, 0.008)
            put(rhodes(m, dur - k * 0.018, v, detune=-4), t0, pan=-0.35 + k * 0.08, gain=0.5, send=0.35)
            put(rhodes(m, dur - k * 0.018, v, detune=+4), t0 + 0.006, pan=0.35 - k * 0.08, gain=0.5, send=0.35)
        # repique suave no "e" do 3 (padrão lofi)
        if du == 4 and SEC[b] in ('A', 'B') and b % 2 == 1:
            for k, m in enumerate(voi[1:]):
                put(rhodes(m, 1.4 * BEAT, 0.25, detune=k * 2), T(b, 2.5) + k * 0.012, pan=0.1 * k, gain=0.5, send=0.4)
        if SEC[b] == 'intro' and b < 2:
            continue
        put(bass(root, (min(du, 2.5) - 0.1) * BEAT, 0.7), T(b, st), gain=0.4)
        if du == 4:
            fifth = root + 7 if root + 7 <= 48 else root - 5
            put(bass(fifth, 1.2 * BEAT, 0.55), T(b, st + 2.5), gain=0.36)

# bateria
for b in range(BARS):
    sec = SEC[b]
    if sec == 'intro' and b < 2:
        continue
    final = b == BARS - 1
    for e in range(8):
        bp_ = e / 2
        if sec == 'intro' or final:
            if e % 2 == 0: put(hat(0.12 + rng.uniform(0, .04)), T(b, bp_), pan=0.3)
            continue
        put(hat((0.22 if e % 2 == 0 else 0.13) + rng.uniform(0, 0.05), open_=(e == 7 and b % 4 == 3)), T(b, bp_) + rng.uniform(-0.006, 0.006), pan=0.3)
    if sec == 'intro' or final:
        continue
    kpat = [0, 2.5] if b % 2 == 0 else [0, 1.75, 2.5]
    for k in kpat:
        kk = kick(0.9 if k == 0 else 0.7); put(kk, T(b, k), gain=0.62)
        i = int(T(b, k) * SR); duck_src[i:i + 3000] = np.maximum(duck_src[i:i + 3000], np.linspace(1, 0, 3000))
    for s in (1, 3):
        put(snare(0.5 + rng.uniform(-0.05, 0.05)), T(b, s) + 0.012, pan=-0.05, gain=0.6, send=0.25)
    if b % 4 == 3:
        put(snare(0.18), T(b, 3.75), gain=0.5, send=0.2)
    # guizos de trenó
    if sec == 'A':
        for e in range(8):
            put(jingle(0.32 if e % 2 == 0 else 0.2), T(b, e / 2), pan=0.55, gain=0.55, send=0.3)
    elif sec == 'B':
        for s in (1, 3):
            put(jingle(0.35), T(b, s), pan=0.55, gain=0.55, send=0.4)

# melodia A: refrão de Jingle Bells (Fá maior), caixinha de música uma oitava acima
Fa, Sol, La, Sib, Do = 65, 67, 69, 70, 72
JB = [  # (nota, duração em tempos) por compasso
    [(La, 1), (La, 1), (La, 2)], [(La, 1), (La, 1), (La, 2)], [(La, 1), (Do, 1), (Fa, 1.5), (Sol, .5)], [(La, 4)],
    [(Sib, 1), (Sib, 1), (Sib, 1.5), (Sib, .5)], [(Sib, 1), (La, 1), (La, 1), (La, .5), (La, .5)], [(La, 1), (Sol, 1), (Sol, 1), (La, 1)], [(Sol, 2), (Do, 2)],
    [(La, 1), (La, 1), (La, 2)], [(La, 1), (La, 1), (La, 2)], [(La, 1), (Do, 1), (Fa, 1.5), (Sol, .5)], [(La, 4)],
    [(Sib, 1), (Sib, 1), (Sib, 1.5), (Sib, .5)], [(Sib, 1), (La, 1), (La, 1), (La, .5), (La, .5)], [(Do, 1), (Do, 1), (Sib, 1), (Sol, 1)], [(Fa, 4)],
]
for i, bar in enumerate(JB):
    b = 4 + i; pos = 0
    for m, d in bar:
        v = 0.5 + rng.uniform(-0.06, 0.06) + (0.08 if pos == 0 else 0)
        t0 = T(b, pos) + rng.uniform(-0.012, 0.012)
        put(musicbox(m + 12, v), t0, pan=0.15, gain=0.7, send=0.5)
        if i >= 8:  # segunda volta dobrada em terças suaves
            put(musicbox(m + 12 - (4 if m in (La, Do) else 3), v * 0.45), t0 + 0.01, pan=-0.2, gain=0.42, send=0.6)
        pos += d

# melodia B: Deck the Halls (primeira frase, duas vezes), flauta suave
DH = [
    [(Do, 1.5), (Sib, .5), (La, 1), (Sol, 1)], [(Fa, 1), (Sol, 1), (La, 1), (Fa, 1)],
    [(Sol, .5), (La, .5), (Sib, .5), (Sol, .5), (La, 1.5), (Sol, .5)], [(Fa, 1), (64, 1), (Fa, 2)],
]
for rep in range(2):
    for i, bar in enumerate(DH):
        b = 20 + rep * 4 + i; pos = 0
        for m, d in bar:
            put(flute(m + 12 * (rep == 1), d * BEAT * 0.95, 0.5), T(b, pos), pan=-0.1, gain=0.5, send=0.5)
            if rep == 1:
                put(musicbox(m + 12, 0.3), T(b, pos), pan=0.3, gain=0.25, send=0.6)
            pos += d

# outro: eco do "Jingle Bells" bem suave
for m, d, pos in [(La, 1, 0), (La, 1, 1), (La, 2, 2)]:
    put(musicbox(m + 12, 0.35), T(28, pos), pan=0.2, gain=0.35, send=0.7)
for m, pos in [(La, 0), (Do, 1), (Fa, 2)]:
    put(musicbox(m + 24, 0.25), T(30, pos), pan=-0.2, gain=0.3, send=0.8)

# ---------------------------------------------------------------- mixagem
# ducking leve dos acordes pelo bumbo (efeito "respiração" lofi)
duck = 1 - 0.18 * lp(duck_src, 30)
dry *= duck
# reverb: resposta ao impulso estéreo sintetizada
irL = int(2.6 * SR); ti = np.arange(irL) / SR
ir = np.stack([lp(rng.standard_normal(irL), 6000) * np.exp(-ti * 2.4) for _ in range(2)])
ir[:, : int(0.012 * SR)] = 0
wet = np.stack([fftconvolve(hp(wet_send[c], 200), ir[c])[:N] for c in range(2)])
wet /= np.max(np.abs(wet)) + 1e-9
mix = dry / (np.max(np.abs(dry)) + 1e-9) + wet * 0.32

# vinil: chiado + estalos
hiss = np.stack([lp(hp(rng.standard_normal(N), 1500), 7000) for _ in range(2)]) * 0.012
crack = np.zeros(N); idx = rng.choice(N, size=int(TOTAL * 9), replace=False); crack[idx] = rng.uniform(-1, 1, len(idx)) ** 3
crack = bp(crack, 800, 6000) * 0.6
mix += hiss + np.stack([crack, np.roll(crack, 37)])
# fita: wow & flutter por atraso variável
t = np.arange(N) / SR
delay = (0.0022 * (1 + np.sin(2 * np.pi * 0.55 * t)) + 0.00025 * np.sin(2 * np.pi * 6.3 * t)) * SR
src = np.clip(np.arange(N) - delay, 0, N - 1)
mix = np.stack([np.interp(src, np.arange(N), mix[c]) for c in range(2)])
# timbre de fita: graves limpos, agudos arredondados, saturação
mix = np.stack([lp(hp(mix[c], 40), 8200) for c in range(2)])
mix = np.tanh(mix * 1.25) / np.tanh(1.25)
# fades
fi = int(1.8 * SR); mix[:, :fi] *= np.linspace(0, 1, fi) ** 2
end = int((BARS * BAR + 4.2) * SR); mix = mix[:, :end]
fo = int(5 * SR); mix[:, -fo:] *= np.linspace(1, 0, fo) ** 1.6
mix /= np.max(np.abs(mix)); mix *= 0.89

pcm = (mix.T * 32767).astype('<i2').tobytes()
out = sys.argv[1] if len(sys.argv) > 1 else 'assets/royal26/audio/lofi-natal.mp3'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-',
                '-codec:a', 'libmp3lame', '-b:a', '160k',
                '-metadata', 'title=Lofi de Natal', '-metadata', 'artist=Rádio Royal', out], input=pcm, check=True)
print('ok', out, round(mix.shape[1] / SR, 1), 's')
