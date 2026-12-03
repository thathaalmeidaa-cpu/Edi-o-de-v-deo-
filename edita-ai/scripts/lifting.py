"""Antes e depois Lash Lifting: retoque leve de pele protegendo olhos/cílios/sobrancelhas; 2 layouts."""
import sys, cv2, numpy as np
sys.argv = [sys.argv[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
from retoque import retoque
D = "/home/user/Edi-o-de-v-deo-/edita-ai/lifting/"
CARAMELO, CREME = (168, 116, 63), (254, 253, 249)
S = 1450 / 1126
EYES = {"antes": [(420, 605), (735, 885)], "depois": [(440, 520), (790, 790)]}

def tratar(nome):
    im = cv2.imread(D + nome + ".jpg")
    ret = retoque(im, forca=0.6, sigma=28)
    prot = np.zeros(im.shape[:2], np.uint8)
    for (x, y) in EYES[nome]:
        cv2.ellipse(prot, (int(x * S), int((y - 45) * S)), (int(175 * S), int(140 * S)), -20 if nome == "antes" else -25, 0, 360, 255, -1)
    prot = cv2.GaussianBlur(prot, (0, 0), 25).astype(np.float32)[..., None] / 255
    out = (ret * (1 - prot) + im * prot).astype(np.uint8)
    # luz suave e leve calor
    out = cv2.convertScaleAbs(out, alpha=1.03, beta=4)
    img = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))
    img.save(D + nome + "_tratado.jpg", quality=96)
    return img
A, B = tratar("antes"), tratar("depois")

def pill(txt, bg, fg, size=30):
    f = IN("Bold", size); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); w = sum(tmp.textlength(c, font=f) for c in txt) + 6 * (len(txt) - 1)
    im = Image.new("RGBA", (int(w) + 64, size + 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=bg); x = 32
    for c in txt: d.text((x, 15), c, font=f, fill=fg); x += d.textlength(c, font=f) + 6
    return im

def rounded(img, r):
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius=r, fill=255)
    out = img.convert("RGBA"); out.putalpha(m); return out

