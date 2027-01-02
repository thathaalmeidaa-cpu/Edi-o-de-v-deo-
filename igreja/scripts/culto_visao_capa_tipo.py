"""Capa tipográfica do Culto Visão (1080x1350): fundo = foto desfocada e escura, só textos + logo. uso: FOTO SAIDA"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
_m2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"); _src = open(_m2).read()
_g = {}; exec(_src[:_src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)), _g)
IL, SERIF_I, BRANCO, AZUL = _g["IL"], _g["SERIF_I"], _g["BRANCO"], _g["AZUL_LUZ"]
W, H = 1080, 1350
foto = ImageOps.exif_transpose(Image.open(sys.argv[1])).convert("RGB")
s = max(W / foto.width, H / foto.height)
bg = foto.resize((int(foto.width * s) + 1, int(foto.height * s) + 1), Image.LANCZOS)
bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(22))
a = np.asarray(bg).astype(np.float32) * 0.33; a[..., 2] += 12; a[..., 0] -= 3
ys = np.arange(H)[:, None] / H; xs = np.arange(W)[None, :] / W
v = 1 - np.clip(np.sqrt(((xs - .5) / .7) ** 2 + ((ys - .5) / .8) ** 2) - 0.35, 0, 1) * 0.8
fr = Image.fromarray(np.clip(a * v[..., None], 0, 255).astype(np.uint8)).convert("RGBA")
t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
_g["espacado"](d, W / 2, 330, "MOMENTO DE HONRA", IL(40), BRANCO, 16)
d.line((W / 2 - 40, 405, W / 2 + 40, 405), fill=AZUL, width=3)
d.text((W / 2, 560), "Culto Visão", font=SERIF_I(170), fill=AZUL, anchor="mm")
d.text((W / 2, 760), "2027", font=SERIF_I(110), fill=BRANCO, anchor="mm")
_g["espacado"](d, W / 2, 840, "O ANO DA FRUTIFICAÇÃO", IL(38), BRANCO, 12)
fr.alpha_composite(_g["sombra"](t, r=18, op=0.75), (-54, -54))
lg = _g["logo_branca"](120); fr.alpha_composite(lg, ((W - lg.width) // 2, H - 220))
d2 = ImageDraw.Draw(fr); _g["espacado"](d2, W / 2, H - 80, "CIDADE FORTE CHURCH", IL(28), (205, 208, 218), 9)
fr.convert("RGB").save(sys.argv[2], quality=97, subsampling=0)
