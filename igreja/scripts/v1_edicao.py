"""Igreja v1 · "Eu sou o que a Bíblia diz que eu sou".
Lê base.mov (cortado, 1080x1920) e escreve quadros RGB prontos (zoom + textos + ilustrações) em stdout.
uso: python3 v1_edicao.py BASE.mov [prev t1,t2,...]
"""
import sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
DUR = 16.0
BASE_DUR = 13.43
INTER = "/usr/share/fonts/opentype/inter/"
IN = lambda w, s: ImageFont.truetype(INTER + f"Inter-{w}.otf", s)

BRANCO = (255, 255, 255); PRETO = (14, 14, 18); AZUL = (37, 99, 235); AZUL_CLARO = (96, 150, 255); CINZA = (110, 114, 125)

def ease(p):
    p = max(0.0, min(1.0, p)); return 1 - (1 - p) ** 3
def back(p, s=1.6):
    p = max(0.0, min(1.0, p)); p -= 1; return 1 + (s + 1) * p ** 3 + s * p ** 2

# ---------------- tempos (segundos no vídeo cortado) ----------------
# trechos do original: 11.02-15.62 | 15.85-19.30 | 20.30-23.55 | 24.50-26.60
SECOES = [  # (palavra grande, início, fim da palavra grande, ilustração in, out, fim da seção)
    ("EU SOU",   0.00, 1.00, 2.25, 3.55, 4.60),
    ("EU POSSO", 4.60, 5.45, 6.30, 7.55, 8.05),
    ("EU TENHO", 8.05, 8.90, 9.70, 10.95, 11.30),
]
FIEL_A, FIEL_B = 11.30, 13.40
FIM_A = 13.30

WORDS = [  # legenda palavra por palavra (fora da palavra grande / ilustração)
    ("o", 1.02), ("que", 1.75), ("a", 2.0), ("Bíblia", 2.2),
    ("diz", 3.55), ("que", 3.75), ("eu", 3.95), ("sou", 4.2),
    ("o", 5.55), ("que", 5.75), ("a", 5.95), ("Bíblia", 6.1),
    ("diz", 7.55), ("que", 7.66), ("eu", 7.76), ("posso", 7.85),
    ("o", 8.95), ("que", 9.25), ("a", 9.45), ("Bíblia", 9.6),
    ("diz", 10.95), ("que", 11.0), ("eu", 11.08), ("tenho", 11.15),
]
GRUPOS = [[0, 1, 2, 3], [4, 5, 6, 7], [8, 9, 10, 11], [12, 13, 14, 15], [16, 17, 18, 19], [20, 21, 22, 23]]
GRUPO_FIM = [2.25, 4.60, 6.30, 8.05, 9.70, 11.30]

# ---------------- utilidades ----------------
def soft_shadow(img, r=18, op=0.45, dy=6):
    pad = r * 3
    big = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 255)); sh.putalpha(img.split()[3].point(lambda v: int(v * op)))
    big.paste(sh, (pad, pad + dy), sh); big = big.filter(ImageFilter.GaussianBlur(r))
    big.alpha_composite(img, (pad, pad)); return big

def place(fr, im, cx, cy, alpha=1.0, scale=1.0, dx=0, dy=0):
    if alpha <= 0.01: return
    if abs(scale - 1) > 0.002:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if alpha < 0.999:
        im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    fr.alpha_composite(im, (int(cx - im.width / 2 + dx), int(cy - im.height / 2 + dy)))

def spaced(d, xy, txt, font, fill, sp, anchor_center=True):
    tw = sum(d.textlength(c, font=font) for c in txt) + sp * (len(txt) - 1)
    x = xy[0] - tw / 2 if anchor_center else xy[0]
    for c in txt: d.text((x, xy[1]), c, font=font, fill=fill); x += d.textlength(c, font=font) + sp