# ---------- Versão 1: lado a lado, rosto inteiro, fundo creme ----------
W1, H1 = 1080, 1350
v1 = Image.new("RGBA", (W1, H1), CREME + (255,)); d = ImageDraw.Draw(v1)
logo = Image.open("/home/user/Edi-o-de-v-deo-/edita-ai/feedback/capa_antiga.jpg").crop((690, 15, 1005, 112))
v1.paste(logo, ((W1 - logo.width) // 2, 28))
t1, t2 = "Lash ", "lifting"
w = d.textlength(t1, font=PF(96)) + d.textlength(t2, font=PFI(104)); x = (W1 - w) / 2
d.text((x, 225), t1, font=PF(96), fill=MARROM, anchor="ls"); d.text((x + d.textlength(t1, font=PF(96)), 225), t2, font=PFI(104), fill=CARAMELO, anchor="ls")
pw, ph, gap, top = 495, 900, 30, 270
for k, (im, lab) in enumerate(((A, "ANTES"), (B, "DEPOIS"))):
    cw, ch = im.size; crop = im.crop((int(cw * 0.08), int(ch * 0.10), int(cw * 0.92), int(ch * 0.10 + cw * 0.84 * ph / pw)))
    ph_img = rounded(crop.resize((pw, ph), Image.LANCZOS), 30)
    sh = Image.new("RGBA", (pw + 80, ph + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 48, 40 + pw, 48 + ph), radius=30, fill=(80, 50, 30, 60))
    x0 = (W1 - 2 * pw - gap) // 2 + k * (pw + gap)
    v1.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (x0 - 40, top - 40)); v1.alpha_composite(ph_img, (x0, top))
    p = pill(lab, MARROM if k else NUDE, NUDE if k else MARROM); v1.alpha_composite(p, (x0 + (pw - p.width) // 2, top + ph - p.height - 24))
d = ImageDraw.Draw(v1)
d.text((W1 / 2, 1232), "Curvatura natural, sem extensão", font=IN("Medium", 36), fill=CARAMELO, anchor="mm")
d.text((W1 / 2, 1292), "@thaisalmeidaabeauty", font=IN("SemiBold", 30), fill=MARROM, anchor="mm")
v1.convert("RGB").save(D + "lash_lifting_v1_lado_a_lado.jpg", quality=95)

# ---------- Versão 2: close nos olhos, antes em cima / depois embaixo, fundo marrom ----------
v2 = Image.new("RGBA", (W1, H1), CREME + (255,)); d = ImageDraw.Draw(v2)
v2.paste(logo, ((W1 - logo.width) // 2, 22))
pw, ph = 960, 500
def close(im, nome):
    (x1, y1), (x2, y2) = [(x * S, y * S) for x, y in EYES[nome]]
    ang = np.degrees(np.arctan2(y2 - y1, x2 - x1)); cx, cy = (x1 + x2) / 2, (y1 + y2) / 2 - 20 * S
    rot = im.rotate(ang, resample=Image.BICUBIC, center=(cx, cy))
    dist = np.hypot(x2 - x1, y2 - y1); hw = dist * 0.95; hh = hw * ph / pw
    return rot.crop((int(cx - hw), int(cy - hh), int(cx + hw), int(cy + hh))).resize((pw, ph), Image.LANCZOS)
for k, (im, nome, lab) in enumerate(((B, "depois", "DEPOIS"), (A, "antes", "ANTES"))):
    y0 = 140 + k * (ph + 26)
    c = rounded(close(im, nome), 28)
    sh = Image.new("RGBA", (pw + 80, ph + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 48, 40 + pw, 48 + ph), radius=28, fill=(80, 50, 30, 55))
    v2.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)), ((W1 - pw) // 2 - 40, y0 - 40)); v2.alpha_composite(c, ((W1 - pw) // 2, y0))
    p = pill(lab, MARROM if k == 0 else NUDE, NUDE if k == 0 else MARROM, 26); v2.alpha_composite(p, ((W1 - pw) // 2 + 24, y0 + 22))
d = ImageDraw.Draw(v2)
t1, t2 = "Lash ", "lifting"
w = d.textlength(t1, font=PF(92)) + d.textlength(t2, font=PFI(100)); x = (W1 - w) / 2
d.text((x, 1272), t1, font=PF(92), fill=MARROM, anchor="ls"); d.text((x + d.textlength(t1, font=PF(92)), 1272), t2, font=PFI(100), fill=CARAMELO, anchor="ls")
d.text((W1 / 2, 1318), "@thaisalmeidaabeauty", font=IN("SemiBold", 28), fill=CARAMELO, anchor="mm")
v2.convert("RGB").save(D + "lash_lifting_v2_close_olhos.jpg", quality=95)
print("ok")

# ---------- Versão 3: depois em cima / antes embaixo, fundidos com degradê ----------
PW3, CH, OV = 980, 560, 150
PH3 = 2 * CH - OV
def close3(im, nome):
    (x1, y1), (x2, y2) = [(x * S, y * S) for x, y in EYES[nome]]
    ang = np.degrees(np.arctan2(y2 - y1, x2 - x1)); cx, cy = (x1 + x2) / 2, (y1 + y2) / 2 - 15 * S
    rot = im.rotate(ang, resample=Image.BICUBIC, center=(cx, cy))
    dist = np.hypot(x2 - x1, y2 - y1); hw = dist * 0.92; hh = hw * CH / PW3
    return rot.crop((int(cx - hw), int(cy - hh), int(cx + hw), int(cy + hh))).resize((PW3, CH), Image.LANCZOS)
dep, ant = close3(B, "depois"), close3(A, "antes")
mix = Image.new("RGB", (PW3, PH3)); mix.paste(dep, (0, 0))
g = Image.new("L", (PW3, CH), 255); gd = ImageDraw.Draw(g)
for y in range(OV): t = y / OV; gd.line([(0, y), (PW3, y)], fill=int(255 * (t * t * (3 - 2 * t))))
mix.paste(ant, (0, CH - OV), g)
v3 = Image.new("RGBA", (W1, H1), CREME + (255,)); d = ImageDraw.Draw(v3)
v3.paste(logo, ((W1 - logo.width) // 2, 22))
x0, y0 = (W1 - PW3) // 2, 130
sh = Image.new("RGBA", (PW3 + 80, PH3 + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 50, 40 + PW3, 50 + PH3), radius=32, fill=(80, 50, 30, 60))
v3.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (x0 - 40, y0 - 40)); v3.alpha_composite(rounded(mix, 32), (x0, y0))
# véu escuro suave no rodapé da foto para as etiquetas
p1, p2 = pill("DEPOIS", MARROM, NUDE, 28), pill("ANTES", NUDE, MARROM, 28)
v3.alpha_composite(p1, (x0 + 30, y0 + 28)); v3.alpha_composite(p2, (x0 + 30, y0 + PH3 - p2.height - 28))
d = ImageDraw.Draw(v3)
t1, t2 = "Lash ", "lifting"
w = d.textlength(t1, font=PF(100)) + d.textlength(t2, font=PFI(108)); x = (W1 - w) / 2
d.text((x, 1215), t1, font=PF(100), fill=MARROM, anchor="ls"); d.text((x + d.textlength(t1, font=PF(100)), 1215), t2, font=PFI(108), fill=CARAMELO, anchor="ls")
d.line([(380, 1250), (W1 - 380, 1250)], fill=NUDE, width=3)
d.text((W1 / 2, 1295), "@thaisalmeidaabeauty", font=IN("SemiBold", 30), fill=CARAMELO, anchor="mm")
v3.convert("RGB").save(D + "lash_lifting_v3_degrade.jpg", quality=95)
print("v3 ok")

# ---------- Versão 4: estilo referência (olho único em close), fundo claro, sem logo ----------
def olho1(im, nome, pw, ph, zoom=1.0):
    (x1, y1), (x2, y2) = [(x * S, y * S) for x, y in EYES[nome]]
    ang = np.degrees(np.arctan2(y2 - y1, x2 - x1)); cx, cy = x1 + 15 * S, y1 - 35 * S
    rot = im.rotate(ang, resample=Image.BICUBIC, center=(cx, cy))
    hw = 290 * S / zoom; hh = hw * ph / pw
    return rot.crop((int(cx - hw), int(cy - hh), int(cx + hw), int(cy + hh))).resize((pw, ph), Image.LANCZOS)
v4 = Image.new("RGBA", (W1, H1), CREME + (255,)); d = ImageDraw.Draw(v4)
M, PW4, PH4, GAP = 40, 1000, 470, 22
# título (no fundo claro)
f_lab = IN("Bold", 24); lab = "LASH LIFTING"; x = M + 6
for ch in lab: d.text((x, 62), ch, font=f_lab, fill=CARAMELO); x += d.textlength(ch, font=f_lab) + 6
d.text((M, 150), "Seus cílios naturais,", font=PF(68), fill=MARROM, anchor="ls")
d.text((M, 232), "curvados", font=PFI(78), fill=CARAMELO, anchor="ls")
d.text((M + d.textlength("curvados", font=PFI(78)) + 16, 232), "sem extensão", font=PF(68), fill=MARROM, anchor="ls")
y1 = 290; y2 = y1 + PH4 + GAP
for (im, nome, yy, lab, z) in ((B, "depois", y1, "DEPOIS", 1.0), (A, "antes", y2, "ANTES", 1.0)):
    ph_img = rounded(olho1(im, nome, PW4, PH4, z), 30)
    sh = Image.new("RGBA", (PW4 + 80, PH4 + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 50, 40 + PW4, 50 + PH4), radius=30, fill=(80, 50, 30, 55))
    v4.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)), (M - 40, yy - 40)); v4.alpha_composite(ph_img, (M, yy))
    p = pill(lab, MARROM if lab == "DEPOIS" else NUDE, NUDE if lab == "DEPOIS" else MARROM, 24); v4.alpha_composite(p, (M + 24, yy + 22))
d = ImageDraw.Draw(v4)
d.text((W1 - M, H1 - 22), "@thaisalmeidaabeauty", font=IN("SemiBold", 26), fill=CARAMELO, anchor="rs")
v4.convert("RGB").save(D + "lash_lifting_v4_referencia.jpg", quality=95)
print("v4 ok")

# ---------- Post 2: mesmo modelo, olhos inteiros, frase "Pra você que nunca fez Lash Lifting..." ----------
def ambos(im, nome, pw, ph):
    (x1, y1), (x2, y2) = [(x * S, y * S) for x, y in EYES[nome]]
    ang = np.degrees(np.arctan2(y2 - y1, x2 - x1)); cx, cy = (x1 + x2) / 2, (y1 + y2) / 2 - 30 * S
    rot = im.rotate(ang, resample=Image.BICUBIC, center=(cx, cy))
    dist = np.hypot(x2 - x1, y2 - y1); hw = dist * 0.88; hh = hw * ph / pw
    return rot.crop((int(cx - hw), int(cy - hh), int(cx + hw), int(cy + hh))).resize((pw, ph), Image.LANCZOS)
p2 = Image.new("RGBA", (W1, H1), CREME + (255,)); d = ImageDraw.Draw(p2)
x = M + 6
for ch in "LASH LIFTING": d.text((x, 62), ch, font=f_lab, fill=CARAMELO); x += d.textlength(ch, font=f_lab) + 6
d.text((M, 150), "Pra você que nunca fez", font=PF(68), fill=MARROM, anchor="ls")
d.text((M, 232), "Lash Lifting...", font=PFI(80), fill=CARAMELO, anchor="ls")
for (im, nome, yy, lab) in ((B, "depois", y1, "DEPOIS"), (A, "antes", y2, "ANTES")):
    ph_img = rounded(ambos(im, nome, PW4, PH4), 30)
    sh = Image.new("RGBA", (PW4 + 80, PH4 + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 50, 40 + PW4, 50 + PH4), radius=30, fill=(80, 50, 30, 55))
    p2.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)), (M - 40, yy - 40)); p2.alpha_composite(ph_img, (M, yy))
    pl = pill(lab, MARROM if lab == "DEPOIS" else NUDE, NUDE if lab == "DEPOIS" else MARROM, 24); p2.alpha_composite(pl, (M + 24, yy + 22))
d = ImageDraw.Draw(p2)
t1, t2 = "você pode se surpreender com o ", "resultado"
f1, f2 = PFI(44), PFI(48); w = d.textlength(t1, font=f1) + d.textlength(t2, font=f2); x = (W1 - w) / 2
d.text((x, 1304), t1, font=f1, fill=MARROM, anchor="ls"); d.text((x + d.textlength(t1, font=f1), 1304), t2, font=f2, fill=CARAMELO, anchor="ls")
d.text((W1 / 2, 1336), "@thaisalmeidaabeauty", font=IN("SemiBold", 22), fill=CARAMELO, anchor="mm")
p2.convert("RGB").save(D + "lash_lifting_post2_olhos.jpg", quality=95)
print("post2 ok")
