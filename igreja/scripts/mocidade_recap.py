"""Vídeo-resumo da confraternização "Mocidade Forte Conect" (Reels 1080x1920).
Cortes rápidos por momento do dia + rótulos no estilo da igreja (versalete fino + serifa itálica azul).
Som: ambiente baixo; falas importantes (quiz, oração, bingo) mais altas. Música entra no Instagram.
uso: python3 mocidade_recap.py PASTA_MOCIDADE SAIDA.mp4
"""
import sys, os, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

M, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1080, 1920, 30
TMP = os.path.join(os.path.dirname(os.path.abspath(OUT)), "_seg"); os.makedirs(TMP, exist_ok=True)
INTER = "/usr/share/fonts/opentype/inter/"
PF = os.path.join(os.path.dirname(__file__), "..", "..", "edita-ai", "fontes", "pf1.ttf")
IL = lambda s: ImageFont.truetype(INTER + "Inter-Light.otf", s)
ISB = lambda s: ImageFont.truetype(INTER + "Inter-SemiBold.otf", s)
SERIF_I = lambda s: ImageFont.truetype(PF, s)
BRANCO = (255, 255, 255); AZUL_LUZ = (120, 165, 255)
LOGO = os.path.join(os.path.dirname(__file__), "..", "marca", "logo_preta.png")
V = lambda n: os.path.join(M, "raw", n)
F = lambda n: os.path.join(M, "fotos", n)

# (tipo, arquivo, início, duração, som, rótulo)   tipo v = vídeo, f = foto (zoom lento)
# som: "amb" = ambiente baixo, "fala" = fala em destaque, ("de", arquivo, início) = foto com ambiente de outro vídeo
CLIPS = [
    ("v", V("IMG_7133.mov"), 0.0, 2.6, "amb", "abertura"),
    ("f", F("IMG_7159_c.jpg"), 0, 2.0, ("de", V("IMG_7133.mov"), 2.6), None),
    ("v", V("IMG_7121.mov"), 1.2, 2.8, "amb", ("", "café da manhã")),
    ("v", V("IMG_7123.mov"), 0.2, 2.0, "amb", None),
    ("v", V("IMG_7124.mov"), 0.3, 2.3, "amb", ("", "piscina")),
    ("f", F("IMG_7129_c.jpg"), 0, 1.6, ("de", V("IMG_7124.mov"), 2.6), None),
    ("v", V("IMG_7169.mov"), 0.5, 2.0, "amb", None),
    ("v", V("IMG_7135.mov"), 4.6, 2.6, "fala", ("", "quiz bíblico")),
    ("v", V("IMG_7135.mov"), 7.6, 2.8, "fala", None),
    ("v", V("IMG_7135.mov"), 0.0, 2.8, "fala", ("", "torta na cara")),
    ("v", V("torta1.mp4"), 17.0, 3.6, "fala", None),
    ("v", V("IMG_7135.mov"), 12.6, 2.4, "fala", None),
    ("v", V("torta3.mp4"), 4.6, 3.3, "fala", None),
    ("v", V("torta2.mp4"), 15.6, 3.0, "fala", None),
    ("v", V("IMG_7135.mov"), 33.0, 3.55, "fala", None),
    ("v", V("torta1.mp4"), 28.0, 2.4, "fala", None),
    ("v", V("IMG_7132.mov"), 0.5, 2.4, "amb", ("", "brincadeira")),
    ("v", V("IMG_7141.mov"), 0.0, 3.3, "fala", ("", "oração")),
    ("f", F("IMG_7154_c.jpg"), 0, 1.6, ("de", V("IMG_7139.mov"), 0.0), ("", "almoço")),
    ("v", V("IMG_7139.mov"), 0.6, 2.4, "amb", None),
    ("v", V("IMG_7142.mov"), 0.2, 2.2, "amb", None),
    ("v", V("IMG_7140.mov"), 0.0, 2.2, "fala", None),
    ("v", V("IMG_7158.mov"), 0.3, 2.4, "amb", ("", "dinâmica")),
    ("v", V("IMG_7162.mov"), 0.0, 3.4, "fala", None),
    ("f", F("IMG_7160_c.jpg"), 0, 1.6, ("de", V("IMG_7162.mov"), 3.4), None),
    ("v", V("IMG_7162.mov"), 172.8, 7.0, "fala", None),
    ("v", V("IMG_7162.mov"), 207.0, 4.0, "fala", None),
    ("v", V("ad4f.mp4"), 8.0, 3.4, "amb", ("", "açaí")),
    ("v", V("IMG_7164.mov"), 0.0, 3.2, "amb", ("", "cansados e felizes")),
    ("v", V("IMG_7163.mov"), 0.8, 2.0, "amb", None),
]
FIM = 5.0   # cartão final (versículo do cartão do evento + logo)

