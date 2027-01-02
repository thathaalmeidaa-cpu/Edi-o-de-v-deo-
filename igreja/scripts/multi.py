"""Cortes e base a partir de VÁRIOS vídeos de origem (mesma pregação gravada em arquivos diferentes).
uso: python3 multi.py ROTEIRO.py SAIDA_DIR
ROTEIRO.py define: FONTES = {"FL": ("video.mov", "audio.wav", zoom, cx, topo), ...}
                   SEG = [("FL", início, fim), ...]   (na ordem do vídeo final)
Gera SAIDA_DIR/cortes.json e SAIDA_DIR/base.mov (1080x1920)."""
import sys, json, subprocess, tempfile, os
import numpy as np
cfg = {}; exec(open(sys.argv[1]).read(), cfg)
FONTES, SEG, OUT = cfg["FONTES"], cfg["SEG"], sys.argv[2]
# ajuste dos cortes (o roteiro pode mudar): limiar abaixo da fala, pausa mínima, folgas
C = dict(limiar=10, pausa=0.15, folga_in=0.07, folga_out=0.05, borda=8, borda_pre=0.06, borda_pos=0.10, fade=0.015)
C.update(cfg.get("CORTE", {}))
OW, OH = cfg.get("SAIDA", (1080, 1920))  # resolução da base (maior = permite aproximar sem perder nitidez)
os.makedirs(OUT, exist_ok=True)

DB, THR = {}, {}
for k, (_, wav, *_r) in FONTES.items():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(float) / 32768
    db = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + 320] ** 2)) + 1e-9) for i in range(0, len(x) - 320, 160)])
    sp = np.median(db[db > np.percentile(db, 40)]); DB[k], THR[k] = db, sp - C["limiar"]

def snap(db, t):
    i = int(t * 100); r = range(max(0, i - 15), min(len(db), i + 16))
    return min(r, key=lambda k: db[k]) / 100

KEEP = []; ncut = 0
for src, a, b in SEG:
    db, thr = DB[src], THR[src]
    a, b = snap(db, a), snap(db, b)
    i0 = int(a * 100); low = db[i0:int(b * 100)] < thr; cur = a; j = 0; parts = []
    while j < len(low):
        if low[j]:
            k = j
            while k < len(low) and low[k]: k += 1
            s, e = (i0 + j) / 100, (i0 + k) / 100
            if e - s > C["pausa"] and s > a + 0.05 and e < b - 0.05:
                parts.append((cur, s + C["folga_in"])); cur = e - C["folga_out"]; ncut += 1
            j = k
        else: j += 1
    parts.append((cur, b))
    for pa, pb in parts:  # apara silêncio nas bordas, sem comer fim de palavra
        q0, q1 = int(pa * 100), int(pb * 100)
        while q0 < q1 - 10 and db[q0] < thr - C["borda"]: q0 += 1
        while q1 > q0 + 10 and db[q1 - 1] < thr - C["borda"]: q1 -= 1
        KEEP.append((src, round(max(pa, q0 / 100 - C["borda_pre"]), 3), round(min(pb, q1 / 100 + C["borda_pos"]), 3)))
json.dump({"KEEP": KEEP, "SEG": SEG}, open(f"{OUT}/cortes.json", "w"))
print("pausas cortadas:", ncut, "· fala:", round(sum(b - a for _, a, b in KEEP), 2), "s")

tmp = tempfile.mkdtemp(); lst = []
for i, (src, a, b) in enumerate(KEEP):
    mov, _, z, cx, ty = FONTES[src]; nf = max(1, round((b - a) * 30)); d = nf / 30; p = f"{tmp}/p{i:02d}.mov"  # imagem e som com o MESMO tamanho (sem descompasso)
    vf = f"crop=iw/{z}:ih/{z}:min(max(iw*{cx}-iw/{z}/2\\,0)\\,iw-iw/{z}):ih*{ty},scale={OW}:{OH}:flags=lanczos,fps=30"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", mov, "-vf", vf,
                    "-af", f"afade=t=in:d={C['fade']},afade=t=out:st={d - C['fade'] - 0.01:.3f}:d={C['fade'] + 0.01},apad,atrim=0:{d:.6f}", "-frames:v", str(nf),
                    "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", "-r", "30",
                    "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", p], check=True)
    lst.append(p)
open(f"{tmp}/l.txt", "w").write("".join(f"file '{p}'\n" for p in lst))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-c", "copy", f"{OUT}/base.mov"], check=True)
