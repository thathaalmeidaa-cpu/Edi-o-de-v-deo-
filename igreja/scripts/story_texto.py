"""Texto de story (1080x1920 RGBA) no visual novo: linha fina em cima + palavra em serifa azul + detalhe pequeno.
uso: python3 story_texto.py SAIDA.png "MOMENTO DE" "Louvor" "CULTO · 06.12" [Y_CENTRO]   (BAIXO "" = sem linha de baixo; Y_CENTRO > 960 = degradê embaixo)"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT, CIMA, PAL, BAIXO = sys.argv[1:5]; YC = int(sys.argv[5]) if len(sys.argv) > 5 else 440
W, H = 1080, 1920
INTER = "/usr/share/fonts/opentype/inter/"
PF = os.path.join(os.path.dirname(__file__), "..", "..", "edita-ai", "fontes", "pf1.ttf")
IL = lambda s: ImageFont.truetype(INTER + "Inter-Light.otf", s)
ISB = lambda s: ImageFont.truetype(INTER + "Inter-SemiBold.otf", s)
SERIF_I = lambda s: ImageFont.truetype(PF, s)
BRANCO = (255, 255, 255); AZUL_LUZ = (120, 165, 255)
def espacado(d, cx, y, txt, font, fill, sp):
    tw = sum(d.textlength(c, font=font) for c in txt) + sp * (len(txt) - 1); x = cx - tw / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + sp
def sombra(img, r=16, op=0.7):
    pad = r * 3
    big = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 255)); sh.putalpha(img.split()[3].point(lambda v: int(v * op)))
    big.paste(sh, (pad, pad + 3), sh); big = big.filter(ImageFilter.GaussianBlur(r)); big.alpha_composite(img, (pad, pad)); return big
ys = np.arange(H) / H
a = (np.clip((0.40 - ys) / 0.40, 0, 1) ** 1.3 * 0.62) if YC < 960 else (np.clip((ys - 0.58) / 0.32, 0, 1) ** 1.1 * 0.86)
fr = Image.new("RGBA", (W, H), (0, 0, 0, 255)); fr.putalpha(Image.fromarray((np.repeat(a[:, None], W, 1) * 255).astype(np.uint8)))
t = Image.new("RGBA", (W, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
espacado(d, W / 2, 20, CIMA, IL(40), BRANCO, 14)
d.text((W / 2, 140), PAL, font=SERIF_I(130), fill=AZUL_LUZ, anchor="mm")
d.line((W / 2 - 40, 225, W / 2 + 40, 225), fill=AZUL_LUZ, width=3)
if BAIXO: espacado(d, W / 2, 248, BAIXO, ISB(32), BRANCO, 8)
t = sombra(t); fr.alpha_composite(t, ((W - t.width) // 2, YC - t.height // 2))
fr.save(OUT); print("ok")
