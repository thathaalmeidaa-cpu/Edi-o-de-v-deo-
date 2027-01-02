"""Capa do vídeo Culto da Virada 2027 (1080x1920) com foto de família.
A foto fica na qualidade original (só redimensionada, sem filtro); só o fundo/extensão e um véu escuro embaixo recebem tratamento.
Título dentro da área central 1080x1440 (o recorte do grid do perfil).
uso: python3 capa_virada.py FOTO SAIDA.jpg [y_foto]"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
_m2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"); _src = open(_m2).read()
_g = {}; exec(_src[:_src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)), _g)
IL, ISB, SERIF_I, BRANCO, AZUL, sombra, espacado = _g["IL"], _g["ISB"], _g["SERIF_I"], _g["BRANCO"], _g["AZUL_LUZ"], _g["sombra"], _g["espacado"]
try:
    import pillow_heif; pillow_heif.register_heif_opener()
except ImportError: pass
FOTO, OUT = sys.argv[1:3]; YF = int(sys.argv[3]) if len(sys.argv) > 3 else 0
TOPO = len(sys.argv) > 4 and sys.argv[4] == "topo"      # título no alto (foto com pessoas embaixo)
BAIXO = len(sys.argv) > 4 and sys.argv[4] == "baixo"   # título mais embaixo, sobre o piso
DY = -940 if TOPO else (60 if BAIXO else 0)
W, H = 1080, 1920; OURO = (242, 196, 110)
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textura_ouro.png")

def ouro_txt(txt, font, sp):
    c = Image.new("L", (W + 200, 700), 0); espacado(ImageDraw.Draw(c), (W + 200) / 2, 200, txt, font, 255, sp)
    x0, y0, x1, y1 = c.getbbox(); m = 80; c = c.crop((x0 - m, y0 - m, x1 + m, y1 + m))
    tex = Image.open(TEX).convert("RGB"); s = max(c.width / tex.width, c.height / tex.height) * 1.05
    tex = tex.resize((int(tex.width * s) + 1, int(tex.height * s) + 1), Image.LANCZOS).crop((0, 0, c.width, c.height))
    a = (np.asarray(tex).astype(np.float32) - 128) * 1.25 + 122
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA"); im.putalpha(c)
    fio = Image.new("RGBA", c.size, (120, 80, 30, 255)); fio.putalpha(c.filter(ImageFilter.MaxFilter(3))); fio.alpha_composite(im); return fio
def brilho(im, cor, r, f):
    g = im.filter(ImageFilter.GaussianBlur(r)); c = Image.new("RGBA", im.size, cor + (0,)); c.putalpha(g.split()[3].point(lambda v: min(255, int(v * f)))); return c

foto = ImageOps.exif_transpose(Image.open(FOTO)).convert("RGB")
foto = foto.resize((W, round(foto.height * W / foto.width)), Image.LANCZOS)      # qualidade original, sem filtro
fh = foto.height
# fundo: extensão da própria foto, desfocada e escurecida (só o fundo é tratado)
fundo = foto.resize((W, H), Image.BICUBIC, box=(0, fh * 0.55, W, fh)).filter(ImageFilter.GaussianBlur(40))
fa = np.asarray(fundo).astype(np.float32) * 0.28; fa[..., 2] += 10
cv = Image.fromarray(np.clip(fa, 0, 255).astype(np.uint8)).convert("RGBA")
# foto com borda inferior suave
m = np.ones((fh, 1), np.float32); fade = 260; m[fh - fade:] = np.linspace(1, 0, fade)[:, None] ** 1.2
mask = Image.fromarray((m * 255 * np.ones((1, W))).astype(np.uint8))
fr = foto.convert("RGBA"); fr.putalpha(mask); cv.alpha_composite(fr, (0, YF))
# véu escuro atrás do título (sobre corpos/chão, longe dos rostos)
ys = np.arange(H, dtype=np.float32)[:, None]
if TOPO:
    veu = np.clip((900 - ys) / 620, 0, 1) ** 1.3 * 0.82; topo = np.clip((ys - 1640) / 280, 0, 1) * 0.6
else:
    v0 = 1120 if BAIXO else 1000
    veu = np.clip((ys - v0) / 420, 0, 1) ** 1.4 * 0.88; topo = np.clip((140 - ys) / 140, 0, 1) * 0.35
al = np.maximum(veu, topo)
v = Image.new("RGBA", (W, H), (6, 8, 16, 255)); v.putalpha(Image.fromarray((al * 255 * np.ones((1, W))).astype(np.uint8))); cv.alpha_composite(v)

def camada(fn, h):
    t = Image.new("RGBA", (W, h), (0, 0, 0, 0)); fn(ImageDraw.Draw(t)); return t
culto = sombra(camada(lambda d: espacado(d, W / 2, 20, "CULTO DA", IL(54), BRANCO, 24), 100), 12, .85)
virada = camada(lambda d: d.text((W / 2, 130), "Virada", font=SERIF_I(230), fill=AZUL, anchor="mm"), 280)
ano = ouro_txt("2027", ISB(170), 34)
cv.alpha_composite(culto, (-36, 1235 + DY - 36))
cv.alpha_composite(brilho(virada, AZUL, 26, .6), (0, 1290 + DY)); cv.alpha_composite(sombra(virada, 14, .6), (-42, 1290 + DY - 42))
ax = (W - ano.width) // 2; ay = 1530 + DY - 66; cv.alpha_composite(brilho(ano, OURO, 28, .55), (ax, ay)); cv.alpha_composite(sombra(ano, 12, .7), (ax - 36, ay - 36))
ass = camada(lambda d: (d.line((W / 2 - 40, 8, W / 2 + 40, 8), fill=AZUL, width=3), espacado(d, W / 2, 30, "CIDADE FORTE CHURCH", IL(30), BRANCO, 10)), 90)
cv.alpha_composite(sombra(ass, 8, .8), (-24, 1725 + (40 if BAIXO else 0) - 24))
cv.convert("RGB").save(OUT, quality=95)
print("ok", OUT, "foto", foto.size)
