"""Edição CINEMATOGRÁFICA + objetos na tela + palavras riscadas · Ministra Jessica Ribeiro · "Guiados pelo Espírito" (opção B: Romanos 8:14).
Duas passadas:
  imagem : quadros RGB (pregador em planos aberto/médio/fechado seguindo o rosto + imagens de apoio + transições)
           -> ffmpeg aplica cor de cinema, vinheta e granulado
  texto  : quadros RGBA (frases-chave elegantes, legenda discreta, versículo, cartão final) -> sobreposto depois
uso: python3 cine_edicao.py BASE_HI.mov PALAVRAS.json ROSTO.json PASTA_MIDIA [imagem | texto | dur | prev t1,t2]
"""
import sys, os, math, json, subprocess, glob
_a = sys.argv[1:]; sys.argv = sys.argv[:1]
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
import numpy as np

BASE, PAL, ROSTO, MIDIA = _a[:4]
MODO = _a[4] if len(_a) > 4 else "imagem"
W, H, FPS = 1080, 1920, 30
BW, BH = 1620, 2880                      # base em alta resolução
INTER = "/usr/share/fonts/opentype/inter/"
PF = os.path.join(os.path.dirname(__file__), "..", "..", "edita-ai", "fontes")
IL = lambda s: ImageFont.truetype(INTER + "Inter-Light.otf", s)
IM = lambda s: ImageFont.truetype(INTER + "Inter-Medium.otf", s)
ISB = lambda s: ImageFont.truetype(INTER + "Inter-SemiBold.otf", s)
SERIF_I = lambda s: ImageFont.truetype(os.path.join(PF, "pf1.ttf"), s)   # Playfair SemiBold Itálico
BRANCO = (255, 255, 255); AZUL_CLARO = (150, 185, 255); AZUL_LUZ = (120, 165, 255)   # azul da igreja, mais claro para fundo escuro

def ease(p):
    p = max(0.0, min(1.0, p)); return 1 - (1 - p) ** 3
def smooth(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)

# ---------------- palavras ----------------
FIX = {"Espírito,@2": "Espírito.", "porque@2": "Porque", "conducido": "conduzido", "diário": "diabo", "Diário": "diabo",
       "simples,@32": "simples.", "mesmo@32": "Mesmo", "Senhor@33": "Senhor,", "insensante": "incessante",
       "pelo@40": "pelos", "seu@40": "seus", "filho,": "filhos,", "ele@46": None, "tem@46": None, "que@46": None,
       "convence,": "convence.", "não@47": "Não", "é@47": "sou", "convencer,": "convencer.", "Ele@52": None,
       "lembrar@58": "lembrar,", "que@58": None, "antes@58": "durante", "de@58": "a", "é@60": "o",
       "fazer@64": "desfazer", "Que@67": "E", "consolado.": "Consolador.", "dorme.": "órfãos."}
_raw = json.load(open(PAL)); WORDS = []; _skip = False
for k, w in enumerate(_raw):
    if _skip: _skip = False; continue
    t = FIX.get(f'{w["w"]}@{int(w["a"])}', FIX.get(w["w"], w["w"]))
    if t is None: continue
    if isinstance(t, tuple): WORDS.append((t[1], w["a"], _raw[k + 1]["b"])); _skip = True; continue
    WORDS.append((t, w["a"], w["b"]))
def T(p, n=0, fim=False):
    xs = [(a, b) for w, a, b in WORDS if w.lower().strip(",.?!") == p]
    return xs[n][1] if fim else xs[n][0]
FALA_FIM = WORDS[-1][2]
BASE_DUR = 76.17
FIM_A = FALA_FIM + 1.2
DUR = FIM_A + 4.2

# ---------------- rosto (suavizado) ----------------
_r = json.load(open(ROSTO))
_r = [o for o in _r if o["box"] and o["box"][1] < 760]
_rt = np.array([o["t"] for o in _r if o["box"]])
_rx = np.array([o["box"][0] + o["box"][2] / 2 for o in _r if o["box"]])
_ry = np.array([o["box"][1] + o["box"][3] / 2 for o in _r if o["box"]])
_grid = np.arange(0, BASE_DUR + 1, 0.2)
_gx = np.interp(_grid, _rt, _rx); _gy = np.interp(_grid, _rt, _ry)
_k = np.ones(9) / 9  # média móvel ~1,8 s: câmera acompanha devagar
_gx = np.convolve(np.pad(_gx, 4, mode="edge"), _k, "valid"); _gy = np.convolve(np.pad(_gy, 4, mode="edge"), _k, "valid")
def rosto(t): return float(np.interp(t, _grid, _gx)), float(np.interp(t, _grid, _gy))

