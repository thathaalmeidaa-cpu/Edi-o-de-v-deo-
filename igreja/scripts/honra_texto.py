"""Camadas de texto (1080x1920 RGBA) para o story "Momento de Honra" · Pr. Claudinei Antunes.
uso: python3 honra_texto.py PASTA  -> gera texto_horizontal.png e texto_vertical.png"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1]; W, H = 1080, 1920
INTER = "/usr/share/fonts/opentype/inter/"
PF = os.path.join(os.path.dirname(__file__), "..", "..", "edita-ai", "fontes", "pf1.ttf")
IL = lambda s: ImageFont.truetype(INTER + "Inter-Light.otf", s)
ISB = lambda s: ImageFont.truetype(INTER + "Inter-SemiBold.otf", s)
SERIF_I = lambda s: ImageFont.truetype(PF, s)
BRANCO = (255, 255, 255); AZUL_LUZ = (120, 165, 255)

def sombra(img, r=16, op=0.7):
    pad = r * 3
    big = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 255)); sh.putalpha(img.split()[3].point(lambda v: int(v * op)))
    big.paste(sh, (pad, pad + 3), sh); big = big.filter(ImageFilter.GaussianBlur(r))
    big.alpha_composite(img, (pad, pad)); return big
def espacado(d, cx, y, txt, font, fill, sp):
    tw = sum(d.textlength(c, font=font) for c in txt) + sp * (len(txt) - 1); x = cx - tw / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + sp
def degrade(alpha_fn):
    ys = np.arange(H)[:, None] / H; xs = np.arange(W)[None, :] / W
    a = alpha_fn(xs, ys); m = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    m.putalpha(Image.fromarray((np.clip(a, 0, 1) * 255 * np.ones((H, W))).astype(np.uint8))); return m

# ---- opção 1: texto na horizontal, no alto (sobre a parede, acima das cabeças) ----
fr = degrade(lambda x, y: np.clip((0.40 - y) / 0.40, 0, 1) ** 1.3 * 0.62)
t = Image.new("RGBA", (W, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
espacado(d, W / 2, 20, "MOMENTO DE", IL(40), BRANCO, 14)
d.text((W / 2, 140), "Honra", font=SERIF_I(130), fill=AZUL_LUZ, anchor="mm")
d.line((W / 2 - 40, 225, W / 2 + 40, 225), fill=AZUL_LUZ, width=3)
espacado(d, W / 2, 248, "PR. CLAUDINEI ANTUNES", ISB(34), BRANCO, 7)
t = sombra(t); fr.alpha_composite(t, ((W - t.width) // 2, 455 - t.height // 2))
fr.save(os.path.join(OUT, "texto_horizontal.png"))

# ---- opção 2: texto em pé (vertical), ao longo da lateral esquerda, lendo de baixo para cima ----
fr = degrade(lambda x, y: np.clip((0.34 - x) / 0.34, 0, 1) ** 1.2 * 0.68)
L = 1250
t = Image.new("RGBA", (L, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
d.text((40, 110), "Momento de", font=SERIF_I(92), fill=BRANCO, anchor="lm")
x2 = 40 + d.textlength("Momento de ", font=SERIF_I(92))
d.text((x2, 110), "Honra", font=SERIF_I(92), fill=AZUL_LUZ, anchor="lm")
fim = x2 + d.textlength("Honra", font=SERIF_I(92))
d.line((44, 182, 124, 182), fill=AZUL_LUZ, width=3)
x = 150; f = ISB(28)
for c in "PR. CLAUDINEI ANTUNES": d.text((x, 166), c, font=f, fill=BRANCO); x += d.textlength(c, font=f) + 6
t = t.crop((0, 40, int(max(fim, x)) + 50, 215))
t = sombra(t).rotate(90, expand=True)          # gira: lê de baixo para cima
fr.alpha_composite(t, (30 - 48, (H - t.height) // 2 + 60))
fr.save(os.path.join(OUT, "texto_vertical.png"))
print("ok")
