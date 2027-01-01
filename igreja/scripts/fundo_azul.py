"""Troca o fundo de uma foto por azul no estilo da igreja (marinho + feixe de luz do alto), pessoa intacta.
uso: FOTO MASCARA SAIDA [x0,y0,x1,y1 ...]      (MASCARA: rembg birefnet-general only_mask, mesmo tamanho da foto já girada)"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
_m2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"); _src = open(_m2).read()
_g = {}; exec(_src[:_src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)), _g)
IL, espacado, sombra = _g["IL"], _g["espacado"], _g["sombra"]
foto = ImageOps.exif_transpose(Image.open(sys.argv[1])).convert("RGB"); W, H = foto.size
m = Image.open(sys.argv[2]).convert("L").resize((W, H))
m = m.point(lambda v: 0 if v < 12 else v)                       # tira resíduos quase transparentes
from scipy import ndimage
ma = np.asarray(m).astype(np.float32); lab, n = ndimage.label(ma > 60)
if n > 1:                                                         # só o bloco principal (pessoa + cadeiras); some com pontinhos soltos
    tam = ndimage.sum(np.ones_like(ma), lab, range(1, n + 1)); ok = np.isin(lab, 1 + np.flatnonzero(tam > tam.max() * 0.02))
    ma *= ndimage.binary_dilation(ok, iterations=6)
# pedaços de gente do fundo que o recorte pegou: caixas x0,y0,x1,y1 apagadas (borda suave)
apaga = np.zeros_like(ma)
for bx0, by0, bx1, by1 in [tuple(map(int, c.split(","))) for c in sys.argv[4:]]: apaga[by0:by1, bx0:bx1] = 1
if apaga.any(): ma *= 1 - ndimage.gaussian_filter(apaga, 3)
m = Image.fromarray(ma.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
K = lambda v: round(v * W / 1080)

ys = np.arange(H, dtype=np.float32)[:, None]; xs = np.arange(W, dtype=np.float32)[None, :]
bx, by = m.getbbox()[0] * .5 + m.getbbox()[2] * .5, m.getbbox()[1]
base = np.array([2, 14, 36], np.float32)
v = np.clip(1 - np.sqrt(((xs - W / 2) / (W * .8)) ** 2 + ((ys - H * .45) / (H * .75)) ** 2), 0, 1)
img = base * (0.5 + 0.8 * v[..., None])
luz = np.exp(-(((xs - bx) / (W * .22)) ** 2 + (ys / (H * .12)) ** 2))
feixe = np.exp(-((xs - bx - (ys / H) * (0)) / (W * .12 + ys * .32)) ** 2) * np.clip(1 - ys / (H * 1.05), 0, 1) * 0.55
chao = np.exp(-(((xs - bx) / (W * .45)) ** 2 + ((ys - H * .86) / (H * .12)) ** 2)) * 0.35
img = img + np.array([0, 105, 255], np.float32) * luz[..., None] + np.array([0, 45, 120], np.float32) * (feixe + chao)[..., None]
img += np.random.default_rng(3).normal(0, 2.0, (H, W, 1))
fr = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")

# sombra de contato no chão
sh = Image.new("L", (W, H), 0); d = ImageDraw.Draw(sh); x0, y0, x1, y1 = m.getbbox()
d.ellipse((x0 - K(20), y1 - K(60), x1 + K(20), y1 + K(40)), fill=150)
sh = sh.filter(ImageFilter.GaussianBlur(K(40)))
fr.alpha_composite(Image.merge("RGBA", (*[Image.new("L", (W, H), 0)] * 3, sh)))
p = foto.convert("RGBA"); p.putalpha(m); fr.alpha_composite(p)          # pessoa sem filtro, resolução original
d = ImageDraw.Draw(fr); espacado(d, W / 2, H - K(60), "CIDADE FORTE CHURCH", IL(K(26)), (215, 220, 232), K(9))
fr.convert("RGB").save(sys.argv[3], quality=97, subsampling=0)
