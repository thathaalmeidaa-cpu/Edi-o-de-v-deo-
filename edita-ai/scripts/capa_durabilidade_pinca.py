"""Capa simples (estilo do modelo): foto escurecida + frase grande em serifa, final em roxo."""
import sys
sys.argv = [sys.argv[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
from PIL import ImageEnhance
C = "/home/user/Edi-o-de-v-deo-/edita-ai/capas/"
ROXO, ROXO_LUZ = (196, 140, 255), (140, 60, 255)
src = Image.open(C + "forca_73.5.png").convert("RGB")
src = src.resize((int(1080 * 1.25), int(1920 * 1.25)), Image.LANCZOS)
src = src.crop((115, 0, 115 + 1080, 1920))
src = ImageEnhance.Brightness(src).enhance(0.72)
img = src.convert("RGBA")
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
for y in range(0, 1100): d.line([(0, y), (W, y)], fill=(14, 9, 6, int(170 * (1 - y / 1100) ** 1.1)))
img.alpha_composite(sh)
def line(txt, font, col, glow=False):
    tw = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(txt, font=font); asc, desc = font.getmetrics()
    im = Image.new("RGBA", (int(tw) + 80, asc + desc + 80), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    if glow:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text((40, 40), txt, font=font, fill=ROXO_LUZ + (255,), stroke_width=5, stroke_fill=ROXO_LUZ + (255,))
        for r in (26, 10): out.alpha_composite(g.filter(ImageFilter.GaussianBlur(r)))
    dd.text((40, 40), txt, font=font, fill=col)
    s = Image.new("RGBA", im.size, (0, 0, 0, 0)); s.paste((0, 0, 0, 150), (0, 4), im.split()[3])
    out.alpha_composite(s.filter(ImageFilter.GaussianBlur(8))); out.alpha_composite(im); return out
L = [line("Agora eu quero ver", PF(84), BRANCO), line("falarem que os cílios", PF(84), BRANCO), line("caíram sozinhos!", PFI(112), (168, 116, 63))]
y = 255
for im in L:
    img.alpha_composite(im, ((W - im.width) // 2, y)); y += im.height - 70
img.convert("RGB").save(C + "capa_durabilidade_pinca.jpg", quality=95); print("ok")
