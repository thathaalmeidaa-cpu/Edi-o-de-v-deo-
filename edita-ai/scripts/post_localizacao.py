"""Post de localização (1080x1350), padrão creme da marca, com mapa ilustrado (não é mapa real)."""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = "/home/user/Edi-o-de-v-deo-/edita-ai/fontes/"; I = "/usr/share/fonts/opentype/inter/"
PF = lambda s: ImageFont.truetype(F + "pf3.ttf", s); PFI = lambda s: ImageFont.truetype(F + "pf2.ttf", s)
IN = lambda w, s: ImageFont.truetype(I + f"Inter-{w}.otf", s)
CREME, MARROM, CARAMELO, NUDE = (254, 253, 249), (59, 36, 24), (168, 116, 63), (230, 207, 191)
B = "/home/user/Edi-o-de-v-deo-/edita-ai/"
W, H = 1080, 1350
img = Image.new("RGB", (W, H), CREME); d = ImageDraw.Draw(img)
logo = Image.open(B + "feedback/capa_antiga.jpg").crop((690, 15, 1005, 112))
img.paste(logo, ((W - logo.width) // 2, 40))
def spaced(dr, cx, y, txt, font, fill, track=6):
    w = sum(dr.textlength(c, font=font) for c in txt) + track * (len(txt) - 1); x = cx - w / 2
    for c in txt: dr.text((x, y), c, font=font, fill=fill); x += dr.textlength(c, font=font) + track

f = IN("Bold", 30); t = "ONDE ESTAMOS"; tw = sum(d.textlength(c, font=f) for c in t) + 6 * (len(t) - 1)
pw = tw + 80; d.rounded_rectangle(((W - pw) / 2, 185, (W + pw) / 2, 249), radius=32, fill=NUDE); spaced(d, W / 2, 200, t, f, MARROM, 6)
t1, t2 = "Venha nos ", "visitar"
w = d.textlength(t1, font=PF(96)) + d.textlength(t2, font=PFI(104)); x = (W - w) / 2
d.text((x, 275), t1, font=PF(96), fill=MARROM); d.text((x + d.textlength(t1, font=PF(96)), 268), t2, font=PFI(104), fill=CARAMELO)

# mapa ilustrado
mx0, my0, mw, mh = 110, 440, 860, 420
mp = Image.new("RGBA", (mw, mh), (0, 0, 0, 0)); md = ImageDraw.Draw(mp)
md.rounded_rectangle((0, 0, mw - 1, mh - 1), radius=36, fill=(244, 236, 226))
random.seed(7)
for _ in range(7):  # quarteirões
    x0, y0 = random.randint(20, mw - 220), random.randint(20, mh - 140)
    md.rounded_rectangle((x0, y0, x0 + random.randint(90, 200), y0 + random.randint(60, 120)), radius=14, fill=(236, 224, 209))
for y in (110, 250, 340): md.line([(0, y), (mw, y + 30)], fill=(255, 255, 255), width=26)
for x in (180, 470, 700): md.line([(x, 0), (x - 40, mh)], fill=(255, 255, 255), width=26)
md.line([(0, 190), (mw, 120)], fill=(226, 205, 180), width=34)  # avenida
# rota pontilhada até o pin
pts = [(60, 380), (200, 330), (330, 260), (430, 215)]
for (a, b) in zip(pts, pts[1:]):
    n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / 22)
    for k in range(n):
        if k % 2 == 0:
            p1 = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n); p2 = (a[0] + (b[0] - a[0]) * (k + 1) / n, a[1] + (b[1] - a[1]) * (k + 1) / n)
            md.line([p1, p2], fill=CARAMELO, width=7)
mask = Image.new("L", (mw, mh), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, mw - 1, mh - 1), radius=36, fill=255)
sh = Image.new("RGBA", (mw + 120, mh + 120), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((60, 72, 60 + mw, 72 + mh), radius=36, fill=(80, 50, 30, 50))
sh = sh.filter(ImageFilter.GaussianBlur(22)); img.paste(sh, (mx0 - 60, my0 - 60), sh)
img.paste(mp, (mx0, my0), mask)
# pin
d = ImageDraw.Draw(img)
px, py, r = mx0 + 470, my0 + 150, 62
ps = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ps).ellipse((px - 50, py + 95, px + 50, py + 115), fill=(0, 0, 0, 90))
ps = ps.filter(ImageFilter.GaussianBlur(6)); img.paste(ps, (0, 0), ps); d = ImageDraw.Draw(img)
d.ellipse((px - r, py - r - 40, px + r, py + r - 40), fill=MARROM)
d.polygon([(px - r * 0.86, py - 10), (px + r * 0.86, py - 10), (px, py + 105)], fill=MARROM)
d.ellipse((px - 26, py - 66, px + 26, py - 14), fill=NUDE)

# endereço
d.text((W / 2, 945), "Rua Maria Francisca, 701", font=PF(64), fill=MARROM, anchor="mm")
d.text((W / 2, 1020), "Bairro Boa Vista  ·  Belo Horizonte / MG", font=IN("Medium", 36), fill=CARAMELO, anchor="mm")
d.line([(330, 1080), (W - 330, 1080)], fill=NUDE, width=3)
# chamada
bw, bh = 620, 96; bx, by = (W - bw) / 2, 1120
d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=48, fill=MARROM)
d.text((W / 2, by + bh / 2), "Agende pelo link da bio", font=IN("Bold", 38), fill=NUDE, anchor="mm")
d.text((W / 2, 1270), "@thaisalmeidaabeauty", font=IN("SemiBold", 32), fill=CARAMELO, anchor="mm")
img.save(B + "posts/post_localizacao.jpg", quality=95); print("ok")
