"""Carrossel (1080x1350, 4:5) "Cuidado com as distrações" · Pr. Pedro Henrique · visual novo
(fundo escuro azulado, serifa itálica azul claro, ilustrações em traço branco/azul). Sem numeração e sem "arraste".
uso: python3 carrossel_distracoes.py FOTO_PASTOR.jpg PASTA_SAIDA"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
sys.path.insert(0, os.path.dirname(__file__))
import ilustracoes as ILU

FOTO, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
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

def salvar(fr, n): fr.convert("RGB").save(os.path.join(OUT, f"carrossel_{n:02d}.jpg"), quality=95)

# ---------- 1. capa com foto (modelo das capas: pastor à direita, texto à esquerda) ----------
def cor_cinema(im):
    a = np.asarray(im).astype(np.float32) / 255
    a = 0.03 + a * 0.93; a = a + (a - 0.5) * 0.10
    lum = a.mean(axis=2, keepdims=True); a = lum + (a - lum) * 0.82
    sh = np.clip(1 - lum * 2, 0, 1); a[..., 2] += 0.04 * sh[..., 0]; a[..., 0] -= 0.015 * sh[..., 0]
    a += rng.normal(0, 0.012, a.shape[:2])[..., None]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
foto = ImageOps.exif_transpose(Image.open(FOTO)).convert("RGB")
cw = foto.width / 1.45; ch = cw * H / W; x0 = foto.width * 0.29 - cw / 2; y0 = foto.height * 0.40 - ch / 2   # pastor mais à direita
x0 = min(max(x0, 0), foto.width - cw); y0 = min(max(y0, 0), foto.height - ch)
fr = cor_cinema(foto.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)).filter(ImageFilter.UnsharpMask(2, 60, 2))).convert("RGBA")
ys = np.arange(H)[:, None] / H; xs = np.arange(W)[None, :] / W
a = np.maximum(np.clip((0.7 - xs) / 0.7, 0, 1) ** 1.1 * 0.85, np.clip((ys - 0.7) / 0.3, 0, 1) * 0.7) * np.ones((H, W))
m = Image.new("RGBA", (W, H), (0, 0, 0, 255)); m.putalpha(Image.fromarray((a * 255).astype(np.uint8))); fr.alpha_composite(m)
d = ImageDraw.Draw(fr)
fr.alpha_composite(logo_branca(120), (80, 90))
espacado(d, 86, 640, "CUIDADO COM AS", IL(42), BRANCO, 14, centro=False)
d.text((80, 708), "distrações", font=SERIF_I(124), fill=AZUL_LUZ)
d.line((86, 880, 176, 880), fill=AZUL_LUZ, width=4)
d.text((86, 915), "Não é só o pecado que", font=IR(36), fill=CINZA)
d.text((86, 963), "te afasta de Deus.", font=IR(36), fill=CINZA)
espacado(d, 86, 1180, "PR. PEDRO HENRIQUE", ISB(36), BRANCO, 8, centro=False)
espacado(d, 86, 1232, "CIDADE FORTE CHURCH", IL(26), CINZA, 8, centro=False)
salvar(fr, 1)

# ---------- 2. não é só o pecado ----------
fr = fundo(); brilho(fr, 620, 340, 55); d = ImageDraw.Draw(fr)
espacado(d, W / 2, 380, "PRECISAMOS NOS ATENTAR", IL(40), BRANCO, 12)
serif(d, 520, "não apenas com o pecado,", 84, BRANCO)
serif(d, 650, "mas também com", 84, BRANCO)
serif(d, 790, "as distrações.", 120)
traco(d, 900)
paragrafo(d, 990, "Nem sempre o que nos afasta de Deus é algo errado. Às vezes, é algo que simplesmente ocupa o lugar dEle.")
salvar(fr, 2)

# ---------- 3. não é pecado, é permitido ----------
fr = fundo(); brilho(fr, 430); d = ImageDraw.Draw(fr)
ilus(fr, ILU.il_celular(p=1.0), 420, 0.8)
espacado(d, W / 2, 740, "NÃO É PECADO.", IL(44), BRANCO, 14)
serif(d, 850, "é permitido.", 118)
traco(d, 950)
paragrafo(d, 1040, "O celular, as séries, o trabalho, a correria. Nada disso é errado. Mas o tanto que você se envolve com as distrações pode esfriar você espiritualmente.")
salvar(fr, 3)

# ---------- 4. o diabo vai te esfriando ----------
fr = fundo(); brilho(fr, 430); d = ImageDraw.Draw(fr)
ilus(fr, ILU.il_termometro(p=1.0), 420, 0.8)
espacado(d, W / 2, 740, "É UMA ESTRATÉGIA", IL(44), BRANCO, 14)
serif(d, 850, "para esfriar o crente.", 100)
traco(d, 950)
paragrafo(d, 1040, "Com as distrações, o inimigo vai te esfriando aos poucos. Uma distração de cada vez. E você vai ficando frio, frio, frio.")
salvar(fr, 4)

# ---------- 5. você já não tem tempo para ----------
fr = fundo(); brilho(fr, 700, 380, 50); d = ImageDraw.Draw(fr)
espacado(d, W / 2, 300, "E QUANDO VOCÊ PERCEBE,", IL(40), BRANCO, 12)
serif(d, 420, "já não tem tempo para", 92, BRANCO)
for k, it in enumerate(["orar", "ler a Palavra", "congregar"]):
    y = 610 + k * 160
    d.rounded_rectangle((250, y - 62, 830, y + 62), 62, outline=(120, 165, 255, 160), width=2)
    d.ellipse((290, y - 26, 342, y + 26), outline=AZUL_LUZ, width=3)
    d.line((304, y - 12, 328, y + 12), fill=AZUL_LUZ, width=4); d.line((328, y - 12, 304, y + 12), fill=AZUL_LUZ, width=4)
    d.text((380, y), it, font=SERIF_I(70), fill=BRANCO, anchor="lm")
paragrafo(d, 1130, "Nem para um estudo bíblico. E a vida com Deus vai esfriando.", 36)
salvar(fr, 5)

# ---------- 6. ele acha uma brecha ----------
fr = fundo(); brilho(fr, 430); d = ImageDraw.Draw(fr)
ilus(fr, ILU.il_brecha(p=1.0), 420, 0.8)
espacado(d, W / 2, 740, "ATÉ QUE ELE ACHA", IL(44), BRANCO, 14)
serif(d, 850, "uma brecha.", 120)
traco(d, 950)
paragrafo(d, 1040, "Frio espiritualmente, você fica mais acessível à tentação. E aquilo que começou com uma distração termina dando lugar ao pecado.")
salvar(fr, 6)

# ---------- 7. versículo ----------
fr = fundo(); brilho(fr, 560, 360, 60); d = ImageDraw.Draw(fr)
ilus(fr, ILU.il_biblia(), 330, 0.62)
espacado(d, W / 2, 560, "SEGUNDO A BÍBLIA", IL(36), AZUL_LUZ, 12)
for k, ln in enumerate(["“Deixemos todo o embaraço", "e o pecado que tão de perto", "nos rodeia, e corramos com", "paciência a carreira", "que nos está proposta.”"]):
    serif(d, 680 + k * 92, ln, 66, BRANCO)
traco(d, 1170)
espacado(d, W / 2, 1195, "HEBREUS 12:1", IL(32), AZUL_LUZ, 10)
salvar(fr, 7)

# ---------- 8. o que fazer ----------
fr = fundo(); brilho(fr, 650, 380, 50); d = ImageDraw.Draw(fr)
espacado(d, W / 2, 230, "DESLIGUE AS DISTRAÇÕES.", IL(40), BRANCO, 12)
serif(d, 340, "Ligue-se a Deus.", 112)
traco(d, 440)
dicas = [("Comece o dia com Deus", "antes de abrir o celular."), ("Separe um horário", "fixo para orar e ler a Palavra."),
         ("Não abra mão de congregar.", "A igreja te fortalece."), ("Perceba o que te esfria", "e coloque limites.")]
for k, (a1, a2) in enumerate(dicas):
    y = 540 + k * 175
    d.ellipse((150, y - 4, 196, y + 42), outline=AZUL_LUZ, width=3)
    d.text((173, y + 19), str(k + 1), font=ISB(26), fill=AZUL_LUZ, anchor="mm")
    d.text((230, y), a1, font=ISB(38), fill=BRANCO)
    d.text((230, y + 52), a2, font=IR(34), fill=CINZA)
salvar(fr, 8)

# ---------- 9. chamada ----------
fr = fundo(); brilho(fr, 520, 360, 55); d = ImageDraw.Draw(fr)
lw = logo_branca(220); fr.alpha_composite(lw, ((W - lw.width) // 2, 170))
espacado(d, W / 2, 470, "ESSA PALAVRA", IL(42), BRANCO, 14)
serif(d, 580, "falou com você?", 112)
traco(d, 680)
acoes = [("Salve", "para lembrar sempre"), ("Envie", "para quem precisa ouvir"), ("Siga", "@cidadefortechurch_")]
for k, (a1, a2) in enumerate(acoes):
    y = 780 + k * 110
    d.text((W / 2 - 20, y), a1, font=SERIF_I(64), fill=AZUL_LUZ, anchor="rm")
    d.text((W / 2 + 10, y + 6), a2, font=IR(34), fill=CINZA, anchor="lm")
espacado(d, W / 2, 1180, "MINISTRAÇÃO · PR. PEDRO HENRIQUE", IL(26), CINZA, 7)
espacado(d, W / 2, 1225, "CULTOS · QUI 20H · DOM 19H", IL(26), CINZA, 7)
salvar(fr, 9)
print("ok")
