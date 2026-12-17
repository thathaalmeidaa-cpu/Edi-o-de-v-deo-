"""Antes e depois Cílios Efeito Ariel – modelo do post 2 do lifting (creme, DEPOIS em cima)."""
import sys, cv2, numpy as np
sys.argv = [sys.argv[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
from retoque import retoque
D = "/home/user/Edi-o-de-v-deo-/edita-ai/v11/ba/"
CARAMELO, CREME = (168, 116, 63), (254, 253, 249)
S = 1450 / 1126
EYES = {"antes": [(395, 688), (735, 858)], "depois": [(402, 632), (688, 850)]}
def tratar(nome):
    im = cv2.imread(D + nome + ".jpg"); ret = retoque(im, forca=0.35, sigma=18)
    prot = np.zeros(im.shape[:2], np.uint8)
    for (x, y) in EYES[nome]: cv2.ellipse(prot, (int(x * S), int((y - 40) * S)), (int(170 * S), int(130 * S)), -25, 0, 360, 255, -1)
    prot = cv2.GaussianBlur(prot, (0, 0), 25).astype(np.float32)[..., None] / 255
    out = (ret * (1 - prot) + im * prot).astype(np.uint8)
    return Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))
A, B = tratar("antes"), tratar("depois")
def pill(txt, bg, fg, size=24):
    f = IN("Bold", size); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); w = sum(tmp.textlength(c, font=f) for c in txt) + 6 * (len(txt) - 1)
    im = Image.new("RGBA", (int(w) + 64, size + 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=bg); x = 32
    for c in txt: d.text((x, 15), c, font=f, fill=fg); x += d.textlength(c, font=f) + 6
    return im
def rounded(img, r):
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius=r, fill=255)
    out = img.convert("RGBA"); out.putalpha(m); return out
def ambos(im, nome, pw, ph):
    (x1, y1), (x2, y2) = [(x * S, y * S) for x, y in EYES[nome]]
    ang = np.degrees(np.arctan2(y2 - y1, x2 - x1)); cx, cy = (x1 + x2) / 2, (y1 + y2) / 2 - 30 * S
    rot = im.rotate(ang, resample=Image.BICUBIC, center=(cx, cy))
    dist = np.hypot(x2 - x1, y2 - y1); hw = dist * 0.88; hh = hw * ph / pw
    return rot.crop((int(cx - hw), int(cy - hh), int(cx + hw), int(cy + hh))).resize((pw, ph), Image.LANCZOS)
W1, H1, M, PW, PH, Y1, GAP = 1080, 1350, 40, 1000, 375, 280, 20
p = Image.new("RGBA", (W1, H1), CREME + (255,)); d = ImageDraw.Draw(p); f_lab = IN("Bold", 24)
x = M + 6
for ch in "EXTENSÃO DE CÍLIOS": d.text((x, 62), ch, font=f_lab, fill=CARAMELO); x += d.textlength(ch, font=f_lab) + 6
d.text((M, 150), "Cílios inspirados na", font=PF(68), fill=MARROM, anchor="ls")
d.text((M, 232), "sereia Ariel", font=PFI(80), fill=CARAMELO, anchor="ls")
for (im, nome, yy, lab) in ((B, "depois", Y1, "DEPOIS"), (A, "antes", Y1 + PH + GAP, "ANTES")):
    ph_img = rounded(ambos(im, nome, PW, PH), 30)
    sh = Image.new("RGBA", (PW + 80, PH + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 50, 40 + PW, 50 + PH), radius=30, fill=(80, 50, 30, 55))
    p.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)), (M - 40, yy - 40)); p.alpha_composite(ph_img, (M, yy))
    pl = pill(lab, MARROM if lab == "DEPOIS" else NUDE, NUDE if lab == "DEPOIS" else MARROM); p.alpha_composite(pl, (M + 24, yy + 22))
d = ImageDraw.Draw(p)
d.text((W1 - M, 1150), "E aí, você faria", font=PF(68), fill=MARROM, anchor="rs")
d.text((W1 - M, 1232), "esses cílios?", font=PFI(80), fill=CARAMELO, anchor="rs")
x = W1 - M - 6
for ch in reversed("@THAISALMEIDAABEAUTY"): x -= d.textlength(ch, font=f_lab); d.text((x, 1290), ch, font=f_lab, fill=CARAMELO); x -= 6
p.convert("RGB").filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2)).save(D + "ariel_antes_depois.jpg", quality=97, subsampling=0)
print("ok")

# ---------- V2: rostos inteiros lado a lado, DEPOIS primeiro, título embaixo ----------
v = Image.new("RGBA", (W1, H1), CREME + (255,)); d = ImageDraw.Draw(v)
logo = Image.open("/home/user/Edi-o-de-v-deo-/edita-ai/feedback/capa_antiga.jpg").crop((690, 15, 1005, 112))
v.paste(logo, ((W1 - logo.width) // 2, 26))
pw, ph, gap, top = 495, 900, 30, 150
for k, (im, lab) in enumerate(((B, "DEPOIS"), (A, "ANTES"))):
    cw, ch = im.size; y0 = min(int(ch * 0.10), ch - int(cw * 0.88 * ph / pw)); crop = im.crop((int(cw * 0.06), y0, int(cw * 0.94), y0 + int(cw * 0.88 * ph / pw)))
    ph_img = rounded(crop.resize((pw, ph), Image.LANCZOS), 30)
    sh = Image.new("RGBA", (pw + 80, ph + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 48, 40 + pw, 48 + ph), radius=30, fill=(80, 50, 30, 60))
    x0 = (W1 - 2 * pw - gap) // 2 + k * (pw + gap)
    v.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (x0 - 40, top - 40)); v.alpha_composite(ph_img, (x0, top))
    pl = pill(lab, MARROM if k == 0 else NUDE, NUDE if k == 0 else MARROM); v.alpha_composite(pl, (x0 + (pw - pl.width) // 2, top + ph - pl.height - 24))
d = ImageDraw.Draw(v)
t1, t2 = "Cílios Efeito ", "Ariel"
w = d.textlength(t1, font=PF(84)) + d.textlength(t2, font=PFI(92)); x = (W1 - w) / 2
d.text((x, 1170), t1, font=PF(84), fill=MARROM, anchor="ls"); d.text((x + d.textlength(t1, font=PF(84)), 1170), t2, font=PFI(92), fill=CARAMELO, anchor="ls")
d.line([(380, 1210), (W1 - 380, 1210)], fill=NUDE, width=3)
d.text((W1 / 2, 1262), "@thaisalmeidaabeauty", font=IN("SemiBold", 30), fill=CARAMELO, anchor="mm")
v.convert("RGB").filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2)).save(D + "ariel_antes_depois_rosto.jpg", quality=97, subsampling=0)
print("v2 ok")
