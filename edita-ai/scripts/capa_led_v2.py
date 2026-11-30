"""Capa nova do lançamento Cílios de LED: foco no olho + luz LED, fundo escurecido, título em evidência."""
import sys
sys.argv = [sys.argv[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
C = "/home/user/Edi-o-de-v-deo-/edita-ai/capas/"
CARAMELO = (168, 116, 63)
ROXO, ROXO_LUZ = (196, 140, 255), (140, 60, 255)   # LED continua roxo (pedido dela)

src = Image.open(C + "led4k_24.8.png").convert("RGB")
bg = src.crop((405, 600, 1080, 1800)).resize((W, H), Image.LANCZOS)        # zoom no olho + LED, sem a boca
bg = bg.filter(ImageFilter.GaussianBlur(2.2))
bg = ImageEnhance.Brightness(bg).enhance(0.62) if False else bg
from PIL import ImageEnhance
bg = ImageEnhance.Brightness(bg).enhance(0.55)
img = bg.convert("RGBA")

# vinheta forte + escurecido em cima (onde vai o título); luz do LED fica visível
LX, LY = int((680 - 405) * W / 675), int((1200 - 600) * H / 1200)
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
for y in range(H):
    top = 230 * max(0, 1 - y / 900) ** 1.1
    bot = 200 * max(0, (y - 1350) / 570) ** 1.2
    d.line([(0, y), (W, y)], fill=(14, 9, 6, int(min(240, top + bot + 60))))
hole = Image.new("L", (W, H), 0); ImageDraw.Draw(hole).ellipse((LX - 260, LY - 200, LX + 260, LY + 200), fill=150)
hole = hole.filter(ImageFilter.GaussianBlur(90))
a = ImageChops.subtract(sh.split()[3], hole) if False else None
from PIL import ImageChops
sh.putalpha(ImageChops.subtract(sh.split()[3], hole))
img.alpha_composite(sh)
# reforça a luz roxa real do LED
gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((LX - 70, LY - 70, LX + 70, LY + 70), fill=ROXO_LUZ + (150,))
img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(60)))

def spaced(dr, cx, y, txt, font, fill, track=6):
    w = sum(dr.textlength(c, font=font) for c in txt) + track * (len(txt) - 1); x = cx - w / 2
    for c in txt: dr.text((x, y), c, font=font, fill=fill); x += dr.textlength(c, font=font) + track

d = ImageDraw.Draw(img)
# etiqueta NOVIDADE (nude, letra marrom)
f = IN("ExtraBold", 40); t = "NOVIDADE"; tw = sum(d.textlength(c, font=f) for c in t) + 6 * (len(t) - 1)
pw, ph = tw + 90, 88; d.rounded_rectangle(((W - pw) / 2, 330, (W + pw) / 2, 330 + ph), radius=ph // 2, fill=NUDE)
spaced(d, W / 2, 349, t, f, MARROM, 6)
# "Cílios de" branco
t1 = text_runs([("Cílios de", False)], 124); img.alpha_composite(t1, ((W - t1.width) // 2, 450))
# LED roxo com brilho
glow = Image.new("RGBA", (W, 640), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
gd.text((W / 2, 320), "LED", font=PFI(300), fill=ROXO_LUZ + (255,), anchor="mm", stroke_width=10, stroke_fill=ROXO_LUZ + (255,))
lay = Image.new("RGBA", glow.size, (0, 0, 0, 0))
for r in (60, 30, 12): lay.alpha_composite(glow.filter(ImageFilter.GaussianBlur(r)))
ImageDraw.Draw(lay).text((W / 2, 320), "LED", font=PFI(300), fill=ROXO, anchor="mm")
img.alpha_composite(lay, (0, 430))
# linha + subtítulo caramelo
d = ImageDraw.Draw(img)
d.line([(300, 1105), (W - 300, 1105)], fill=NUDE + (160,), width=2)
f2 = IN("SemiBold", 42); t2 = "DURABILIDADE DE 30 A 40 DIAS"
sh2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); spaced(ImageDraw.Draw(sh2), W / 2, 1140, t2, f2, (0, 0, 0, 200), 4)
img.alpha_composite(sh2.filter(ImageFilter.GaussianBlur(6)))
spaced(ImageDraw.Draw(img), W / 2, 1140, t2, f2, CARAMELO + (255,), 4)
img.convert("RGB").save(C + "capa_lancamento_led.jpg", quality=95); print("ok")
