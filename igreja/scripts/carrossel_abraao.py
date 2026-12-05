"""Carrossel "A história de Abraão" (recriado no visual novo, a partir dos rascunhos dela; texto revisado e conferido com a Bíblia).
v2: tamanhos equilibrados — títulos e ilustrações menores, textos de apoio mais claros e legíveis.
uso: python3 carrossel_abraao.py PASTA_SAIDA"""
import sys
_out = sys.argv[1]; sys.argv = sys.argv[:1]
from carrossel_base import *
from v1_edicao import il_montanha
OUT = _out
CLARO = (228, 231, 239)           # texto de apoio mais claro que o cinza anterior

def bloco(d, y, linhas, sz, cor=BRANCO, entre=1.45, fonte=None):
    f = fonte or SERIF_I(sz)
    for k, ln in enumerate(linhas):
        d.text((W / 2, y + k * sz * entre), ln, font=f, fill=cor, anchor="mm")
    return y + len(linhas) * sz * entre

def lamina(n, il, cima, titulo, ref, verso, texto, il_esc=0.56):
    """modelo das lâminas 2-5: ilustração pequena em cima, título, versículo e aplicação"""
    fr = fundo(); brilho(fr, 390, 300, 60); d = ImageDraw.Draw(fr)
    ilus(fr, il, 380, il_esc)
    espacado(d, W / 2, 590, cima, IL(36), BRANCO, 10)
    serif(d, 690, titulo, 80, maxw=900)
    traco(d, 762)
    espacado(d, W / 2, 802, ref, IL(30), AZUL_LUZ, 9)
    y = bloco(d, 890, verso, 42)
    paragrafo(d, y + 45, texto, 36, CLARO, 860, 1.5)
    salvar(fr, n, OUT)

