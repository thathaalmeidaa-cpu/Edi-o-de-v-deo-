"""Edição "multicâmera" de louvor a partir de UM plano 4K em pé (celular): cortes no tempo da música,
closes nos instrumentos (teclado, violão, baixo, bateria) e na ministra, com rastreio do músico em cada plano
(o enquadramento acompanha a pessoa mesmo com a câmera andando). Áudio original contínuo (sem perder o sincronismo).
uso: python3 louvor_multicam.py ORIGINAL.mov SAIDA.mp4"""
import sys, os, json, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw
_m2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"); src = open(_m2).read()
exec(src[:src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)))
IN, OUT = sys.argv[1:3]
FPS = 30; SW, SH = 2160, 3840; TW, TH = 540, 960      # fonte (já em pé) e resolução de rastreio
BPM_T = 0.8359; FASE = 0.21
def bt(k): return round(FASE + k * BPM_T, 3)            # tempo da batida k
# (início, fim, zoom_ini, zoom_fim, âncora(t, x, y) ou None = quadro fixo no centro)
PLANOS = [
    (0.0,     bt(3),  1.55, 1.80, (0.3, 0.57, 0.42)),   # ministra, plano médio
    (bt(3),   bt(5),  2.55, 2.80, (3.0, 0.59, 0.36)),   # ministra, close (rosto + microfone)
    (bt(5),   bt(8),  1.05, 1.10, None),                # aberto: câmera passa para o teclado
    (bt(8),   bt(10), 3.90, 4.20, (7.0, 0.44, 0.505)),   # DETALHE mãos no teclado
    (bt(10),  bt(12), 1.30, 1.42, (8.5, 0.47, 0.44)),   # teclado + vozes
    (bt(12),  bt(15), 1.05, 1.08, None),                # aberto: volta para a ministra e segue para a banda
    (bt(15),  bt(17), 3.60, 3.90, (13.0, 0.60, 0.50)),  # DETALHE mão no violão
    (bt(17),  bt(19), 3.40, 3.70, (15.6, 0.45, 0.47)),  # DETALHE baixo
    (bt(19),  bt(21), 1.55, 1.70, (15.6, 0.30, 0.44)),  # violão + baixo
    (bt(21),  bt(24), 1.35, 1.45, (19.8, 0.70, 0.46)),  # baixo + bateria
    (bt(24),  bt(27), 3.70, 4.00, (19.8, 0.23, 0.45)),  # DETALHE violão
    (bt(27),  bt(30), 1.85, 2.15, (23.6, 0.43, 0.38)),  # violonista, plano médio fechado
    (bt(30),  bt(32), 3.30, 3.55, (26.0, 0.80, 0.49)),  # DETALHE baixo
    (bt(32),  bt(33), 1.05, 1.10, None),                # aberto (movimento)
    (bt(33),  bt(35), 2.80, 3.10, (28.2, 0.62, 0.47)),  # DETALHE bateria
    (bt(35),  bt(36), 1.05, 1.08, None),                # aberto: volta para a ministra
    (bt(36),  34.6,   1.40, 1.85, (32.5, 0.50, 0.45)),  # ministra, aproximação lenta até o fim
]
FIM = 2.3   # cartão final por cima do fim
# ---------- leitura em baixa para rastreio
def ler(w, h, fmt="gray", ch=1):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", IN, "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", fmt, "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(w * h * ch)
        if len(b) < w * h * ch: break
        yield np.frombuffer(b, np.uint8).reshape(h, w) if ch == 1 else np.frombuffer(b, np.uint8).reshape(h, w, ch)
