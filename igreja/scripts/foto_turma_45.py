"""Foto da turma (horizontal) montada em 4:5 (1080x1350) para abrir o carrossel:
fundo = a própria foto desfocada e escurecida; foto inteira no meio com leve ajuste de cor;
título "CIDADE FORTE / Formandos New Life / 2026" em cima e logo embaixo.
uso: python3 foto_turma_45.py FOTO.jpg SAIDA.jpg"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
FOTO, OUT = sys.argv[1], sys.argv[2]
W, H = 1080, 1350
INTER = "/usr/share/fonts/opentype/inter/"
PF = os.path.join(os.path.dirname(__file__), "..", "..", "edita-ai", "fontes", "pf1.ttf")
IL = lambda s: ImageFont.truetype(INTER + "Inter-Light.otf", s)
SERIF_I = lambda s: ImageFont.truetype(PF, s)
BRANCO = (255, 255, 255); AZUL_LUZ = (120, 165, 255)
LOGO = os.path.join(os.path.dirname(__file__), "..", "marca", "logo_preta.png")

im = ImageOps.exif_transpose(Image.open(FOTO)).convert("RGB")
# ajuste leve: um pouco mais de luz, contraste e cor, nitidez suave
im = ImageEnhance.Brightness(im).enhance(1.05); im = ImageEnhance.Contrast(im).enhance(1.06)
im = ImageEnhance.Color(im).enhance(1.05); im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))
# recorte: tira parte da parede/TV de cima e sobra de chão
sx, sy = im.width / 2000, im.height / 1500
foto = im.crop((int(150 * sx), int(330 * sy), int(1850 * sx), int(1440 * sy)))
fw = W; fh = int(foto.height * W / foto.width); foto = foto.resize((fw, fh), Image.LANCZOS)

fundo = im.resize((int(im.width * H / im.height), H), Image.LANCZOS)
x0 = (fundo.width - W) // 2; fundo = fundo.crop((x0, 0, x0 + W, H)).filter(ImageFilter.GaussianBlur(40))
fundo = ImageEnhance.Brightness(fundo).enhance(0.35)
fr = fundo.convert("RGBA")
Y = 330
# foto com bordas de cima/baixo se desmanchando no fundo
m = np.ones((fh, fw), np.float32); f = 60
m[:f] *= np.linspace(0, 1, f)[:, None]; m[-f:] *= np.linspace(1, 0, f)[:, None]
fa = foto.convert("RGBA"); fa.putalpha(Image.fromarray((m * 255).astype(np.uint8)))
fr.alpha_composite(fa, (0, Y))

d = ImageDraw.Draw(fr)
def espacado(cx, y, txt, font, fill, sp):
    tw = sum(d.textlength(c, font=font) for c in txt) + sp * (len(txt) - 1); x = cx - tw / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + sp
espacado(W / 2, 48, "CIDADE FORTE", IL(32), BRANCO, 11)
d.text((W / 2, 160), "Formandos New Life", font=SERIF_I(92), fill=AZUL_LUZ, anchor="mm")
d.line((W / 2 - 40, 238, W / 2 + 40, 238), fill=AZUL_LUZ, width=3)
espacado(W / 2, 255, "2026", IL(26), BRANCO, 10)
lg = Image.open(LOGO).convert("RGBA"); a = lg.split()[3]; wh = Image.new("RGBA", lg.size, BRANCO + (255,)); wh.putalpha(a)
wh = wh.resize((120, int(lg.height * 120 / lg.width)), Image.LANCZOS)
yb = Y + fh + (H - Y - fh - wh.height) // 2
fr.alpha_composite(wh, ((W - wh.width) // 2, max(Y + fh + 10, yb)))
fr.convert("RGB").save(OUT, quality=95); print(fh, Y + fh)
