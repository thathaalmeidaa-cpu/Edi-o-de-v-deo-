"""Texto estilo 'leia a legenda': discreto, branco, centralizado, fixo o vídeo todo."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 46)
f2 = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 36)
L = ["10 coisas que eu faria ainda em dezembro", "para começar 2027 com os", "resultados que eu desejo"]
img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
y = 760
for l in L: d.text((W / 2, y), l, font=f, fill=255, anchor="mm"); y += 64
d.text((W / 2, y + 40), "(leia a legenda)", font=f2, fill=200, anchor="mm")
sh = Image.new("RGBA", (W, H), (0, 0, 0, 255)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, int(v * 1.0))))
img.alpha_composite(sh); wt = Image.new("RGBA", (W, H), (255, 255, 255, 255)); wt.putalpha(m); img.alpha_composite(wt)
img.save("texto.png"); print("ok")
