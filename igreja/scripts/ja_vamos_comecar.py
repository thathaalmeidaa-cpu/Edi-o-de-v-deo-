"""Story "Já vamos começar": foto na resolução original (sem filtro), véu escuro só embaixo,
"Já vamos começar" + arte "2027 · o ano da frutificação" (extraída do flyer) + CIDADE FORTE CHURCH.
uso: FOTO FLYER SAIDA [FRASE]"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
_m2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"); _src = open(_m2).read()
_g = {}; exec(_src[:_src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)), _g)
IL, SERIF_I, BRANCO, AZUL, espacado, sombra = _g["IL"], _g["SERIF_I"], _g["BRANCO"], _g["AZUL_LUZ"], _g["espacado"], _g["sombra"]
FOTO, FLY, OUT = sys.argv[1:4]; FRASE = sys.argv[4] if len(sys.argv) > 4 else "Já vamos começar"

foto = ImageOps.exif_transpose(Image.open(FOTO)).convert("RGB"); W, H = foto.size
K = lambda v: round(v * W / 1080)

fly = Image.open(FLY).convert("RGB")
def extrai(box):   # arte branca/laranja sobre azul -> RGBA
    c = fly.crop(box); a = np.asarray(c).astype(np.float32)
    pq = c.resize((c.width // 4, c.height // 4)).filter(ImageFilter.MinFilter(31)).filter(ImageFilter.GaussianBlur(8)).resize(c.size, Image.BILINEAR)
    bg = np.asarray(pq).astype(np.float32)
    al = np.clip((a.max(2) - bg.max(2) - 25) / (230 - bg.max(2) - 25), 0, 1)
    cor = np.clip((a - (1 - al[..., None]) * bg) / np.maximum(al[..., None], 1e-3), 0, 255)
    return Image.fromarray(np.dstack([cor, al * 255]).astype(np.uint8), "RGBA")
TIT = extrai((505, 280, 2075, 1005))

fr = foto.convert("RGBA")
ys = np.arange(H, dtype=np.float32)[:, None] / H
veu = np.clip((ys - 0.52) / 0.22, 0, 1) ** 1.3 * 0.88                      # só a parte de baixo escurece
fr.alpha_composite(Image.fromarray(np.dstack([np.full((H, W), 2), np.full((H, W), 8), np.full((H, W), 20), (veu * 255 * np.ones((1, W)))]).astype(np.uint8), "RGBA"))

t = Image.new("RGBA", (W, K(300)), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
d.text((W / 2, K(110)), FRASE, font=SERIF_I(K(112)), fill=BRANCO, anchor="mm")
d.line((W / 2 - K(40), K(215), W / 2 + K(40), K(215)), fill=AZUL, width=K(3))
s = sombra(t, r=K(14), op=.8); fr.alpha_composite(s, ((W - s.width) // 2, K(1195) - 3 * K(14)))
tw = K(760); tt = TIT.resize((tw, round(TIT.height * tw / TIT.width)), Image.LANCZOS)
s = sombra(tt, r=K(14), op=.6); fr.alpha_composite(s, ((W - s.width) // 2, K(1440) - 3 * K(14)))
d = ImageDraw.Draw(fr); espacado(d, W / 2, H - K(70), "CIDADE FORTE CHURCH", IL(K(28)), (225, 228, 236), K(9))
fr.convert("RGB").save(OUT, quality=97, subsampling=0)