# ---------------- textos ----------------
def big_word(txt):
    """palavra grande branca, firme, com sombra"""
    f = IN("Black", 150)
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    a, b = txt.split(" ")
    wa, wb = d0.textlength(a, font=f), d0.textlength(b, font=f)
    im = Image.new("RGBA", (int(max(wa, wb)) + 40, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((im.width / 2, 80), a, font=IN("Black", 96), fill=BRANCO, anchor="mm")
    # segunda palavra dentro de faixa azul
    bw = wb + 70
    im2 = Image.new("RGBA", (int(max(im.width, bw)) + 20, 360), (0, 0, 0, 0)); d2 = ImageDraw.Draw(im2)
    d2.text((im2.width / 2, 70), a, font=IN("Black", 96), fill=BRANCO, anchor="mm")
    x0 = (im2.width - bw) / 2
    d2.rounded_rectangle((x0, 140, x0 + bw, 330), 26, fill=AZUL)
    d2.text((im2.width / 2, 236), b, font=f, fill=BRANCO, anchor="mm")
    return soft_shadow(im2, r=22, op=0.55)

BIG = {s[0]: big_word(s[0]) for s in SECOES}

cap_cache = {}
def caption(gi, wi):
    key = (gi, wi)
    if key in cap_cache: return cap_cache[key]
    f = IN("ExtraBold", 66)
    ws = [WORDS[i][0].upper() for i in GRUPOS[gi]]
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    sp = 22; px, py = 18, 10
    widths = [d0.textlength(w, font=f) for w in ws]
    tot = sum(widths) + sp * (len(ws) - 1) + 2 * px + 20
    im = Image.new("RGBA", (int(tot), 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 10 + px
    for i, (w, ww) in enumerate(zip(ws, widths)):
        if i == wi:
            d.rounded_rectangle((x - px, 60 - 42 - py + 6, x + ww + px, 60 + 42 + py - 2), 16, fill=AZUL)
        if i <= wi:
            d.text((x, 62), w, font=f, fill=BRANCO, anchor="lm")
        x += ww + sp
    out = soft_shadow(im, r=14, op=0.6, dy=4); cap_cache[key] = out; return out

def cur_caption(t):
    for gi, idx in enumerate(GRUPOS):
        a = WORDS[idx[0]][1]; b = GRUPO_FIM[gi]
        if a <= t < b:
            wi = max(i for i, k in enumerate(idx) if WORDS[k][1] <= t)
            return gi, wi, t - a
    return None

# ---------------- ilustrações (traço preto + azul, fundo branco) ----------------
S2 = 2  # supersampling
LW = 9 * S2

def canvas(w=760, h=560):
    im = Image.new("RGBA", (w * S2, h * S2), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)

def finish(im):
    return im.resize((im.width // S2, im.height // S2), Image.LANCZOS)

def rays(d, cx, cy, r0, r1, n, ang0, ang1, col, w):
    for i in range(n):
        a = math.radians(ang0 + (ang1 - ang0) * i / (n - 1))
        d.line((cx + r0 * math.cos(a), cy - r0 * math.sin(a), cx + r1 * math.cos(a), cy - r1 * math.sin(a)), fill=col, width=w)

def il_biblia(rot=0.0):
    im, d = canvas(); s = S2; cx = 380 * s
    rays(d, cx, 300 * s, 210 * s, 270 * s, 9, 20 + rot, 160 + rot, AZUL, 8 * s)
    # páginas (livro aberto)
    L = [(cx, 250 * s), (cx - 70 * s, 228 * s), (cx - 250 * s, 240 * s), (cx - 270 * s, 470 * s), (cx - 80 * s, 455 * s), (cx, 480 * s)]
    R = [(2 * cx - x, y) for x, y in L]
    for P in (L, R): d.polygon(P, fill=BRANCO, outline=PRETO, width=LW)
    # capa
    d.line([(cx - 285 * s, 255 * s), (cx - 290 * s, 495 * s), (cx, 505 * s), (cx + 290 * s, 495 * s), (cx + 285 * s, 255 * s)], fill=PRETO, width=LW, joint="curve")
    d.line((cx, 250 * s, cx, 490 * s), fill=PRETO, width=LW)
    # linhas de texto
    for k in range(5):
        y = 290 * s + k * 34 * s
        d.line((cx - 215 * s + k * 3 * s, y, cx - 50 * s, y - 6 * s + k * 1 * s), fill=CINZA, width=5 * s)
        if k != 2: d.line((cx + 50 * s, y - 6 * s + k * s, cx + 215 * s - k * 3 * s, y), fill=CINZA, width=5 * s)
    # cruz azul na página da direita
    d.rectangle((cx + 122 * s, 330 * s, cx + 138 * s, 410 * s), fill=AZUL)
    d.rectangle((cx + 102 * s, 352 * s, cx + 158 * s, 368 * s), fill=AZUL)
    # fitinha
    d.polygon([(cx - 10 * s, 480 * s), (cx + 10 * s, 480 * s), (cx + 10 * s, 545 * s), (cx, 532 * s), (cx - 10 * s, 545 * s)], fill=AZUL)
    return finish(im)

def il_montanha(p=1.0):
    im, d = canvas(); s = S2
    # sol
    d.ellipse((470 * s, 70 * s, 610 * s, 210 * s), outline=AZUL, width=8 * s)
    rays(d, 540 * s, 140 * s, 90 * s, 120 * s, 8, 0, 315, AZUL, 6 * s)
    # montanhas
    d.polygon([(60 * s, 500 * s), (330 * s, 150 * s), (600 * s, 500 * s)], fill=BRANCO, outline=PRETO, width=LW)
    d.polygon([(380 * s, 500 * s), (540 * s, 290 * s), (720 * s, 500 * s)], fill=BRANCO, outline=PRETO, width=LW)
    d.polygon([(60 * s, 500 * s), (330 * s, 150 * s), (600 * s, 500 * s)], fill=BRANCO, outline=PRETO, width=LW)
    # neve
    d.line([(262 * s, 238 * s), (295 * s, 262 * s), (330 * s, 236 * s), (365 * s, 262 * s), (398 * s, 238 * s)], fill=PRETO, width=LW, joint="curve")
    # trilha
    d.line([(300 * s, 495 * s), (360 * s, 440 * s), (290 * s, 380 * s), (345 * s, 320 * s), (318 * s, 270 * s)], fill=CINZA, width=5 * s, joint="curve")
    d.line((40 * s, 502 * s, 740 * s, 502 * s), fill=PRETO, width=LW)
    # bandeira (sobe com p)
    top = 150 * s; hgt = 120 * s
    d.line((330 * s, top, 330 * s, top - hgt), fill=PRETO, width=7 * s)
    fy = top - hgt + (1 - p) * 70 * s
    d.polygon([(334 * s, fy), (440 * s, fy + 28 * s), (334 * s, fy + 56 * s)], fill=AZUL)
    return finish(im)

def il_calice(p=0.0):
    im, d = canvas(); s = S2; cx = 380 * s
    # brilho
    rays(d, cx, 250 * s, 190 * s, 240 * s, 7, 30, 150, AZUL, 7 * s)
    # líquido transbordando (azul)
    d.ellipse((cx - 160 * s, 170 * s, cx + 160 * s, 230 * s), fill=AZUL)
    for k, (ox, ln) in enumerate([(-150, 120), (150, 150), (-120, 70)]):
        L = ln * s * min(1, p * 1.4 + 0.25)
        x = cx + ox * s
        d.rounded_rectangle((x - 13 * s, 200 * s, x + 13 * s, 200 * s + L), 13 * s, fill=AZUL)
    # gotas caindo
    for k, ox in enumerate([-175, 170, 120]):
        y = 300 * s + ((p * 1.0 + k * 0.33) % 1.0) * 200 * s
        d.ellipse((cx + ox * s - 10 * s, y - 10 * s, cx + ox * s + 10 * s, y + 14 * s), fill=AZUL)
    # taça
    bowl = [(cx - 165 * s, 200 * s)] + [(cx + 165 * s * math.cos(math.radians(a)), 200 * s + 170 * s * math.sin(math.radians(a))) for a in range(180, -1, -10)][::-1]
    bowl = [(cx - 165 * s * math.cos(math.pi * i / 24), 200 * s + 175 * s * math.sin(math.pi * i / 24) ** 0.7) for i in range(25)]
    d.polygon(bowl, fill=BRANCO)
    d.line(bowl + [bowl[0]], fill=PRETO, width=LW, joint="curve")
    d.ellipse((cx - 165 * s, 175 * s, cx + 165 * s, 225 * s), outline=PRETO, width=LW)
    d.ellipse((cx - 150 * s, 180 * s, cx + 150 * s, 220 * s), fill=AZUL)
    d.line((cx, 375 * s, cx, 480 * s), fill=PRETO, width=LW + 4 * s)
    d.ellipse((cx - 30 * s, 405 * s, cx + 30 * s, 440 * s), fill=BRANCO, outline=PRETO, width=LW)
    d.polygon([(cx - 110 * s, 515 * s), (cx - 40 * s, 478 * s), (cx + 40 * s, 478 * s), (cx + 110 * s, 515 * s)], fill=BRANCO, outline=PRETO, width=LW)
    d.line((cx - 110 * s, 515 * s, cx + 110 * s, 515 * s), fill=PRETO, width=LW)
    # reflexo
    d.arc((cx - 120 * s, 215 * s, cx - 40 * s, 340 * s), 110, 170, fill=PRETO, width=5 * s)
    return finish(im)

def il_cruz(rot=0.0, w=760, h=520):
    im, d = canvas(w, h); s = S2; cx = w // 2 * s; hy = 420 * s
    d.pieslice((cx - 170 * s, hy - 170 * s, cx + 170 * s, hy + 170 * s), 180, 360, fill=(225, 234, 255))
    rays(d, cx, hy, 200 * s, 250 * s, 11, 10 + rot, 170 + rot, AZUL, 8 * s)
    d.rectangle((cx - 20 * s, 90 * s, cx + 20 * s, hy), fill=PRETO)
    d.rectangle((cx - 95 * s, 160 * s, cx + 95 * s, 198 * s), fill=PRETO)
    d.line((cx - 330 * s, hy, cx + 330 * s, hy), fill=PRETO, width=LW)
    return finish(im)

def insert_card(t0, t, il, titulo, verso, ref):
    """tela branca com ilustração, título e versículo"""
    fr = Image.new("RGBA", (W, H), BRANCO + (255,))
    d = ImageDraw.Draw(fr)
    p = (t - t0)
    # etiqueta
    spaced(d, (W / 2, 330), "SEGUNDO A BÍBLIA", IN("Bold", 30), AZUL, 9)
    a = ease(p / 0.35)
    place(fr, il, W / 2, 760, a, scale=0.86 + 0.14 * back(p / 0.4))
    # título
    fy = 1180 + 40 * (1 - ease((p - 0.08) / 0.3))
    fa = ease((p - 0.08) / 0.25)
    lines = titulo.split("\n")
    for k, ln in enumerate(lines):
        timg = Image.new("RGBA", (W, 130), (0, 0, 0, 0)); td = ImageDraw.Draw(timg)
        parts = ln.split("*")
        f = IN("Black", 92)
        tw = sum(td.textlength(x, font=f) for x in parts)
        x = (W - tw) / 2
        for i, x_txt in enumerate(parts):
            td.text((x, 65), x_txt, font=f, fill=AZUL if i % 2 else PRETO, anchor="lm"); x += td.textlength(x_txt, font=f)
        place(fr, timg, W / 2, fy + k * 108, fa)
    vy = 1180 + 108 * len(lines) + 50
    va = ease((p - 0.25) / 0.3)
    vimg = Image.new("RGBA", (W, 160), (0, 0, 0, 0)); vd = ImageDraw.Draw(vimg)
    vd.text((W / 2, 40), verso, font=IN("Medium", 40), fill=CINZA, anchor="mm")
    vd.text((W / 2, 105), ref, font=IN("Bold", 36), fill=AZUL, anchor="mm")
    place(fr, vimg, W / 2, vy + 60, va, dy=20 * (1 - va))
    return fr

ILUS = {
    0: (lambda t: il_biblia(rot=math.sin(t * 2) * 3), "UMA NOVA\n*CRIATURA*", "“Se alguém está em Cristo, é nova criatura.”", "2 CORÍNTIOS 5:17"),
    1: (lambda t: il_montanha(p=ease(t / 0.6)), "TUDO *POSSO*", "“...naquele que me fortalece.”", "FILIPENSES 4:13"),
    2: (lambda t: il_calice(p=t / 1.2), "NADA ME\n*FALTARÁ*", "“O Senhor é o meu pastor.”", "SALMOS 23:1"),
}

# ---------------- final ----------------
CRUZ = None
def fim_card(t):
    global CRUZ
    p = t - FIM_A
    fr = Image.new("RGBA", (W, H), BRANCO + (255,)); d = ImageDraw.Draw(fr)
    if CRUZ is None: CRUZ = il_cruz()
    place(fr, CRUZ, W / 2, 470, ease(p / 0.35), scale=0.9 + 0.1 * back(p / 0.45))
    a = ease((p - 0.15) / 0.3)
    timg = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); td = ImageDraw.Draw(timg)
    td.text((W / 2, 70), "DEUS É", font=IN("Black", 100), fill=PRETO, anchor="mm")
    td.text((W / 2, 190), "FIEL", font=IN("Black", 150), fill=AZUL, anchor="mm")
    place(fr, timg, W / 2, 880, a, dy=30 * (1 - a))
    # checklist da declaração
    itens = ["Eu sou", "Eu posso", "Eu tenho"]
    for k, it in enumerate(itens):
        q = ease((p - 0.55 - k * 0.22) / 0.25)
        if q <= 0: continue
        row = Image.new("RGBA", (760, 90), (0, 0, 0, 0)); rd = ImageDraw.Draw(row)
        rd.ellipse((10, 15, 70, 75), fill=AZUL)
        rd.line([(26, 46), (37, 58), (56, 33)], fill=BRANCO, width=8, joint="curve")
        rd.text((95, 45), it, font=IN("Bold", 50), fill=PRETO, anchor="lm")
        rd.text((95 + rd.textlength(it + " ", font=IN("Bold", 50)), 47), "o que a Bíblia diz", font=IN("Medium", 34), fill=CINZA, anchor="lm")
        place(fr, row, W / 2 + 20, 1110 + k * 100, q, dx=-40 * (1 - q))
    # botão seguir
    q = ease((p - 1.4) / 0.3)
    if q > 0:
        pulse = 1 + 0.035 * math.sin(max(0, p - 1.7) * 6) if p > 1.7 else 1
        b = Image.new("RGBA", (820, 300), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
        bd.text((410, 40), "Declare com a gente e", font=IN("Medium", 40), fill=PRETO, anchor="mm")
        bd.rounded_rectangle((40, 95, 780, 215), 60, fill=PRETO)
        bd.text((410, 155), "SIGA @cidadefortechurch_", font=IN("ExtraBold", 44), fill=BRANCO, anchor="mm")
        bd.text((410, 262), "Compartilhe com quem precisa ouvir isso", font=IN("Medium", 32), fill=CINZA, anchor="mm")
        place(fr, b, W / 2, 1530, q, scale=pulse * (0.92 + 0.08 * back(q)))
    return fr

# ---------------- sombra de baixo ----------------
def grad(y0, y1, amax, top=False):
    g = np.zeros((H, 1), np.float32)
    ys = np.arange(H)
    if top: g[:, 0] = np.clip((y1 - ys) / (y1 - y0), 0, 1) ** 1.6 * amax
    else: g[:, 0] = np.clip((ys - y0) / (y1 - y0), 0, 1) ** 1.4 * amax
    return Image.fromarray(np.repeat(g, W, 1).astype(np.uint8), "L")
SOMBRA_BAIXO = Image.new("RGBA", (W, H), (0, 0, 0, 255)); SOMBRA_BAIXO.putalpha(grad(1050, H, 210))

# ---------------- zoom do vídeo ----------------
def zoom_at(t):
    for word, a, b, ia, ib, end in SECOES:
        if a <= t < end:
            k = t - a
            z = 1.16 - 0.12 * ease(k / 0.25)           # soco de entrada
            return z + 0.03 * (k / (end - a))           # aproxima devagar
    if FIEL_A <= t:
        k = t - FIEL_A
        return 1.10 - 0.08 * ease(k / 0.25) + 0.04 * (k / 2.1)
    return 1.0

def frame_at(t, base):
    z = zoom_at(t)
    if z > 1.001:
        cw, ch = W / z, H / z
        cx, cy = W / 2, H * 0.42
        x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
        base = base.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    fr = base.convert("RGBA")
    if t >= FIM_A + 0.12:
        return fim_card(t)
    # tela branca com ilustração
    for si, (word, a, b, ia, ib, end) in enumerate(SECOES):
        if ia <= t < ib:
            il, tit, ver, ref = ILUS[si]
            return insert_card(ia, t, il(t - ia), tit, ver, ref)
    fr.alpha_composite(SOMBRA_BAIXO)
    # palavra grande
    for word, a, b, ia, ib, end in SECOES:
        if a <= t < b + 0.12:
            p = (t - a) / 0.22
            sc = 1.5 - 0.5 * ease(p)
            al = min(1, p * 2) * (1 - max(0, (t - b) / 0.12))
            place(fr, BIG[word], W / 2, 1380, al, scale=sc)
    # Deus é fiel
    if FIEL_A <= t < FIM_A + 0.12:
        k = t - FIEL_A
        if not hasattr(frame_at, "fiel"): frame_at.fiel = big_word("DEUS FIEL")
        img = fiel_img()
        p = k / 0.22
        place(fr, img, W / 2, 1380, min(1, p * 2), scale=1.5 - 0.5 * ease(p))
        if k > 1.1:  # segunda vez: pulsa
            q = (k - 1.1) / 0.2
            place(fr, img, W / 2, 1380, max(0, 0.5 - q * 0.5), scale=1 + 0.25 * ease(q))
    cc = cur_caption(t)
    if cc:
        gi, wi, k = cc
        place(fr, caption(gi, wi), W / 2, 1420, min(1, k / 0.1), dy=14 * (1 - ease(k / 0.15)))
    # flash branco nas viradas
    for word, a, b, ia, ib, end in SECOES:
        for tc in (ib,):
            if tc <= t < tc + 0.1:
                fl = Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - (t - tc) / 0.1))))
                fr.alpha_composite(fl)
    if FIM_A <= t < FIM_A + 0.12:
        fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (t - FIM_A) / 0.12))))
    return fr

