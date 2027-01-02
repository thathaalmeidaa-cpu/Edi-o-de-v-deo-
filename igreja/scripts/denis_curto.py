"""Corte curto cinematográfico · Denis Aguilar (série "Não tenha medo do diabo").
O vídeo do Drive (464x832, 4:36) só tem fala limpa no começo (0–13s) e no fim (262.9–276s); o meio está abafado.
uso: python3 denis_curto.py ORIGINAL.mp4 PALAVRAS.json SAIDA.mp4"""
import sys, os, json, subprocess
import numpy as np
from PIL import Image, ImageDraw
_m2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"); src = open(_m2).read()
exec(src[:src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)))
IN, PAL, OUT = sys.argv[1:4]
FPS = 30; XF = 0.25; FIM = 5.0
SEG = [(0.0, 7.05), (10.5, 12.95), (262.95, 276.1)]     # autoridade no nome de Jesus / veio cumprir um propósito / tome a sua cruz
FIX = {"entrei": "crê", "para@4": "fará", "Ele,": None}
CROP = dict(cx=0.475, cy=0.0); ZOOMS = [1.35, 1.6, 1.45]   # um enquadramento por trecho (corte vira mudança de plano)
AF = ("highpass=f=90,afftdn=nf=-25,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3,"
      "acompressor=threshold=-20dB:ratio=3:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=8")
# ---- tempos de saída
off = []; t = 0.0
for k, (a, b) in enumerate(SEG): off.append(t); t += (b - a) - (XF if k < len(SEG) - 1 else 0)
DV = t; DUR = DV + FIM - 0.4
def mapa(s):
    for (a, b), o in zip(SEG, off):
        if a - 0.05 <= s <= b + 0.05: return s - a + o
words = []
for w in json.load(open(PAL)):
    tx = FIX.get(f'{w["w"]}@{int(w["a"])}', FIX.get(w["w"], w["w"]))
    if tx is None: continue
    if tx.startswith("-") and words: words[-1]["w"] += tx; words[-1]["b"] = mapa(w["b"]) or words[-1]["b"]; continue
    a, b = mapa(w["a"]), mapa(w["b"])
    if a is None or b is None: continue
    words.append(dict(w=tx, a=a, b=b))
# grupos de legenda: até 4 palavras, quebra em pontuação
grupos, g = [], []
for w in words:
    g.append(w)
    if len(g) >= 4 or w["w"][-1] in ".,?!": grupos.append(g); g = []
if g: grupos.append(g)
# ---- base de imagem (crop/zoom, cor de cinema) + áudio
fc = []; fa = []
for k, (a, b) in enumerate(SEG):
    z = ZOOMS[k]
    fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS},crop=iw/{z}:ih/{z}:(iw-ow)*{CROP['cx']}:(ih-oh)*{CROP['cy']},"
              f"scale=1080:1920:flags=lanczos,setsar=1[v{k}]")
    fa.append(f"[0:a:0]atrim={a}:{b},asetpts=PTS-STARTPTS[a{k}]")
fc += fa
vl, al = "v0", "a0"
for k in range(1, len(SEG)):
    fc.append(f"[{vl}][v{k}]xfade=transition=fade:duration={XF}:offset={off[k]:.3f}[vx{k}]")
    fc.append(f"[{al}][a{k}]acrossfade=d={XF}[ax{k}]"); vl, al = f"vx{k}", f"ax{k}"
fc.append(f"[{vl}]unsharp=5:5:0.8,eq=contrast=1.06:saturation=0.86:gamma=0.97,"
          f"colorbalance=bs=0.05:rs=-0.02:rh=0.03:bh=-0.02,noise=alls=6:allf=t,format=yuv420p[vb]")
fc.append(f"[{al}]{AF},afade=t=out:st={DV - 0.6:.2f}:d=0.6,apad=pad_dur={FIM}[ab]")
base = OUT + ".base.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", IN, "-filter_complex", ";".join(fc), "-map", "[vb]", "-map", "[ab]",
                "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", base], check=True)
# ---- camada de texto
def colar(fr, im, y, alfa):
    if alfa <= 0: return
    if alfa < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * alfa)))
    fr.alpha_composite(im, ((W - im.width) // 2, int(y)))
def legenda(t):
    for gi, g in enumerate(grupos):
        fim = grupos[gi + 1][0]["a"] if gi + 1 < len(grupos) else g[-1]["b"] + 0.4
        if g[0]["a"] - 0.05 <= t < min(fim, g[-1]["b"] + 0.6):
            im = Image.new("RGBA", (W, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = IM(50)
            tot = sum(d.textlength(w["w"] + " ", font=f) for w in g); x = (W - tot) / 2
            atual = ([w for w in g if w["a"] <= t] or [None])[-1]
            for w in g:
                d.text((x, 40), w["w"], font=f, fill=AZUL_LUZ if w is atual else BRANCO); x += d.textlength(w["w"] + " ", font=f)
            return sombra(im, r=10, op=0.8)
IM = lambda s: ImageFont.truetype(INTER + "Inter-Medium.otf", s)
def abertura(t):
    if t > 3.2: return None
    al = smooth(t / 0.5) * (1 - smooth((t - 2.6) / 0.6))
    im = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    espacado(d, W / 2, 200, "DENIS AGUILAR", IL(36), BRANCO, 12)
    return sombra(im, r=16, op=0.75), al
def cartao(p):
    fr = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * smooth(p / 0.6))))
    colar(fr, logo_branca(240), 560, smooth((p - 0.3) / 0.7))
    im = Image.new("RGBA", (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, ln in enumerate(["“Se alguém quiser acompanhar-me,", "negue-se a si mesmo, tome", "diariamente a sua cruz e siga-me.”"]):
        d.text((W / 2, 60 + k * 86), ln, font=SERIF_I(58), fill=BRANCO, anchor="mm")
    d.line((W / 2 - 40, 315, W / 2 + 40, 315), fill=AZUL_LUZ, width=3)
    espacado(d, W / 2, 340, "LUCAS 9:23", IL(30), AZUL_LUZ, 9)
    colar(fr, sombra(im), 990, smooth((p - 0.7) / 0.7))
    im2 = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); d2 = ImageDraw.Draw(im2)
    espacado(d2, W / 2, 20, "@CIDADEFORTECHURCH_", ISB(30), BRANCO, 5)
    espacado(d2, W / 2, 85, "CULTOS · QUI 20H · DOM 19H", IL(28), (200, 200, 205), 6)
    colar(fr, im2, 1400, smooth((p - 1.2) / 0.7))
    return fr
def smooth(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", base, "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-filter_complex", f"[0:v]tpad=stop_mode=clone:stop_duration={FIM}[b];[b][1:v]overlay=0:0,vignette=angle=PI/5,format=yuv420p[v]",
    "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "slow", "-b:v", "9000k", "-maxrate", "11000k", "-bufsize", "18M",
    "-c:a", "copy", "-t", f"{DUR:.2f}", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
vazio = Image.new("RGBA", (W, H), (0, 0, 0, 0))
for i in range(int(DUR * FPS) + 1):
    t = i / FPS
    if t >= DV - 0.4: fr = cartao(t - (DV - 0.4))
    else:
        fr = vazio.copy(); ab = abertura(t)
        if ab: colar(fr, ab[0], 1160, ab[1])
        lg = legenda(t)
        if lg is not None and t > 0.3: fr.alpha_composite(lg, (-30, 1380))
    enc.stdin.write(fr.tobytes())
enc.stdin.close(); enc.wait(); os.remove(base); print("ok", OUT, round(DUR, 2))
