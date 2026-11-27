"""Carrossel (1080x1350) a partir do vídeo "Eu sou o que a Bíblia diz que eu sou".
uso: python3 v1_carrossel.py PASTA_QUADROS PASTA_SAIDA
PASTA_QUADROS precisa ter f_12.6.jpg e f_20.6.jpg (quadros 4K tirados do original)."""
import sys, os
sys.argv = sys.argv[:1] + sys.argv[1:]
_args = sys.argv[1:]
sys.argv = sys.argv[:1]
from v1_edicao import (IN, BRANCO, PRETO, AZUL, CINZA, il_biblia, il_montanha, il_calice, il_cruz, soft_shadow, spaced, grad)
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import numpy as np

QD, OUT = _args[0], _args[1]
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350
N = 7
AZUL_SUAVE = (232, 239, 255)

def wrap(d, txt, font, maxw):
    out, cur = [], ""
    for w in txt.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: out.append(cur); cur = w
    out.append(cur); return out

def topo(d, i, escuro=False):
    cor = BRANCO if escuro else PRETO
    spaced(d, (70, 70), "CIDADE FORTE", IN("Bold", 24), cor, 6, anchor_center=False)
    d.text((W - 70, 70), f"{i}/{N}", font=IN("SemiBold", 26), fill=cor if escuro else CINZA, anchor="ra")

def arraste(d, escuro=False):
    cor = BRANCO if escuro else AZUL
    f = IN("Bold", 26)
    d.text((W - 110, H - 70), "ARRASTE", font=f, fill=cor, anchor="rm")
    d.line((W - 96, H - 70, W - 66, H - 70), fill=cor, width=4)
    d.line((W - 78, H - 82, W - 66, H - 70, W - 78, H - 58), fill=cor, width=4)

def titulo(d, y, txt, size=96, cor2=AZUL):
    """'EU *SOU*' -> texto preto com parte azul, centralizado"""
    f = IN("Black", size); parts = txt.split("*")
    tw = sum(d.textlength(p, font=f) for p in parts); x = (W - tw) / 2
    for k, p in enumerate(parts):
        d.text((x, y), p, font=f, fill=cor2 if k % 2 else PRETO, anchor="lm"); x += d.textlength(p, font=f)

def foto(nome, y0, escurece=0.0):
    im = Image.open(os.path.join(QD, nome)).convert("RGB")
    im = ImageEnhance.Contrast(im).enhance(1.06); im = ImageEnhance.Color(im).enhance(0.92)
    s = W / im.width; im = im.resize((W, int(im.height * s)), Image.LANCZOS)
    im = im.crop((0, y0, W, y0 + H))
    if escurece: im = Image.blend(im, Image.new("RGB", im.size, (0, 0, 0)), escurece)
    return im.convert("RGBA")

def sombra_baixo(y0, amax):
    g = np.clip((np.arange(H) - y0) / (H - y0), 0, 1) ** 1.3 * amax
    a = Image.fromarray(np.repeat(g[:, None], W, 1).astype(np.uint8), "L")
    s = Image.new("RGBA", (W, H), (0, 0, 0, 255)); s.putalpha(a); return s

# ---------- 1. capa ----------
def capa():
    fr = foto("f_12.6.jpg", 40)
    fr.alpha_composite(sombra_baixo(520, 245))
    d = ImageDraw.Draw(fr)
    topo(d, 1, escuro=True)
    # etiqueta
    f = IN("Bold", 26); txt = "DECLARE EM VOZ ALTA"
    tw = sum(d.textlength(c, font=f) for c in txt) + 6 * (len(txt) - 1)
    d.rounded_rectangle(((W - tw) / 2 - 26, 832, (W + tw) / 2 + 26, 884), 26, outline=BRANCO, width=3)
    spaced(d, (W / 2, 843), txt, f, BRANCO, 6)
    d.text((W / 2, 960), "EU SOU O QUE A", font=IN("Black", 78), fill=BRANCO, anchor="mm")
    fb = IN("Black", 104); bw = d.textlength("BÍBLIA", font=fb) + 60
    d.rounded_rectangle(((W - bw) / 2, 1012, (W + bw) / 2, 1148), 24, fill=AZUL)
    d.text((W / 2, 1082), "BÍBLIA", font=fb, fill=BRANCO, anchor="mm")
    d.text((W / 2, 1210), "DIZ QUE EU SOU", font=IN("Black", 78), fill=BRANCO, anchor="mm")
    arraste(d, escuro=True)
    return fr