# 1 · capa (gancho escolhido por ela: opção 1)
fr = fundo(); brilho(fr, 470, 330, 60); d = ImageDraw.Draw(fr)
lw = logo_branca(110); fr.alpha_composite(lw, ((W - lw.width) // 2, 90))
ilus(fr, ILU.il_placa(), 455, 0.52)
espacado(d, W / 2, 655, "NEM TUDO O QUE VOCÊ AMA", IL(38), BRANCO, 11)
bloco(d, 785, ["pode ir com você", "para o futuro."], 104, AZUL_LUZ, 1.15)
traco(d, 1010)
espacado(d, W / 2, 1050, "O QUE A HISTÓRIA DE ABRAÃO NOS ENSINA", IL(28), CLARO, 7)
espacado(d, W / 2, 1100, "GÊNESIS 12–13", IL(26), AZUL_LUZ, 9)
salvar(fr, 1, OUT)

# 1 · capa opção 1 sem desenho
fr = fundo(); brilho(fr, 690, 380, 55); d = ImageDraw.Draw(fr)
lw = logo_branca(110); fr.alpha_composite(lw, ((W - lw.width) // 2, 230))
espacado(d, W / 2, 540, "NEM TUDO O QUE VOCÊ AMA", IL(42), BRANCO, 12)
bloco(d, 700, ["pode ir com você", "para o futuro."], 110, AZUL_LUZ, 1.15)
traco(d, 925)
espacado(d, W / 2, 970, "O QUE A HISTÓRIA DE ABRAÃO NOS ENSINA", IL(30), CLARO, 7)
espacado(d, W / 2, 1025, "GÊNESIS 12–13", IL(26), AZUL_LUZ, 9)
fr.convert("RGB").save(os.path.join(OUT, "carrossel_01_opcao1_sem_desenho.jpg"), quality=95)

# 1 · capa alternativa (opção 2, sem desenho)
fr = fundo(); brilho(fr, 690, 380, 55); d = ImageDraw.Draw(fr)
lw = logo_branca(110); fr.alpha_composite(lw, ((W - lw.width) // 2, 190))
espacado(d, W / 2, 490, "VOCÊ QUER A BÊNÇÃO…", IL(42), BRANCO, 12)
bloco(d, 650, ["mas ainda carrega", "o que Deus mandou", "deixar?"], 98, AZUL_LUZ, 1.18)
traco(d, 985)
espacado(d, W / 2, 1030, "ABRAÃO TAMBÉM PASSOU POR ISSO", IL(30), CLARO, 8)
espacado(d, W / 2, 1085, "GÊNESIS 12–13", IL(26), AZUL_LUZ, 9)
fr.convert("RGB").save(os.path.join(OUT, "carrossel_01_opcao2.jpg"), quality=95)

# 2 · a ordem
lamina(2, ILU.il_caminho(), "JUNTO COM A PROMESSA,", "veio uma ordem clara", "GÊNESIS 12:1",
       ["“Saia da sua terra, do meio dos seus", "parentes e da casa de seu pai, e vá", "para a terra que eu lhe mostrarei.”"],
       "Para viver o novo de Deus, Abraão precisaria deixar para trás aquilo que o prendia ao passado.")

# 3 · levou Ló
lamina(3, ILU.il_tendas(), "ABRAÃO OBEDECEU…", "mas não completamente.", "GÊNESIS 12:4",   # escolha dela (versão original)
       ["“Partiu Abrão, como lhe ordenara", "o Senhor, e Ló foi com ele.”"],
       "Às vezes, não é a desobediência aberta que nos impede, mas os “Lós” que insistimos em levar conosco.")

# 4 · conflitos
lamina(4, ILU.il_placa(), "A PRESENÇA DE LÓ GEROU", "conflitos e separação.", "GÊNESIS 13:7-8",
       ["“Houve desentendimento entre os pastores…", "Então Abrão disse a Ló: Não haja", "desavença entre mim e você.”"],
       "Nem tudo o que amamos é o que Deus quer que levemos para o futuro que Ele tem para nós.")

# 5 · Deus falou de novo
lamina(5, il_montanha(p=1.0), "E DEPOIS QUE LÓ SE SEPAROU…", "Deus falou de novo.", "GÊNESIS 13:14-15",
       ["“Olhe para o norte, para o sul, para o leste", "e para o oeste. Toda a terra que você", "está vendo darei a você.”"],
       "Quando Abraão deixou para trás o que precisava, a promessa ficou ainda mais clara.")

# 6 · quantas vezes…
fr = fundo(); brilho(fr, 700, 360, 45); d = ImageDraw.Draw(fr)
espacado(d, W / 2, 200, "QUANTAS VEZES QUEREMOS", IL(36), BRANCO, 10)
serif(d, 300, "a bênção,", 100)
paragrafo(d, 400, "mas insistimos em carregar o que Deus já pediu para deixar para trás?", 38, CLARO, 820, 1.5)
itens = ["um relacionamento", "um hábito", "um medo", "uma mágoa", "um pecado", "uma dependência"]
for k, it in enumerate(itens):
    col, row = k % 2, k // 2
    x = 110 + col * 470; yy = 620 + row * 105
    d.ellipse((x, yy - 16, x + 32, yy + 16), outline=AZUL_LUZ, width=3)
    d.line((x + 9, yy - 7, x + 23, yy + 7), fill=AZUL_LUZ, width=3); d.line((x + 23, yy - 7, x + 9, yy + 7), fill=AZUL_LUZ, width=3)
    d.text((x + 48, yy), it, font=IR(38), fill=BRANCO, anchor="lm")
traco(d, 960)
serif(d, 1045, "A promessa continua de pé.", 62, AZUL_LUZ)
paragrafo(d, 1130, "Mas é a obediência que abre o caminho para vivê-la por completo.", 36, CLARO, 820, 1.5)
salvar(fr, 6, OUT)

# 7 · chamada
fr = fundo(); brilho(fr, 520, 330, 50); d = ImageDraw.Draw(fr)
lw = logo_branca(170); fr.alpha_composite(lw, ((W - lw.width) // 2, 220))
espacado(d, W / 2, 500, "O QUE VOCÊ PRECISA", IL(38), BRANCO, 12)
serif(d, 600, "deixar para trás hoje?", 84)
traco(d, 680)
acoes = [("Salve", "para lembrar sempre"), ("Envie", "para quem precisa ouvir"), ("Siga", "@cidadefortechurch_")]
for k, (a1, a2) in enumerate(acoes):
    y = 790 + k * 100
    d.text((W / 2 - 20, y), a1, font=SERIF_I(56), fill=AZUL_LUZ, anchor="rm")
    d.text((W / 2 + 10, y + 5), a2, font=IR(36), fill=CLARO, anchor="lm")
espacado(d, W / 2, 1140, "CULTOS · QUI 20H · DOM 19H", IL(28), CLARO, 7)
salvar(fr, 7, OUT)
print("ok")
