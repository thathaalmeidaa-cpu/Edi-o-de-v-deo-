"""Cortes de pregação (1080x1920) a partir de plano aberto em 4K vertical:
 - pausas longas removidas (cortes secos), cada trecho vira um plano com enquadramento próprio no pregador
   (rastreio da camisa clara), alternando plano médio (2x = pixel nativo do 4K) e fechado (2,6x)
 - título-gancho nos primeiros segundos, legenda palavra a palavra, CIDADE FORTE CHURCH, cartão final
uso: python3 pregacao.py VIDEO PAL.json CHAVE TRACK.json CHAVE_TRACK INICIO FIM "TÍTULO|linha 2" SAIDA.mp4 [prev t1,t2]
"""
import sys, os, json, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
_m2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"); _src = open(_m2).read()
_g = {}; exec(_src[:_src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)), _g)
IL, ISB, SERIF_I, BRANCO, AZUL, sombra, espacado = _g["IL"], _g["ISB"], _g["SERIF_I"], _g["BRANCO"], _g["AZUL_LUZ"], _g["sombra"], _g["espacado"]
IM = lambda s: ImageFont.truetype(_g["INTER"] + "Inter-Medium.otf", s)
VID, PALF, PK, TRF, TK, A, B, TIT, OUT = sys.argv[1:10]; A, B = float(A), float(B)
PREV = sys.argv[11] if len(sys.argv) > 11 and sys.argv[10] == "prev" else None
W, H, FPS = 1080, 1920, 30
SW, SH = 2160, 3840
D_FIM, D_TIT = 3.0, 4.2

# correções da transcrição (palavra@tempo -> texto; "" some)
FIX = {"Thales@20.38": "Thalles", "a@57.08": "aos", "Coríntio@57.22": "Coríntios", "5,@57.44": "5:17,", "17,@57.76": "",
       "pé@111.66": "perto", "Céu@115.96": "centro", "Sua@116.16": "sua", "História,@116.32": "história,",
       "Céu@118.54": "centro", "Sua@118.74": "sua", "História,@118.88": "história,"}
pal = [(s, e, FIX.get(f"{w}@{s}", w)) for s, e, w in json.load(open(PALF))[PK] if A - 0.05 <= s < B]
TRK = json.load(open(TRF))[TK]

# ---------- trechos sem pausas longas ----------
pecas = []; ini = max(A, pal[0][0] - 0.2)
for i in range(len(pal) - 1):
    if pal[i + 1][0] - pal[i][1] > 0.75:
        pecas.append([ini, pal[i][1] + 0.22]); ini = pal[i + 1][0] - 0.15
pecas.append([ini, min(B, pal[-1][1] + 0.5)])
planos = []
for a, b in pecas:                       # trechos longos viram mais de um plano, cortando numa respiração
    fila = [(a, b)]
    while fila:
        a2, b2 = fila.pop(0)
        if b2 - a2 <= 9.0: planos.append([a2, b2]); continue
        gaps = [(pal[i + 1][0] - pal[i][1], (pal[i][1] + pal[i + 1][0]) / 2) for i in range(len(pal) - 1) if a2 + 3 < pal[i][1] < b2 - 3]
        if not gaps: planos.append([a2, b2]); continue
        meio = (a2 + b2) / 2; c = max(gaps, key=lambda g: g[0] - abs(g[1] - meio) * 0.02)[1]
        fila[:0] = [(a2, c), (c, b2)]
planos.sort()
# enquadramento de cada plano
def trk(t0, t1):
    pts = [p for p in TRK[int(t0 * 2):int(t1 * 2) + 1] if p[0] is not None]
    if not pts: return .5, .3, 0, 1
    xs = np.array([p[0] for p in pts]); ys = np.array([p[1] for p in pts]); n = np.array([p[2] for p in pts])
    return float(np.median(xs)), float(np.median(ys)), float(np.percentile(xs, 90) - np.percentile(xs, 10)), float(np.median(n))
NMED = float(np.median([p[2] for p in TRK if p[2]]))
alt = 0
for k, p in enumerate(planos):
    x, y, spread, n = trk(*p)
    if p[0] - planos[0][0] < D_TIT + 0.3: z = 1.6   # abertura: mais aberto, com espaço p/ o título acima da cabeça
    elif n > 2.2 * NMED: z = 1.0                # câmera já estava fechada nele
    elif spread > 0.15: z = 1.5               # ele anda: plano mais aberto
    else: z = (2.0, 2.6)[alt % 2]; alt += 1
    cw, ch = SW / z, SH / z
    cx = min(max(x * SW - cw / 2, 0), SW - cw)
    cy = min(max(y * SH - (0.44 if z < 1.8 else 0.27 if z < 2.3 else 0.31) * ch, 0), SH - ch) if z > 1 else 0
    p += [z, int(cx), int(cy), int(cw), int(ch)]