# ---------------- planos ----------------
# ("p", início, fim, zoom_de, zoom_até, altura do rosto no quadro)  -> pregador
# ("f", início, fim, foto, zoom_de, zoom_até)                       -> foto de apoio
# ("v", início, fim, vídeo, velocidade)                             -> vídeo de apoio
SHOTS = [
    ("p", 0.0, T("porque") - 0.1, 1.25, 1.45, 0.30),
    ("p", T("porque") - 0.1, T("trilha") - 0.3, 1.05, 1.15, 0.28),
    ("i", T("trilha") - 0.3, T("trilha") + 2.6, "caminho"),
    ("p", T("trilha") + 2.6, T("se") - 0.1, 1.60, 1.80, 0.31),
    ("p", T("se") - 0.1, T("se", 1) - 0.1, 1.15, 1.30, 0.29),
    ("p", T("se", 1) - 0.1, T("mesmo") - 0.1, 1.75, 1.95, 0.32),
    ("p", T("mesmo") - 0.1, T("enviou") - 0.3, 1.15, 1.30, 0.29),
    ("i", T("enviou") - 0.3, T("enviou") + 2.7, "pomba"),
    ("p", T("enviou") + 2.7, T("mas") - 0.1, 1.70, 1.90, 0.32),
    ("p", T("mas") - 0.1, T("lembrar") + 1.6, 1.20, 1.35, 0.29),
    ("i", T("lembrar") + 1.6, T("lembrar") + 4.3, "biblia"),
    ("p", T("lembrar") + 4.3, T("jesus") - 0.2, 1.80, 2.00, 0.33),
    ("i", T("jesus") - 0.2, T("mas", 1) - 0.1, "cruz"),
    ("p", T("mas", 1) - 0.1, T("ele", -1) - 0.1, 1.15, 1.35, 0.29),
    ("p", T("ele", -1) - 0.1, 99, 1.55, 1.75, 0.31),
]
XF = 0.45   # duração das fusões entre planos
FOCO = {}   # foto: altura do ponto de interesse (0 = topo, 1 = base)
BLURS = []

# ---------------- cartões escuros com ilustração ----------------
sys.path.insert(0, os.path.dirname(__file__))
import ilustracoes as ILU
def recolorir(il):
    """ilustração de traço preto/fundo branco -> traço branco, preenchimento escuro, azul mais claro"""
    a = np.asarray(il.convert("RGBA")).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3:]
    lum = rgb.mean(axis=2, keepdims=True); sat = rgb.max(axis=2, keepdims=True) - rgb.min(axis=2, keepdims=True)
    azul = sat > 60
    out = np.where(azul, np.array(AZUL_CLARO, np.float32), 255 - lum)   # preto->branco, branco->preto
    novo_al = np.where(azul, al, al * np.clip((255 - lum) / 255 * 1.2 + 0.0, 0, 1))  # preenchimento branco vira transparente
    return Image.fromarray(np.concatenate([out, novo_al], 2).clip(0, 255).astype(np.uint8), "RGBA")
_fundo_card = None
def fundo_card():
    global _fundo_card
    if _fundo_card is None:
        ys = np.arange(H)[:, None] / H; xs = np.arange(W)[None, :] / W
        r = np.sqrt(((xs - 0.5) / 0.9) ** 2 + ((ys - 0.42) / 0.7) ** 2)
        v = (34 - 24 * np.clip(r, 0, 1))
        rgb = np.stack([v * 0.75, v * 0.85, v * 1.25], 2)
        _fundo_card = Image.fromarray(rgb.clip(0, 255).astype(np.uint8))
    return _fundo_card