def sh(cmd): subprocess.run(cmd, check=True)

def seg(i, c):
    tipo, src, a, d, som, _ = c
    nf = round(d * FPS); d = nf / FPS; p = f"{TMP}/s{i:02d}.mov"
    grade = "eq=contrast=1.05:saturation=1.08:brightness=0.01,colorbalance=rm=0.02:bm=-0.01"
    if tipo == "v":
        vin = ["-ss", f"{a:.3f}", "-t", f"{d + 0.2:.3f}", "-i", src]
        vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},{grade}"
        asrc = vin; aidx = 0
        tem_som = "audio" in subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", src], capture_output=True, text=True).stdout
        if not tem_som: asrc = ["-f", "lavfi", "-t", f"{d + 0.2:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]; aidx = 1
    else:
        vin = ["-loop", "1", "-t", f"{d + 0.2:.3f}", "-i", src]
        vf = (f"crop=iw:iw*16/9,scale=1620:2880,zoompan=z='1+0.06*on/{nf}':d={nf}:s={W}x{H}:fps={FPS}"
              f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)',{grade}") if Image.open(src).height / Image.open(src).width >= 16 / 9 else \
             (f"crop=ih*9/16:ih,scale=1620:2880,zoompan=z='1+0.06*on/{nf}':d={nf}:s={W}x{H}:fps={FPS}"
              f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)',{grade}")
        _, asrc_f, asrc_a = som; asrc = ["-ss", f"{asrc_a:.3f}", "-t", f"{d + 0.2:.3f}", "-i", asrc_f]; aidx = 1
        som = "amb"
    nivel = "volume=1.0" if som == "fala" else "volume=0.45"
    af = f"loudnorm=I=-18:TP=-2:LRA=7,{nivel},afade=t=in:d=0.06,afade=t=out:st={d - 0.08:.3f}:d=0.08,apad,atrim=0:{d:.6f}"
    if aidx == 1 and som == "amb" and tipo == "v": af = f"apad,atrim=0:{d:.6f}"
    cmd = ["ffmpeg", "-v", "error", "-y"] + vin + (asrc if aidx == 1 else []) + \
          ["-map", "0:v:0", "-map", f"{aidx}:a:0", "-vf", vf, "-af", af, "-frames:v", str(nf),
           "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", p]
    sh(cmd); return p, d

# ---------------- textos ----------------
def smooth(p): p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
def espacado(d, cx, y, txt, font, fill, sp):
    tw = sum(d.textlength(c, font=font) for c in txt) + sp * (len(txt) - 1); x = cx - tw / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + sp
def sombra(img, r=14, op=0.6):
    pad = r * 3
    big = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    s = Image.new("RGBA", img.size, (0, 0, 0, 255)); s.putalpha(img.split()[3].point(lambda v: int(v * op)))
    big.paste(s, (pad, pad + 3), s); big = big.filter(ImageFilter.GaussianBlur(r)); big.alpha_composite(img, (pad, pad)); return big
def logo_branca(w):
    lg = Image.open(LOGO).convert("RGBA"); a = lg.split()[3]; wh = Image.new("RGBA", lg.size, BRANCO + (255,)); wh.putalpha(a)
    return wh.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
