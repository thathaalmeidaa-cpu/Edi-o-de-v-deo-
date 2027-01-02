"""Capa 1080x1920 com fundo mais cinematográfico (tom teal/laranja, brilho difuso, profundidade de campo falsa, vinheta forte)
e título centralizado: L1 em Playfair itálico branco, L2 em Playfair itálico azul, L3 em Inter Light espaçado branco.
uso: python3 capa_cinema_centro.py FOTO SAIDA "L1" "L2" "L3" ZOOM CX CY [YBASE] [FOCO_Y]"""
import sys, os
_m2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"); src = open(_m2).read()
exec(src[:src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)))
FOTO, OUT, L1, L2, L3 = sys.argv[1:6]; ZOOM, CX, CY = map(float, sys.argv[6:9])
YB = int(sys.argv[9]) if len(sys.argv) > 9 else 1180; FY = float(sys.argv[10]) if len(sys.argv) > 10 else 0.30
base = recorte(ImageOps.exif_transpose(Image.open(FOTO)).convert("RGB"), ZOOM, CX, CY)
# profundidade de campo: nítido em torno de FOTO_Y, desfocando para cima e para baixo
blur = base.filter(ImageFilter.GaussianBlur(12))
ys = np.arange(H, dtype=np.float32)[:, None] / H
k = np.clip((np.abs(ys - FY) - 0.14) / 0.22, 0, 1) ** 1.2
a = np.asarray(base, np.float32) * (1 - k[..., None]) + np.asarray(blur, np.float32) * k[..., None]
a /= 255
# grade: exposição menor, contraste em S, teal nas sombras, âmbar nas altas
a = a * 0.70
a = np.clip(a, 0, 1); a = a * a * (3 - 2 * a) * 0.55 + a * 0.45
lum = a.mean(2, keepdims=True); a = lum + (a - lum) * 0.78
sh = np.clip(1 - lum * 1.8, 0, 1); hi = np.clip(lum * 1.6 - 0.6, 0, 1)
a += sh * np.array([-0.05, 0.015, 0.075]) + hi * np.array([0.07, 0.03, -0.04])
# brilho difuso (bloom) nas luzes
hl = np.clip(a - 0.62, 0, 1); bl = np.asarray(Image.fromarray((hl * 255 * 2).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(28)), np.float32) / 255
a = 1 - (1 - a) * (1 - bl * 0.35 * np.array([1.0, 0.92, 0.8]))
a += np.random.default_rng(7).normal(0, 0.016, a.shape[:2])[..., None]
fr = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
sombreado(fr, topo=0.30, base=0.62, vinheta=1.25)
t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
d.text((W / 2, YB), L1, font=SERIF_I(92), fill=BRANCO, anchor="ma")
sz = 180; f = SERIF_I(sz)
while d.textlength(L2, font=f) > 920: sz -= 6; f = SERIF_I(sz)
d.text((W / 2, YB + 105), L2, font=f, fill=AZUL_LUZ, anchor="ma")
yl = YB + 105 + int(sz * 1.32); d.line((W / 2 - 45, yl, W / 2 + 45, yl), fill=AZUL_LUZ, width=3)
espacado(d, W / 2, yl + 34, L3, IL(30), (235, 238, 245), 9)
fr.alpha_composite(sombra(t, r=20, op=0.75), (-60, -60))
fr.convert("RGB").save(OUT, quality=94); print("ok", OUT)
