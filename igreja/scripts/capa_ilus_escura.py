"""Capa no formato da capa antiga (ilustração + título, sem foto), mas no visual NOVO:
fundo escuro azulado, ilustração em traço branco/azul, títulos em serifa itálica azul claro.
uso: python3 capa_ilus_escura.py SAIDA.jpg ILUSTRACAO "CIMA" "TITULO" "BAIXO"   (ILUSTRACAO = celular | balanca | tribunal | ...)"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
import ilustracoes as ILU
OUT, ILUS, CIMA, TIT, BAIXO = sys.argv[1:6]
W, H = 1080, 1920
INTER = "/usr/share/fonts/opentype/inter/"
PF = os.path.join(os.path.dirname(__file__), "..", "..", "edita-ai", "fontes", "pf1.ttf")
IL = lambda s: ImageFont.truetype(INTER + "Inter-Light.otf", s)
SERIF_I = lambda s: ImageFont.truetype(PF, s)
BRANCO = (255, 255, 255); AZUL_LUZ = (120, 165, 255); AZUL_CLARO = (150, 185, 255)
LOGO = os.path.join(os.path.dirname(__file__), "..", "marca", "logo_preta.png")

def recolorir(il):
    a = np.asarray(il.convert("RGBA")).astype(np.float32); rgb, al = a[..., :3], a[..., 3:]
    lum = rgb.mean(axis=2, keepdims=True); sat = rgb.max(axis=2, keepdims=True) - rgb.min(axis=2, keepdims=True)
    azul = sat > 60
    out = np.where(azul, np.array(AZUL_CLARO, np.float32), 255 - lum)
    novo = np.where(azul, al, al * np.clip((255 - lum) / 255 * 1.2, 0, 1))
    return Image.fromarray(np.concatenate([out, novo], 2).clip(0, 255).astype(np.uint8), "RGBA")
def espacado(d, cx, y, txt, font, fill, sp):
    tw = sum(d.textlength(c, font=font) for c in txt) + sp * (len(txt) - 1); x = cx - tw / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + sp
def sombra(img, r=18, op=0.7):
    pad = r * 3
    big = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 255)); sh.putalpha(img.split()[3].point(lambda v: int(v * op)))
    big.paste(sh, (pad, pad + 3), sh); big = big.filter(ImageFilter.GaussianBlur(r)); big.alpha_composite(img, (pad, pad)); return big

# fundo escuro azulado com luz suave no centro + granulado leve (mesmo clima dos cartões dos vídeos)
ys = np.arange(H)[:, None] / H; xs = np.arange(W)[None, :] / W
r = np.sqrt(((xs - 0.5) / 0.9) ** 2 + ((ys - 0.45) / 0.7) ** 2)
v = 36 - 26 * np.clip(r, 0, 1) + np.random.default_rng(2).normal(0, 1.6, (H, W))
fr = Image.fromarray(np.stack([v * 0.75, v * 0.85, v * 1.25], 2).clip(0, 255).astype(np.uint8)).convert("RGBA")
# luz azul atrás da ilustração
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((W / 2 - 330, 560, W / 2 + 330, 1160), fill=(60, 100, 230, 70))
fr.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))

lg = Image.open(LOGO).convert("RGBA"); a = lg.split()[3]; wh = Image.new("RGBA", lg.size, BRANCO + (255,)); wh.putalpha(a)
wh = wh.resize((150, int(lg.height * 150 / lg.width)), Image.LANCZOS); fr.alpha_composite(wh, ((W - wh.width) // 2, 300))

il = {"celular": lambda: ILU.il_celular(p=1.0), "balanca": lambda: ILU.il_balanca(p=1.0, inclina=0.0),
      "tribunal": lambda: ILU.il_tribunal(p=1.0), "porta": lambda: ILU.il_estreita(p=1.0)}[ILUS]()
il = recolorir(il); il = il.resize((int(il.width * 0.95), int(il.height * 0.95)), Image.LANCZOS)
fr.alpha_composite(il, ((W - il.width) // 2, 850 - il.height // 2))

t = Image.new("RGBA", (W, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
espacado(d, W / 2, 20, CIMA, IL(44), BRANCO, 14)
sz = 150
while d.textlength(TIT, font=SERIF_I(sz)) > 940: sz -= 6
d.text((W / 2, 165), TIT, font=SERIF_I(sz), fill=AZUL_LUZ, anchor="mm")
d.line((W / 2 - 45, 265, W / 2 + 45, 265), fill=AZUL_LUZ, width=3)
if BAIXO: espacado(d, W / 2, 290, BAIXO, IL(32), (215, 215, 225), 10)
t = sombra(t); fr.alpha_composite(t, ((W - t.width) // 2, 1400 - t.height // 2))
fr.convert("RGB").save(OUT, quality=95); print("ok")
