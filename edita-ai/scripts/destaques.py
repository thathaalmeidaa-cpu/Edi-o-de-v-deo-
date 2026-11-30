"""Capas de destaques (1080x1920, ícone no centro): fundo marrom, ícone nude em traço."""
import math, os
from PIL import Image, ImageDraw, ImageFilter
OUT = "/home/user/Edi-o-de-v-deo-/edita-ai/destaques/"; os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920; CX, CY = W // 2, H // 2
MARROM, MARROM2, NUDE, ROXO, ROXO_LUZ = (59, 36, 24), (44, 26, 17), (230, 207, 191), (196, 140, 255), (140, 60, 255)
S = 14  # espessura do traço

def base():
    img = Image.new("RGB", (W, H), MARROM); d = ImageDraw.Draw(img)
    for r in range(760, 0, -8):  # leve vinheta radial
        t = r / 760; c = tuple(int(a * (1 - t * 0.35) + b * t * 0.35) for a, b in zip(MARROM, MARROM2))
        d.ellipse((CX - r, CY - r, CX + r, CY + r), fill=c)
    return img, ImageDraw.Draw(img)

def arc_pts(cx, cy, rx, ry, a0, a1, n=60):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def curso(d):
    d.polygon([(CX, CY - 150), (CX + 260, CY - 40), (CX, CY + 70), (CX - 260, CY - 40)], outline=NUDE, width=S)
    d.line(arc_pts(CX, CY + 10, 150, 110, 0, 180), fill=NUDE, width=S, joint="curve")
    d.line([(CX - 150, CY + 10), (CX - 150, CY - 10)], fill=NUDE, width=S); d.line([(CX + 150, CY + 10), (CX + 150, CY - 20)], fill=NUDE, width=S)
    d.line([(CX + 200, CY - 20), (CX + 200, CY + 130)], fill=NUDE, width=S - 4)
    d.ellipse((CX + 182, CY + 120, CX + 218, CY + 156), fill=NUDE)

def alunas(d):
    for dx, sc in ((-120, 0.9), (120, 0.9), (0, 1.05)):
        r = 62 * sc; cx = CX + dx; cy = CY - 70 * sc
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=NUDE, width=S)
        d.line(arc_pts(cx, CY + 150 * sc, 115 * sc, 120 * sc, 200, 340), fill=NUDE, width=S, joint="curve")

def feedbacks(d):
    d.rounded_rectangle((CX - 230, CY - 170, CX + 230, CY + 110), radius=60, outline=NUDE, width=S)
    d.polygon([(CX - 120, CY + 104), (CX - 170, CY + 190), (CX - 50, CY + 104)], fill=NUDE)
    s = 62; cx, cy = CX, CY - 40  # coração
    d.ellipse((cx - s, cy - s * 0.7, cx, cy + s * 0.3), fill=NUDE); d.ellipse((cx, cy - s * 0.7, cx + s, cy + s * 0.3), fill=NUDE)
    d.polygon([(cx - s * 0.98, cy - 4), (cx + s * 0.98, cy - 4), (cx, cy + s * 1.05)], fill=NUDE)

def cilios_led(img, d):
    d.line(arc_pts(CX, CY + 40, 250, 150, 180, 360), fill=NUDE, width=S, joint="curve")   # pálpebra
    d.line(arc_pts(CX, CY - 20, 250, 90, 0, 180), fill=NUDE, width=S, joint="curve")      # olho fechado (cílios para baixo)
    for i in range(9):
        a = math.radians(20 + i * 17.5); x = CX + 250 * math.cos(a); y = CY - 20 + 90 * math.sin(a)
        d.line([(x, y), (x + 55 * math.cos(a), y + 70 * math.sin(a))], fill=NUDE, width=10)
    # brilho do LED (roxo)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gx, gy = CX + 190, CY - 190
    gd.ellipse((gx - 46, gy - 46, gx + 46, gy + 46), fill=ROXO_LUZ + (255,))
    img.paste(glow.filter(ImageFilter.GaussianBlur(34)), (0, 0), glow.filter(ImageFilter.GaussianBlur(34)))
    d = ImageDraw.Draw(img)
    for k in range(4):
        a = math.radians(45 + k * 90); d.line([(gx + 18 * math.cos(a), gy + 18 * math.sin(a)), (gx + 58 * math.cos(a), gy + 58 * math.sin(a))], fill=ROXO, width=10)
    d.ellipse((gx - 22, gy - 22, gx + 22, gy + 22), fill=ROXO)

