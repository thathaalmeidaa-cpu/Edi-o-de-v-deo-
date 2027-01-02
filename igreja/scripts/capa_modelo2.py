"""Capa no MODELO PADRÃO (opção 2 escolhida): pregador à direita, sombra à esquerda, texto à esquerda.
Capas (1080x1920) no estilo cinematográfico do "Cristo dentro de nós" a partir de uma foto do pregador.
Textos dentro da área que aparece na grade do perfil (3:4, y 240-1680).
uso: python3 capa_modelo2.py FOTO.jpg SAIDA.jpg "CIMA" "linha1" "linha2" "NOME" ZOOM CX CY
"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps


W, H = 1080, 1920
INTER = "/usr/share/fonts/opentype/inter/"
PF = os.path.join(os.path.dirname(__file__), "..", "..", "edita-ai", "fontes", "pf1.ttf")
IL = lambda s: ImageFont.truetype(INTER + "Inter-Light.otf", s)
ISB = lambda s: ImageFont.truetype(INTER + "Inter-SemiBold.otf", s)
SERIF_I = lambda s: ImageFont.truetype(PF, s)
BRANCO = (255, 255, 255); AZUL_LUZ = (120, 165, 255)
LOGO = os.path.join(os.path.dirname(__file__), "..", "marca", "logo_preta.png")

def cor_cinema(im):
    a = np.asarray(im).astype(np.float32) / 255
    a = 0.03 + a * 0.93                                   # pretos levantados de leve, brancos contidos
    a = a + (a - 0.5) * 0.10                              # contraste suave
    lum = a.mean(axis=2, keepdims=True)
    a = lum + (a - lum) * 0.82                            # menos saturação
    sh = np.clip(1 - lum * 2, 0, 1)
    a[..., 2] += 0.04 * sh[..., 0]; a[..., 0] -= 0.015 * sh[..., 0]   # sombras levemente frias
    hi = np.clip(lum * 2 - 1, 0, 1); a[..., 0] += 0.02 * hi[..., 0]   # altas levemente quentes
    rng = np.random.default_rng(3); a += rng.normal(0, 0.012, a.shape[:2])[..., None]  # granulado
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

def recorte(im, zoom, cx, cy):
    """recorta 9:16 com zoom em torno de (cx, cy) (frações da foto) e leva para 1080x1920"""
    cw = im.width / zoom; ch = cw * H / W
    if ch > im.height: ch = im.height; cw = ch * W / H
    x0 = min(max(cx * im.width - cw / 2, 0), im.width - cw); y0 = min(max(cy * im.height - ch / 2, 0), im.height - ch)
    out = im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
    return out.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))

def sombreado(fr, topo=0.0, base=0.0, esq=0.0, vinheta=0.55):
    ys = np.arange(H)[:, None] / H; xs = np.arange(W)[None, :] / W
    a = np.zeros((H, W), np.float32)
    if topo: a = np.maximum(a, np.clip((topo - ys) / topo, 0, 1) ** 1.3 * 0.85)
    if base: a = np.maximum(a, np.clip((ys - (1 - base)) / base, 0, 1) ** 1.2 * 0.9)
    if esq: a = np.maximum(a, np.clip((esq - xs) / esq, 0, 1) ** 1.1 * 0.8)
    r = np.sqrt(((xs - 0.5) / 0.75) ** 2 + ((ys - 0.48) / 0.85) ** 2)
    a = np.maximum(a, np.clip(r - 0.45, 0, 1) * vinheta)
    m = Image.new("RGBA", (W, H), (0, 0, 0, 255)); m.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    fr.alpha_composite(m)

def sombra(img, r=16, op=0.65):
    pad = r * 3
    big = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 255)); sh.putalpha(img.split()[3].point(lambda v: int(v * op)))
    big.paste(sh, (pad, pad + 3), sh); big = big.filter(ImageFilter.GaussianBlur(r))
    big.alpha_composite(img, (pad, pad)); return big

def espacado(d, x, y, txt, font, fill, sp, centro=True):
    tw = sum(d.textlength(c, font=font) for c in txt) + sp * (len(txt) - 1)
    x = x - tw / 2 if centro else x
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + sp
    return tw

def logo_branca(w):
    lg = Image.open(LOGO).convert("RGBA"); a = lg.split()[3]
    wh = Image.new("RGBA", lg.size, BRANCO + (255,)); wh.putalpha(a)
    return wh.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)


FOTO, OUT, CIMA, L1, L2, NOME = sys.argv[1:7]
ZOOM, CX, CY = map(float, sys.argv[7:10])
foto = ImageOps.exif_transpose(Image.open(FOTO)).convert("RGB")
fr = cor_cinema(recorte(foto, ZOOM, CX, CY)).convert("RGBA")
sombreado(fr, topo=0.25, base=0.36, esq=0.68, vinheta=0.7)
X = 90
t = Image.new("RGBA", (W, 620), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
espacado(d, X + 6, 20, CIMA, IL(int(os.environ.get("CIMA_SZ", 46))), BRANCO, 16, centro=False)
sz = 140
while max(d.textlength(L1, font=SERIF_I(sz)), d.textlength(L2, font=SERIF_I(sz))) > int(os.environ.get("MAXW", 760)): sz -= 6
d.text((X, 140), L1, font=SERIF_I(sz), fill=AZUL_LUZ)
linhas = 2 if L2.strip() else 1   # L2 vazio = título de uma linha só
if linhas == 2: d.text((X, 140 + int(sz * 1.14)), L2, font=SERIF_I(sz), fill=AZUL_LUZ)
yl = 140 + int(sz * (2.57 if linhas == 2 else 1.43))
d.line((X + 6, yl, X + 96, yl), fill=AZUL_LUZ, width=4)
t = sombra(t, r=20, op=0.75); fr.alpha_composite(t, (-60, 900 - 60))
n = Image.new("RGBA", (W, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(n)
espacado(d, X + 6, 20, NOME, ISB(42), BRANCO, 9, centro=False)
espacado(d, X + 6, 85, "CIDADE FORTE CHURCH", IL(28), (205, 205, 215), 8, centro=False)
n = sombra(n); fr.alpha_composite(n, (-48, 1480 - 48))
lg = logo_branca(130); fr.alpha_composite(lg, (X, 300))
fr.convert("RGB").save(OUT, quality=95); print("ok")
