"""Texto 'leia a legenda' no padrão da marca: Playfair branco + destaque caramelo itálico + Inter nude."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920
F = "/home/user/Edi-o-de-v-deo-/edita-ai/fontes/"
PF, PFI = ImageFont.truetype(F + "pf3.ttf", 62), ImageFont.truetype(F + "pf2.ttf", 66)
IN = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 30)
BRANCO, CARAMELO, NUDE = (255, 255, 255), (168, 116, 63), (230, 207, 191)
LINES = [[("10 coisas que eu faria", 0)], [("ainda em dezembro para", 0)], [("começar ", 0), ("2027", 1)], [("com os resultados que", 0)], [("eu desejo", 0)]]
img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
hz = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(hz).ellipse((110, 620, 970, 1180), fill=(20, 12, 8, 120)); img.alpha_composite(hz.filter(ImageFilter.GaussianBlur(70)))
txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
y = 690
for parts in LINES:
    w = sum(d.textlength(t, font=PFI if a else PF) for t, a in parts); x = (W - w) / 2
    for t, a in parts:
        d.text((x, y + 58), t, font=PFI if a else PF, fill=(CARAMELO if a else BRANCO) + (255,), anchor="ls"); x += d.textlength(t, font=PFI if a else PF)
    y += 78
lab = "LEIA A LEGENDA"; tr = 6
w = sum(d.textlength(c, font=IN) for c in lab) + tr * (len(lab) - 1); x = (W - w) / 2
for c in lab: d.text((x, y + 40), c, font=IN, fill=NUDE + (255,)); x += d.textlength(c, font=IN) + tr
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.paste((20, 12, 8, 255), (0, 3), txt.split()[3])
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
img.alpha_composite(txt); img.save("texto.png"); print("ok")
