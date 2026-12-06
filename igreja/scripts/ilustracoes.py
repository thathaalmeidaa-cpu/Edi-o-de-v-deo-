"""Ilustrações (traço preto + azul) usadas nos vídeos da Cidade Forte. Gerado a partir dos scripts v2-v7."""
import math
from PIL import Image, ImageDraw
from v1_edicao import IN, BRANCO, PRETO, AZUL, CINZA, ease, back, canvas, finish, rays, S2, LW, il_biblia, il_cruz

def il_celular(p=1.0):
    im, d = canvas(); s = S2; cx = 380 * s
    # vibração
    for k in (1, -1):
        for j in range(2):
            x = cx + k * (150 + j * 35) * s
            d.arc((x - 30 * s, 220 * s, x + 30 * s, 340 * s), 300 if k > 0 else 120, 60 if k > 0 else 240, fill=AZUL, width=7 * s)
    d.rounded_rectangle((cx - 120 * s, 40 * s, cx + 120 * s, 520 * s), 36 * s, fill=BRANCO, outline=PRETO, width=LW)
    d.rounded_rectangle((cx - 40 * s, 62 * s, cx + 40 * s, 76 * s), 7 * s, fill=PRETO)
    # notificações caindo
    for k in range(4):
        q = ease((p - k * 0.18) / 0.3)
        if q <= 0: continue
        y = 110 * s + k * 92 * s - (1 - q) * 40 * s
        col = AZUL if k % 2 == 0 else PRETO
        d.rounded_rectangle((cx - 100 * s, y, cx + 100 * s, y + 72 * s), 16 * s, outline=col, width=6 * s)
        d.ellipse((cx - 85 * s, y + 18 * s, cx - 49 * s, y + 54 * s), fill=col)
        d.line((cx - 35 * s, y + 26 * s, cx + 80 * s, y + 26 * s), fill=CINZA, width=6 * s)
        d.line((cx - 35 * s, y + 48 * s, cx + 40 * s, y + 48 * s), fill=CINZA, width=6 * s)
    # selo com número
    n = min(99, int(3 + p * 96))
    d.ellipse((cx + 70 * s, 10 * s, cx + 160 * s, 100 * s), fill=AZUL)
    d.text((cx + 115 * s, 55 * s), f"{n}+" if n >= 99 else str(n), font=IN("Black", 34 * s), fill=BRANCO, anchor="mm")
    return finish(im)

def il_termometro(p=1.0):
    im, d = canvas(); s = S2; cx = 330 * s
    d.rounded_rectangle((cx - 42 * s, 40 * s, cx + 42 * s, 420 * s), 42 * s, fill=BRANCO, outline=PRETO, width=LW)
    d.ellipse((cx - 80 * s, 380 * s, cx + 80 * s, 540 * s), fill=BRANCO, outline=PRETO, width=LW)
    top = 90 * s + ease(p) * 260 * s  # nível descendo
    col = tuple(int(a + (b - a) * ease(p)) for a, b in zip((230, 60, 60), AZUL))
    d.rounded_rectangle((cx - 20 * s, top, cx + 20 * s, 440 * s), 20 * s, fill=col)
    d.ellipse((cx - 58 * s, 402 * s, cx + 58 * s, 518 * s), fill=col)
    for k in range(6):
        y = 90 * s + k * 52 * s
        d.line((cx + 42 * s, y, cx + 70 * s, y), fill=PRETO, width=5 * s)
    # flocos de neve
    def floco(x, y, r):
        for a in range(0, 180, 60):
            ra = math.radians(a)
            d.line((x - r * math.cos(ra), y - r * math.sin(ra), x + r * math.cos(ra), y + r * math.sin(ra)), fill=AZUL, width=6 * s)
    for k, (x, y, r) in enumerate([(530, 140, 46), (620, 300, 34), (500, 400, 28), (150, 200, 30)]):
        if p > 0.15 + k * 0.15: floco(x * s, (y + 20 * math.sin(p * 3 + k)) * s, r * s)
    return finish(im)

