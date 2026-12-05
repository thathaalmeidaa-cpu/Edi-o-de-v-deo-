"""Carrossel "A história de Abraão" (recriado no visual novo, a partir dos rascunhos dela; texto revisado).
uso: python3 carrossel_abraao.py PASTA_SAIDA"""
import sys
_out = sys.argv[1]; sys.argv = sys.argv[:1]
from carrossel_base import *
from v1_edicao import il_montanha
OUT = _out

def caixa_verso(d, y, ref, linhas, sz=36):
    """versículo em bloco: referência em azul + texto em serifa"""
    espacado(d, W / 2, y, ref, IL(32), AZUL_LUZ, 10)
    for k, ln in enumerate(linhas):
        d.text((W / 2, y + 85 + k * int(sz * 1.95)), ln, font=SERIF_I(sz + 12), fill=BRANCO, anchor="mm")
    return y + 85 + len(linhas) * int(sz * 1.95)

# 1 · capa
fr = fundo(); brilho(fr, 400, 360, 70); d = ImageDraw.Draw(fr)
lw = logo_branca(120); fr.alpha_composite(lw, ((W - lw.width) // 2, 70))
ilus(fr, ILU.il_estrelas(), 380, 0.78)
espacado(d, W / 2, 640, "A HISTÓRIA DE", IL(44), BRANCO, 14)
serif(d, 770, "Abraão", 190)
traco(d, 880)
paragrafo(d, 950, "Deus escolheu Abraão e lhe fez uma grande promessa:", 36)
serif(d, 1080, "“Farei de você", 84, BRANCO)
serif(d, 1180, "um grande povo.”", 84)
espacado(d, W / 2, 1250, "GÊNESIS 12:2", IL(28), AZUL_LUZ, 10)
salvar(fr, 1, OUT)

# 2 · a ordem
fr = fundo(); brilho(fr, 380); d = ImageDraw.Draw(fr)
ilus(fr, ILU.il_caminho(), 360, 0.78)
espacado(d, W / 2, 620, "JUNTO COM A PROMESSA,", IL(42), BRANCO, 12)
serif(d, 740, "veio uma ordem clara", 104)
traco(d, 840)
y = caixa_verso(d, 880, "GÊNESIS 12:1", ["“Saia da sua terra, do meio dos seus", "parentes e da casa de seu pai, e vá", "para a terra que eu lhe mostrarei.”"], 34)
paragrafo(d, y + 40, "Para viver o novo de Deus, Abraão precisaria deixar para trás aquilo que o prendia ao passado.", 34)
salvar(fr, 2, OUT)

# 3 · obedeceu, mas não completamente
fr = fundo(); brilho(fr, 380); d = ImageDraw.Draw(fr)
ilus(fr, ILU.il_tendas(), 360, 0.78)
espacado(d, W / 2, 610, "ABRAÃO OBEDECEU…", IL(44), BRANCO, 14)
serif(d, 730, "mas levou Ló com ele.", 96)
traco(d, 830)
y = caixa_verso(d, 870, "GÊNESIS 12:4", ["“Partiu Abrão, como lhe ordenara", "o Senhor, e Ló foi com ele.”"], 34)
paragrafo(d, y + 40, "Deus mandou deixar os parentes (Gn 12:1), mas o sobrinho foi junto. Às vezes, o que nos atrasa são os “Lós” que insistimos em levar conosco.", 34)
salvar(fr, 3, OUT)

# 4 · conflitos e separação
fr = fundo(); brilho(fr, 380); d = ImageDraw.Draw(fr)
ilus(fr, ILU.il_placa(), 360, 0.78)
espacado(d, W / 2, 610, "A PRESENÇA DE LÓ GEROU", IL(42), BRANCO, 12)
serif(d, 730, "conflitos e separação.", 100)
traco(d, 830)
y = caixa_verso(d, 870, "GÊNESIS 13:7-8", ["“Houve desentendimento entre os pastores…", "Então Abrão disse a Ló: Não haja", "desavença entre mim e você.”"], 32)
paragrafo(d, y + 40, "Nem tudo o que amamos é o que Deus quer que levemos para o futuro que Ele tem para nós.", 34)
salvar(fr, 4, OUT)

# 5 · depois da separação, a promessa se renova (acrescentado: Gn 13:14-15)
fr = fundo(); brilho(fr, 380, 360, 75); d = ImageDraw.Draw(fr)
ilus(fr, il_montanha(p=1.0), 360, 0.78)
espacado(d, W / 2, 610, "E DEPOIS QUE LÓ SE SEPAROU…", IL(40), BRANCO, 12)
serif(d, 730, "Deus falou de novo.", 108)
traco(d, 830)
y = caixa_verso(d, 870, "GÊNESIS 13:14-15", ["“Olhe para o norte, para o sul, para o leste", "e para o oeste. Toda a terra que você", "está vendo darei a você.”"], 32)
paragrafo(d, y + 40, "Quando Abraão deixou para trás o que precisava, a promessa ficou ainda mais clara.", 34)
salvar(fr, 5, OUT)

# 6 · quantas vezes…
fr = fundo(); brilho(fr, 760, 380, 50); d = ImageDraw.Draw(fr)
espacado(d, W / 2, 150, "QUANTAS VEZES QUEREMOS", IL(40), BRANCO, 12)
serif(d, 270, "a bênção,", 128)
paragrafo(d, 380, "mas insistimos em carregar o que Deus já pediu para deixar para trás?", 38, BRANCO, 820)
itens = ["um relacionamento", "um hábito", "um medo", "uma mágoa", "um pecado", "uma dependência"]
for k, it in enumerate(itens):
    col, row = k % 2, k // 2
    x = 80 + col * 510; yy = 600 + row * 120
    d.ellipse((x, yy - 18, x + 36, yy + 18), outline=AZUL_LUZ, width=3)
    d.line((x + 10, yy - 8, x + 26, yy + 8), fill=AZUL_LUZ, width=3); d.line((x + 26, yy - 8, x + 10, yy + 8), fill=AZUL_LUZ, width=3)
    d.text((x + 52, yy), it, font=SERIF_I(44), fill=BRANCO, anchor="lm")
traco(d, 990)
serif(d, 1080, "A promessa continua de pé.", 70, BRANCO)
paragrafo(d, 1170, "Mas é a obediência que abre o caminho para vivê-la por completo.", 34)
salvar(fr, 6, OUT)

# 7 · chamada
fr = fundo(); brilho(fr, 520, 360, 55); d = ImageDraw.Draw(fr)
lw = logo_branca(220); fr.alpha_composite(lw, ((W - lw.width) // 2, 160))
espacado(d, W / 2, 460, "O QUE VOCÊ PRECISA", IL(42), BRANCO, 14)
serif(d, 580, "deixar para trás hoje?", 104)
traco(d, 680)
acoes = [("Salve", "para lembrar sempre"), ("Envie", "para quem precisa ouvir"), ("Siga", "@cidadefortechurch_")]
for k, (a1, a2) in enumerate(acoes):
    y = 790 + k * 110
    d.text((W / 2 - 20, y), a1, font=SERIF_I(64), fill=AZUL_LUZ, anchor="rm")
    d.text((W / 2 + 10, y + 6), a2, font=IR(34), fill=CINZA, anchor="lm")
espacado(d, W / 2, 1200, "CULTOS · QUI 20H · DOM 19H", IL(26), CINZA, 7)
salvar(fr, 7, OUT)
print("ok")