# ---------- 2-5. verdades ----------
def verdade(i, il, tit, itens):
    fr = Image.new("RGBA", (W, H), BRANCO + (255,)); d = ImageDraw.Draw(fr)
    topo(d, i)
    spaced(d, (W / 2, 150), "SEGUNDO A BÍBLIA", IN("Bold", 26), AZUL, 8)
    il = il.resize((int(il.width * 0.72), int(il.height * 0.72)), Image.LANCZOS)
    fr.alpha_composite(il, ((W - il.width) // 2, 200))
    titulo(d, 650, tit)
    y = 750
    for frase, ref in itens:
        fb = IN("Bold", 36); fr_ = IN("Bold", 24)
        linhas = wrap(d, frase, fb, 760)
        hbox = 36 + 46 * len(linhas) + 40
        d.rounded_rectangle((110, y, W - 110, y + hbox), 22, fill=AZUL_SUAVE)
        d.rectangle((110, y + 18, 118, y + hbox - 18), fill=AZUL)
        for k, ln in enumerate(linhas):
            d.text((150, y + 26 + 46 * k), ln, font=fb, fill=PRETO)
        d.text((150, y + 30 + 46 * len(linhas)), ref, font=fr_, fill=AZUL)
        y += hbox + 22
    arraste(d)
    return fr

SLIDES_VERDADE = [
    (il_biblia(), "EU *SOU*", [("Uma nova criatura", "2 CORÍNTIOS 5:17"), ("Filho(a) amado(a) de Deus", "JOÃO 1:12"), ("Mais que vencedor(a)", "ROMANOS 8:37")]),
    (il_montanha(), "EU *POSSO*", [("Todas as coisas naquele que me fortalece", "FILIPENSES 4:13"), ("Chegar com confiança diante de Deus", "HEBREUS 4:16"), ("Entregar a Ele toda a minha ansiedade", "1 PEDRO 5:7")]),
    (il_calice(p=0.6), "EU *TENHO*", [("O Senhor como meu pastor: nada me faltará", "SALMOS 23:1"), ("Paz com Deus por meio de Jesus", "ROMANOS 5:1"), ("A vida eterna", "1 JOÃO 5:13")]),
]

def fiel(i):
    fr = Image.new("RGBA", (W, H), BRANCO + (255,)); d = ImageDraw.Draw(fr)
    topo(d, i)
    c = il_cruz(); c = c.resize((int(c.width * 0.95), int(c.height * 0.95)), Image.LANCZOS)
    fr.alpha_composite(c, ((W - c.width) // 2, 130))
    d.text((W / 2, 700), "DEUS É", font=IN("Black", 96), fill=PRETO, anchor="mm")
    fb = IN("Black", 150); bw = d.textlength("FIEL", font=fb) + 70
    d.rounded_rectangle(((W - bw) / 2, 765, (W + bw) / 2, 955), 26, fill=AZUL)
    d.text((W / 2, 862), "FIEL", font=fb, fill=BRANCO, anchor="mm")
    fq = IN("Medium", 38)
    for k, ln in enumerate(wrap(d, "“As misericórdias do Senhor se renovam a cada manhã. Grande é a tua fidelidade.”", fq, 820)):
        d.text((W / 2, 1040 + 52 * k), ln, font=fq, fill=CINZA, anchor="mm")
    d.text((W / 2, 1040 + 52 * 2 + 30), "LAMENTAÇÕES 3:22-23", font=IN("Bold", 28), fill=AZUL, anchor="mm")
    arraste(d)
    return fr

# ---------- 6. declaração completa ----------
def declaracao(i):
    fr = foto("f_20.6.jpg", 250, escurece=0.72)
    fr = fr.filter(ImageFilter.GaussianBlur(3))
    d = ImageDraw.Draw(fr)
    topo(d, i, escuro=True)
    spaced(d, (W / 2, 190), "AGORA É A SUA VEZ", IN("Bold", 28), (150, 180, 255), 8)
    d.text((W / 2, 280), "DECLARE COMIGO", font=IN("Black", 80), fill=BRANCO, anchor="mm")
    linhas = [("Eu sou", "o que a Bíblia diz que eu sou."), ("Eu posso", "o que a Bíblia diz que eu posso."), ("Eu tenho", "o que a Bíblia diz que eu tenho.")]
    y = 420
    for a, b in linhas:
        fa = IN("Black", 64); fb = IN("Medium", 42)
        d.text((W / 2, y), a.upper(), font=fa, fill=BRANCO, anchor="mm")
        d.text((W / 2, y + 66), b, font=fb, fill=(220, 225, 235), anchor="mm")
        y += 190
    fb = IN("Black", 70); txt = "DEUS É FIEL!"; bw = d.textlength(txt, font=fb) + 70
    d.rounded_rectangle(((W - bw) / 2, 1000, (W + bw) / 2, 1120), 24, fill=AZUL)
    d.text((W / 2, 1061), txt, font=fb, fill=BRANCO, anchor="mm")
    d.text((W / 2, 1205), "Salve este post para declarar todos os dias.", font=IN("Medium", 34), fill=BRANCO, anchor="mm")
    arraste(d, escuro=True)
    return fr

# ---------- 7. chamada ----------
def icone(d, kind, cx, cy):
    s = 34
    if kind == "salvar":
        d.polygon([(cx - s * .6, cy - s), (cx + s * .6, cy - s), (cx + s * .6, cy + s), (cx, cy + s * .45), (cx - s * .6, cy + s)], outline=AZUL, width=6)
    elif kind == "enviar":
        d.polygon([(cx - s, cy - s * .2), (cx + s, cy - s), (cx + s * .25, cy + s)], outline=AZUL, width=6)
        d.line((cx - s * .1, cy, cx + s, cy - s), fill=AZUL, width=6)
    else:  # seguir
        d.ellipse((cx - s * .45, cy - s, cx + s * .45, cy - s * .1), outline=AZUL, width=6)
        d.arc((cx - s * .85, cy - s * .05, cx + s * .85, cy + s * 1.6), 180, 360, fill=AZUL, width=6)
        d.line((cx + s * .9, cy - s * .55, cx + s * .9, cy + s * .05), fill=AZUL, width=6)
        d.line((cx + s * .6, cy - s * .25, cx + s * 1.2, cy - s * .25), fill=AZUL, width=6)

def chamada(i):
    fr = Image.new("RGBA", (W, H), BRANCO + (255,)); d = ImageDraw.Draw(fr)
    topo(d, i)
    c = il_cruz(); c = c.resize((int(c.width * 0.6), int(c.height * 0.6)), Image.LANCZOS)
    fr.alpha_composite(c, ((W - c.width) // 2, 140))
    d.text((W / 2, 520), "ESSA PALAVRA", font=IN("Black", 74), fill=PRETO, anchor="mm")
    d.text((W / 2, 610), "FALOU COM VOCÊ?", font=IN("Black", 74), fill=AZUL, anchor="mm")
    itens = [("salvar", "Salve", "para declarar todo dia"), ("enviar", "Envie", "para quem precisa ouvir"), ("seguir", "Siga", "para mais palavras como essa")]
    y = 730
    for k, a, b in itens:
        icone(d, k, 230, y + 40)
        d.text((310, y + 40), a, font=IN("Black", 46), fill=PRETO, anchor="lm")
        d.text((310 + d.textlength(a + " ", font=IN("Black", 46)), y + 44), b, font=IN("Medium", 34), fill=CINZA, anchor="lm")
        y += 110
    d.rounded_rectangle((130, 1090, W - 130, 1210), 60, fill=PRETO)
    d.text((W / 2, 1150), "@cidadefortechurch_", font=IN("ExtraBold", 50), fill=BRANCO, anchor="mm")
    return fr

slides = [capa()] + [verdade(k + 2, *SLIDES_VERDADE[k]) for k in range(3)] + [fiel(5), declaracao(6), chamada(7)]
for k, s in enumerate(slides, 1):
    s.convert("RGB").save(os.path.join(OUT, f"carrossel_{k:02d}.png"))
print("ok", len(slides))
