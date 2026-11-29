"""Capa do Reels "Distrações" sem foto (fundo branco, ilustração, logo).
uso: python3 v2_capa_sem_foto.py PALAVRAS_BASE.json SAIDA.jpg"""
import sys
out = sys.argv[2]; sys.argv = [sys.argv[0], "-", sys.argv[1]]
from v2_edicao import il_celular, IN, BRANCO, PRETO, AZUL, CINZA, spaced
import marca
from PIL import Image, ImageDraw
W, H = 1080, 1920
fr = Image.new("RGBA", (W, H), BRANCO + (255,)); d = ImageDraw.Draw(fr)
lg = marca.logo(230); fr.alpha_composite(lg, ((W - lg.width) // 2, 300))
il = il_celular(p=1.0); il = il.resize((int(il.width * 1.25), int(il.height * 1.25)), Image.LANCZOS)
fr.alpha_composite(il, ((W - il.width) // 2, 560))
def fit(txt, size, maxw):
    while d.textlength(txt, font=IN("Black", size)) > maxw: size -= 4
    return IN("Black", size)
d.text((W / 2, 1300), "NÃO É SÓ O PECADO.", font=fit("NÃO É SÓ O PECADO.", 80, 940), fill=PRETO, anchor="mm")
f = fit("DISTRAÇÕES", 130, 860); bw = d.textlength("DISTRAÇÕES", font=f) + 70; hh = int(f.size * 1.3)
d.rounded_rectangle(((W - bw) / 2, 1365, (W + bw) / 2, 1365 + hh), 26, fill=AZUL)
d.text((W / 2, 1365 + hh / 2 + 4), "DISTRAÇÕES", font=f, fill=BRANCO, anchor="mm")
spaced(d, (W / 2, 1365 + hh + 40), "TAMBÉM TE ESFRIAM", IN("Bold", 34), CINZA, 8)
fr.convert("RGB").save(out, quality=95); print("ok")
