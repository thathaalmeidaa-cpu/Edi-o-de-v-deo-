"""Montagem cinematográfica 'Porta de Dezembro' (1080x1350) com fotos reais recortadas."""
import math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
D = "/home/user/Edi-o-de-v-deo-/edita-ai/dezembro/"
F = "/home/user/Edi-o-de-v-deo-/edita-ai/fontes/"; I = "/usr/share/fonts/opentype/inter/"
PF = lambda s: ImageFont.truetype(F + "pf3.ttf", s); PFI = lambda s: ImageFont.truetype(F + "pf2.ttf", s)
IN = lambda w, s: ImageFont.truetype(I + f"Inter-{w}.otf", s)
W, H = 1080, 1350
OURO, OURO2, OURO3 = (232, 190, 110), (255, 228, 160), (170, 120, 55)
random.seed(3)

def cut(name, box=None, thr=25):
    im = Image.open(D + name + ".jpg").convert("RGB"); m = Image.open(D + name + "_m.png").convert("L")
    if box: im, m = im.crop(box), m.crop(box)
    m = m.point(lambda v: 0 if v < thr else min(255, int((v - thr) * 255 / (255 - thr))))
    out = im.convert("RGBA"); out.putalpha(m); return out.crop(m.getbbox())
def fit_h(im, h): return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
def warm(im, k=1.0, b=1.0):
    r, g, bb, a = im.split(); rgb = Image.merge("RGB", (r, g, bb))
    rgb = ImageEnhance.Brightness(rgb).enhance(b)
    arr = np.asarray(rgb).astype(float); arr[..., 0] *= 1 + 0.06 * k; arr[..., 2] *= 1 - 0.08 * k
    rgb = Image.fromarray(arr.clip(0, 255).astype("uint8")); out = rgb.convert("RGBA"); out.putalpha(a); return out
def rim(im, col=OURO2, r=10, op=200):
    """luz de contorno dourada vinda de trás"""
    a = im.split()[3]; edge = ImageChops.subtract(a.filter(ImageFilter.MaxFilter(9)), a.filter(ImageFilter.MinFilter(9)))
    g = Image.new("RGBA", im.size, col + (0,)); g.putalpha(edge.point(lambda v: int(v * op / 255)).filter(ImageFilter.GaussianBlur(r)))
    out = im.copy(); out.alpha_composite(g); return out

# ---------- fundo ----------
img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
bg = Image.new("RGB", (W, H)); bd = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H; bd.line([(0, y), (W, y)], fill=(int(28 - 10 * t), int(18 - 7 * t), int(12 - 5 * t)))
img.alpha_composite(bg.convert("RGBA"))

# porta (arco)
AX0, AX1, AY0, AY1 = 300, 1010, 250, 1230
R = (AX1 - AX0) // 2
arch = Image.new("L", (W, H), 0); ad = ImageDraw.Draw(arch)
ad.rectangle((AX0, AY0 + R, AX1, AY1), fill=255); ad.ellipse((AX0, AY0, AX1, AY0 + 2 * R), fill=255)
# interior luminoso
inside = Image.new("RGB", (W, H)); idr = ImageDraw.Draw(inside)
cx, cy = (AX0 + AX1) // 2, AY0 + 330
for rr in range(900, 0, -6):
    t = rr / 900; c = (int(255 - 70 * t), int(232 - 110 * t), int(170 - 130 * t)); idr.ellipse((cx - rr, cy - rr * 1.2, cx + rr, cy + rr * 1.2), fill=c)
# raios de luz
rays = Image.new("L", (W, H), 0); rd = ImageDraw.Draw(rays)
for k in range(14):
    a = math.radians(-90 + (k - 6.5) * 13); rd.polygon([(cx, cy), (cx + 1400 * math.cos(a - 0.03), cy - 1400 * abs(math.sin(a - 0.03)) * -1), (cx + 1400 * math.cos(a + 0.03), cy - 1400 * abs(math.sin(a + 0.03)) * -1)], fill=60)