_fiel = None
def fiel_img():
    global _fiel
    if _fiel is None:
        f = IN("Black", 150)
        d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        bw = d0.textlength("FIEL", font=f) + 70
        im = Image.new("RGBA", (900, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((450, 70), "DEUS É", font=IN("Black", 96), fill=BRANCO, anchor="mm")
        x0 = (900 - bw) / 2
        d.rounded_rectangle((x0, 140, x0 + bw, 330), 26, fill=AZUL)
        d.text((450, 236), "FIEL", font=f, fill=BRANCO, anchor="mm")
        _fiel = soft_shadow(im, r=22, op=0.55)
    return _fiel

# ---------------- efeitos sonoros (tempo, nome) ----------------
SFX = [("boom", s[1] + 0.02) for s in SECOES] + [("whoosh", s[3] - 0.12) for s in SECOES] + [("boom", FIEL_A + 0.02), ("whoosh", FIM_A - 0.1), ("ding", FIM_A + 1.45)]

def read_frames(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", "eq=contrast=1.06:saturation=0.92", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield Image.frombytes("RGB", (W, H), b)

if __name__ == "__main__":
    base_path = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == "sfx":
        print(" ".join(f"{n}:{int(t * 1000)}" for n, t in SFX)); sys.exit()
    if len(sys.argv) > 3 and sys.argv[2] == "prev":
        ts = [float(x) for x in sys.argv[3].split(",")]
        for i, b in enumerate(read_frames(base_path)):
            t = i / FPS
            for x in ts:
                if abs(t - x) < 0.5 / FPS: frame_at(x, b).convert("RGB").save(f"prev_{x}.jpg", quality=88)
            last = b
        for x in ts:
            if x >= BASE_DUR: frame_at(x, last).convert("RGB").save(f"prev_{x}.jpg", quality=88)
        sys.exit()
    out = sys.stdout.buffer; i = 0; last = None
    for b in read_frames(base_path):
        t = i / FPS
        if t >= DUR: break
        out.write(frame_at(t, b).convert("RGB").tobytes()); last = b; i += 1
    while i < int(DUR * FPS):
        out.write(frame_at(i / FPS, last).convert("RGB").tobytes()); i += 1
