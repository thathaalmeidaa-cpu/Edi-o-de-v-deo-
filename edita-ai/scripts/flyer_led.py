"""Flyer de stories 1080x1920 · Cílios de LED · promoção segunda 30/11."""
import sys, cv2
sys.argv = [sys.argv[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
from retoque import retoque
from v2_overlay import ROXO, ROXO_LUZ

OUT = "/home/user/Edi-o-de-v-deo-/edita-ai/flyers/flyer-led-30-11.png"
bg = cv2.imread("/home/user/Edi-o-de-v-deo-/edita-ai/flyers/f24.8.png")
bg = retoque(bg)
img = Image.fromarray(cv2.cvtColor(bg, cv2.COLOR_BGR2RGB)).convert("RGBA")

# sombras: forte em cima (título) e embaixo (preço)
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
for y in range(0, 900):
    d.line([(0, y), (W, y)], fill=(12, 8, 6, int(235 * (1 - y / 900) ** 1.2)))
for y in range(1050, H):
    d.line([(0, y), (W, y)], fill=(12, 8, 6, int(245 * ((y - 1050) / (H - 1050)) ** 1.0)))
img.alpha_composite(sh)

def spaced(d, cx, y, txt, font, fill, track=6):
    w = sum(d.textlength(c, font=font) for c in txt) + track * (len(txt) - 1); x = cx - w / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + track

# etiqueta
pf_ = IN("ExtraBold", 46); txt_ = "SÓ NA SEGUNDA  •  30/11"; tr_ = 4
tmpd = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
tw_ = sum(tmpd.textlength(ch_, font=pf_) for ch_ in txt_) + tr_ * (len(txt_) - 1)
pw, ph = int(tw_ + 90), 96
pill = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); pd_ = ImageDraw.Draw(pill)
pd_.rounded_rectangle((0, 0, pw - 1, ph - 1), radius=ph // 2, fill=NUDE + (255,))
spaced(pd_, pw / 2, 20, txt_, pf_, FUNDO + (255,), tr_)
s_, pad_ = shadow(pill, r=16, op=0.5)
img.alpha_composite(s_, ((W - pw) // 2 - pad_, 262 - pad_))

# título "Cílios de" + LED roxo com brilho
t1 = text_runs([("Cílios de", False)], 110)
img.alpha_composite(t1, ((W - t1.width) // 2, 380))
glow = Image.new("RGBA", (W, 560), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
gd.text((W / 2, 280), "LED", font=PFI(250), fill=ROXO_LUZ + (255,), anchor="mm", stroke_width=8, stroke_fill=ROXO_LUZ + (255,))
led = Image.new("RGBA", glow.size, (0, 0, 0, 0))
for r in (50, 26, 12): led.alpha_composite(glow.filter(ImageFilter.GaussianBlur(r)))
ld = ImageDraw.Draw(led)
ld.text((W / 2, 280), "LED", font=PFI(250), fill=ROXO, anchor="mm")
ld.text((W / 2, 280), "LED", font=PFI(250), fill=None, anchor="mm", stroke_width=1, stroke_fill=(238, 224, 255))
img.alpha_composite(led, (0, 350))

# selo 40% OFF
R = 125; selo = Image.new("RGBA", (2 * R + 20, 2 * R + 20), (0, 0, 0, 0)); sd2 = ImageDraw.Draw(selo)
sd2.ellipse((10, 10, 10 + 2 * R, 10 + 2 * R), fill=NUDE + (255,))
sd2.ellipse((24, 24, 2 * R - 4, 2 * R - 4), outline=FUNDO + (255,), width=2)
sd2.text((R + 10, R - 12), "40%", font=PF(96), fill=FUNDO, anchor="mm")
sd2.text((R + 10, R + 62), "OFF", font=IN("ExtraBold", 40), fill=FUNDO, anchor="mm")
selo = selo.rotate(-10, resample=Image.BICUBIC, expand=True)
s, pad = shadow(selo, r=18, op=0.45)
img.alpha_composite(s, (W - selo.width - 40 - pad, 760 - pad))

# cartão do preço
cw, ch = 860, 450
c = card(cw, ch, 235); cd = ImageDraw.Draw(c)
# "De R$ 199,90" riscado
fd = IN("SemiBold", 54); de_lbl, de_val = "De ", "R$ 199,90"
w = cd.textlength(de_lbl, font=fd) + cd.textlength(de_val, font=fd); x = (cw - w) / 2
cd.text((x, 30), de_lbl, font=fd, fill=(240, 234, 228)); x += cd.textlength(de_lbl, font=fd)
cd.text((x, 30), de_val, font=fd, fill=(240, 234, 228))
cd.line([(x - 6, 66), (x + cd.textlength(de_val, font=fd) + 6, 66)], fill=(214, 120, 110), width=5)
# "por R$ 119,90"
fp, f_rs, f_val = PFI(64), PF(70), PF(170)
por, rs, val = "por ", "R$ ", "119,90"
w = cd.textlength(por, font=fp) + cd.textlength(rs, font=f_rs) + cd.textlength(val, font=f_val); x = (cw - w) / 2
cd.text((x, 196), por, font=fp, fill=NUDE); x += cd.textlength(por, font=fp)
cd.text((x, 192), rs, font=f_rs, fill=NUDE); x += cd.textlength(rs, font=f_rs)
cd.text((x, 124), val, font=f_val, fill=BRANCO)
cd.line([(110, 346), (cw - 110, 346)], fill=NUDE + (90,), width=2)
cd.text((cw / 2, 394), "Durabilidade de 30 a 40 dias", font=IN("Medium", 32), fill=(235, 228, 222), anchor="mm")
s, pad = shadow(c, r=20, op=0.5)
img.alpha_composite(s, ((W - cw) // 2 - pad, 1135 - pad))

# chamada
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
bw, bh = 640, 104; bx, by = (W - bw) / 2, 1620
d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=52, fill=NUDE + (255,))
d.text((W / 2, by + bh / 2), "Agende pelo link da bio", font=IN("Bold", 40), fill=FUNDO, anchor="mm")
d.text((W / 2, by + bh + 46), "@thaisalmeidaabeauty", font=IN("SemiBold", 34), fill=NUDE + (255,), anchor="mm")
img.alpha_composite(lay)

img.convert("RGB").save(OUT, quality=95)
print(OUT)
