"""Gera efeitos sonoros simples (48 kHz mono wav): boom, whoosh, ding."""
import numpy as np, wave, sys, os
R = 48000; out = sys.argv[1]; os.makedirs(out, exist_ok=True)
def save(n, x):
    x = (np.clip(x / (np.abs(x).max() + 1e-9) * 0.9, -1, 1) * 32767).astype(np.int16)
    w = wave.open(f"{out}/{n}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes(x.tobytes()); w.close()
rng = np.random.default_rng(1)
t = np.arange(int(R * 0.9)) / R
f = 70 * np.exp(-t * 3) + 38
boom = np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-t * 4.5)
cl = rng.standard_normal(len(t)) * np.exp(-t * 60) * 0.25
save("boom", boom + cl)
t = np.arange(int(R * 0.45)) / R
n = rng.standard_normal(len(t)); env = np.sin(np.pi * t / t[-1]) ** 2
# filtro passa-baixa que varre (média móvel variável simples)
y = np.zeros_like(n); a = 0
for i in range(len(n)):
    c = 0.02 + 0.25 * env[i]; a += c * (n[i] - a); y[i] = a
save("whoosh", y * env)
t = np.arange(int(R * 1.2)) / R
ding = (np.sin(2 * np.pi * 1318 * t) + 0.5 * np.sin(2 * np.pi * 1976 * t) + 0.25 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 4)
save("ding", ding * np.minimum(1, t / 0.005))
t = np.arange(int(R * 0.15)) / R
pop = np.sin(2 * np.pi * (900 - 2500 * t) * t) * np.exp(-t * 40)
save("pop", pop)