def il_brecha(p=1.0):
    im, d = canvas(); s = S2
    # muro de tijolos
    x0, y0, bw, bh = 110, 120, 135, 62
    for r in range(6):
        off = 0 if r % 2 == 0 else -bw // 2
        for c in range(-1, 5):
            x = x0 + off + c * bw; y = y0 + r * bh
            xa, xb = max(x, x0), min(x + bw, x0 + 4 * bw + 0)
            if xb - xa < 10: continue
            d.rectangle((xa * s, y * s, xb * s, (y + bh) * s), fill=BRANCO, outline=PRETO, width=6 * s)
    # rachadura (aparece com p)
    pts = [(390, 120), (360, 190), (405, 250), (350, 320), (400, 390), (370, 492)]
    n = max(2, int(len(pts) * min(1, p * 1.5)))
    for w, col in ((26, BRANCO), (9, AZUL)):
        d.line([(x * s, y * s) for x, y in pts[:n]], fill=col, width=w * s, joint="curve")
    # luz saindo
    if p > 0.6:
        rays(d, 378 * s, 300 * s, 40 * s, 90 * s, 5, -40, 40, AZUL, 6 * s)
    d.line((60 * s, 500 * s, 700 * s, 500 * s), fill=PRETO, width=LW)
    return finish(im)

def pessoa(d, x, y, h, col):
    """bonequinho simples: cabeça + corpo (x = centro, y = pés)"""
    s = h / 10
    d.ellipse((x - 1.6 * s, y - 10 * s, x + 1.6 * s, y - 6.8 * s), fill=col)
    d.rounded_rectangle((x - 2.4 * s, y - 6.3 * s, x + 2.4 * s, y), 2 * s, fill=col)

def porta(d, x0, x1, ytop, ybot, luz=False, s=S2):
    if luz:
        d.rectangle((x0, ytop, x1, ybot), fill=(225, 234, 255))
        rays(d, (x0 + x1) / 2, ytop + (ybot - ytop) * 0.35, (x1 - x0) * 0.9, (x1 - x0) * 0.9 + 60 * s, 7, 20, 160, AZUL, 6 * s)
    d.rectangle((x0, ytop, x1, ybot), outline=PRETO, width=LW)

def il_estreita(p=1.0):
    im, d = canvas(); s = S2
    d.line((60 * s, 500 * s, 700 * s, 500 * s), fill=PRETO, width=LW)
    porta(d, 430 * s, 520 * s, 110 * s, 500 * s, luz=True)
    x = 160 + ease(p) * 200
    pessoa(d, x * s, 500 * s, 150 * s, AZUL)
    for k in range(3):  # passos
        xx = x - 60 - k * 55
        if xx > 80: d.ellipse(((xx - 8) * s, 488 * s, (xx + 8) * s, 498 * s), fill=CINZA)
    return finish(im)

def il_portas(p=1.0):
    im, d = canvas(); s = S2
    d.line((30 * s, 470 * s, 730 * s, 470 * s), fill=PRETO, width=LW)
    porta(d, 60 * s, 330 * s, 150 * s, 470 * s)
    for k, x in enumerate([100, 150, 200, 250, 300, 125, 225, 275]):
        h = 95 if k < 5 else 80
        pessoa(d, x * s, (470 - (0 if k < 5 else 0)) * s, h * s, CINZA if k < 5 else (170, 174, 184))
    porta(d, 520 * s, 590 * s, 150 * s, 470 * s, luz=True)
    pessoa(d, 555 * s, 470 * s, 100 * s, AZUL)
    f = IN("Black", 34 * s)
    d.text((195 * s, 525 * s), "LARGA", font=f, fill=PRETO, anchor="mm")
    d.text((555 * s, 525 * s), "ESTREITA", font=f, fill=AZUL, anchor="mm")
    return finish(im)

