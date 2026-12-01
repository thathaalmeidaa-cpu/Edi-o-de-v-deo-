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
a = txt.split()[3]
sh = Image.new("RGBA", (W, H), (20, 12, 8, 0)); sh.putalpha(a.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3)))
img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); img.alpha_composite(sh); img.alpha_composite(txt)
IB = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 30); lab = "LEIA A LEGENDA"; tr = 5
dd = ImageDraw.Draw(img); w = sum(dd.textlength(c, font=IB) for c in lab) + tr * (len(lab) - 1)
pw, ph = w + 70, 64; px, py = (W - pw) / 2, y + 10
ps = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ps).rounded_rectangle((px, py + 6, px + pw, py + ph + 6), radius=32, fill=(0, 0, 0, 110))
img.alpha_composite(ps.filter(ImageFilter.GaussianBlur(10))); dd = ImageDraw.Draw(img)
dd.rounded_rectangle((px, py, px + pw, py + ph), radius=32, fill=NUDE + (255,))
x = px + 35
for c in lab: dd.text((x, py + ph / 2), c, font=IB, fill=(59, 36, 24), anchor="lm"); x += dd.textlength(c, font=IB) + tr
img.save("texto.png"); print("ok")