_il_cache = {}
def cartao_ilus(nome, k):
    q = smooth(k / 0.9)
    if nome == "biblia": il = ILU.il_biblia(rot=math.sin(k * 1.5) * 3)
    elif nome == "cruz": il = ILU.il_cruz(rot=math.sin(k * 1.5) * 3)
    else: il = getattr(ILU, "il_" + nome)(p=k / 1.0)
    il = recolorir(il); sc = 1.15 + 0.06 * q
    il = il.resize((int(il.width * sc), int(il.height * sc)), Image.LANCZOS)
    fr = fundo_card().convert("RGBA"); a = smooth(k / 0.5)
    il.putalpha(il.split()[3].point(lambda v: int(v * a)))
    fr.alpha_composite(il, ((W - il.width) // 2, int(720 - il.height / 2 + 30 * (1 - q))))
    return fr.convert("RGB")

# ---------------- mídia de apoio ----------------
_foto = {}
def foto(nome):
    if nome not in _foto:
        f = os.path.join(MIDIA, "fotos", nome + ".jpg")
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
        tw, th = int(W * 1.15), int(H * 1.15)
        s = max(tw / im.width, th / im.height)
        im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
        x0 = (im.width - tw) // 2; y0 = (im.height - th) // 2
        _foto[nome] = im.crop((x0, y0, x0 + tw, y0 + th))
    return _foto[nome]

_vid = {}
def vid_frame(nome, k):
    """quadro k do vídeo de apoio (extraído uma vez para o disco)"""
    d = os.path.join(MIDIA, "_quadros", nome)
    if nome not in _vid:
        if not os.path.isdir(d) or not os.listdir(d):
            os.makedirs(d, exist_ok=True)
            subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(MIDIA, "raw", nome), "-vf", "scale=1080:1920,fps=30",
                            "-q:v", "2", os.path.join(d, "%04d.jpg")], check=True)
        _vid[nome] = sorted(glob.glob(os.path.join(d, "*.jpg")))
    fs = _vid[nome]
    return Image.open(fs[min(len(fs) - 1, max(0, k))]).convert("RGB")

def shot_img(s, t, base):
    kind, a, b = s[:3]; p = (t - a) / max(0.01, b - a)
    if kind == "p":
        _, _, _, z0, z1, fy = s
        z = z0 + (z1 - z0) * smooth(p)
        cw, ch = BW / z, BH / z
        fx, fyy = rosto(t)
        x0 = min(max(fx - cw / 2, 0), BW - cw); y0 = min(max(fyy - ch * fy, 0), BH - ch)
        im = base.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        for BLUR_A, BLUR_B in BLURS:
            q = min(1, (t - (BLUR_A - 0.6)) / 0.6, ((BLUR_B + 0.6) - t) / 0.6) if a - 0.01 <= BLUR_A <= b + 0.01 else 0
            if q > 0:
                bl = im.filter(ImageFilter.GaussianBlur(18 * q))
                im = Image.blend(bl, Image.new("RGB", (W, H), (0, 0, 0)), 0.45 * q)
        return im
    if kind == "i":
        return cartao_ilus(s[3], t - a)
    if kind == "f":
        _, _, _, nome, z0, z1 = s
        big = foto(nome); z = z0 + (z1 - z0) * smooth(p)
        cw, ch = big.width / 1.15 / z, big.height / 1.15 / z
        cx = big.width / 2
        cy = min(max(FOCO.get(nome, 0.5) * big.height, ch / 2), big.height - ch / 2)   # ponto de interesse na vertical
        return big.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    _, _, _, nome, vel = s
    return vid_frame(nome, int((t - a) * FPS * vel))

def picture(t, base):
    i = max(k for k, s in enumerate(SHOTS) if s[1] <= t or k == 0)
    im = shot_img(SHOTS[i], t, base)
    a = SHOTS[i][1]
    if i > 0 and t < a + XF:                     # fusão com o plano anterior
        prev = shot_img(SHOTS[i - 1], t, base)
        im = Image.blend(prev, im, smooth((t - a) / XF))
    if t < 0.8: im = Image.blend(Image.new("RGB", (W, H)), im, smooth(t / 0.8))           # abre do preto
    if t >= FIM_A - 0.9: im = Image.blend(im, Image.new("RGB", (W, H)), smooth((t - (FIM_A - 0.9)) / 0.9))  # fecha no preto
    return im

# ---------------- textos ----------------
def sombra(img, r=12, op=0.55):
    pad = r * 3
    big = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 255)); sh.putalpha(img.split()[3].point(lambda v: int(v * op)))
    big.paste(sh, (pad, pad + 3), sh); big = big.filter(ImageFilter.GaussianBlur(r))
    big.alpha_composite(img, (pad, pad)); return big

