"""Capa 1080x1920 com título centralizado embaixo (dentro da grade 3:4): CIMA em Inter Light espaçado + TÍTULO em Playfair itálico azul.
uso: python3 capa_titulo_centro.py FOTO.jpg SAIDA.jpg "CIMA" "Título" ZOOM CX CY [YBASE]
Reaproveita os helpers do capa_modelo2.py (cor, recorte, sombreado, sombra, espacado, logo)."""
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py")).read()
exec(src[:src.index("FOTO, OUT, CIMA")].replace("__file__", repr(os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"))))
FOTO, OUT, CIMA, TIT = sys.argv[1:5]; ZOOM, CX, CY = map(float, sys.argv[5:8])
YB = int(sys.argv[8]) if len(sys.argv) > 8 else 1300
foto = ImageOps.exif_transpose(Image.open(FOTO)).convert("RGB")
fr = cor_cinema(recorte(foto, ZOOM, CX, CY)).convert("RGBA")
sombreado(fr, topo=0.18, base=0.55, vinheta=0.6)
t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
espacado(d, W / 2, YB, CIMA, IL(40), BRANCO, 14)
sz = 170; f = SERIF_I(sz)
while d.textlength(TIT, font=f) > 900: sz -= 6; f = SERIF_I(sz)
d.text((W / 2, YB + 60), TIT, font=f, fill=AZUL_LUZ, anchor="ma")
yl = YB + 60 + int(sz * 1.32); d.line((W / 2 - 45, yl, W / 2 + 45, yl), fill=AZUL_LUZ, width=3)
espacado(d, W / 2, yl + 34, "CIDADE FORTE", IL(26), (225, 230, 240), 10)
fr.alpha_composite(sombra(t, r=18, op=0.7), (-54, -54))
fr.convert("RGB").save(OUT, quality=94)
print("ok", OUT)