def il_presente(p=1.0):
    im, d = canvas(); s = S2; cx = 380 * s
    q = ease(p / 0.8)
    rays(d, cx, 260 * s, 170 * s + q * 30 * s, 230 * s + q * 40 * s, 9, 15, 165, AZUL, 8 * s)
    d.rectangle((cx - 190 * s, 290 * s, cx + 190 * s, 520 * s), fill=BRANCO, outline=PRETO, width=LW)
    d.rectangle((cx - 28 * s, 290 * s, cx + 28 * s, 520 * s), fill=AZUL)
    ly = 230 * s - q * 35 * s; tilt = q * 8 * s
    d.polygon([(cx - 215 * s, ly + tilt), (cx + 215 * s, ly - tilt), (cx + 215 * s, ly + 60 * s - tilt), (cx - 215 * s, ly + 60 * s + tilt)], fill=BRANCO, outline=PRETO, width=LW)
    d.polygon([(cx - 28 * s, ly + 2 * s), (cx + 28 * s, ly - 2 * s), (cx + 28 * s, ly + 58 * s), (cx - 28 * s, ly + 62 * s)], fill=AZUL)
    # laço
    for k in (-1, 1):
        d.ellipse((cx + k * 70 * s - 60 * s, ly - 85 * s, cx + k * 70 * s + 60 * s, ly - 5 * s), outline=AZUL, width=14 * s)
    d.ellipse((cx - 22 * s, ly - 40 * s, cx + 22 * s, ly + 4 * s), fill=AZUL)
    return finish(im)

def chave(d, cx, cy, ang, L, col, s):
    """chave: argola + haste + dentes, girada 'ang' graus em torno da argola"""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    R = lambda x, y: (cx + (x * ca - y * sa) * s, cy + (x * sa + y * ca) * s)
    r = L * 0.22
    d.ellipse((cx - r * s, cy - r * s, cx + r * s, cy + r * s), outline=col, width=int(16 * s))
    d.line([R(r, 0), R(L, 0)], fill=col, width=int(18 * s))
    for k, (x, h) in enumerate([(L * 0.78, 38), (L * 0.92, 52)]):
        d.line([R(x, 0), R(x, h)], fill=col, width=int(18 * s))

def il_chaves(p=1.0):
    im, d = canvas(); s = S2
    rays(d, 380 * s, 260 * s, 230 * s, 280 * s, 9, 20, 160, AZUL, 7 * s)
    for k, (x, ang, col) in enumerate([(215, -100, PRETO), (380, -90, AZUL), (545, -80, PRETO)]):
        q = ease((p - k * 0.15) / 0.4)
        if q <= 0: continue
        chave(d, x * s, (500 + 30 * (1 - q)) * s, ang, 330, col, s * (0.85 + 0.15 * q))
    return finish(im)

def il_bau(p=1.0):
    im, d = canvas(); s = S2; cx = 380 * s
    q = ease(p / 0.7)
    rays(d, cx, 250 * s, 170 * s + 30 * s * q, 230 * s + 40 * s * q, 9, 15, 165, AZUL, 8 * s)
    # moedas/joias saindo
    for k, (x, y, r) in enumerate([(-90, 250, 26), (-20, 225, 30), (60, 240, 24), (110, 262, 20), (10, 268, 22)]):
        yy = y + (1 - q) * 60
        d.ellipse((cx + (x - r) * s, (yy - r) * s, cx + (x + r) * s, (yy + r) * s), fill=AZUL if k % 2 == 0 else BRANCO, outline=AZUL, width=6 * s)
    # tampa (arco) aberta
    lid_y = 270 - 50 * q
    d.chord((cx - 200 * s, (lid_y - 90) * s, cx + 200 * s, (lid_y + 70) * s), 180, 360, fill=BRANCO, outline=PRETO, width=LW)
    # caixa
    d.rectangle((cx - 200 * s, 290 * s, cx + 200 * s, 500 * s), fill=BRANCO, outline=PRETO, width=LW)
    d.line((cx - 200 * s, 340 * s, cx + 200 * s, 340 * s), fill=PRETO, width=LW)
    for x in (-130, 130): d.line((cx + x * s, 290 * s, cx + x * s, 500 * s), fill=PRETO, width=7 * s)
    d.rounded_rectangle((cx - 34 * s, 320 * s, cx + 34 * s, 395 * s), 10 * s, fill=AZUL)
    d.ellipse((cx - 10 * s, 342 * s, cx + 10 * s, 362 * s), fill=BRANCO)
    return finish(im)

