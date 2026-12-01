"""v4 (FL · Jesus continua operando milagres): escolhe trechos e corta pausas internas. Gera cortes.json com KEEP (tempos do original).
uso: python3 v2_cortes.py AUDIO.wav"""
import subprocess, numpy as np, json, sys
SEG = [  # (início, fim) aproximados no original
    (141.28, 144.35),  # Jesus continua operando milagre nos dias de hoje
    (144.70, 147.95),  # Amém? É você repetir comigo hoje
    (148.70, 159.32),  # Jesus continua operando milagre... continua fazendo o sobrenatural, continua falando à sua igreja, e o livro de Atos nos mostra
    (160.86, 173.66),  # três chaves preciosas, poderosas em Deus... tanto físico como espiritualmente
    (176.45, 182.63),  # porque se nós praticarmos a palavra, absorvermos ela e colocarmos em prática
]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(float) / 32768
db = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + 320] ** 2)) + 1e-9) for i in range(0, len(x) - 320, 160)])
fala = db[:6200]; speech = np.median(fala[fala > np.percentile(fala, 40)]); thr = speech - 12
def snap(t, dirn):
    """move a borda para o ponto mais baixo próximo (±0,15 s)"""
    i = int(t * 100); r = range(max(0, i - 15), min(len(db), i + 16))
    return min(r, key=lambda k: db[k]) / 100
KEEP = []; cortes = []
for a, b in SEG:
    a, b = snap(a, -1), snap(b, 1)
    i0, i1 = int(a * 100), int(b * 100); low = db[i0:i1] < thr; cur = a; j = 0
    while j < len(low):
        if low[j]:
            k = j
            while k < len(low) and low[k]: k += 1
            s, e = (i0 + j) / 100, (i0 + k) / 100
            if e - s > 0.22 and s > a + 0.05 and e < b - 0.05:
                KEEP.append((round(cur, 3), round(s + 0.07, 3))); cortes.append((s, e)); cur = round(e - 0.06, 3)
            j = k
        else: j += 1
    KEEP.append((round(cur, 3), b))
json.dump({"KEEP": KEEP, "SEG": SEG}, open("cortes.json", "w"))
print("limiar", round(thr, 1), "pausas cortadas:", len(cortes))
print("fala:", round(sum(b - a for a, b in KEEP), 2), "s; trechos:", len(KEEP))
