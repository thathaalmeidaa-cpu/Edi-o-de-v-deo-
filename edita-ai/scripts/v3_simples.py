"""v3 versão simples: um único texto durante o vídeo todo."""
import sys
_a = sys.argv; sys.argv = [_a[0]]
from v1_overlay import *
sys.argv = _a
DUR = 28.5
def linha(txt, size=62):
    f = IN("Bold", size); asc, desc = f.getmetrics()
    w = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(txt, font=f)
    im = Image.new("RGBA", (int(w) + 40, asc + desc + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((20, 15), txt, font=f, fill=BRANCO, stroke_width=3, stroke_fill=(0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (0, 4), im.split()[3])
    out = sh.filter(ImageFilter.GaussianBlur(8)); out.alpha_composite(im); return out
TXT = stack([linha("Agora eu quero ver vocês"), linha("falarem que o cílio"), linha("caiu sozinho...")], gap=-14)
scr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(scr)
for y in range(0, 620): sd.line([(0, y), (W, y)], fill=(0, 0, 0, int(90 * (1 - y / 620) ** 1.3)))
def frame_at(t):
    fr = scr.copy(); place(fr, TXT, W / 2, 270, min(1, ease(t / 0.3))); return fr
if __name__ == "__main__":
    if len(sys.argv) > 1: frame_at(5.0).save(sys.argv[1]); sys.exit()
    f0 = frame_at(5.0).tobytes(); out = sys.stdout.buffer
    for i in range(int(round(DUR * FPS))): out.write(frame_at(i / FPS).tobytes() if i < 12 else f0)