def il_coracao(p=1.0):
    im, d = canvas(); s = S2; cx, cy = 380 * s, 300 * s
    q = ease(p / 0.7)
    rays(d, cx, cy, 230 * s + 20 * s * q, 280 * s + 30 * s * q, 11, 10, 170, AZUL, 7 * s)
    pts = []
    for i in range(200):
        t = 2 * math.pi * i / 200
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * 12.5 * s, cy - y * 12.5 * s + 20 * s))
    d.polygon(pts, fill=BRANCO); d.line(pts + [pts[0]], fill=PRETO, width=LW, joint="curve")
    a = int(255 * q)
    cr = Image.new("RGBA", im.size, (0, 0, 0, 0)); cd = ImageDraw.Draw(cr)
    cd.rectangle((cx - 16 * s, cy - 90 * s, cx + 16 * s, cy + 110 * s), fill=AZUL + (a,))
    cd.rectangle((cx - 70 * s, cy - 40 * s, cx + 70 * s, cy - 8 * s), fill=AZUL + (a,))
    im.alpha_composite(cr)
    return finish(im)

def il_biblia_celular(p=1.0):
    im, d = canvas(); s = S2
    q = ease(p / 0.6)
    # Bíblia fechada, deixada de lado (cinza)
    x0, y0 = 120, 250
    d.rounded_rectangle((x0 * s, y0 * s, (x0 + 230) * s, (y0 + 290) * s), 18 * s, fill=(236, 238, 242), outline=CINZA, width=LW)
    d.rectangle(((x0 + 108) * s, (y0 + 60) * s, (x0 + 122) * s, (y0 + 170) * s), fill=CINZA)
    d.rectangle(((x0 + 75) * s, (y0 + 92) * s, (x0 + 155) * s, (y0 + 106) * s), fill=CINZA)
    for k in range(3):  # poeira
        d.arc(((x0 + 40 + k * 60) * s, (y0 - 50) * s, (x0 + 80 + k * 60) * s, (y0 - 10) * s), 200, 340, fill=CINZA, width=5 * s)
    # celular em destaque (sobe)
    cx, top = 520, 70 + 40 * (1 - q)
    d.rounded_rectangle(((cx - 110) * s, top * s, (cx + 110) * s, (top + 440) * s), 34 * s, fill=BRANCO, outline=PRETO, width=LW)
    d.rounded_rectangle(((cx - 36) * s, (top + 20) * s, (cx + 36) * s, (top + 33) * s), 6 * s, fill=PRETO)
    for k in range(3):
        y = top + 70 + k * 100
        d.rounded_rectangle(((cx - 85) * s, y * s, (cx + 85) * s, (y + 70) * s), 14 * s, outline=AZUL if k % 2 == 0 else PRETO, width=6 * s)
        d.ellipse(((cx - 70) * s, (y + 18) * s, (cx - 36) * s, (y + 52) * s), fill=AZUL if k % 2 == 0 else PRETO)
    d.ellipse(((cx + 60) * s, (top - 30) * s, (cx + 140) * s, (top + 50) * s), fill=AZUL)
    d.text(((cx + 100) * s, (top + 10) * s), "99+", font=IN("Black", 30 * s), fill=BRANCO, anchor="mm")
    return finish(im)

def il_escudo(p=1.0):
    im, d = canvas(); s = S2; cx = 380 * s
    q = ease(p / 0.6)
    rays(d, cx, 300 * s, 220 * s + 20 * s * q, 270 * s + 30 * s * q, 11, 10, 170, AZUL, 7 * s)
    pts = [(-170, 80), (0, 40), (170, 80), (160, 300), (0, 500), (-160, 300)]
    sh = [(cx + x * s, y * s) for x, y in pts]
    d.polygon(sh, fill=BRANCO); d.line(sh + [sh[0]], fill=PRETO, width=LW, joint="curve")
    # Bíblia aberta pequena dentro do escudo
    L = [(0, 200), (-40, 185), (-110, 195), (-115, 330), (-40, 320), (0, 335)]
    R = [(-x, y) for x, y in L]
    for P in (L, R):
        pp = [(cx + x * s, y * s) for x, y in P]; d.polygon(pp, fill=BRANCO); d.line(pp + [pp[0]], fill=AZUL, width=10 * s, joint="curve")
    d.line((cx, 200 * s, cx, 335 * s), fill=AZUL, width=10 * s)
    d.rectangle((cx + 52 * s, 225 * s, cx + 64 * s, 290 * s), fill=AZUL); d.rectangle((cx + 35 * s, 243 * s, cx + 81 * s, 255 * s), fill=AZUL)
    return finish(im)

