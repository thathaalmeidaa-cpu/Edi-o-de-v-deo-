"""Modelo de capa 'Feedback da aluna' (post 1080x1350) no padrão da marca.
uso: feedback_capa.py saida.jpg [print_da_conversa.png]
Sem print: usa o depoimento em forma de citação (texto real tirado do post dela)."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = "/home/user/Edi-o-de-v-deo-/edita-ai/fontes/"; I = "/usr/share/fonts/opentype/inter/"
PF = lambda s: ImageFont.truetype(F + "pf3.ttf", s); PFI = lambda s: ImageFont.truetype(F + "pf2.ttf", s)
IN = lambda w, s: ImageFont.truetype(I + f"Inter-{w}.otf", s)
CREME, MARROM, CARAMELO, NUDE, TEXTO = (254, 253, 249), (59, 36, 24), (168, 116, 63), (230, 207, 191), (60, 50, 44)
W, H = 1080, 1350
D = "/home/user/Edi-o-de-v-deo-/edita-ai/feedback/"
out, prt = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)

img = Image.new("RGB", (W, H), CREME)
img.paste(Image.open(D + "capa_antiga.jpg").crop((0, 0, W, 120)), (0, 0))  # logo + linha, iguais ao original
d = ImageDraw.Draw(img)

def spaced(cx, y, txt, font, fill, track=6):
    w = sum(d.textlength(c, font=font) for c in txt) + track * (len(txt) - 1); x = cx - w / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + track
def shadow_paste(card, x, y, r=22, op=60):
    sh = Image.new("RGBA", (card.width + 120, card.height + 120), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((60, 70, 60 + card.width, 70 + card.height), radius=34, fill=(80, 50, 30, op))
    img.paste(sh.filter(ImageFilter.GaussianBlur(r)), (x - 60, y - 60), sh.filter(ImageFilter.GaussianBlur(r)))
    img.paste(card, (x, y), card)
def heart(dr, cx, cy, s, col):
    dr.ellipse((cx - s, cy - s * 0.6, cx, cy + s * 0.4), fill=col); dr.ellipse((cx, cy - s * 0.6, cx + s, cy + s * 0.4), fill=col)
    dr.polygon([(cx - s * 0.98, cy), (cx + s * 0.98, cy), (cx, cy + s * 1.05)], fill=col)
def star(dr, cx, cy, r, col):
    import math
    pts = [(cx + (r if i % 2 == 0 else r * 0.45) * math.cos(math.radians(-90 + i * 36)), cy + (r if i % 2 == 0 else r * 0.45) * math.sin(math.radians(-90 + i * 36))) for i in range(10)]
    dr.polygon(pts, fill=col)

# etiqueta + título
f = IN("Bold", 28); txt = "DEPOIMENTO REAL"; tw = sum(d.textlength(c, font=f) for c in txt) + 5 * (len(txt) - 1)
pw = tw + 70; d.rounded_rectangle(((W - pw) / 2, 190, (W + pw) / 2, 250), radius=30, fill=NUDE)
spaced(W / 2, 204, txt, f, MARROM, 5)
t1, t2 = "Feedback da ", "aluna"
w = d.textlength(t1, font=PF(92)) + d.textlength(t2, font=PFI(100)); x = (W - w) / 2
d.text((x, 275), t1, font=PF(92), fill=MARROM); d.text((x + d.textlength(t1, font=PF(92)), 268), t2, font=PFI(100), fill=CARAMELO)

if prt:  # print da conversa num cartão
    p = Image.open(prt).convert("RGB")
    maxw, maxh = 760, 760
    s = min(maxw / p.width, maxh / p.height); p = p.resize((int(p.width * s), int(p.height * s)), Image.LANCZOS)
    card = Image.new("RGBA", (p.width + 40, p.height + 40), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle((0, 0, card.width - 1, card.height - 1), radius=34, fill=(255, 255, 255, 255))
    m = Image.new("L", p.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, p.width - 1, p.height - 1), radius=22, fill=255)
    card.paste(p, (20, 20), m)
    shadow_paste(card, (W - card.width) // 2, 440)
else:     # depoimento em citação
    msg = ["Passando aqui para agradecer", "pelo curso, foi maravilhoso!", "Você é super atenciosa e educada,", "gostei mesmo. Te desejo todo", "sucesso do mundo"]
    cw, ch = 860, 600
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, cw - 1, ch - 1), radius=34, fill=(255, 255, 255, 255))
    cd.text((44, -40), "“", font=PF(200), fill=NUDE)
    y = 175
    for i, l in enumerate(msg):
        cd.text((cw / 2, y), l, font=IN("Medium", 38), fill=TEXTO, anchor="mm"); y += 58
    xh = cw / 2 + cd.textlength(msg[-1], font=IN("Medium", 38)) / 2 + 30
    for k in range(3): heart(cd, xh + k * 40, y - 64, 15, (200, 60, 70))
    cd.line([(cw / 2 - 120, y + 20), (cw / 2 + 120, y + 20)], fill=NUDE, width=3)
    cd.text((cw / 2, y + 75), "Aluna do curso", font=IN("SemiBold", 30), fill=CARAMELO, anchor="mm")
    shadow_paste(card, (W - cw) // 2, 480)

d = ImageDraw.Draw(img)
d.text((W / 2, H - 95), "@thaisalmeidaabeauty", font=IN("SemiBold", 32), fill=CARAMELO, anchor="mm")
img.save(out, quality=95); print(out)
