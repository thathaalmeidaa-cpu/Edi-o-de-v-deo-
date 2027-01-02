"""Capa 9:16 (1080x1920): casal recortado (sem fundo) sobre o fundo do flyer "2027 · O ano da frutificação".
uso: FOTO MASCARA FLYER SAIDA MODELO(1|2)
 - FOTO na resolução original; MASCARA = recorte (rembg birefnet-portrait, only_mask); o casal entra em escala 1:1, sem filtro.
 - A arte do título é extraída do próprio flyer (branco/laranja sobre azul -> alfa).
 1: título no alto, casal embaixo, selo + "Plantados em Deus" no rodapé.
 2: casal no alto, título por cima do quadril, selo centralizado no rodapé."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
_m2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"); _src = open(_m2).read()
_g = {}; exec(_src[:_src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)), _g)
IL, BRANCO, AZUL, espacado, sombra = _g["IL"], _g["BRANCO"], _g["AZUL_LUZ"], _g["espacado"], _g["sombra"]
FOTO, MASC, FLY, OUT, MOD = sys.argv[1:6]
W, H = 1080, 1920
LAR = (247, 148, 29)

# ---------- fundo no estilo do flyer: azul-marinho, luz azul no alto, brilho suave atrás das pessoas ----------
def fundo(brilho_y):
    ys = np.arange(H)[:, None].astype(np.float32); xs = np.arange(W)[None, :].astype(np.float32)
    base = np.array([1, 12, 30], np.float32)
    v = np.clip(1 - np.sqrt(((xs - W / 2) / (W * .75)) ** 2 + ((ys - H * .5) / (H * .7)) ** 2), 0, 1)
    img = base * (0.45 + 0.75 * v[..., None])
    luz = np.exp(-(((xs - W / 2) / 260) ** 2 + (ys / 210) ** 2))           # holofote no topo
    feixe = np.exp(-((xs - W / 2) / (180 + ys * .35)) ** 2) * np.exp(-ys / 900) * 0.45
    glow = np.exp(-(((xs - W / 2) / 420) ** 2 + ((ys - brilho_y) / 380) ** 2)) * 0.55
    img = img + np.array([0, 110, 255], np.float32) * luz[..., None] + np.array([0, 40, 110], np.float32) * (feixe + glow)[..., None]
    rng = np.random.default_rng(7); img += rng.normal(0, 2.2, (H, W, 1))   # textura leve só no fundo
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")

# ---------- arte do título extraída do flyer ----------
fly = Image.open(FLY).convert("RGB")
def extrai(box):
    c = fly.crop(box); a = np.asarray(c).astype(np.float32)
    pq = c.resize((c.width // 4, c.height // 4)).filter(ImageFilter.MinFilter(31)).filter(ImageFilter.GaussianBlur(8)).resize(c.size, Image.BILINEAR)
    bg = np.asarray(pq).astype(np.float32)
    al = np.clip((a.max(2) - bg.max(2) - 25) / (230 - bg.max(2) - 25), 0, 1)
    cor = np.clip((a - (1 - al[..., None]) * bg) / np.maximum(al[..., None], 1e-3), 0, 255)
    return Image.fromarray(np.dstack([cor, al * 255]).astype(np.uint8), "RGBA")
TITULO = extrai((505, 280, 2075, 1005))
SELO = extrai((85, 1030, 490, 1430))
def esc(im, w): return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)

# ---------- casal recortado em resolução original ----------
foto = ImageOps.exif_transpose(Image.open(FOTO)).convert("RGB")
m = Image.open(MASC).convert("L").resize(foto.size)
CORTE = 1650                                        # acima da grade que cobre as pernas dela
x0, y0, x1, _ = m.getbbox()
pess = foto.convert("RGBA"); pess.putalpha(m); pess = pess.crop((x0 - 20, y0 - 20, x1 + 20, CORTE))
a = np.asarray(pess.getchannel("A")).astype(np.float32)
fade = np.clip((pess.height - np.arange(pess.height)) / 230, 0, 1) ** 1.4        # some suavemente no quadril
pess.putalpha(Image.fromarray((a * fade[:, None]).astype(np.uint8)))

def texto(d, x, y, s, f, cor, esp): espacado(d, x, y, s, f, cor, esp)

if MOD == "1":
    fr = fundo(1350)
    t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    texto(d, W / 2, 150, "CULTO VISÃO", IL(34), BRANCO, 14); d.line((W / 2 - 36, 212, W / 2 + 36, 212), fill=AZUL, width=3)
    fr.alpha_composite(sombra(t, r=14, op=.7), (-42, -42))
    tt = esc(TITULO, 960); fr.alpha_composite(sombra(tt, r=16, op=.55), (60 - 48, 330 - 48))
    px = (W - pess.width) // 2 + 10; py = 1745 - pess.height
    fr.alpha_composite(sombra(pess, r=22, op=.45), (px - 66, py - 66 + 8))
    fr.alpha_composite(pess, (px, py))
    sl = esc(SELO, 190); fr.alpha_composite(sl, (55, H - 225))
    d = ImageDraw.Draw(fr)
    d.text((W - 60, H - 170), "PLANTADOS EM DEUS,", font=IL(25), fill=BRANCO, anchor="rm")
    d.text((W - 60, H - 132), "PARA DAR MUITO FRUTO.", font=IL(25), fill=BRANCO, anchor="rm")
    d.line((W - 160, H - 100, W - 60, H - 100), fill=LAR, width=3)
    d.text((W - 60, H - 70), "JOÃO 15:8", font=IL(24), fill=(215, 218, 228), anchor="rm")
else:
    fr = fundo(700)
    t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    texto(d, W / 2, 150, "CULTO VISÃO", IL(34), BRANCO, 14); d.line((W / 2 - 36, 212, W / 2 + 36, 212), fill=AZUL, width=3)
    fr.alpha_composite(sombra(t, r=14, op=.7), (-42, -42))
    px = (W - pess.width) // 2 + 10; py = 250
    fr.alpha_composite(sombra(pess, r=22, op=.45), (px - 66, py - 66 + 8)); fr.alpha_composite(pess, (px, py))
    # véu escuro atrás do título para ele ler bem sobre o quadril
    ys = np.arange(H)[:, None]; veu = np.clip((ys - 950) / 260, 0, 1) * np.clip((1700 - ys) / 200, 0, 1) * 150
    fr.alpha_composite(Image.fromarray(np.dstack([np.full((H, W), 1), np.full((H, W), 10), np.full((H, W), 26), np.broadcast_to(veu, (H, W))]).astype(np.uint8), "RGBA"))
    tt = esc(TITULO, 1000); fr.alpha_composite(sombra(tt, r=18, op=.7), (40 - 54, 1060 - 54))
    d = ImageDraw.Draw(fr)
    texto(d, W / 2, 1585, "PLANTADOS EM DEUS, PARA DAR MUITO FRUTO.", IL(25), BRANCO, 5)
    d.line((W / 2 - 40, 1625, W / 2 + 40, 1625), fill=LAR, width=3)
    texto(d, W / 2, 1660, "JOÃO 15:8", IL(23), (215, 218, 228), 6)
    sl = esc(SELO, 170); fr.alpha_composite(sl, ((W - sl.width) // 2, H - 220))
fr.convert("RGB").save(OUT, quality=97, subsampling=0)