def il_igreja_fogo(p=1.0):
    """igreja tremendo + chama (Espírito Santo) — Atos 4:31"""
    im, d = canvas(); s = S2; cx = 380 * s
    q = ease(p / 0.6); sh = math.sin(p * 40) * 6 * s * max(0, 1 - p / 1.5)  # tremida
    # linhas de tremor
    for k in (-1, 1):
        for j in range(3):
            x = cx + k * (230 + j * 28) * s
            d.line((x, (300 + j * 30) * s, x + k * 10 * s, (360 + j * 30) * s), fill=AZUL, width=7 * s)
    x0 = cx - 170 * s + sh
    d.polygon([(x0, 300 * s), (x0 + 170 * s, 170 * s), (x0 + 340 * s, 300 * s)], fill=BRANCO, outline=PRETO, width=LW)
    d.rectangle((x0 + 20 * s, 300 * s, x0 + 320 * s, 500 * s), fill=BRANCO, outline=PRETO, width=LW)
    d.rounded_rectangle((x0 + 135 * s, 390 * s, x0 + 205 * s, 500 * s), 30 * s, outline=PRETO, width=LW)
    d.rectangle((x0 + 164 * s, 215 * s, x0 + 176 * s, 285 * s), fill=PRETO); d.rectangle((x0 + 145 * s, 236 * s, x0 + 195 * s, 248 * s), fill=PRETO)
    # chama azul acima
    fy = 150 * s - 30 * s * q
    pts = [(cx, fy - 120 * s * q), (cx + 45 * s, fy - 40 * s), (cx + 30 * s, fy), (cx, fy + 10 * s), (cx - 30 * s, fy), (cx - 45 * s, fy - 40 * s)]
    if q > 0.05: d.polygon(pts, fill=AZUL)
    d.line((40 * s, 502 * s, 720 * s, 502 * s), fill=PRETO, width=LW)
    return finish(im)

def il_broto(p=1.0):
    """semente brotando — trazer à existência (Romanos 4:17)"""
    im, d = canvas(); s = S2; cx = 380 * s
    q = ease(p / 0.9)
    rays(d, cx, 260 * s, 190 * s, 240 * s, 9, 20, 160, AZUL, 7 * s)
    d.chord((cx - 260 * s, 430 * s, cx + 260 * s, 600 * s), 180, 360, fill=BRANCO, outline=PRETO, width=LW)
    d.ellipse((cx - 30 * s, 440 * s, cx + 30 * s, 480 * s), fill=PRETO)
    top = 450 - 220 * q
    d.line((cx, 455 * s, cx, top * s), fill=AZUL, width=14 * s)
    if q > 0.3:
        r = (q - 0.3) / 0.7
        for k in (-1, 1):
            lx = cx + k * 90 * s * r
            d.ellipse((min(cx, lx), (top + 20 - 40 * r) * s, max(cx, lx) + 1, (top + 20 + 40 * r) * s), fill=AZUL)
    return finish(im)

def il_olho(p=1.0):
    """olho que vela — Jeremias 1:12"""
    im, d = canvas(); s = S2; cx, cy = 380 * s, 300 * s
    q = ease(p / 0.6)
    rays(d, cx, cy, 250 * s, 300 * s, 11, 10, 170, AZUL, 7 * s)
    h = 130 * q + 10
    up = [(cx + 260 * s * math.cos(math.radians(a)), cy - h * s * math.sin(math.radians(a))) for a in range(0, 181, 6)]
    dn = [(cx + 260 * s * math.cos(math.radians(a)), cy - h * s * math.sin(math.radians(a))) for a in range(180, 361, 6)]
    d.polygon(up + dn, fill=BRANCO); d.line(up + dn + [up[0]], fill=PRETO, width=LW, joint="curve")
    if q > 0.3:
        r = 95 * min(1, (q - 0.3) / 0.5)
        d.ellipse((cx - r * s, cy - r * s, cx + r * s, cy + r * s), fill=AZUL)
        d.rectangle((cx - 10 * s, cy - 55 * s, cx + 10 * s, cy + 55 * s), fill=BRANCO)
        d.rectangle((cx - 40 * s, cy - 25 * s, cx + 40 * s, cy - 8 * s), fill=BRANCO)
    return finish(im)