# linha do tempo
T0 = []; t = 0
for p in planos: T0.append(t); t += p[1] - p[0]
DV = t; DUR = DV + D_FIM
def src2tl(s):
    for (a, b, *_), t0 in zip(planos, T0):
        if a - 0.01 <= s <= b + 0.01: return t0 + s - a
    return None

# ---------- legenda ----------
pl = []
for s, e, w in pal:
    if not w: continue
    ts = src2tl(s)
    if ts is None: continue
    te = src2tl(min(e, s + 1.2)) or ts + 0.3
    pl.append({"w": w, "a": ts, "b": max(te, ts + 0.1)})
grupos, g = [], []
for i, w in enumerate(pl):
    g.append(w)
    nxt = pl[i + 1] if i + 1 < len(pl) else None
    largura = sum(len(x["w"]) + 1 for x in g)
    if len(g) == 4 or largura > 24 or w["w"][-1] in ".,?!" or nxt is None or nxt["a"] - w["b"] > 0.6: grupos.append(g); g = []
def legenda(t):
    for gi, g in enumerate(grupos):
        prox = grupos[gi + 1][0]["a"] if gi + 1 < len(grupos) else 1e9
        if g[0]["a"] - 0.05 <= t < min(prox, g[-1]["b"] + 0.5):
            im = Image.new("RGBA", (W, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = IM(58)
            tot = sum(d.textlength(w["w"] + " ", font=f) for w in g); x = (W - tot) / 2
            atual = ([w for w in g if w["a"] <= t] or [None])[-1]
            for w in g:
                d.text((x, 40), w["w"], font=f, fill=AZUL if w is atual else BRANCO); x += d.textlength(w["w"] + " ", font=f)
            return sombra(im, r=10, op=0.9)

# ---------- artes ----------
def sm(p): p = max(0.0, min(1.0, float(p))); return p * p * (3 - 2 * p)
def colar(fr, im, x, y, a):
    if a <= 0: return
    if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(x), int(y)))
_ys = np.arange(H, dtype=np.float32)[:, None] / H
def grad(top, base, forca):
    a = np.maximum(np.clip((top - _ys) / top, 0, 1) ** 1.3, np.clip((_ys - (1 - base)) / base, 0, 1) ** 1.2) * forca
    m = Image.new("RGBA", (W, H), (0, 0, 0, 255)); m.putalpha(Image.fromarray((a * 255 * np.ones((1, W))).astype(np.uint8))); return m
