"""Trilha provisória alegre (pop/festa, 120 bpm, Ré maior) sintetizada — para a Confra 2027 enquanto não vem a música escolhida.
Batida = 0,5 s. Compasso = 2 s. Progressão D - A - Bm - G (1 compasso cada).
uso: python3 trilha_festa.py SAIDA.wav DURACAO_S"""
import sys, wave
import numpy as np
OUT, DUR = sys.argv[1], float(sys.argv[2])
SR = 48000; B = 0.5; n = int((DUR + 2) * SR)
L = np.zeros(n, np.float32); R = np.zeros(n, np.float32)
rg = np.random.default_rng(7)
def add(t, x, pan=0.0, g=1.0):
    i = int(t * SR); x = x[: max(0, n - i)] * g
    L[i:i + len(x)] += x * (1 - pan) ; R[i:i + len(x)] += x * (1 + pan)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def env(m, a, d):
    tt = np.arange(m) / SR; return np.minimum(1, tt / a) * np.exp(-tt / d)
def lowpass(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X /= np.sqrt(1 + (f / fc) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)
def kick():
    m = int(0.35 * SR); tt = np.arange(m) / SR; f = 48 + 110 * np.exp(-tt * 30)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)).astype(np.float32)
def clap():
    m = int(0.25 * SR); x = rg.normal(0, 1, m).astype(np.float32); x = lowpass(x, 5000) - lowpass(x, 900)
    e = np.zeros(m); tt = np.arange(m) / SR
    for o in (0, .011, .022): e += (tt >= o) * np.exp(-(tt - o).clip(0) * 45)
    return x * e.astype(np.float32) * 0.9
def hat(aberto=False):
    m = int((0.18 if aberto else 0.05) * SR); x = rg.normal(0, 1, m).astype(np.float32); x = x - lowpass(x, 7000)
    return x * env(m, 0.001, 0.06 if aberto else 0.012) * 0.5
def saw(f, m, det=(0, -0.11, 0.11)):
    tt = np.arange(m) / SR; y = 0
    for d in det: ph = (f * 2 ** (d / 12) * tt + rg.random()) % 1; y = y + (2 * ph - 1)
    return (y / len(det)).astype(np.float32)
def pluck(m_, d=0.25, fc=2500):
    m = int(d * SR); return lowpass(saw(hz(m_), m), fc) * env(m, 0.003, d * 0.45)
def bell(m_, d=0.6):
    m = int(d * SR); tt = np.arange(m) / SR; f = hz(m_)
    y = np.sin(2 * np.pi * f * tt + 1.2 * np.sin(2 * np.pi * f * 3.5 * tt) * np.exp(-tt * 6))
    return (y * env(m, 0.002, 0.22)).astype(np.float32)
ACOR = [(62, 66, 69), (61, 64, 69), (59, 62, 66), (59, 62, 67)]      # D A Bm G (vozes próximas)
BAIXO = [38, 45, 47, 43]
MEL = [(0, 74), (.75, 76), (1.5, 78), (2.5, 76), (3, 73), (3.5, 76), (4, 74), (5, 71), (5.5, 74), (6.5, 71), (7, 74), (7.5, 79)]
K, CL, HC, HA = kick(), clap(), hat(), hat(True)
nbar = int(DUR / 2) + 2
for bar in range(nbar):
    t0 = bar * 2.0; c = bar % 4; intro = bar < 2
    for b in range(4):
        tb = t0 + b * B
        if not intro or b % 2 == 0: add(tb, K, g=0.95)
        if b % 2 == 1: add(tb, CL, g=0.5 if intro else 0.7)
        add(tb + B / 2, HA, pan=0.3, g=0.35)
        for s in (0.25, 0.75): add(tb + s * B, HC, pan=-0.3, g=0.25)
    for e in range(8):                                   # baixo em colcheias (oitavas)
        mb = BAIXO[c] + (12 if e % 2 else 0)
        add(t0 + e * B / 2, lowpass(saw(hz(mb), int(0.22 * SR), (0,)), 700) * env(int(0.22 * SR), 0.004, 0.12), g=0.55 if not intro else 0.3)
    for s in (0, 0.75, 1.5, 2.5, 3, 3.5):                 # acordes sincopados
        for k, nt in enumerate(ACOR[c]): add(t0 + s * B, pluck(nt, 0.3, 2200), pan=(k - 1) * 0.5, g=0.16)
    if not intro and (bar // 4) % 2 == 1:                 # melodia em sinos a cada 2a volta
        for s, nt in MEL:
            if s < 4 and c % 2 == 0: add(t0 + s * B, bell(nt), pan=0.15, g=0.22)
            if s >= 4 and c % 2 == 1: add(t0 + (s - 4) * B, bell(nt), pan=0.15, g=0.22)
    # pad
    m = int(2.0 * SR); pad = sum(lowpass(saw(hz(nt - 12), m), 900) for nt in ACOR[c]) / 3
    add(t0, pad * np.minimum(1, np.arange(m) / (0.3 * SR)) * np.minimum(1, (m - np.arange(m)) / (0.2 * SR)), g=0.10)
# sidechain leve (bombeia com o bumbo)
tt = np.arange(n) / SR; sc = 1 - 0.35 * np.exp(-((tt % B) / 0.09))
mix = np.stack([L * sc, R * sc], 1)[: int(DUR * SR)]
mix[-int(1.5 * SR):] *= np.linspace(1, 0, int(1.5 * SR))[:, None] ** 1.5
mix = np.tanh(mix / (np.abs(mix).max() + 1e-9) * 1.6) * 0.85
w = wave.open(OUT, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close(); print("ok", OUT, DUR)