def il_balanca(p=1.0, inclina=1.0):
    """balança da justiça; inclina=1 desequilibrada, 0 equilibrada (com luz)"""
    im, d = canvas(); s = S2; cx = 380 * s
    q = ease(p / 0.8); ang = math.radians(16 * inclina * q)
    if inclina < 0.5: rays(d, cx, 150 * s, 120 * s, 170 * s, 9, 20, 160, AZUL, 7 * s)
    d.line((cx, 120 * s, cx, 480 * s), fill=PRETO, width=LW)                       # coluna
    d.polygon([(cx - 110 * s, 500 * s), (cx + 110 * s, 500 * s), (cx + 60 * s, 470 * s), (cx - 60 * s, 470 * s)], fill=PRETO)
    d.ellipse((cx - 16 * s, 104 * s, cx + 16 * s, 136 * s), fill=AZUL)
    L = 250
    bx = (cx - L * s * math.cos(ang), 150 * s + L * s * math.sin(ang)); ex = (cx + L * s * math.cos(ang), 150 * s - L * s * math.sin(ang))
    d.line((bx, ex), fill=PRETO, width=LW)                                            # travessão
    for k, (x, y) in enumerate((bx, ex)):
        top = y; bot = y + 170 * s
        d.line((x, top, x - 70 * s, bot), fill=PRETO, width=5 * s); d.line((x, top, x + 70 * s, bot), fill=PRETO, width=5 * s)
        d.chord((x - 95 * s, bot - 40 * s, x + 95 * s, bot + 40 * s), 0, 180, fill=AZUL if k == 0 else BRANCO, outline=PRETO, width=LW)
    return finish(im)

def il_tribunal(p=1.0):
    """tribunal celestial: prédio com colunas e luz acima"""
    im, d = canvas(); s = S2; cx = 380 * s
    q = ease(p / 0.7)
    rays(d, cx, 170 * s, 150 * s + 25 * s * q, 200 * s + 35 * s * q, 11, 15, 165, AZUL, 7 * s)
    d.polygon([(cx - 260 * s, 220 * s), (cx, 110 * s), (cx + 260 * s, 220 * s)], fill=BRANCO, outline=PRETO, width=LW)   # frontão
    d.ellipse((cx - 24 * s, 150 * s, cx + 24 * s, 198 * s), fill=AZUL)
    d.rectangle((cx - 250 * s, 220 * s, cx + 250 * s, 250 * s), fill=BRANCO, outline=PRETO, width=LW)
    for k in range(5):                                                              # colunas
        x = cx - 200 * s + k * 100 * s
        d.rectangle((x - 22 * s, 262 * s, x + 22 * s, 440 * s), fill=BRANCO, outline=PRETO, width=7 * s)
    d.rectangle((cx - 270 * s, 450 * s, cx + 270 * s, 480 * s), fill=BRANCO, outline=PRETO, width=LW)
    d.rectangle((cx - 300 * s, 485 * s, cx + 300 * s, 512 * s), fill=BRANCO, outline=PRETO, width=LW)
    return finish(im)

def _estrela(d, x, y, r, col, s):
    pts = []
    for k in range(8):
        rr = r if k % 2 == 0 else r * 0.32
        a = math.pi / 2 + k * math.pi / 4
        pts.append((x + rr * s * math.cos(a), y - rr * s * math.sin(a)))
    d.polygon(pts, fill=col)

