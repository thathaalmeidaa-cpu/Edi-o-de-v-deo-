"""Edição CINEMATOGRÁFICA (teste) · "Cristo dentro de nós".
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
FIX = {"é@0": None, "e@1": "em", "Deus.@27": "Jesus.", "lançar": ("+", "lançá-los"), "cumpre.": "cumpra.",
       "de@42": "diante", "entre@43": None, "o@43": "do", "Ministério.": "ministério."}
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
BASE_DUR = 71.1
FIM_A = FALA_FIM + 0.5              # escurece e entra o cartão final
DUR = FIM_A + 4.2

# ---------------- rosto (suavizado) ----------------
_r = json.load(open(ROSTO))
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
    ("p", 0.0, T("cristo") - 0.1, 1.30, 1.50, 0.32),
    ("f", T("cristo") - 0.1, T("espírito") - 0.2, "IMG_5374", 1.00, 1.10),
    ("f", T("espírito") - 0.2, T("jesus", 1) - 0.25, "IMG_5377", 1.10, 1.00),
    ("p", T("jesus", 1) - 0.25, T("ensinando") - 0.1, 1.00, 1.12, 0.30),
    ("f", T("ensinando") - 0.1, T("então") - 0.1, "foto_1a98", 1.00, 1.12),
    ("p", T("então") - 0.1, T("e", 1) - 0.05, 1.85, 2.05, 0.34),
    ("p", T("e", 1) - 0.05, T("da", 2) - 0.1, 1.15, 1.30, 0.30),           # (tirado: vídeo da igreja batendo palma)
    ("f", T("da", 2) - 0.1, T("ele", 1) - 0.1, "nova_grupo_orando", 1.14, 1.22),
    ("p", T("ele", 1) - 0.1, T("assumiram") - 0.3, 1.40, 1.60, 0.32),
    ("f", T("assumiram") - 0.3, T("e", 3) - 0.1, "nova_homem_orando", 1.00, 1.10),
    ("f", T("e", 3) - 0.1, T("deus", 1) - 0.2, "foto_ad9d", 1.12, 1.00),   # (tirado: diaconato orando em roda)
    ("p", T("deus", 1) - 0.2, T("então", 1) - 0.1, 1.90, 2.10, 0.34),     # versículo de Jeremias por cima (desfocado)
    ("f", T("então", 1) - 0.1, T("promessa") + 0.6, "IMG_5404", 1.00, 1.10),
    ("f", T("promessa") + 0.6, T("deus", 4) - 0.2, "nova_ministracao", 1.10, 1.00),
    ("p", T("deus", 4) - 0.2, T("se", 2) - 0.6, 1.75, 2.00, 0.33),
    ("f", T("se", 2) - 0.6, DUR, "IMG_5405", 1.00, 1.12),
]
XF = 0.45   # duração das fusões entre planos
FOCO = {"nova_grupo_orando": 0.63}   # foto: altura do ponto de interesse (0 = topo, 1 = base)
BLUR_A, BLUR_B = T("deus", 1) + 0.3, T("então", 1) - 0.3   # pregador desfocado enquanto aparece o versículo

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
        if BLUR_A - 0.6 <= t <= BLUR_B + 0.6 and a <= BLUR_A <= b:
            q = min(1, (t - (BLUR_A - 0.6)) / 0.6, ((BLUR_B + 0.6) - t) / 0.6)
            if q > 0:
                bl = im.filter(ImageFilter.GaussianBlur(18 * q))
                im = Image.blend(bl, Image.new("RGB", (W, H), (0, 0, 0)), 0.45 * q)
        return im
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
    (0.35, T("os") - 0.1, "a vida de Jesus", "em nós"),
    (T("cristo"), T("espírito") - 0.3, "Cristo", "dentro de nós"),
    (T("três"), T("ele") - 0.1, "caminhou com eles", "três anos e meio"),
    (T("exercer"), T("e", 1) - 0.2, "exercer todos os", "ensinamentos"),
    (T("início"), T("ele", 1) - 0.2, "o início da", "nossa história"),
    (T("mesmo"), T("assumiram") - 0.4, "mesmo pecando,", "errando"),
    (T("anunciando"), T("deus", 1) - 0.3, "anunciando a Palavra", "todos os dias"),
    (T("promessa"), T("deus", 4) - 0.3, "a promessa se cumpre", "na sua vida"),
    (T("cumpra", 2) - 0.3, FIM_A - 0.4, "se cumpra o que", "Ele prometeu"),
]
VERSOS = [  # (início, fim, texto, referência)
    (T("espírito") - 0.2, T("jesus", 1) - 0.35, "“Já não sou eu quem vive,\nmas Cristo vive em mim.”", "GÁLATAS 2:20"),
    (BLUR_A, BLUR_B, "“Eu velo sobre a minha palavra\npara cumpri-la.”", "JEREMIAS 1:12"),
]

def verso_img(txt, ref):
    im = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, ln in enumerate(txt.split("\n")):
        sz = 62
        while d.textlength(ln, font=SERIF_I(sz)) > 960: sz -= 2
        d.text((W / 2, 90 + k * 92), ln, font=SERIF_I(sz), fill=BRANCO, anchor="mm")
    d.line((W / 2 - 40, 270, W / 2 + 40, 270), fill=AZUL_CLARO, width=2)
    espacado(d, W / 2, 300, ref, IL(32), AZUL_CLARO, 9)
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
    return any(a <= t < b for a, b, *_ in FRASES) or any(a <= t < b for a, b, *_ in VERSOS) or t >= FIM_A - 0.4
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
    espacado(d, W / 2, 30, "DEUS CUMPRE", IL(40), BRANCO, 10)
    d.text((W / 2, 170), "o que promete.", font=SERIF_I(100), fill=BRANCO, anchor="mm")
    colar(fr, im, 1020, smooth((p - 0.5) / 0.8))
    im2 = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); d2 = ImageDraw.Draw(im2)
    espacado(d2, W / 2, 20, "@CIDADEFORTECHURCH_", ISB(34), BRANCO, 6)
    espacado(d2, W / 2, 90, "CULTOS · QUI 20H · DOM 19H", IL(28), (200, 200, 205), 6)
    colar(fr, im2, 1420, smooth((p - 1.1) / 0.8))
    return fr

_g = np.clip((np.arange(H) - 880) / (H - 880), 0, 1) ** 1.2 * 175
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
            colar(fr, _verso[tx], 1180 if a > 20 else 1500, fade(t, a, b, 0.6, 0.5))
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
