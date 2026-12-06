"""Trilha original estilo rock'n'roll anos 60 (shuffle 12 compassos), sintetizada do zero.
Sem samples nem obra de terceiros. Uso: python3 trilha.py saida.wav [inicio_s] [dur_total_s]"""
import sys, wave, numpy as np
SR = 48000
BPM = 120; BEAT = 60 / BPM; BAR = 4 * BEAT
saida = sys.argv[1]; INICIO = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5
TOTAL = float(sys.argv[3]) if len(sys.argv) > 3 else 68.5
rng = np.random.default_rng(7)
mix = np.zeros((int(SR * (TOTAL + 1)), 2))

def hz(semi):  # semitons a partir de A2 (110 Hz)
    return 110 * 2 ** (semi / 12)

def add(sig, t, g=1.0):  # mono, como os discos da época
    i = int(t * SR); n = min(len(sig), len(mix) - i)
    if n <= 0: return
    mix[i:i+n] += (sig[:n] * g)[:, None]

def env(n, a=0.005, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(t / a, 1) * np.exp(-t / d)

def smooth(x, k):
    k = max(1, int(k)); c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.zeros(k - 1)])

def tone(f, dur, harm=(1, .5, .25, .12), dec=0.3, a=0.004):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(h * np.sin(2 * np.pi * f * (k + 1) * t) for k, h in enumerate(harm))
    return s * env(n, a, dec)

def bass(f, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2*np.pi*f*t) + 0.35*np.sin(4*np.pi*f*t) + 0.15*np.sin(6*np.pi*f*t)
    return s * env(n, 0.003, 0.35) * np.minimum(1, (n - np.arange(n)) / (0.01 * SR))

def kick():
    n = int(0.3 * SR); t = np.arange(n) / SR
    return np.sin(2*np.pi*(50 + 90*np.exp(-t/0.03))*t) * np.exp(-t/0.12)

def snare():
    n = int(0.25 * SR); t = np.arange(n) / SR
    nz = rng.standard_normal(n); nz = nz - smooth(nz, 6)
    return (0.8*nz*np.exp(-t/0.07) + 0.5*np.sin(2*np.pi*190*t)*np.exp(-t/0.05))

def hat(open_=False):
    n = int((0.18 if open_ else 0.05) * SR); t = np.arange(n) / SR
    nz = rng.standard_normal(n); nz = np.diff(np.diff(nz, prepend=0), prepend=0)
    return nz * np.exp(-t / (0.06 if open_ else 0.015)) * 0.12

def sax(f, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    vib = 1 + 0.006*np.sin(2*np.pi*5.5*t)*np.minimum(t/0.15, 1)
    ph = np.cumsum(2*np.pi*f*vib/SR)
    s = sum((1/k)*np.sin(k*ph) for k in range(1, 9)) * (0.6 + 0.4*np.sin(ph*0.5)**2)
    s = smooth(s, 4)
    e = np.minimum(t/0.03, 1) * np.minimum(1, (n - np.arange(n))/(0.04*SR)) * (1 - 0.2*t/max(dur, .01))
    return s * e

# progressão (graus em semitons a partir de A): 12 compassos
BLUES = [0, 0, 0, 0, 5, 5, 0, 0, 7, 5, 0, 7]
comp = [0, 0] + BLUES + BLUES + [0, 5, 0, 5, 0, 7]   # 2 de intro + 2 voltas + tag = 32 compassos (64 s)
FINAL_BAR = len(comp)
sw = BEAT * 2 / 3   # colcheia "swingada": longa 2/3, curta 1/3

def oito(b, i):  # tempo da i-ésima colcheia (0..7) do compasso b
    return INICIO + b*BAR + (i//2)*BEAT + (sw if i % 2 else 0)

for b, r in enumerate(comp):
    t0 = INICIO + b*BAR
    # bateria
    for q in range(4):
        add(kick() * 0.9, t0 + q*BEAT) if q in (0, 2) else add(snare() * 0.55, t0 + q*BEAT)
        add(hat(), t0 + q*BEAT, g=1.0); add(hat(), t0 + q*BEAT + sw, g=0.7)
    if b < 2: continue
    # baixo boogie: 1 3 5 6 b7 6 5 3
    walk = [0, 4, 7, 9, 10, 9, 7, 4]
    for i, w in enumerate(walk):
        add(bass(hz(r + w - 12 + 12), BEAT*0.6) * 0.55, oito(b, i))
    # piano: acordes curtos nos contratempos (dom7)
    acorde = [r + 12, r + 16, r + 19, r + 22]
    for i in (1, 3, 5, 7):
        for nota in acorde:
            add(tone(hz(nota) * 2, 0.25, dec=0.12) * 0.07, oito(b, i))
    # sax: riff na 2a volta e no tag
    if b >= 14:
        riff = [(0, 12, .4), (1, 15, .2), (2, 16, .4), (3, 19, .2), (4, 21, .5), (6, 19, .2), (7, 16, .3)]
        if b % 2: riff = [(0, 22, .6), (2, 21, .3), (3, 19, .3), (4, 16, .5), (6, 12, .5)]
        for i, s_, d in riff:
            add(sax(hz(r + s_), d) * 0.10, oito(b, i))

# final: acorde parado + prato
tf = INICIO + FINAL_BAR*BAR
add(kick(), tf); 
for nota in [12, 16, 19, 22, 24]:
    add(tone(hz(nota)*2, 3.0, dec=1.2) * 0.09, tf)
add(bass(hz(0), 2.5) * 0.7, tf); add(sax(hz(24), 1.6) * 0.12, tf)
n = int(2.5*SR); cr = rng.standard_normal(n); cr = np.diff(cr, prepend=0)
add(cr * np.exp(-np.arange(n)/SR/0.8) * 0.05, tf)

# contagem do projetor: tiques nos 3 primeiros tempos
for k in range(3):
    n = int(0.03*SR); add(rng.standard_normal(n)*np.exp(-np.arange(n)/SR/0.004)*0.5, k*0.5)
    add(tone(880, 0.12, harm=(1,), dec=0.05) * 0.25, k*0.5)

# chiado de vinil (estalos leves) para clima retrô
pops = np.zeros(len(mix)); idx = rng.integers(0, len(mix), int(TOTAL*6)); pops[idx] = rng.uniform(-0.25, 0.25, len(idx))
mix += np.stack([pops, pops], 1) * 0.5 + rng.standard_normal(mix.shape) * 0.004

mix = mix[:int(TOTAL*SR)]
fade = int(0.3*SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix = np.tanh(mix / np.abs(mix).max() * 1.6) * 0.9   # saturação leve "fita"
pcm = (mix * 32767).astype('<i2')
with wave.open(saida, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', saida, TOTAL, 's')