def espacado(d, cx, y, txt, font, fill, sp):
    tw = sum(d.textlength(c, font=font) for c in txt) + sp * (len(txt) - 1); x = cx - tw / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + sp

_frase = {}
def frase(cima, baixo):
    """linha de cima em versalete fino espaçado + linha de baixo em serifa itálica"""
    k = (cima, baixo)
    if k not in _frase:
        im = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        espacado(d, W / 2, 40, cima.upper(), IL(40), BRANCO, 10)
        sz = 104
        while d.textlength(baixo, font=SERIF_I(sz)) > 940: sz -= 4
        d.text((W / 2, 185), baixo, font=SERIF_I(sz), fill=AZUL_LUZ, anchor="mm")   # opção B: frase principal em azul claro
        d.line((W / 2 - 40, 268, W / 2 + 40, 268), fill=AZUL_LUZ, width=3)
        _frase[k] = sombra(im, r=16, op=0.6)
    return _frase[k]

FRASES = [  # (início, fim, linha de cima, linha de baixo)
    (T("trilha") + 0.1, T("trilha") + 2.5, "você vai trilhar os", "caminhos"),
    (T("paz") - 0.3, T("segurança") - 0.35, "que te levam para a", "paz"),
    (T("segurança") - 0.3, T("segurança", fim=True) + 0.5, "e para um lugar de", "segurança"),
    (T("hábito") - 0.3, T("santo") + 0.6, "o hábito de ouvir a", "voz do Espírito"),
    (T("desiste") - 0.4, T("vontade") + 0.3, "o Senhor", "não desiste de nós"),
    (T("buscando") - 0.2, T("enviou") - 0.4, "buscando pelos", "seus filhos"),
    (T("enviou") + 0.1, T("enviou") + 2.5, "Ele enviou o", "Espírito Santo"),
    (T("enviou") + 2.8, T("convence", fim=True) + 0.6, "é o Espírito Santo", "que te convence"),
    (T("mas") - 0.1, T("convencer", 1, fim=True) + 0.4, "o Espírito Santo tem o", "poder"),
    (T("lembrar") - 0.3, T("lembrar") + 1.5, "Ele te faz", "lembrar"),
    (T("lembrar") + 1.7, T("lembrar") + 4.2, "tudo o que foi", "ministrado"),
    (T("desfazer") - 0.3, T("mal", fim=True) + 0.5, "Ele tem poder para desfazer", "toda obra do mal"),
    (T("jesus"), T("mas", 1) - 0.2, "Jesus morreu e", "ressuscitou"),
    (T("mas", 1), T("deixar") - 0.7, "Ele deixou o", "Consolador"),
    (T("ele", -1) - 0.2, FIM_A - 0.3, "", "Ele não nos deixou."),
]
VERSOS = []
LISTA = (-10, -10, [])
# palavras riscadas: (início, fim, linha de cima, palavras, índices riscados, momento do risco, linha extra, momento da linha extra, referência)
RISCOS = [
    (0.25, T("porque") + 0.9, "OS FILHOS DE DEUS", ["são", "guiados", "pelo", "Espírito."], [], 0, "", 0, "ROMANOS 8:14"),
    (T("ouvir", 1) - 0.1, T("simples", 1, fim=True) + 0.4, "OUVIR A VOZ DE DEUS", ["é", "difícil."], [1], T("simples") - 0.1,
     "é simples.", T("simples") + 0.3, ""),
    (T("deixar") - 0.6, T("ele", -1) - 0.25, "EU NÃO VOU DEIXAR VOCÊS", ["órfãos."], [], 0, "", 0, "JOÃO 14:18"),
]

