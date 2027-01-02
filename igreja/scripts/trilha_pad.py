"""Trilha de TESTE: fundo suave (acordes longos tipo pad/piano), gerado por síntese. uso: trilha_pad.py DURACAO SAIDA.wav"""
import sys, wave, numpy as np
D = float(sys.argv[1]); R = 48000; n = int(D * R); t = np.arange(n) / R
nota = lambda m: 440 * 2 ** ((m - 69) / 12)
ACORDES = [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61]]  # Ré · Si m · Sol · Lá
dur = 6.0; out = np.zeros(n)
for k in range(int(D / dur) + 1):
    a = k * dur; ch = ACORDES[k % 4]
    i0, i1 = int(a * R), min(n, int((a + dur + 2.5) * R))
    if i0 >= n: break
    tt = t[i0:i1] - a
    env = np.minimum(1, tt / 1.8) * np.exp(-np.maximum(0, tt - dur) / 0.9)
    s = sum(np.sin(2 * np.pi * nota(m) * tt) + 0.3 * np.sin(2 * np.pi * nota(m) * 2.003 * tt) + 0.15 * np.sin(2 * np.pi * nota(m + 12) * 0.998 * tt) for m in ch)
    out[i0:i1] += s * env
# suaviza (passa-baixa simples) e dá forma geral: entra devagar, cresce no fim
k = 40; out = np.convolve(out, np.ones(k) / k, "same")
forma = np.minimum(1, t / 3.0) * (0.75 + 0.25 * np.clip((t - (D - 14)) / 8, 0, 1)) * np.minimum(1, (D - t) / 2.0)
out = out * forma; out = out / (np.abs(out).max() + 1e-9) * 0.8
st = np.stack([out, np.roll(out, 600)], 1)
w = wave.open(sys.argv[2], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R)
w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()
