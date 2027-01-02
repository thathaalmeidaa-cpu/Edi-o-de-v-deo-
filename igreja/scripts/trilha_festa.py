"""Trilha provisória alegre (pop/festa, BPM ajustável - padrão 128, Ré maior) sintetizada — para a Confra 2027 enquanto não vem a música escolhida.
Batida = 0,5 s. Compasso = 2 s. Progressão D - A - Bm - G (1 compasso cada).
uso: python3 trilha_festa.py SAIDA.wav DURACAO_S [BPM]"""
import sys, wave
import numpy as np
OUT, DUR = sys.argv[1], float(sys.argv[2])
BPM = float(sys.argv[3]) if len(sys.argv) > 3 else 128.0
SR = 48000; B = 60 / BPM; BAR = 4 * B; n = int((DUR + 4) * SR)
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
def riser(d):
    m = int(d * SR); tt = np.arange(m) / SR; x = rg.normal(0, 1, m).astype(np.float32); x = x - lowpass(x, 1500)
    return x * (tt / d) ** 2.5 * 0.5
def crash():
    m = int(1.6 * SR); x = rg.normal(0, 1, m).astype(np.float32); x = x - lowpass(x, 4000); return x * env(m, 0.001, 0.5) * 0.5
def snare():
    m = int(0.15 * SR); tt = np.arange(m) / SR; x = rg.normal(0, 1, m).astype(np.float32); x = lowpass(x, 7000) - lowpass(x, 1200)
    return (x * np.exp(-tt * 30) + np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 40) * 0.6).astype(np.float32)
SN = snare(); CR = crash()
MEL2 = [(0, 78), (.5, 76), (1, 74), (1.5, 76), (2, 78), (2.5, 81), (3, 78), (3.5, 76),
        (4, 76), (4.5, 74), (5, 73), (5.5, 74), (6, 76), (6.5, 73), (7, 69), (7.5, 71)]
nbar = int(DUR / BAR) + 2
for bar in range(nbar):
    t0 = bar * BAR; c = bar % 4; intro = bar < 1; sec = bar % 8
    if sec == 0 and bar > 0: add(t0, CR, pan=0.2, g=0.55)
    for b in range(4):
        tb = t0 + b * B
        add(tb, K, g=1.0)
        if b % 2 == 1: add(tb, CL, g=0.75); add(tb, SN, g=0.35)
        add(tb + B / 2, HA, pan=0.3, g=0.42)
        for s in (0.25, 0.5, 0.75): add(tb + s * B, HC, pan=-0.3, g=0.22 if s != 0.5 else 0.15)
    if sec == 7:                                          # virada de caixa + riser antes da próxima seção
        for j in range(8): add(t0 + 2 * B + j * B / 4, SN, g=0.25 + 0.05 * j)
        add(t0, riser(BAR), g=0.6)
    for e in range(8):                                    # baixo "pulando" nos contratempos + oitava
        mb = BAIXO[c] + (12 if e % 2 else 0); m_ = int(B / 2 * 0.9 * SR)
        add(t0 + e * B / 2, lowpass(saw(hz(mb), m_, (0, 0.08)), 900) * env(m_, 0.003, 0.1), g=0.6 if e % 2 else 0.45)
    for s in (0, 0.75, 1.5, 2.5, 3, 3.5):                 # acordes sincopados, brilhantes
        for k, nt in enumerate(ACOR[c]): add(t0 + s * B, pluck(nt + 12, 0.28, 4200), pan=(k - 1) * 0.6, g=0.13)
    if not intro:                                         # melodia sempre (sinos + saw)
        for s, nt in MEL2:
            if (s < 4) == (c % 2 == 0):
                tt_ = t0 + (s % 4) * B; add(tt_, bell(nt, 0.4), pan=0.15, g=0.2)
                add(tt_, pluck(nt, 0.2, 3500), pan=-0.15, g=0.1)
    m = int(BAR * SR); pad = sum(lowpass(saw(hz(nt - 12), m), 1200) for nt in ACOR[c]) / 3
    add(t0, pad * np.minimum(1, np.arange(m) / (0.2 * SR)) * np.minimum(1, (m - np.arange(m)) / (0.2 * SR)), g=0.09)
# sidechain leve (bombeia com o bumbo)
tt = np.arange(n) / SR; sc = 1 - 0.4 * np.exp(-((tt % B) / 0.08))
mix = np.stack([L * sc, R * sc], 1)[: int(DUR * SR)]
mix[-int(1.5 * SR):] *= np.linspace(1, 0, int(1.5 * SR))[:, None] ** 1.5
mix = np.tanh(mix / (np.abs(mix).max() + 1e-9) * 1.6) * 0.85
w = wave.open(OUT, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close(); print("ok", OUT, DUR)
