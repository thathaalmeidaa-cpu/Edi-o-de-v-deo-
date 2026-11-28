"""Capas de destaques do Instagram (1080x1920, ícone no centro: aparece no círculo do perfil).
Fundo preto, ícone em traço branco com detalhe azul (cores da Cidade Forte).
uso: python3 destaques.py PASTA_SAIDA"""
import sys, os, math
from PIL import Image, ImageDraw

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920; S = 2
FUNDO = (14, 14, 18); BRANCO = (255, 255, 255); AZUL = (37, 99, 235)
LW = 30 * S

def base():
    im = Image.new("RGB", (W * S, H * S), FUNDO); return im, ImageDraw.Draw(im)

def done(im, nome):
    im.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, nome + ".png"))

C = (W * S // 2, H * S // 2)
def P(x, y): return (C[0] + x * S, C[1] + y * S)

def heart(d, cx, cy, r, **kw):
    pts = []
    for i in range(200):
        t = 2 * math.pi * i / 200
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * r / 16, cy - y * r / 16))
    if "fill" in kw: d.polygon(pts, fill=kw["fill"])
    if "outline" in kw: d.line(pts + [pts[0]], fill=kw["outline"], width=kw.get("width", LW), joint="curve")

def contribuicao():
    im, d = base()
    heart(d, C[0], C[1], 210 * S, outline=BRANCO)
    heart(d, C[0], C[1] + 10 * S, 90 * S, fill=AZUL)
    done(im, "destaque_contribuicao")

def eventos():
    im, d = base()
    x0, y0, x1, y1 = P(-210, -170) + P(210, 220)
    d.rounded_rectangle((x0, y0, x1, y1), 40 * S, outline=BRANCO, width=LW)
    d.line((x0, y0 + 110 * S, x1, y0 + 110 * S), fill=BRANCO, width=LW)
    for dx in (-110, 110):
        d.line(P(dx, -225) + P(dx, -130), fill=BRANCO, width=LW)
    # grade de dias
    for r in range(2):
        for c in range(3):
            x, y = -120 + c * 120, 40 + r * 100
            if (r, c) == (0, 1): d.rounded_rectangle(P(x - 42, y - 36) + P(x + 42, y + 36), 14 * S, fill=AZUL)
            else: d.ellipse(P(x - 16, y - 16) + P(x + 16, y + 16), fill=BRANCO)
    done(im, "destaque_eventos")

def celulas():
    im, d = base()
    roof = [P(-250, -20), P(0, -240), P(250, -20)]
    d.line(roof, fill=BRANCO, width=LW, joint="curve")
    d.line([P(-195, -60), P(-195, 230), P(195, 230), P(195, -60)], fill=BRANCO, width=LW, joint="curve")
    # 3 pessoas dentro (a do meio em azul)
    for x, col, sc in ((-100, BRANCO, 0.85), (100, BRANCO, 0.85), (0, AZUL, 1.0)):
        r = 34 * sc
        d.ellipse(P(x - r, 40 - r - 10 * sc) + P(x + r, 40 + r - 10 * sc), fill=col)
        d.chord(P(x - 62 * sc, 95) + P(x + 62 * sc, 95 + 160 * sc), 180, 360, fill=col)
    done(im, "destaque_celulas")

def localizacao():
    im, d = base()
    cx, cy, r, ty = 0, -70, 170, 250
    D = ty - cy; al = math.degrees(math.acos(r / D))  # ângulo da tangente
    # arco de cima (da tangente esquerda à direita, passando pelo topo) + duas retas até a ponta
    a0, a1 = 90 + al, 90 - al + 360
    arc = [(cx + r * math.cos(math.radians(t)), cy + r * math.sin(math.radians(t))) for t in [a0 + (a1 - a0) * i / 120 for i in range(121)]]
    pts = [P(x, y) for x, y in arc] + [P(0, ty)]
    d.line(pts + [pts[0]], fill=BRANCO, width=LW, joint="curve")
    d.ellipse(P(-60, cy - 60) + P(60, cy + 60), fill=AZUL)
    d.arc(P(-150, 225) + P(150, 300), 20, 160, fill=BRANCO, width=16 * S)
    done(im, "destaque_localizacao")

def pregacoes():
    im, d = base()
    # Bíblia aberta
    L = [P(0, -110), P(-90, -140), P(-250, -120), P(-260, 150), P(-90, 130), P(0, 160)]
    R = [(2 * C[0] - x, y) for x, y in L]
    for pts in (L, R): d.line(pts + [pts[0]], fill=BRANCO, width=LW, joint="curve")
    d.line(P(0, -110) + P(0, 160), fill=BRANCO, width=LW)
    for k in range(3):
        y = -60 + k * 55
        d.line(P(-200, y) + P(-60, y - 8), fill=BRANCO, width=16 * S)
    d.rectangle(P(118, -75) + P(142, 75), fill=AZUL); d.rectangle(P(80, -30) + P(180, -6), fill=AZUL)
    d.polygon([P(-14, 160), P(14, 160), P(14, 250), P(0, 232), P(-14, 250)], fill=AZUL)
    done(im, "destaque_pregacoes")

def quem_somos():
    im = Image.new("RGB", (W, H), FUNDO)
    lg = Image.open(os.path.join(os.path.dirname(__file__), "..", "marca", "logo_preta.png")).convert("RGBA")
    a = lg.split()[3]
    # só o símbolo (parte de cima, sem o nome)
    bbox_sym = (0, 0, lg.width, int(lg.height * 0.78))
    a = a.crop(bbox_sym); a = a.crop(a.getbbox())
    wh = Image.new("RGBA", a.size, BRANCO + (255,)); wh.putalpha(a)
    w = 520; wh = wh.resize((w, int(a.height * w / a.width)), Image.LANCZOS)
    im.paste(wh, ((W - wh.width) // 2, (H - wh.height) // 2), wh)
    im.save(os.path.join(OUT, "destaque_quem_somos.png"))

for f in (contribuicao, eventos, celulas, localizacao, pregacoes, quem_somos): f()
print("ok")
