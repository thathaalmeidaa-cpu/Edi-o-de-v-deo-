"""'Leia a legenda' minimalista no padrão da marca."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920
F = "/home/user/Edi-o-de-v-deo-/edita-ai/fontes/"
PF, PFI = ImageFont.truetype(F + "pf3.ttf", 48), ImageFont.truetype(F + "pf2.ttf", 52)
IN = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 26)
BRANCO, CARAMELO, NUDE = (255, 255, 255), (168, 116, 63), (230, 207, 191)
LINES = [[("10 coisas que eu faria ainda em dezembro", 0)], [("para começar ", 0), ("2027", 1), (" com os", 0)], [("resultados que eu desejo", 0)]]
txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
y = 800
for parts in LINES:
    w = sum(d.textlength(t, font=PFI if a else PF) for t, a in parts); x = (W - w) / 2
    for t, a in parts:
        d.text((x, y), t, font=PFI if a else PF, fill=(CARAMELO if a else BRANCO) + (255,), anchor="ls"); x += d.textlength(t, font=PFI if a else PF)
    y += 64
lab = "LEIA A LEGENDA"; tr = 6
w = sum(d.textlength(c, font=IN) for c in lab) + tr * (len(lab) - 1); x = (W - w) / 2
for c in lab: d.text((x, y + 6), c, font=IN, fill=NUDE + (255,), anchor="ls"); x += d.textlength(c, font=IN) + tr
a = txt.split()[3]
sh = Image.new("RGBA", (W, H), (20, 12, 8, 0)); sh.putalpha(a.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3)))
img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); img.alpha_composite(sh); img.alpha_composite(txt); img.save("texto.png"); print("ok")