def il_estrelas(p=1.0):
    """céu de estrelas (descendência como as estrelas) + horizonte com tenda"""
    im, d = canvas(); s = S2
    pos = [(120, 90, 18), (230, 160, 12), (330, 70, 22), (450, 140, 14), (560, 80, 18), (650, 170, 12), (180, 250, 10),
           (400, 230, 16), (520, 260, 10), (300, 300, 12), (620, 300, 16), (90, 330, 12), (470, 340, 10)]
    for k, (x, y, r) in enumerate(pos): _estrela(d, x * s, y * s, r, AZUL if k % 3 == 0 else PRETO, s)
    d.line((40 * s, 500 * s, 720 * s, 500 * s), fill=PRETO, width=LW)
    cx = 380 * s
    d.polygon([(cx - 110 * s, 500 * s), (cx, 400 * s), (cx + 110 * s, 500 * s)], fill=BRANCO, outline=PRETO, width=LW)
    d.line((cx, 400 * s, cx, 500 * s), fill=PRETO, width=6 * s)
    return finish(im)

def il_caminho(p=1.0):
    """estrada que segue até o horizonte com o sol nascendo"""
    im, d = canvas(); s = S2
    d.pieslice((470 * s, 140 * s, 650 * s, 320 * s), 180, 360, fill=AZUL)
    rays(d, 560 * s, 230 * s, 115 * s, 165 * s, 7, 15, 165, AZUL, 6 * s)
    d.line([(40 * s, 240 * s), (250 * s, 215 * s), (470 * s, 232 * s), (720 * s, 210 * s)], fill=PRETO, width=LW, joint="curve")
    esq = [(390, 236), (360, 280), (300, 340), (230, 420), (150, 510)]
    dir_ = [(420, 236), (440, 280), (470, 340), (520, 420), (600, 510)]
    d.line([(x * s, y * s) for x, y in esq], fill=PRETO, width=LW, joint="curve")
    d.line([(x * s, y * s) for x, y in dir_], fill=PRETO, width=LW, joint="curve")
    for k in range(5):
        t = k / 5; y = 250 + t * 250; x = 405 + (375 - 405) * t * 0.3 + 0
        d.line((x * s, y * s, x * s, (y + 22) * s), fill=CINZA, width=5 * s)
    return finish(im)

def il_tendas(p=1.0):
    """duas tendas lado a lado (Abraão e Ló)"""
    im, d = canvas(); s = S2
    d.ellipse((520 * s, 80 * s, 600 * s, 160 * s), fill=AZUL)
    for cx, w, h in ((280, 190, 200), (530, 130, 140)):
        cx *= s; w *= s; h *= s; base = 470 * s
        d.polygon([(cx - w, base), (cx, base - h), (cx + w, base)], fill=BRANCO, outline=PRETO, width=LW)
        d.line((cx, base - h, cx, base), fill=PRETO, width=6 * s)
        d.polygon([(cx - w * 0.18, base), (cx, base - h * 0.45), (cx + w * 0.18, base)], fill=PRETO)
    d.line((40 * s, 470 * s, 720 * s, 470 * s), fill=PRETO, width=LW)
    return finish(im)

def il_placa(p=1.0, esq="ABRÃO", dir_="LÓ"):
    """placa de bifurcação com dois caminhos"""
    im, d = canvas(); s = S2; cx = 380 * s
    d.line([(cx - 20 * s, 500 * s), (200 * s, 340 * s)], fill=PRETO, width=LW)
    d.line([(cx + 20 * s, 500 * s), (560 * s, 340 * s)], fill=PRETO, width=LW)
    d.line((40 * s, 500 * s, 720 * s, 500 * s), fill=PRETO, width=LW)
    d.rectangle((cx - 10 * s, 120 * s, cx + 10 * s, 500 * s), fill=PRETO)
    f = IN("Black", 34 * s)
    d.polygon([(cx - 10 * s, 150 * s), (cx - 230 * s, 150 * s), (cx - 270 * s, 190 * s), (cx - 230 * s, 230 * s), (cx - 10 * s, 230 * s)], fill=BRANCO, outline=PRETO, width=7 * s)
    d.text((cx - 130 * s, 190 * s), esq, font=f, fill=PRETO, anchor="mm")
    d.polygon([(cx + 10 * s, 250 * s), (cx + 230 * s, 250 * s), (cx + 270 * s, 290 * s), (cx + 230 * s, 330 * s), (cx + 10 * s, 330 * s)], fill=AZUL)
    d.text((cx + 130 * s, 290 * s), dir_, font=f, fill=BRANCO, anchor="mm")
    return finish(im)