def risco_img(t, cima, pal, idx, tr, extra, te, ref):
    im = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    espacado(d, W / 2, 30, cima, IL(40), BRANCO, 10)
    sz = 104; f = SERIF_I(sz); txt = " ".join(pal)
    while d.textlength(txt, font=f) > 940: sz -= 4; f = SERIF_I(sz)
    x = W / 2 - d.textlength(txt, font=f) / 2; y = 170
    p = smooth((t - tr) / 0.45)
    for k, w in enumerate(pal):
        ww = d.textlength(w, font=f)
        riscado = k in idx and p > 0
        d.text((x, y), w, font=f, fill=(170, 175, 190) if riscado and p > 0.6 else AZUL_LUZ, anchor="lm")
        if riscado:
            d.line((x - 8, y + 4, x - 8 + (ww + 16) * p, y + 4 - 6 * p), fill=BRANCO, width=7)
        x += d.textlength(w + " ", font=f)
    if extra and t >= te:
        q = smooth((t - te) / 0.5)
        sz2 = 60; f2 = SERIF_I(sz2)
        while d.textlength(extra, font=f2) > 940: sz2 -= 2; f2 = SERIF_I(sz2)
        d.text((W / 2, 300), extra, font=f2, fill=(255, 255, 255, int(255 * q)), anchor="mm")
    if ref:
        d.line((W / 2 - 40, 268, W / 2 + 40, 268), fill=AZUL_LUZ, width=3)
        espacado(d, W / 2, 292, ref, IL(30), AZUL_LUZ, 9)
    return sombra(im, r=16, op=0.65)