inside = Image.composite(Image.new("RGB", (W, H), (255, 245, 215)), inside, rays.filter(ImageFilter.GaussianBlur(14)))
# nuvens douradas no chão do outro lado
cl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(cl)
for _ in range(40):
    x = random.randint(AX0 - 50, AX1 + 50); y = random.randint(AY1 - 260, AY1 + 20); r = random.randint(60, 150)
    cd.ellipse((x - r, y - r * 0.5, x + r, y + r * 0.5), fill=(255, 238, 205, 120))
inside = inside.convert("RGBA"); inside.alpha_composite(cl.filter(ImageFilter.GaussianBlur(30)))

# ---------- os 3 desejos (do outro lado da porta) ----------
fam = warm(cut("familia"), 0.6, 1.02); fam = rim(fit_h(fam, 540))
inside.alpha_composite(fam, (AX0 + 10, AY1 - fam.height - 25))
alu = cut("alunas", (0, 450, 1450, 2576)); alu = rim(warm(fit_h(alu, 400), 0.6, 1.0))
alu.putalpha(ImageChops.multiply(alu.split()[3], Image.new("L", alu.size, 225)))
inside.alpha_composite(alu, (AX1 - alu.width + 10, AY1 - alu.height - 15))
# cliente: foto em moldura oval dourada (flutuando)
cli = Image.open(D + "cliente.jpg").convert("RGB"); cw, ch = cli.size
cli = cli.crop((int(cw * 0.05), int(ch * 0.05), int(cw * 0.95), int(ch * 0.72))).resize((210, 252), Image.LANCZOS)
cli = ImageEnhance.Brightness(cli).enhance(1.05)
om = Image.new("L", cli.size, 0); ImageDraw.Draw(om).ellipse((0, 0, 209, 251), fill=255)
fr = Image.new("RGBA", (226, 268), (0, 0, 0, 0)); fd = ImageDraw.Draw(fr); fd.ellipse((0, 0, 225, 267), fill=OURO + (255,))
fr.paste(cli, (8, 8), om)
gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((cx - 160, AY0 + 70, cx + 160, AY0 + 420), fill=OURO2 + (170,))
inside.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40)))
inside.alpha_composite(fr, (cx - 113, AY0 + 110))

img.paste(inside, (0, 0), arch)

# brilho vazando pela porta
leak = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(leak)
ld.ellipse((AX0 - 200, AY1 - 120, AX1 + 220, AY1 + 260), fill=(255, 210, 140, 150))
img.alpha_composite(leak.filter(ImageFilter.GaussianBlur(70)))
halo = arch.filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.GaussianBlur(28))
hl = Image.new("RGBA", (W, H), (255, 215, 140, 0)); hl.putalpha(ImageChops.subtract(halo, arch).point(lambda v: int(v * 0.8)))
img.alpha_composite(hl)

# moldura dourada do arco
fr_l = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fdd = ImageDraw.Draw(fr_l)
fdd.arc((AX0 - 14, AY0 - 14, AX1 + 14, AY0 + 2 * R + 14), 180, 360, fill=OURO3, width=26)
fdd.rectangle((AX0 - 27, AY0 + R, AX0 - 1, AY1), fill=OURO3); fdd.rectangle((AX1 + 1, AY0 + R, AX1 + 27, AY1), fill=OURO3)
fdd.arc((AX0 - 8, AY0 - 8, AX1 + 8, AY0 + 2 * R + 8), 180, 360, fill=OURO2, width=4)
img.alpha_composite(fr_l)

# folha da porta aberta (madeira escura, em perspectiva, à direita)
door = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(door)
dx0, dx1 = AX0 - 27, 60
dpoly = [(dx0, AY0 + R - 60), (dx1, AY0 + R - 230), (dx1, AY1 + 120), (dx0, AY1)]
dd.polygon(dpoly, fill=(52, 32, 19, 255))
for k in range(1, 4):
    t = k / 4; x = dx0 + (dx1 - dx0) * t; dd.line([(x, AY0 + R - 60 - 170 * t), (x, AY1 + 120 * t)], fill=(38, 23, 13, 255), width=4)
