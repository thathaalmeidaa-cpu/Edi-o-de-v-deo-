"""Cartão final padrão da Cidade Forte: logo + frase + botão SIGA."""
import math, os
from PIL import Image, ImageDraw
from v1_edicao import IN, BRANCO, PRETO, AZUL, CINZA, ease, back, place

W, H = 1080, 1920
_LOGO = {}
def logo(w=520):
    if w not in _LOGO:
        im = Image.open(os.path.join(os.path.dirname(__file__), "..", "marca", "logo_preta.png")).convert("RGBA")
        _LOGO[w] = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    return _LOGO[w]

def fim_card(t, t0, linha1, linha2, sub="Envie para alguém que precisa ouvir isso", ref=""):
    p = t - t0
    fr = Image.new("RGBA", (W, H), BRANCO + (255,)); d = ImageDraw.Draw(fr)
    place(fr, logo(), W / 2, 520, ease(p / 0.35), scale=0.9 + 0.1 * back(p / 0.45))
    a = ease((p - 0.15) / 0.3)
    timg = Image.new("RGBA", (W, 330), (0, 0, 0, 0)); td = ImageDraw.Draw(timg)
    for txt, y, size, col in ((linha1, 70, 66, PRETO), (linha2, 175, 96, AZUL)):
        while td.textlength(txt, font=IN("Black", size)) > 980: size -= 4
        td.text((W / 2, y), txt, font=IN("Black", size), fill=col, anchor="mm")
    if ref: td.text((W / 2, 270), ref, font=IN("Bold", 34), fill=AZUL, anchor="mm")
    place(fr, timg, W / 2, 1000, a, dy=30 * (1 - a))
    q = ease((p - 0.8) / 0.3)
    if q > 0:
        pulse = 1 + 0.035 * math.sin(max(0, p - 1.1) * 6) if p > 1.1 else 1
        b = Image.new("RGBA", (820, 300), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
        bd.rounded_rectangle((40, 40, 780, 160), 60, fill=PRETO)
        bd.text((410, 100), "SIGA @cidadefortechurch_", font=IN("ExtraBold", 44), fill=BRANCO, anchor="mm")
        bd.text((410, 215), sub, font=IN("Medium", 34), fill=CINZA, anchor="mm")
        place(fr, b, W / 2, 1360, q, scale=pulse * (0.92 + 0.08 * back(q)))
    return fr