def verso_img(txt, ref):
    """versículo de várias linhas (mesmo tamanho de letra em todas) + referência"""
    lns = txt.split("\n"); n = len(lns)
    im = Image.new("RGBA", (W, 160 + n * 86 + 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sz = 60
    while max(d.textlength(ln, font=SERIF_I(sz)) for ln in lns) > 960: sz -= 2
    for k, ln in enumerate(lns):
        d.text((W / 2, 80 + k * 86), ln, font=SERIF_I(sz), fill=BRANCO, anchor="mm")
    yl = 80 + n * 86
    d.line((W / 2 - 40, yl, W / 2 + 40, yl), fill=AZUL_CLARO, width=2)
    espacado(d, W / 2, yl + 28, ref, IL(32), AZUL_CLARO, 9)
    return sombra(im, r=16, op=0.6)
_verso = {}

# legenda discreta (frases curtas)
GRUPOS = []; cur = []
_d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
for i, (w, a, b) in enumerate(WORDS):
    larg = _d0.textlength(" ".join(WORDS[k][0] for k in cur + [i]), font=IM(42))
    if cur and (larg > 860 or WORDS[cur[-1]][0][-1] in ",.?!" or a - WORDS[cur[-1]][2] > 0.4):
        GRUPOS.append(cur); cur = []
    cur.append(i)
GRUPOS.append(cur)
def ocupado(t):
    return any(r[0] <= t < r[1] for r in RISCOS) or (LISTA[0] <= t < LISTA[1]) or any(a <= t < b for a, b, *_ in FRASES) or any(a <= t < b for a, b, *_ in VERSOS) or t >= FIM_A - 0.4
_leg = {}
def legenda(gi, wi):
    """legenda discreta; a palavra falada no momento fica em azul claro (opção B)"""
    if (gi, wi) not in _leg:
        ws = [WORDS[k][0] for k in GRUPOS[gi]]; txt = " ".join(ws); f = IM(42)
        im = Image.new("RGBA", (W, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        x = W / 2 - d.textlength(txt, font=f) / 2
        for k, w in enumerate(ws):
            d.text((x, 45), w, font=f, fill=AZUL_LUZ if k == wi else BRANCO, anchor="lm"); x += d.textlength(w + " ", font=f)
        _leg[(gi, wi)] = sombra(im, r=10, op=0.75)
    return _leg[(gi, wi)]

def colar(fr, im, cy, al, dy=0):
    if al <= 0.01: return
    if al < 0.999:
        im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * al)))
    fr.alpha_composite(im, ((W - im.width) // 2, int(cy - im.height / 2 + dy)))

def fade(t, a, b, fi=0.5, fo=0.4):
    return min(1, smooth((t - a) / fi), smooth((b - t) / fo))

def cartao_final(t):
    p = t - FIM_A
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lg = Image.open(os.path.join(os.path.dirname(__file__), "..", "marca", "logo_preta.png")).convert("RGBA")
    al = lg.split()[3]; lw = Image.new("RGBA", lg.size, BRANCO + (255,)); lw.putalpha(al)
    lw = lw.resize((300, int(lg.height * 300 / lg.width)), Image.LANCZOS)
    colar(fr, lw, 640, smooth(p / 0.8))
    im = Image.new("RGBA", (W, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    espacado(d, W / 2, 30, "GUIADOS PELO", IL(40), BRANCO, 10)
    d.text((W / 2, 170), "Espírito.", font=SERIF_I(100), fill=AZUL_LUZ, anchor="mm")
    espacado(d, W / 2, 290, "MINISTRA JESSICA RIBEIRO", IL(28), (200, 200, 205), 7)
    colar(fr, im, 1020, smooth((p - 0.5) / 0.8))
    im2 = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); d2 = ImageDraw.Draw(im2)
    espacado(d2, W / 2, 20, "@CIDADEFORTECHURCH_", ISB(34), BRANCO, 6)
    espacado(d2, W / 2, 90, "CULTOS · QUI 20H · DOM 19H", IL(28), (200, 200, 205), 6)
    colar(fr, im2, 1420, smooth((p - 1.1) / 0.8))
    return fr

_g = np.clip((np.arange(H) - 720) / 620, 0, 1) ** 0.9 * 215   # mais escuro atrás dos textos (calça clara)
GRAD = Image.new("RGBA", (W, H), (0, 0, 0, 255)); GRAD.putalpha(Image.fromarray(np.repeat(_g[:, None], W, 1).astype(np.uint8), "L"))
def texto(t):
    if t >= FIM_A: return cartao_final(t)
    fr = GRAD.copy()   # escurece a parte de baixo para o texto branco aparecer em qualquer imagem
    if t >= FIM_A - 0.9: fr.putalpha(fr.split()[3].point(lambda v: int(v * (1 - smooth((t - (FIM_A - 0.9)) / 0.9)))))
    for a, b, c1, c2 in FRASES:
        if a <= t < b: colar(fr, frase(c1, c2), 1250, fade(t, a, b), dy=18 * (1 - smooth((t - a) / 0.6)))
    for a, b, tx, ref in VERSOS:
        if a <= t < b:
            if tx not in _verso: _verso[tx] = verso_img(tx, ref)
            colar(fr, _verso[tx], 1060, fade(t, a, b, 0.6, 0.5))
    for a, b, cima, pal, idx, tr, extra, te, ref in RISCOS:
        if a <= t < b: colar(fr, risco_img(t, cima, pal, idx, tr, extra, te, ref), 1280, fade(t, a, b), dy=18 * (1 - smooth((t - a) / 0.6)))
    if LISTA[0] <= t < LISTA[1]:   # lista elegante: cada frase aparece quando ele fala
        la, lb, itens = LISTA
        for k, (tk, tx) in enumerate(itens):
            if t >= tk - 0.1:
                im = Image.new("RGBA", (W, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
                d.text((W / 2, 60), tx, font=SERIF_I(78), fill=AZUL_LUZ if k == len(itens) - 1 else BRANCO, anchor="mm")
                colar(fr, sombra(im, r=14, op=0.7), 1160 + k * 118, fade(t, tk - 0.1, lb, 0.35, 0.4), dy=14 * (1 - smooth((t - tk) / 0.4)))
    if not ocupado(t):
        for gi, idx in enumerate(GRUPOS):
            a = WORDS[idx[0]][1]; b = WORDS[idx[-1]][2] + 0.25
            nxt = WORDS[GRUPOS[gi + 1][0]][1] if gi + 1 < len(GRUPOS) else b
            if a <= t < min(b, nxt):
                wi = max(j for j, k in enumerate(idx) if WORDS[k][1] <= t)
                colar(fr, legenda(gi, wi), 1640, fade(t, a, min(b, nxt), 0.15, 0.12))
    return fr

# ---------------- leitura da base ----------------
def base_frames():
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", BASE, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = BW * BH * 3; last = None
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        last = Image.frombytes("RGB", (BW, BH), b); yield last
    while True: yield last

if __name__ == "__main__":
    if MODO == "dur": print(round(DUR, 2)); sys.exit()
    out = sys.stdout.buffer; N = int(round(DUR * FPS))
    if MODO == "texto":
        for i in range(N): out.write(texto(i / FPS).tobytes())
        sys.exit()
    if MODO == "prev":
        ts = sorted(float(x) for x in _a[5].split(","))
        for i, b in zip(range(N), base_frames()):
            t = i / FPS
            for x in ts:
                if abs(t - x) < 0.5 / FPS:
                    im = picture(t, b).convert("RGBA"); im.alpha_composite(texto(t)); im.convert("RGB").save(f"prev_{x}.jpg", quality=88)
        sys.exit()
    for i, b in zip(range(N), base_frames()):
        out.write(picture(i / FPS, b).tobytes())
