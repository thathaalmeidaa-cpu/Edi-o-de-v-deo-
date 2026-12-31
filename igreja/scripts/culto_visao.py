"""Post do Culto Visão (feed 1080x1350): foto horizontal do departamento no meio, fundo escuro cinematográfico,
"CULTO VISÃO" + nome do departamento (Playfair itálico azul) em cima, CIDADE FORTE CHURCH + logo embaixo.
uso: python3 culto_visao.py FOTO SAIDA "Departamento" [ZOOM]"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageEnhance
_m2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"); _src = open(_m2).read()
_g = {}; exec(_src[:_src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)), _g)
IL, ISB, SERIF_I, BRANCO, AZUL = _g["IL"], _g["ISB"], _g["SERIF_I"], _g["BRANCO"], _g["AZUL_LUZ"]
FOTO, OUT, NOME = sys.argv[1:4]; ZOOM = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
W, H = 1080, 1350
foto = ImageOps.exif_transpose(Image.open(FOTO)).convert("RGB")
graded = _g["cor_cinema"](foto)

# fundo: a própria foto, desfocada e bem escura, puxada para o azul
s = max(W / foto.width, H / foto.height)
bg = graded.resize((int(foto.width * s) + 1, int(foto.height * s) + 1), Image.LANCZOS)
bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(40))
a = np.asarray(bg).astype(np.float32) * 0.28; a[..., 2] += 10; a[..., 0] -= 3
fr = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")

# foto no meio, ocupando a largura, com bordas superior/inferior esfumadas
cw = foto.width / ZOOM; ch = cw * foto.height / foto.width
x0 = (foto.width - cw) / 2; y0 = (foto.height - ch) * 0.6
ph = graded.resize((W, int(W * foto.height / foto.width)), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
ph = ph.filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2)).convert("RGBA")
ys = np.arange(ph.height, dtype=np.float32)[:, None]; f = 70
m = np.clip(np.minimum(ys / f, (ph.height - 1 - ys) / f), 0, 1) ** 1.2 * np.ones((1, W))
ph.putalpha(Image.fromarray((m * 255).astype(np.uint8)))
Y0 = 410; fr.alpha_composite(ph, (0, Y0))

d = ImageDraw.Draw(fr)
_g["espacado"](d, W / 2, 110, "CULTO VISÃO", IL(40), BRANCO, 16)
d.line((W / 2 - 40, 185, W / 2 + 40, 185), fill=AZUL, width=3)
sz = 150
while d.textlength(NOME, font=SERIF_I(sz)) > 900: sz -= 6
t = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); td = ImageDraw.Draw(t)
td.text((W / 2, 120), NOME, font=SERIF_I(sz), fill=AZUL, anchor="mm")
fr.alpha_composite(_g["sombra"](t, r=16, op=0.7), (-48, 175 - 48))

yb = Y0 + ph.height + 50
d.text((W / 2, yb), "Obrigado por servir com excelência.", font=SERIF_I(46), fill=(225, 228, 236), anchor="mm")
lg = _g["logo_branca"](120); fr.alpha_composite(lg, ((W - lg.width) // 2, H - 220))
_g["espacado"](d, W / 2, H - 80, "CIDADE FORTE CHURCH", IL(28), (205, 208, 218), 9)
fr.convert("RGB").save(OUT, quality=95)