def colar(fr, im, cy, al, dy=0):
    if al <= 0.01: return
    im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * al)))
    fr.alpha_composite(im, ((W - im.width) // 2, int(cy - im.height / 2 + dy)))
_cache = {}
def rotulo(cima, baixo):
    if (cima, baixo) not in _cache:
        im = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if cima: espacado(d, W / 2, 30, cima, IL(40), BRANCO, 10)
        sz = 110
        while d.textlength(baixo, font=SERIF_I(sz)) > 940: sz -= 4
        d.text((W / 2, 165), baixo, font=SERIF_I(sz), fill=AZUL_LUZ, anchor="mm")
        _cache[(cima, baixo)] = sombra(im, r=16, op=0.7)
    return _cache[(cima, baixo)]
def titulo():
    im = Image.new("RGBA", (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    espacado(d, W / 2, 20, "CONFRATERNIZAÇÃO", IL(42), BRANCO, 12)
    d.text((W / 2, 175), "Mocidade", font=SERIF_I(150), fill=AZUL_LUZ, anchor="mm")
    d.text((W / 2, 330), "Forte", font=SERIF_I(150), fill=AZUL_LUZ, anchor="mm")
    d.line((W / 2 - 45, 440, W / 2 + 45, 440), fill=AZUL_LUZ, width=3)
    espacado(d, W / 2, 462, "CONECT", IL(32), BRANCO, 14)
    return sombra(im, r=20, op=0.75)
TIT = titulo()
_g = np.clip((np.arange(H) - 1000) / 700, 0, 1) ** 1.1 * 190
GRAD = Image.new("RGBA", (W, H), (0, 0, 0, 255)); GRAD.putalpha(Image.fromarray(np.repeat(_g[:, None], W, 1).astype(np.uint8), "L"))
_gt = np.clip((np.arange(H) - 650) / 500, 0, 1) ** 1.0 * 150
GRADT = Image.new("RGBA", (W, H), (0, 0, 0, 255)); GRADT.putalpha(Image.fromarray(np.repeat(_gt[:, None], W, 1).astype(np.uint8), "L"))

def cartao_final(p):
    fr = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * smooth(p / 0.6))))
    colar(fr, logo_branca(260), 560, smooth((p - 0.3) / 0.7))
    im = Image.new("RGBA", (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, ln in enumerate(["“Consagre ao Senhor tudo o que", "você faz, e os seus planos", "serão bem-sucedidos.”"]):
        d.text((W / 2, 60 + k * 88), ln, font=SERIF_I(62), fill=BRANCO, anchor="mm")
    d.line((W / 2 - 40, 320, W / 2 + 40, 320), fill=AZUL_LUZ, width=3)
    espacado(d, W / 2, 345, "PROVÉRBIOS 16:3", IL(30), AZUL_LUZ, 9)
    colar(fr, sombra(im), 1010, smooth((p - 0.7) / 0.7))
    im2 = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); d2 = ImageDraw.Draw(im2)
    espacado(d2, W / 2, 20, "MOCIDADE FORTE · @CIDADEFORTECHURCH_", ISB(30), BRANCO, 5)
    espacado(d2, W / 2, 85, "CULTOS · QUI 20H · DOM 19H", IL(28), (200, 200, 205), 6)
    colar(fr, im2, 1400, smooth((p - 1.2) / 0.7))
    return fr

def texto(t, marcas, dur_videos):
    if t >= dur_videos - 0.4: return cartao_final(t - (dur_videos - 0.4))
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for a, b, rot in marcas:
        if a <= t < b:
            al = min(smooth((t - a) / 0.35), smooth((b - t) / 0.35))
            if rot == "abertura":
                g = GRADT.copy(); g.putalpha(g.split()[3].point(lambda v: int(v * al))); fr.alpha_composite(g)
                colar(fr, TIT, 1250, al, dy=20 * (1 - smooth((t - a) / 0.6)))
            else:
                g = GRAD.copy(); g.putalpha(g.split()[3].point(lambda v: int(v * al))); fr.alpha_composite(g)
                colar(fr, rotulo(*rot), 1440, al, dy=16 * (1 - smooth((t - a) / 0.5)))
    return fr

if __name__ == "__main__":
    partes = []; marcas = []; t = 0.0
    for i, c in enumerate(CLIPS):
        p, d = seg(i, c); partes.append(p)
        if c[5]: marcas.append((t + 0.15, t + (2.45 if c[5] == "abertura" else min(d, 2.4) - 0.1), c[5]))
        t += d
    DV = t; DUR = DV + FIM - 0.4
    # fim: segura o último quadro enquanto o cartão aparece
    open(f"{TMP}/l.txt", "w").write("".join(f"file '{p}'\n" for p in partes))
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/l.txt", "-c", "copy", f"{TMP}/base.mov"])
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", f"{TMP}/base.mov", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-filter_complex", f"[0:v]tpad=stop_mode=clone:stop_duration={FIM}[b];[b][1:v]overlay=0:0,format=yuv420p,vignette=angle=PI/6[v];"
                           f"[0:a]apad,atrim=0:{DUR:.3f},afade=t=out:st={DV - 0.6:.3f}:d=1.4,volume=4dB,alimiter=limit=0.84:attack=5:release=80:level=false[a]",
                           "-map", "[v]", "-map", "[a]", "-t", f"{DUR:.3f}", "-c:v", "libx264", "-b:v", "5200k", "-maxrate", "8000k", "-bufsize", "16000k",
                           "-preset", "medium", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for k in range(int(round(DUR * FPS))):
        pr.stdin.write(texto(k / FPS, marcas, DV).tobytes())
    pr.stdin.close(); pr.wait()
    json.dump({"marcas": [(a, b, str(r)) for a, b, r in marcas], "DV": DV, "DUR": DUR}, open(f"{TMP}/marcas.json", "w"), ensure_ascii=False)
    print("ok", round(DUR, 2))
