"""Capa com estrelas, SEM o título "Abraão": destaque para "Deus escolheu Abraão e lhe fez uma grande promessa" (pedido dela).
uso: python3 capa_abraao_estrelas.py SAIDA.jpg"""
import sys
_out = sys.argv[1]; sys.argv = sys.argv[:1]
from carrossel_base import *
CLARO = (228, 231, 239)
fr = fundo(); brilho(fr, 420, 330, 65); d = ImageDraw.Draw(fr)
lw = logo_branca(110); fr.alpha_composite(lw, ((W - lw.width) // 2, 130))
ilus(fr, ILU.il_estrelas(), 450, 0.6)
# sem o título "Abraão": a frase da escolha vira o destaque
serif(d, 710, "Deus escolheu Abraão", 78, BRANCO)
serif(d, 810, "e lhe fez uma", 88)
serif(d, 910, "grande promessa:", 88)
traco(d, 995)
for k, ln in enumerate(["“Farei de você uma grande nação.”"]):
    d.text((W / 2, 1070 + k * 70), ln, font=SERIF_I(52), fill=CLARO, anchor="mm")
espacado(d, W / 2, 1130, "GÊNESIS 12:2", IL(28), AZUL_LUZ, 9)
fr.convert("RGB").save(_out, quality=95); print("ok")
