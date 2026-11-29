"""Montagem: leão amarrado no banco do passageiro ao lado da Thaís."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops

D = "/home/user/Edi-o-de-v-deo-/edita-ai/leao/"
base = Image.open(D + "thais.jpg").convert("RGBA"); BW, BH = base.size
pm = Image.open(D + "thais_m.png").convert("L")
lion = Image.open(D + "leao2.jpg").convert("RGB")
lm = Image.open(D + "leao2_m.png").convert("L")

# --- leão: recorte, escala e cor parecidas com a luz do carro ---
box = (0, 0, 1320, 1662)
L = lion.crop(box); M = lm.crop(box)
S = 0.92
L = L.resize((int(L.width * S), int(L.height * S)), Image.LANCZOS)
M = M.resize(L.size, Image.LANCZOS)
L = ImageEnhance.Color(L).enhance(1.0)
L = ImageEnhance.Brightness(L).enhance(0.97)
L = ImageEnhance.Contrast(L).enhance(1.04)
r, g, b = L.split()
r = r.point(lambda v: v * 1.0); b = b.point(lambda v: v * 0.98)
L = Image.merge("RGB", (r, g, b))
# tira o azul do céu que fica na borda da juba
_a = np.asarray(L).astype(np.float32); _lim = (_a[..., 0] * 0.55 + _a[..., 1] * 0.45) * 0.85
_a[..., 2] = np.minimum(_a[..., 2], _lim); L = Image.fromarray(_a.clip(0, 255).astype(np.uint8))
# some a parte de baixo (patas) suavemente, como se entrasse na sombra do banco
grad = Image.new("L", M.size, 255); gd = ImageDraw.Draw(grad)
for y in range(M.height - 140, M.height):
    gd.line([(0, y), (M.width, y)], fill=int(255 * (1 - (y - (M.height - 140)) / 140) ** 0.8))
M = ImageChops.multiply(M, grad)
M = M.point(lambda v: 0 if v < 20 else v)
LX, LY = -115, 334  # posição do recorte no quadro
lion_rgba = L.convert("RGBA"); lion_rgba.putalpha(M)

canvas = base.copy()
# sombra do leão no banco
sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
shm = Image.new("L", base.size, 0); shm.paste(M, (LX + 35, LY + 30))
sh.putalpha(shm.point(lambda v: int(v * 0.55)).filter(ImageFilter.GaussianBlur(40)))
canvas.alpha_composite(sh)
canvas.alpha_composite(lion_rgba, (LX, LY))

# máscara do leão no quadro (para as cordas só aparecerem sobre ele)
lionmask = Image.new("L", base.size, 0); lionmask.paste(M, (LX, LY))

# --- cordas ---
def rope_layer(points, w=34):
    """corda redonda (sombreado cilíndrico) e torcida ao longo de uma polilinha"""
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # reamostra o caminho a cada 3 px
    P = []
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        n = max(1, int(math.hypot(x2 - x1, y2 - y1) / 3))
        P += [(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n) for i in range(n)]
    P.append(points[-1])
    d.line(P, fill=(70, 50, 30, 255), width=w + 4, joint="curve")
    for k in range(w // 2, -1, -2):  # de fora para dentro: mais claro no meio
        f = 1 - (k / (w / 2)) ** 2
        c = (int(110 + 95 * f), int(82 + 80 * f), int(50 + 62 * f))
        off = -k * 0.25  # luz vem de cima
        d.line([(x, y + off) for x, y in P], fill=c + (255,), width=max(2, 2 * k), joint="curve")
    # fios torcidos
    for i in range(0, len(P) - 2, 5):
        (x1, y1), (x2, y2) = P[i], P[min(i + 2, len(P) - 1)]
        sg = math.hypot(x2 - x1, y2 - y1) or 1
        ux, uy = (x2 - x1) / sg, (y2 - y1) / sg; nx, ny = -uy, ux
        h = w * 0.48
        a = (x1 + nx * h - ux * 6, y1 + ny * h - uy * 6); b = (x1 - nx * h + ux * 6, y1 - ny * h + uy * 6)
        d.line([a, b], fill=(85, 60, 35, 150), width=3)
    return lay

def wrap(cx, cy, rx, ry, tilt=0, a0=10, a1=170, n=40):
    """arco da frente de uma volta de corda em torno do corpo (elipse)"""
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        x, y = rx * math.cos(a), ry * math.sin(a)
        xr = x * math.cos(tilt) - y * math.sin(tilt); yr = x * math.sin(tilt) + y * math.cos(tilt)
        pts.append((cx + xr, cy + yr))
    return pts

body = lionmask.filter(ImageFilter.MaxFilter(9))
def add_rope(pts, w=40, clip=True):
    lay = rope_layer(pts, w)
    if clip:
        a = ImageChops.multiply(lay.split()[3], body); lay.putalpha(a)
    # sombrinha embaixo da corda
    s = Image.new("RGBA", base.size, (0, 0, 0, 0)); s.putalpha(lay.split()[3].point(lambda v: int(v * 0.5)))
    s = s.filter(ImageFilter.GaussianBlur(8))
    canvas.alpha_composite(s, (0, 10)); canvas.alpha_composite(lay)

# coordenadas de referência do leão no quadro
cx = LX + 690 * S                       # centro da cara
neck_y = LY + 1000 * S                   # pescoço / juba de baixo
chest_y = LY + 1200 * S                  # peito
legs_y = LY + 1480 * S                  # patas
add_rope(wrap(cx, neck_y, 430, 110, tilt=-0.06, a0=2, a1=178), 40)
add_rope(wrap(cx + 10, chest_y, 450, 120, tilt=0.07, a0=2, a1=178), 42)
add_rope(wrap(cx - 40, LY + 1415 * S, 340, 55, tilt=0.03, a0=2, a1=178), 38)
# nó
kn = Image.new("RGBA", base.size, (0, 0, 0, 0)); kd = ImageDraw.Draw(kn)
kx, ky = cx - 60, LY + 1415 * S + 52
kd.ellipse((kx - 42, ky - 34, kx + 42, ky + 34), fill=(120, 90, 55, 255))
kd.ellipse((kx - 36, ky - 28, kx + 36, ky + 28), fill=(196, 160, 112, 255))
for i in range(-2, 3): kd.line([(kx - 30, ky + i * 11 - 8), (kx + 30, ky + i * 11 + 8)], fill=(120, 90, 55, 220), width=4)
canvas.alpha_composite(kn)

# --- cinto de segurança (sai da coluna do carro e cruza o leão) ---
belt = Image.new("RGBA", base.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(belt)
p0, p1 = (30, 1120), (cx + 330, legs_y + 40)
bd.line([p0, p1], fill=(28, 28, 30, 255), width=58)
bd.line([(p0[0] + 18, p0[1]), (p1[0] + 18, p1[1])], fill=(55, 55, 58, 200), width=6)
bd.line([(p0[0] - 20, p0[1]), (p1[0] - 20, p1[1])], fill=(55, 55, 58, 160), width=4)
bs = Image.new("RGBA", base.size, (0, 0, 0, 0)); bs.putalpha(belt.split()[3].point(lambda v: int(v * 0.45)))
canvas.alpha_composite(bs.filter(ImageFilter.GaussianBlur(10)), (8, 14)); canvas.alpha_composite(belt)

# --- a Thaís sempre na frente (cabelo, ombro, braço) ---
front = base.copy(); front.putalpha(pm)
canvas.alpha_composite(front)
bag = Image.new("L", base.size, 0)
ImageDraw.Draw(bag).polygon([(0, 1610), (150, 1625), (285, 1700), (300, 1800), (290, 2080), (0, 2100)], fill=255)
bagl = base.copy(); bagl.putalpha(bag.filter(ImageFilter.GaussianBlur(3))); canvas.alpha_composite(bagl)

canvas.convert("RGB").save(D + "thais-leao2.jpg", quality=94)
print("ok", cx, neck_y, chest_y, legs_y)
