"""Base comum dos carrosséis no visual novo (1080x1350): fundo escuro azulado, serifa itálica azul claro,
ilustrações em traço branco/azul. Importar e definir OUT antes de salvar."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
import ilustracoes as ILU

OUT = "."
W, H = 1080, 1350
INTER = "/usr/share/fonts/opentype/inter/"
PF = os.path.join(os.path.dirname(__file__), "..", "..", "edita-ai", "fontes", "pf1.ttf")
IL = lambda s: ImageFont.truetype(INTER + "Inter-Light.otf", s)
IR = lambda s: ImageFont.truetype(INTER + "Inter-Regular.otf", s)
ISB = lambda s: ImageFont.truetype(INTER + "Inter-SemiBold.otf", s)
SERIF_I = lambda s: ImageFont.truetype(PF, s)
BRANCO = (255, 255, 255); CINZA = (200, 204, 215); AZUL_LUZ = (120, 165, 255); AZUL_CLARO = (150, 185, 255)
LOGO = os.path.join(os.path.dirname(__file__), "..", "marca", "logo_preta.png")
rng = np.random.default_rng(5)

def fundo():
    ys = np.arange(H)[:, None] / H; xs = np.arange(W)[None, :] / W
    r = np.sqrt(((xs - 0.5) / 0.9) ** 2 + ((ys - 0.42) / 0.75) ** 2)
    v = 36 - 26 * np.clip(r, 0, 1) + rng.normal(0, 1.6, (H, W))
    return Image.fromarray(np.stack([v * 0.75, v * 0.85, v * 1.25], 2).clip(0, 255).astype(np.uint8)).convert("RGBA")

def brilho(fr, cy, raio=300, a=70):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((W / 2 - raio, cy - raio, W / 2 + raio, cy + raio), fill=(60, 100, 230, a))
    fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(110)))

def recolorir(il):
    a = np.asarray(il.convert("RGBA")).astype(np.float32); rgb, al = a[..., :3], a[..., 3:]
    lum = rgb.mean(axis=2, keepdims=True); sat = rgb.max(axis=2, keepdims=True) - rgb.min(axis=2, keepdims=True)
    azul = sat > 60
    out = np.where(azul, np.array(AZUL_CLARO, np.float32), 255 - lum)
    novo = np.where(azul, al, al * np.clip((255 - lum) / 255 * 1.2, 0, 1))
    return Image.fromarray(np.concatenate([out, novo], 2).clip(0, 255).astype(np.uint8), "RGBA")

def ilus(fr, im, cy, esc=0.8):
    im = recolorir(im); im = im.resize((int(im.width * esc), int(im.height * esc)), Image.LANCZOS)
    fr.alpha_composite(im, ((W - im.width) // 2, int(cy - im.height / 2)))

def espacado(d, cx, y, txt, font, fill, sp, centro=True):
    tw = sum(d.textlength(c, font=font) for c in txt) + sp * (len(txt) - 1); x = cx - tw / 2 if centro else cx
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + sp

def serif(d, cy, txt, sz=110, cor=AZUL_LUZ, maxw=940):
    while d.textlength(txt, font=SERIF_I(sz)) > maxw: sz -= 4
    d.text((W / 2, cy), txt, font=SERIF_I(sz), fill=cor, anchor="mm"); return sz

def traco(d, y): d.line((W / 2 - 40, y, W / 2 + 40, y), fill=AZUL_LUZ, width=3)

def paragrafo(d, y, txt, sz=38, cor=CINZA, maxw=860, entre=1.45):
    f = IR(sz); out, cur = [], ""
    for w in txt.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: out.append(cur); cur = w
    out.append(cur)
    for k, ln in enumerate(out): d.text((W / 2, y + k * sz * entre), ln, font=f, fill=cor, anchor="mm")
    return y + len(out) * sz * entre

def logo_branca(w):
    lg = Image.open(LOGO).convert("RGBA"); a = lg.split()[3]; wh = Image.new("RGBA", lg.size, BRANCO + (255,)); wh.putalpha(a)
    return wh.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)

def salvar(fr, n, pasta): os.makedirs(pasta, exist_ok=True); fr.convert("RGB").save(os.path.join(pasta, f"carrossel_{n:02d}.jpg"), quality=95)

