"""Capa "Abraão" com estrelas (versão da capa antiga SEM "A HISTÓRIA DE", pedido dela).
uso: python3 capa_abraao_estrelas.py SAIDA.jpg"""
import sys
_out = sys.argv[1]; sys.argv = sys.argv[:1]
from carrossel_base import *
CLARO = (228, 231, 239)
fr = fundo(); brilho(fr, 360, 330, 65); d = ImageDraw.Draw(fr)
lw = logo_branca(110); fr.alpha_composite(lw, ((W - lw.width) // 2, 80))
ilus(fr, ILU.il_estrelas(), 390, 0.6)
serif(d, 700, "Abraão", 150)
traco(d, 810)
paragrafo(d, 870, "Deus escolheu Abraão e lhe fez uma grande promessa:", 36, CLARO, 820, 1.5)
for k, ln in enumerate(["“Farei de você", "um grande povo.”"]):
    d.text((W / 2, 1030 + k * 83), ln, font=SERIF_I(64), fill=AZUL_LUZ, anchor="mm")
espacado(d, W / 2, 1185, "GÊNESIS 12:2", IL(28), AZUL_LUZ, 9)
fr.convert("RGB").save(_out, quality=95); print("ok")