def il_jardim(p=1.0):
    """árvore com frutos (Jardim do Éden)"""
    im, d = canvas(); s = S2; cx = 380 * s
    d.line((40 * s, 500 * s, 720 * s, 500 * s), fill=PRETO, width=LW)
    d.polygon([(cx - 26 * s, 500 * s), (cx - 16 * s, 300 * s), (cx + 16 * s, 300 * s), (cx + 26 * s, 500 * s)], fill=BRANCO, outline=PRETO, width=LW)
    d.line((cx, 360 * s, cx - 70 * s, 290 * s), fill=PRETO, width=LW); d.line((cx, 340 * s, cx + 80 * s, 280 * s), fill=PRETO, width=LW)
    for x, y, r in ((0, 190, 150), (-120, 250, 105), (120, 245, 110), (-60, 120, 95), (70, 125, 95)):
        d.ellipse((cx + (x - r) * s, (y - r) * s, cx + (x + r) * s, (y + r) * s), fill=BRANCO, outline=PRETO, width=LW)
    for x, y in ((-90, 230), (60, 170), (130, 270), (-20, 290), (-130, 150)):
        d.ellipse((cx + (x - 20) * s, (y - 20) * s, cx + (x + 20) * s, (y + 20) * s), fill=AZUL)
    for x in (-230, -190, 200, 240):
        d.line((cx + x * s, 500 * s, cx + (x - 10) * s, 470 * s), fill=PRETO, width=5 * s); d.line((cx + x * s, 500 * s, cx + (x + 12) * s, 472 * s), fill=PRETO, width=5 * s)
    return finish(im)

def il_pomba(p=1.0):
    """pomba (Espírito Santo) descendo com luz"""
    im, d = canvas(); s = S2; cx, cy = 380 * s, 300 * s
    q = ease(p / 0.8)
    rays(d, cx, cy, 200 * s + 20 * s * q, 255 * s + 30 * s * q, 11, 10, 170, AZUL, 7 * s)
    w1 = [(cx - 20 * s, cy), (cx - 120 * s, cy - 120 * s), (cx - 230 * s, cy - 150 * s), (cx - 180 * s, cy - 90 * s), (cx - 230 * s, cy - 70 * s), (cx - 160 * s, cy - 30 * s), (cx - 200 * s, cy + 5 * s), (cx - 60 * s, cy + 20 * s)]
    w2 = [(cx + 20 * s, cy), (cx + 120 * s, cy - 120 * s), (cx + 230 * s, cy - 150 * s), (cx + 180 * s, cy - 90 * s), (cx + 230 * s, cy - 70 * s), (cx + 160 * s, cy - 30 * s), (cx + 200 * s, cy + 5 * s), (cx + 60 * s, cy + 20 * s)]
    for w in (w1, w2): d.polygon(w, fill=BRANCO, outline=PRETO, width=LW)
    d.ellipse((cx - 60 * s, cy - 20 * s, cx + 60 * s, cy + 120 * s), fill=BRANCO, outline=PRETO, width=LW)          # corpo
    d.ellipse((cx - 38 * s, cy - 80 * s, cx + 38 * s, cy - 4 * s), fill=BRANCO, outline=PRETO, width=LW)            # cabeça
    d.polygon([(cx - 12 * s, cy - 10 * s), (cx + 12 * s, cy - 10 * s), (cx, cy + 12 * s)], fill=AZUL)                # bico (olhando p/ baixo)
    d.polygon([(cx - 50 * s, cy + 105 * s), (cx + 50 * s, cy + 105 * s), (cx + 70 * s, cy + 190 * s), (cx, cy + 160 * s), (cx - 70 * s, cy + 190 * s)], fill=BRANCO, outline=PRETO, width=LW)  # cauda
    return finish(im)
