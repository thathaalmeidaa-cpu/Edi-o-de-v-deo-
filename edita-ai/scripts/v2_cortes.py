"""Encontra pausas dentro dos trechos mantidos e gera KEEP (tempos do áudio original) mais seco."""
import subprocess, numpy as np, json
SEG = [(1.17, 5.48), (5.86, 8.74), (9.14, 12.02), (15.10, 18.34), (18.62, 20.10), (20.50, 25.46), (25.62, 28.32)]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "narracao.m4a", "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(float) / 32768
hop = 160  # 10 ms
db = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + 320] ** 2)) + 1e-9) for i in range(0, len(x) - 320, hop)])
speech = np.median(db[db > np.percentile(db, 40)])
thr = speech - 10
KEEP = []; cortes = []
for a, b in [(a + 0.02, b - 0.04) for a, b in SEG]:
    i0, i1 = int(a * 100), int(b * 100)
    low = db[i0:i1] < thr
    cur = a; j = 0
    while j < len(low):
        if low[j]:
            k = j
            while k < len(low) and low[k]: k += 1
            s, e = (i0 + j) / 100, (i0 + k) / 100
            if e - s > 0.15 and s > a + 0.05 and e < b - 0.05:
                cut_a, cut_b = s + 0.045, e - 0.045
                KEEP.append((round(cur, 3), round(cut_a, 3))); cortes.append((round(s, 2), round(e, 2))); cur = cut_b
            j = k
        else: j += 1
    KEEP.append((round(cur, 3), b))
json.dump({"KEEP": KEEP, "SEG": SEG}, open("cortes.json", "w"))
print("limiar", round(thr, 1), "pausas cortadas:", cortes)
print("fala:", round(sum(b - a for a, b in KEEP), 2), "s; trechos:", len(KEEP))
