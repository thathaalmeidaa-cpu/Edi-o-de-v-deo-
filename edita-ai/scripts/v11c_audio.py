"""Áudio 2 da Ariel: tira a frase repetida, encurta pausas e remapeia as palavras."""
import json, subprocess, numpy as np
V = "/home/user/Edi-o-de-v-deo-/edita-ai/v11/"; SR = 48000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", V + "voz2.m4a", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32)
ws = json.load(open(V + "palavras_v2.json"))
CORTES = [(15.36, 19.1), (38.36, 39.38)]  # 1ª "o meu maior tamanho...", 1º "você faria"
ws = [w for w in ws if not any(a - 0.01 <= w["a"] < b for a, b in CORTES)]
# blocos de fala: separa onde a pausa > 0.22 s ou onde houve corte
blocks, cur = [], [ws[0]]
for p, w in zip(ws, ws[1:]):
    cut = any(p["b"] <= a + 0.05 and w["a"] >= b - 0.05 for a, b in CORTES)
    if w["a"] - p["b"] > 0.22 or cut: blocks.append(cur); cur = [w]
    else: cur.append(w)
blocks.append(cur)
GAP = 0.14; PAD = 0.04; out = []; words = []; t = 0.0
fade = int(0.01 * SR)
for bl in blocks:
    a = max(0, bl[0]["a"] - PAD); b = bl[-1]["b"] + PAD
    seg = x[int(a * SR):int(b * SR)].copy(); seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    for w in bl: words.append({"w": w["w"], "a": round(t + w["a"] - a, 3), "b": round(t + w["b"] - a, 3)})
    out.append(seg); out.append(np.zeros(int(GAP * SR), np.float32)); t += (b - a) + GAP
y = np.concatenate(out)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", V + "voz2_corte.wav"], input=y.tobytes(), check=True)
FIX = {"série": "sereia", "leite": "LED", "real": "Ariel?", "erruir": "ruivinha", "conta": "conta,"}
res = []
for i, w in enumerate(words):
    t = w["w"]
    if t == "vinha": continue
    if t == "com" and i + 1 < len(words) and words[i + 1]["w"] == "lado": continue
    if t == "erruir": w = dict(w, b=words[i + 1]["b"])
    if t in ("série", "leite", "real", "erruir"): t = FIX[t]
    if t == "Ariel" and i + 1 < len(words) and words[i + 1]["w"] == "comigo,": pass
    res.append({"w": t, "a": w["a"], "b": w["b"]})
json.dump(res, open(V + "palavras_v2e.json", "w"), ensure_ascii=False)
print(round(len(y) / SR, 2)); print(" ".join(f"{w['w']}[{w['a']:.1f}]" for w in res))