def agenda(d):
    d.rounded_rectangle((CX - 220, CY - 170, CX + 220, CY + 200), radius=40, outline=NUDE, width=S)
    d.line([(CX - 220, CY - 70), (CX + 220, CY - 70)], fill=NUDE, width=S)
    for x in (CX - 120, CX + 120): d.line([(x, CY - 220), (x, CY - 130)], fill=NUDE, width=S + 4)
    d.line([(CX - 80, CY + 60), (CX - 20, CY + 120), (CX + 100, CY - 5)], fill=NUDE, width=S + 6, joint="curve")

def local(d):
    d.line(arc_pts(CX, CY - 60, 170, 170, 150, 390), fill=NUDE, width=S, joint="curve")
    a1, a2 = math.radians(150), math.radians(30)
    d.line([(CX + 170 * math.cos(a1), CY - 60 + 170 * math.sin(a1)), (CX, CY + 220), (CX + 170 * math.cos(a2), CY - 60 + 170 * math.sin(a2))], fill=NUDE, width=S, joint="curve")
    d.ellipse((CX - 60, CY - 120, CX + 60, CY), outline=NUDE, width=S)

def joias(d):
    pts = [(CX - 220, CY - 60), (CX - 130, CY - 170), (CX + 130, CY - 170), (CX + 220, CY - 60), (CX, CY + 200)]
    d.polygon(pts, outline=NUDE, width=S)
    d.line([(CX - 220, CY - 60), (CX + 220, CY - 60)], fill=NUDE, width=S)
    d.line([(CX - 130, CY - 170), (CX - 70, CY - 60), (CX, CY + 200)], fill=NUDE, width=S - 4)
    d.line([(CX + 130, CY - 170), (CX + 70, CY - 60), (CX, CY + 200)], fill=NUDE, width=S - 4)
    d.line([(CX - 70, CY - 60), (CX, CY - 170), (CX + 70, CY - 60)], fill=NUDE, width=S - 4)

def loja(d):
    d.rounded_rectangle((CX - 200, CY - 100, CX + 200, CY + 210), radius=30, outline=NUDE, width=S)
    d.line(arc_pts(CX, CY - 100, 100, 110, 180, 360), fill=NUDE, width=S, joint="curve")
    d.ellipse((CX - 112, CY - 40, CX - 84, CY - 12), fill=NUDE); d.ellipse((CX + 84, CY - 40, CX + 112, CY - 12), fill=NUDE)

ICONS = [("curso", curso), ("alunas", alunas), ("feedbacks", feedbacks), ("cilios_led", None), ("agenda", agenda),
         ("localizacao", local), ("semi_joias", joias), ("loja", loja)]
prev = Image.new("RGB", (len(ICONS) * 250 + 30, 280), (255, 255, 255))
for i, (nome, fn) in enumerate(ICONS):
    img, _ = base()
    lay = Image.new("RGB", (W, H), (0, 0, 0)); ld = ImageDraw.Draw(lay)
    tmp = Image.new("RGB", (W, H), MARROM); td = ImageDraw.Draw(tmp)
    if nome == "cilios_led": cilios_led(tmp, td)
    else: fn(td)
    # máscara do ícone = onde tmp difere do fundo liso
    import numpy as np
    diff = np.abs(np.asarray(tmp).astype(int) - np.array(MARROM)).sum(2)
    mask = Image.fromarray((np.clip(diff * 3, 0, 255)).astype("uint8"))
    K = 1.35
    big = tmp.resize((int(W * K), int(H * K)), Image.LANCZOS); bm = mask.resize(big.size, Image.LANCZOS)
    ox, oy = (big.width - W) // 2, (big.height - H) // 2
    img.paste(big.crop((ox, oy, ox + W, oy + H)), (0, 0), bm.crop((ox, oy, ox + W, oy + H)))
    img.save(OUT + f"destaque_{nome}.jpg", quality=95)
    c = img.crop((0, CY - 540, W, CY + 540)).resize((220, 220), Image.LANCZOS)
    m = Image.new("L", (220, 220), 0); ImageDraw.Draw(m).ellipse((0, 0, 219, 219), fill=255)
    prev.paste(c, (30 + i * 250, 20), m)
prev.save("/tmp/claude-0/-home-user-Edi-o-de-v-deo-/6b3c6dd3-6958-5133-8408-a94ee002eda3/scratchpad/destaques.png")
prev.save(OUT + "previa_destaques.png")
print("ok")