dd.line([dpoly[0], dpoly[1]], fill=OURO3, width=6); dd.line([dpoly[0], dpoly[3]], fill=OURO2, width=5); dd.line([dpoly[1], dpoly[2]], fill=OURO3, width=4)
hx = dx0 + (dx1 - dx0) * 0.82; hy = (AY0 + AY1) // 2 + 120
dd.ellipse((hx - 16, hy - 16, hx + 16, hy + 16), fill=OURO)
lightband = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lightband).polygon(dpoly, fill=(255, 200, 120, 40))
door.alpha_composite(lightband.filter(ImageFilter.GaussianBlur(30)))
img.alpha_composite(door)

# ---------- DEZEMBRO em letras douradas no topo da porta ----------
def gold_text(txt, font, cx_, cy_, track=10):
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = sum(tmp.textlength(c, font=font) for c in txt) + track * (len(txt) - 1)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); m = Image.new("L", (W, H), 0); md = ImageDraw.Draw(m); x = cx_ - w / 2
    for c in txt: md.text((x, cy_), c, font=font, fill=255, anchor="lm"); x += tmp.textlength(c, font=font) + track
    asc = font.getmetrics()[0]; grad = Image.new("RGBA", (W, H))
    gd = ImageDraw.Draw(grad)
    for y in range(int(cy_ - asc), int(cy_ + asc)):
        t = (y - (cy_ - asc)) / (2 * asc); c = tuple(int(a + (b - a) * abs(math.sin(t * math.pi * 1.2))) for a, b in zip(OURO3, OURO2)); gd.line([(0, y), (W, y)], fill=c)
    glow = Image.new("RGBA", (W, H), OURO + (0,)); glow.putalpha(m.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.8)))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.7)))
    img.alpha_composite(sh, (0, 6) if False else (0, 0)); img.alpha_composite(glow)
    grad.putalpha(m); img.alpha_composite(grad)
gold_text("DEZEMBRO", PF(108), (AX0 + AX1) / 2 - 20, 150, 14)

# ---------- Thaís abrindo a porta (frente, à esquerda) ----------
th = warm(cut("thais", thr=110), 0.4, 1.0); th = fit_h(th, 1060)
th = rim(th, OURO2, 12, 230)
tx, ty = -20, H - th.height + 40
shp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(shp).ellipse((tx + 60, H - 60, tx + th.width - 20, H + 10), fill=(0, 0, 0, 160))
img.alpha_composite(shp.filter(ImageFilter.GaussianBlur(20)))
img.alpha_composite(th, (tx, ty))

# ---------- partículas douradas ----------
pt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(pt)
for _ in range(260):
    x = random.gauss(cx, 330); y = random.gauss(AY0 + 520, 380); r = random.choice([2, 2, 3, 3, 4, 6, 9])
    a = random.randint(90, 255); pd.ellipse((x - r, y - r, x + r, y + r), fill=OURO2 + (a,))
img.alpha_composite(pt.filter(ImageFilter.GaussianBlur(1.2))); img.alpha_composite(pt.filter(ImageFilter.GaussianBlur(8)))

# ---------- frase ----------
vg = Image.new("RGBA", (W, H), (0, 0, 0, 0)); vd = ImageDraw.Draw(vg)
for y in range(1120, H): vd.line([(0, y), (W, y)], fill=(10, 6, 3, int(230 * (y - 1120) / (H - 1120))))
img.alpha_composite(vg)
f1 = PFI(56); txt = "Que o último capítulo seja surpreendente."
tw = ImageDraw.Draw(img).textlength(txt, font=f1)
if tw > W - 80: f1 = PFI(int(56 * (W - 80) / tw))
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((W / 2, 1275), txt, font=f1, fill=(0, 0, 0, 220), anchor="mm")
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
ImageDraw.Draw(img).text((W / 2, 1275), txt, font=f1, fill=OURO2, anchor="mm")

# vinheta final
vin = Image.new("L", (W, H), 0); ImageDraw.Draw(vin).ellipse((-200, -150, W + 200, H + 250), fill=255)
dark = Image.new("RGBA", (W, H), (0, 0, 0, 255)); dark.putalpha(ImageChops.invert(vin.filter(ImageFilter.GaussianBlur(120))).point(lambda v: int(v * 0.55)))
img.alpha_composite(dark)
img.convert("RGB").save(D + "dezembro_porta.jpg", quality=95); print("ok")