baixa = list(ler(TW, TH)); N = len(baixa); DUR = N / FPS
def rastrear(ta, x, y, i0, i1):
    ia = min(int(round(ta * FPS)), N - 1); half = 34; busca = 60
    pos = {ia: (x * TW, y * TH)}
    for passo in (1, -1):
        cx, cy = pos[ia]; tpl = None
        fim = i1 if passo == 1 else i0
        for i in range(ia, fim + passo, passo):
            if not (0 <= i < N): break
            f = baixa[i]
            if tpl is None:
                x0, y0 = int(cx - half), int(cy - half); tpl = f[max(y0, 0):y0 + 2 * half, max(x0, 0):x0 + 2 * half].astype(np.float32); continue
            sx0, sy0 = int(max(cx - half - busca, 0)), int(max(cy - half - busca, 0))
            reg = f[sy0:int(min(cy + half + busca, TH)), sx0:int(min(cx + half + busca, TW))].astype(np.float32)
            if reg.shape[0] <= tpl.shape[0] or reg.shape[1] <= tpl.shape[1]: pos[i] = (cx, cy); continue
            r = cv2.matchTemplate(reg, tpl, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(r)
            if mv > 0.35:
                cx, cy = sx0 + ml[0] + tpl.shape[1] / 2, sy0 + ml[1] + tpl.shape[0] / 2
                nt = f[int(cy - tpl.shape[0] / 2):int(cy - tpl.shape[0] / 2) + tpl.shape[0], int(cx - tpl.shape[1] / 2):int(cx - tpl.shape[1] / 2) + tpl.shape[1]].astype(np.float32)
                if nt.shape == tpl.shape: tpl = 0.85 * tpl + 0.15 * nt
            pos[i] = (cx, cy)
    xs = np.array([pos.get(i, pos[ia])[0] for i in range(i0, i1 + 1)]); ys = np.array([pos.get(i, pos[ia])[1] for i in range(i0, i1 + 1)])
    k = np.exp(-0.5 * (np.arange(-12, 13) / 5.0) ** 2); k /= k.sum()
    sm = lambda v: np.convolve(np.pad(v, 12, mode="edge"), k, "valid")
    return sm(xs) / TW, sm(ys) / TH
trilhas = []
for (a, b, z0, z1, anc) in PLANOS:
    i0, i1 = int(round(a * FPS)), min(int(round(b * FPS)), N - 1)
    trilhas.append(rastrear(anc[0], anc[1], anc[2], i0, i1) if anc else None)
print("rastreio ok", N)
# ---------- texto
def smooth(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
def colar(fr, im, y, alfa):
    if alfa <= 0: return
    if alfa < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * alfa)))
    fr.alpha_composite(im, ((W - im.width) // 2, int(y)))
_tit = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); _d = ImageDraw.Draw(_tit)
espacado(_d, W / 2, 40, "CIDADE FORTE", IL(34), BRANCO, 14)
_d.text((W / 2, 170), "Louvor", font=SERIF_I(120), fill=AZUL_LUZ, anchor="mm")
_tit = sombra(_tit, r=18, op=0.75)
_lg = logo_branca(240)
_c2 = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); _d2 = ImageDraw.Draw(_c2)
espacado(_d2, W / 2, 20, "@CIDADEFORTECHURCH_", ISB(30), BRANCO, 5)
espacado(_d2, W / 2, 85, "CULTOS · QUI 20H · DOM 19H", IL(28), (205, 205, 210), 6)
def camada(t):
    fr = None
    if 0.5 <= t < 3.0:
        fr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); colar(fr, _tit, 1330, smooth((t - 0.5) / 0.6) * (1 - smooth((t - 2.4) / 0.6)))
    p = t - (DUR - FIM)
    if p >= 0:
        fr = Image.new("RGBA", (W, H), (0, 0, 0, int(235 * smooth(p / 0.9))))
        colar(fr, _lg, 760, smooth((p - 0.5) / 0.7)); colar(fr, _c2, 1080, smooth((p - 1.0) / 0.7))
    return fr
# ---------- render
AF = "highpass=f=40,acompressor=threshold=-18dB:ratio=2:attack=20:release=200,loudnorm=I=-14:TP=-1.2:LRA=9"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", IN,
    "-filter_complex", "[0:v]eq=contrast=1.07:saturation=0.9:gamma=0.97,colorbalance=bs=0.06:gs=0.01:rs=-0.03:rh=0.04:bh=-0.03,"
    "vignette=angle=PI/5,noise=alls=5:allf=t,format=yuv420p[v];"
    f"[1:a:0]{AF},afade=t=in:d=0.3,afade=t=out:st={DUR - 1.6:.2f}:d=1.6[a]",
    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-b:v", "8500k", "-maxrate", "11000k", "-bufsize", "20M",
    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i, f in enumerate(ler(SW, SH, "rgb24", 3)):
    t = i / FPS
    k = next((j for j, pl in enumerate(PLANOS) if pl[0] <= t < pl[1]), len(PLANOS) - 1)
    a, b, z0, z1, anc = PLANOS[k]; p = smooth((t - a) / max(b - a, 0.01)); z = z0 + (z1 - z0) * p
    if trilhas[k] is None: cx, cy = 0.5, 0.5
    else:
        xs, ys = trilhas[k]; j = min(max(i - int(round(a * FPS)), 0), len(xs) - 1); cx, cy = xs[j], ys[j]
    cw, ch = SW / z, SH / z
    x0 = min(max(cx * SW - cw / 2, 0), SW - cw); y0 = min(max(cy * SH - ch / 2, 0), SH - ch)
    crop = f[int(y0):int(y0 + ch), int(x0):int(x0 + cw)]
    out = cv2.resize(crop, (W, H), interpolation=cv2.INTER_AREA if z < 2 else cv2.INTER_LANCZOS4)
    if z >= 2: out = cv2.addWeighted(out, 1.35, cv2.GaussianBlur(out, (0, 0), 1.6), -0.35, 0)
    ov = camada(t)
    if ov is not None:
        im = Image.fromarray(out).convert("RGBA"); im.alpha_composite(ov); out = np.asarray(im.convert("RGB"))
    enc.stdin.write(np.ascontiguousarray(out).tobytes())
enc.stdin.close(); enc.wait(); print("ok", OUT, round(DUR, 2))
