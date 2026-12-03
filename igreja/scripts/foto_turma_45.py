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
a = np.asarray(im).astype(np.float32) / 255
im = Image.fromarray((np.clip(a ** 0.82 * 1.04, 0, 1) * 255).astype(np.uint8))   # clareia, levantando mais as sombras
im = ImageEnhance.Contrast(im).enhance(1.04)
im = ImageEnhance.Color(im).enhance(1.05); im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))
# recorte: tira parte da parede/TV de cima e sobra de chão
sx, sy = im.width / 2000, im.height / 1500
foto = im.crop((int(150 * sx), int(330 * sy), int(1850 * sx), int(1440 * sy)))
fw = W; fh = int(foto.height * W / foto.width); foto = foto.resize((fw, fh), Image.LANCZOS)

fundo = im.resize((int(im.width * H / im.height), H), Image.LANCZOS)
x0 = (fundo.width - W) // 2; fundo = fundo.crop((x0, 0, x0 + W, H)).filter(ImageFilter.GaussianBlur(40))
fundo = ImageEnhance.Brightness(fundo).enhance(0.62)
fr = fundo.convert("RGBA")
Y = 190
# foto com bordas de cima/baixo se desmanchando no fundo
m = np.ones((fh, fw), np.float32); f = 60
m[:f] *= np.linspace(0, 1, f)[:, None]; m[-f:] *= np.linspace(1, 0, f)[:, None]
fa = foto.convert("RGBA"); fa.putalpha(Image.fromarray((m * 255).astype(np.uint8)))
fr.alpha_composite(fa, (0, Y))

d = ImageDraw.Draw(fr)
def espacado(cx, y, txt, font, fill, sp):
    tw = sum(d.textlength(c, font=font) for c in txt) + sp * (len(txt) - 1); x = cx - tw / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + sp
# logo pequena em cima
lg = Image.open(LOGO).convert("RGBA"); a = lg.split()[3]; wh = Image.new("RGBA", lg.size, BRANCO + (255,)); wh.putalpha(a)
wh = wh.resize((110, int(lg.height * 110 / lg.width)), Image.LANCZOS)
fr.alpha_composite(wh, ((W - wh.width) // 2, (Y - wh.height) // 2 + 5))
# título embaixo, com sombra suave para ler bem
t = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); dt = ImageDraw.Draw(t)
def esp(cx, y, txt, font, fill, sp):
    tw = sum(dt.textlength(c, font=font) for c in txt) + sp * (len(txt) - 1); x = cx - tw / 2
    for c in txt: dt.text((x, y), c, font=font, fill=fill); x += dt.textlength(c, font=font) + sp
# (sem "CIDADE FORTE" aqui: o nome já está na logo de cima)
dt.text((W / 2, 130), "Formandos New Life", font=SERIF_I(92), fill=AZUL_LUZ, anchor="mm")
dt.line((W / 2 - 40, 208, W / 2 + 40, 208), fill=AZUL_LUZ, width=3)
esp(W / 2, 225, "2026", IL(26), BRANCO, 10)
pad = 48; sh = Image.new("RGBA", (t.width + 2 * pad, t.height + 2 * pad), (0, 0, 0, 0))
k = Image.new("RGBA", t.size, (0, 0, 0, 255)); k.putalpha(t.split()[3].point(lambda v: int(v * 0.7)))
sh.paste(k, (pad, pad + 3), k); sh = sh.filter(ImageFilter.GaussianBlur(16)); sh.alpha_composite(t, (pad, pad))
yt = Y + fh + (H - Y - fh - t.height) // 2
fr.alpha_composite(sh, (-pad, yt - pad))
fr.convert("RGB").save(OUT, quality=95); print(fh, Y + fh)