GRAD = grad(0.001, 0.36, 0.7); GRAD_T = grad(0.34, 0.001, 0.75)
def txt_tit():
    l1, l2 = (TIT.split("|") + [""])[:2]
    t = Image.new("RGBA", (W, 460), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    espacado(d, W / 2, 40, "CULTO DA VIRADA · PR. PEDRO HENRIQUE", IL(28), BRANCO, 8)
    d.line((W / 2 - 40, 95, W / 2 + 40, 95), fill=AZUL, width=3)
    sz = 104
    while max(d.textlength(l1, font=SERIF_I(sz)), d.textlength(l2, font=SERIF_I(sz))) > 960: sz -= 4
    d.text((W / 2, 200), l1, font=SERIF_I(sz), fill=BRANCO, anchor="mm")
    d.text((W / 2, 200 + sz * 1.1), l2, font=SERIF_I(sz), fill=AZUL, anchor="mm")
    return sombra(t, r=16, op=0.85)
TITIM = txt_tit()
LOGO = _g["logo_branca"](300)
def _assin():
    t = Image.new("RGBA", (W, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    espacado(d, W / 2, 30, "CIDADE FORTE CHURCH", IL(28), (230, 233, 240), 9)
    return sombra(t, r=8, op=0.85).crop((24, 24, 24 + W, 24 + 90))
ASSIN = _assin()
def fim_card(p):
    fr = Image.new("RGBA", (W, H), (8, 10, 16, 255))
    colar(fr, LOGO, (W - LOGO.width) // 2, 520, sm(p / 0.5))
    t = Image.new("RGBA", (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    espacado(d, W / 2, 20, "CIDADE FORTE CHURCH", IL(36), BRANCO, 12)
    d.line((W / 2 - 45, 100, W / 2 + 45, 100), fill=AZUL, width=3)
    d.text((W / 2, 190), "Quinta · 20h", font=SERIF_I(84), fill=BRANCO, anchor="mm")
    d.text((W / 2, 300), "Domingo · 19h", font=SERIF_I(84), fill=BRANCO, anchor="mm")
    espacado(d, W / 2, 400, "@CIDADEFORTECHURCH_", ISB(32), AZUL, 6)
    colar(fr, t, 0, 1000, sm((p - 0.35) / 0.5))
    return fr

# ---------- quadros ----------
def frames_plano(p, n):
    a, b, z, cx, cy, cw, ch = p
    vf = f"fps={FPS},crop={cw}:{ch}:{cx}:{cy},scale={int(W*1.03)}:{int(H*1.03)}:flags=lanczos"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-i", VID, "-t", f"{n / FPS + 0.2:.3f}", "-vf", vf, "-an",
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    WW, HH = int(W * 1.03), int(H * 1.03); last = None
    for i in range(n):
        buf = pr.stdout.read(WW * HH * 3)
        if len(buf) == WW * HH * 3: last = Image.frombytes("RGB", (WW, HH), buf)
        k = (WW / W) - (WW / W - 1) * i / max(1, n - 1)   # aproximação lenta dentro do plano
        w2, h2 = W * k, H * k
        yield last.resize((W, H), Image.BILINEAR, box=((WW - w2) / 2, (HH - h2) * 0.4, (WW + w2) / 2, (HH - h2) * 0.4 + h2))
    pr.kill()
def frames():
    f0 = 0
    for p, t0 in zip(planos, T0):
        f1 = int(round((t0 + p[1] - p[0]) * FPS)); n = f1 - f0
        for i, base in enumerate(frames_plano(p, n)):
            t = (f0 + i) / FPS
            fr = base.convert("RGBA"); fr.alpha_composite(GRAD)
            if t < D_TIT + 0.5:
                a = sm(t / 0.5) * (1 - sm((t - D_TIT) / 0.5)); fr.alpha_composite(Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 0)), GRAD_T, a))
                colar(fr, TITIM, (W - TITIM.width) // 2, 130 + 20 * (1 - sm(t / 0.6)), a)
            leg = legenda(t)
            if leg is not None: colar(fr, leg, (W - leg.width) // 2, 1440, 1)
            colar(fr, ASSIN, 0, 1760, 1)
            yield t, fr
        f0 = f1
    ult = fr
    for i in range(int(round(DUR * FPS)) - f0):
        t = (f0 + i) / FPS; p = t - DV
        yield t, Image.blend(ult, fim_card(p), sm(p / 0.4))

LIMPA = ("highpass=f=90,lowpass=f=12500,afftdn=nf=-28:nr=10:tn=1,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3000:t=q:w=1.2:g=2,"
         "deesser=i=0.35,acompressor=threshold=-20dB:ratio=3:attack=8:release=200:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=7")
def audio(T):
    fc = []
    for i, (a, b, *_) in enumerate(planos):
        fc.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-0.03:.3f}:d=0.03[p{i}]")
    fc.append("".join(f"[p{i}]" for i in range(len(planos))) + f"concat=n={len(planos)}:v=0:a=1,aresample=48000,{LIMPA},"
              f"afade=t=out:st={DV-0.4:.2f}:d=0.4,apad=whole_dur={DUR:.2f}[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VID, "-filter_complex", ";".join(fc), "-map", "[a]", "-t", f"{DUR:.2f}", f"{T}/a.wav"], check=True)

if __name__ == "__main__":
    print(f"planos {len(planos)}  duração {DUR:.1f}s (fala {DV:.1f}s de {B-A:.1f}s)")
    if PREV:
        alvo = [float(x) for x in PREV.split(",")]
        for t, fr in frames():
            for x in alvo:
                if abs(t - x) < 0.5 / FPS: fr.convert("RGB").save(f"prev_{x}.jpg", quality=88)
            if t > max(alvo): break
        sys.exit()
    T = tempfile.mkdtemp(); audio(T)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", f"{T}/a.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for t, fr in frames(): enc.stdin.write(fr.convert("RGB").tobytes())
    enc.stdin.close(); enc.wait(); print("ok", DUR)
