"""Post do Culto Visão (feed 4:5): foto horizontal do departamento no meio, fundo escuro, "CULTO VISÃO" + nome do
departamento (Playfair itálico azul) em cima, frase + logo + CIDADE FORTE CHURCH embaixo.
A FOTO FICA COMO ORIGINAL: sem filtro, sem granulado, sem nitidez extra e na resolução nativa (arte com a largura da foto).
uso: python3 culto_visao.py FOTO SAIDA "Departamento" [Y0] [LINHA_CIMA] [FRASE]   (capa: "Culto Visão" 0.235 "MOMENTO DE HONRA" "2027 · o ano da frutificação")
  foto mais alta que 16:9 (ex. 4:3): recorta só na altura para 16:9, a partir de Y0 (fração da altura; padrão 0.2). Sem redimensionar."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
_m2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"); _src = open(_m2).read()
_g = {}; exec(_src[:_src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)), _g)
IL, SERIF_I, BRANCO, AZUL = _g["IL"], _g["SERIF_I"], _g["BRANCO"], _g["AZUL_LUZ"]
FOTO, OUT, NOME = sys.argv[1:4]
foto = ImageOps.exif_transpose(Image.open(FOTO)).convert("RGB")
if foto.height > foto.width * 0.5625 + 2:
    hh = round(foto.width * 0.5625); y0 = min(round(foto.height * float(sys.argv[4] if len(sys.argv) > 4 else 0.2)), foto.height - hh)
    foto = foto.crop((0, y0, foto.width, y0 + hh))
W = foto.width; H = round(W * 1.25); k = W / 1080          # medidas pensadas em 1080 e escaladas por k
K = lambda v: int(round(v * k))

# fundo: a própria foto desfocada e bem escura, puxada para o azul (só o fundo é tratado)
s = max(W / foto.width, H / foto.height)
bg = foto.resize((int(foto.width * s) + 1, int(foto.height * s) + 1), Image.BILINEAR)
bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(K(40)))
a = np.asarray(bg).astype(np.float32) * 0.28; a[..., 2] += 10; a[..., 0] -= 3
fr = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")

# foto original, pixel a pixel, com bordas superior/inferior esfumadas
ph = foto.convert("RGBA")
ys = np.arange(ph.height, dtype=np.float32)[:, None]; f = K(60)
m = np.clip(np.minimum(ys / f, (ph.height - 1 - ys) / f), 0, 1) ** 1.2 * np.ones((1, W))
ph.putalpha(Image.fromarray((m * 255).astype(np.uint8)))
Y0 = K(410); fr.alpha_composite(ph, (0, Y0))

d = ImageDraw.Draw(fr)
_g["espacado"](d, W / 2, K(110), (sys.argv[5] if len(sys.argv) > 5 else "CULTO VISÃO"), IL(K(40)), BRANCO, K(16))
d.line((W / 2 - K(40), K(185), W / 2 + K(40), K(185)), fill=AZUL, width=K(3))
sz = K(150)
while d.textlength(NOME, font=SERIF_I(sz)) > K(900): sz -= 4
t = Image.new("RGBA", (W, K(260)), (0, 0, 0, 0)); td = ImageDraw.Draw(t)
td.text((W / 2, K(120)), NOME, font=SERIF_I(sz), fill=AZUL, anchor="mm")
r = K(16); fr.alpha_composite(_g["sombra"](t, r=r, op=0.7), (-3 * r, K(175) - 3 * r))
yb = Y0 + ph.height + K(50)
d.text((W / 2, yb), (sys.argv[6] if len(sys.argv) > 6 else "Obrigado por servir com excelência."), font=SERIF_I(K(46)), fill=(225, 228, 236), anchor="mm")
lg = _g["logo_branca"](K(120)); fr.alpha_composite(lg, ((W - lg.width) // 2, H - K(220)))
_g["espacado"](d, W / 2, H - K(80), "CIDADE FORTE CHURCH", IL(K(28)), (205, 208, 218), K(9))
fr.convert("RGB").save(OUT, quality=97, subsampling=0)
