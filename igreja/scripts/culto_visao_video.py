"""Reels do Culto Visão (1080x1920, 30 qps): fala de honra (IMG_7756) como fio condutor, imagens cobrindo cada frase,
montagem dos departamentos, arte "2027 · o ano da frutificação" + João 15:8 e cartão final.
uso: python3 culto_visao_video.py PASTA_UPLOADS PASTA_FOTOS_POSTS PAL.json | ffmpeg ...   (ver culto_visao_video.sh)
     python3 culto_visao_video.py ... prev t1,t2,...   -> prev_T.jpg
"""
import sys, os, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
_m2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"); _src = open(_m2).read()
_g = {}; exec(_src[:_src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)), _g)
IL, ISB, SERIF_I, BRANCO, AZUL, sombra, espacado = _g["IL"], _g["ISB"], _g["SERIF_I"], _g["BRANCO"], _g["AZUL_LUZ"], _g["sombra"], _g["espacado"]
IM = lambda s: ImageFont.truetype(_g["INTER"] + "Inter-Medium.otf", s)
UP, FT, PAL = sys.argv[1:4]; PREV = sys.argv[5] if len(sys.argv) > 5 and sys.argv[4] == "prev" else None
W, H, FPS = 1080, 1920, 30
F = lambda n: os.path.join(UP, n)
V0 = 5.0; A0 = 13.85          # a fala (áudio do 7756 a partir de A0) entra em V0 na linha do tempo
VOZ = [(13.85, 43.85, V0), (0.55, 13.6, 35.1)]   # (início, fim no 7756, onde entra) -- 2º trecho cobre os departamentos

# (duração, tipo, parâmetros, texto)   v: (arquivo, início, velocidade, zoom, cx, cy)   f: foto 9:16   l: foto horizontal   arte / fim
SEG = [
    (2.6, "arte", ("bd2e1336-image.jpg",), "inicio"),                            # abre com a arte 2027 (sem "Momento de Honra")
    (1.2, "v", ("3bb774cf-IMG_7363.mp4", 0.8, 1.0, 1.0, .5, .5), None),          # brindes: canecas
    (1.2, "v", ("3bb774cf-IMG_7363.mp4", 3.6, 1.0, 1.0, .5, .5), None),          # brindes: caixas
    (3.4, "v", ("5eea41b4-IMG_7756.mp4", 13.85, 1.0, 1.3, .52, .42), None),     # Deus sabe de tudo que a gente passou
    (3.0, "v", ("3bb774cf-IMG_7363.mp4", 17.5, 1.0, 1.0, .5, .5), None),        # Jesus foi fiel
    (2.4, "v", ("3bb774cf-IMG_7363.mp4", 51.2, 1.0, 1.0, .5, .5), None),        # me lembro do dia: diaconato orando
    (3.6, "f", ("befcc6e3-image.jpg",), None),                                  # chegamos e não tinha nada
    (3.6, "v", ("3bb774cf-IMG_7363.mp4", 56.1, 1.0, 1.0, .5, .5), None),        # tínhamos uma palavra: pastor na palavra
    (3.1, "f", ("4765ec1a-image.jpg",), None),                                  # terra prometida
    (3.6, "v", ("1e82c775-IMG_7726.mov", 0.0, 0.5, 1.0, .5, .5), None),         # vamos crescer (câmera lenta)
    (2.7, "v", ("db9cc15b-IMG_7738.mp4", 0.0, 1.0, 1.0, .5, .5), None),         # palavra de Deus. Amém
    (4.6, "v", ("5eea41b4-IMG_7756.mp4", 39.25, 1.0, 1.3, .52, .42), None),     # aplausos + abraço
    (2.2, "v", ("3bb774cf-IMG_7363.mp4", 95.2, 1.0, 1.0, .5, .5), None),        # Que o amor pelas pessoas cresça: irmãs orando abraçadas
    (1.9, "v", ("3bb774cf-IMG_7363.mp4", 98.4, 1.0, 1.0, .5, .5), None),        # decisões: igreja adorando
    (1.7, "v", ("3bb774cf-IMG_7363.mp4", 48.5, 1.0, 1.0, .5, .5), None),        # recepção na entrada
    (1.5, "v", ("3bb774cf-IMG_7363.mp4", 14.0, 1.0, 1.0, .5, .5), None),        # arco de balões
] + [(1.2, "l", (os.path.join(FT, a),), n) for a, n in [
    ("lideres.jpg", "Líderes e Ministros"), ("diaconato.jpg", "Diaconato"), ("musica.jpg", "Música"), ("midia.jpg", "Mídia"),
    ("celulas.jpg", "Células"), ("kids.jpg", "Kids"), ("cafe.jpg", "Cidade Café")]] + [
    (1.8, "v", ("3bb774cf-IMG_7363.mp4", 62.2, 1.0, 1.0, .5, .5), None),        # fila dos líderes com as caixas diante do telão
    (4.6, "arte", ("bd2e1336-image.jpg",), None),
    (3.0, "fim", None, None),
]
INI = np.cumsum([0] + [s[0] for s in SEG]); DUR = float(INI[-1])

# ---------------- legenda da fala ----------------
FIX = {"a@29.34": "o", "Que@32.68": "E"}
pal = []
for ini, fim, ent in VOZ:
    for w in json.load(open(PAL)):
        if ini - 0.6 <= w["a"] < fim - 0.3:
            k = f'{w["w"]}@{w["a"]}'
            w = dict(w); w["w"] = FIX.get(k, w["w"]); w["a"] = max(ent, w["a"] + ent - ini); w["b"] += ent - ini; pal.append(w)
grupos, g = [], []
for w in pal:
    g.append(w)
    if len(g) == 4 or w["w"][-1] in ".,?": grupos.append(g); g = []
if g: grupos.append(g)
def legenda(t):
    for gi, g in enumerate(grupos):
        fim = grupos[gi + 1][0]["a"] if gi + 1 < len(grupos) else g[-1]["b"] + 0.5
        if g[0]["a"] - 0.05 <= t < min(fim, g[-1]["b"] + 0.7):
            im = Image.new("RGBA", (W, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = IM(52)
            tot = sum(d.textlength(w["w"] + " ", font=f) for w in g); x = (W - tot) / 2
            atual = ([w for w in g if w["a"] <= t] or [None])[-1]
            for w in g:
                d.text((x, 40), w["w"], font=f, fill=AZUL if w is atual else BRANCO); x += d.textlength(w["w"] + " ", font=f)
            return sombra(im, r=10, op=0.85)

# ---------------- utilidades ----------------
def sm(p): p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
def colar(fr, im, x, y, a):
    if a <= 0: return
    if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(x), int(y)))
_ys = np.arange(H, dtype=np.float32)[:, None] / H
def grad(top, base, forca=0.8):
    a = np.maximum(np.clip((top - _ys) / top, 0, 1) ** 1.3 if top else 0 * _ys, np.clip((_ys - (1 - base)) / base, 0, 1) ** 1.2 if base else 0 * _ys)
    m = Image.new("RGBA", (W, H), (0, 0, 0, 255)); m.putalpha(Image.fromarray((a * forca * 255 * np.ones((1, W))).astype(np.uint8))); return m
GRAD_LEG = grad(0.18, 0.40, 0.75); GRAD_DEP = grad(0.0, 0.0)

def fundo_desfocado(im):
    s = max(W / im.width, H / im.height)
    bg = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.BILINEAR)
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(40))
    a = np.asarray(bg).astype(np.float32) * 0.28; a[..., 2] += 10; a[..., 0] -= 3
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def frames_video(arq, ini, vel, zoom, cx, cy, n):
    vf = (f"setpts=PTS/{vel}," if vel != 1 else "") + f"fps=30,scale={int(W*zoom)}:{int(H*zoom)}:force_original_aspect_ratio=increase:flags=lanczos," \
         f"crop={W}:{H}:(iw-{W})*{cx}:(ih-{H})*{cy}"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ini), "-i", F(arq), "-t", f"{n / FPS / 1 + 0.3:.2f}" if vel == 1 else f"{n / FPS * vel + 0.3:.2f}",
                          "-vf", vf, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last = None
    for i in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: last = Image.frombytes("RGB", (W, H), b)
        yield last
    p.kill()

def frames_foto916(arq, n):
    im = ImageOps.exif_transpose(Image.open(F(arq))).convert("RGB")
    s = max(W / im.width, H / im.height) * 1.08
    big = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    for i in range(n):
        z = 1.08 - 0.06 * i / max(1, n - 1); cw, ch = W * 1.08 / z, H * 1.08 / z
        x0, y0 = (big.width - cw) / 2, (big.height - ch) / 2
        yield big.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))

def frames_horizontal(arq, n, y_foto=None):
    im = ImageOps.exif_transpose(Image.open(arq)).convert("RGB")
    if im.height > im.width * 0.5625 + 2:   # 4:3 -> 16:9 (tira a parede de cima)
        hh = round(im.width * 0.5625); y0 = min(round(im.height * 0.24), im.height - hh); im = im.crop((0, y0, im.width, y0 + hh))
    bg = fundo_desfocado(im).convert("RGBA")
    ys = None
    for i in range(n):
        z = 1.0 + 0.04 * i / max(1, n - 1); w = int(W * z); h = int(w * im.height / im.width)
        ph = im.resize((w, h), Image.LANCZOS if i == 0 or i == n - 1 else Image.BILINEAR).convert("RGBA")
        yy = np.arange(h, dtype=np.float32)[:, None]; f = 50
        m = np.clip(np.minimum(yy / f, (h - 1 - yy) / f), 0, 1) ** 1.2 * np.ones((1, w)); ph.putalpha(Image.fromarray((m * 255).astype(np.uint8)))
        fr = bg.copy(); fr.alpha_composite(ph, ((W - w) // 2, (y_foto or 820) - h // 2 + 60))
        yield fr.convert("RGB")

# ---------------- textos fixos ----------------
def txt_titulo():
    t = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    espacado(d, W / 2, 40, "MOMENTO DE HONRA", IL(40), BRANCO, 16)
    d.line((W / 2 - 40, 115, W / 2 + 40, 115), fill=AZUL, width=3)
    d.text((W / 2, 250), "Culto Visão", font=SERIF_I(170), fill=AZUL, anchor="mm")
    return sombra(t, r=18, op=0.8)
TIT = txt_titulo()
def txt_abertura():   # só "Culto Visão" (sem "Momento de Honra")
    t = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.text((W / 2, 130), "Culto Visão", font=SERIF_I(170), fill=AZUL, anchor="mm")
    d.line((W / 2 - 40, 255, W / 2 + 40, 255), fill=AZUL, width=3)
    return sombra(t, r=18, op=0.8)
ABER = txt_abertura()
_dep = {}
def txt_dep(nome):
    if nome not in _dep:
        t = Image.new("RGBA", (W, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
        espacado(d, W / 2, 30, "CULTO VISÃO", IL(40), BRANCO, 16)
        d.line((W / 2 - 40, 105, W / 2 + 40, 105), fill=AZUL, width=3)
        sz = 150
        while d.textlength(nome, font=SERIF_I(sz)) > 940: sz -= 6
        d.text((W / 2, 220), nome, font=SERIF_I(sz), fill=AZUL, anchor="mm")
        _dep[nome] = sombra(t, r=16, op=0.75)
    return _dep[nome]
VERS = ["\u201cNisto é glorificado meu Pai,", "em que deis muito fruto;", "e assim vos tornareis", "meus discípulos.\u201d"]
def txt_vers():
    t = Image.new("RGBA", (W, 480), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    for k, ln in enumerate(VERS): d.text((W / 2, 60 + k * 82), ln, font=SERIF_I(58), fill=BRANCO, anchor="mm")
    espacado(d, W / 2, 400, "JOÃO 15:8", IL(30), AZUL, 9)
    return sombra(t, r=14, op=0.8)
VERS_IM = txt_vers()
LOGO = _g["logo_branca"](300)
def _assin():
    t = Image.new("RGBA", (W, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    espacado(d, W / 2, 30, "CIDADE FORTE CHURCH", IL(28), (225, 228, 236), 9)
    return sombra(t, r=8, op=0.8).crop((24, 24, 24 + W, 24 + 90))
ASSIN = _assin()
def fim_card(p):
    fr = Image.new("RGBA", (W, H), (8, 10, 16, 255))
    colar(fr, LOGO, (W - LOGO.width) // 2, 520, sm(p / 0.5))
    t = Image.new("RGBA", (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    espacado(d, W / 2, 20, "CIDADE FORTE CHURCH", IL(36), BRANCO, 12)
    d.line((W / 2 - 45, 100, W / 2 + 45, 100), fill=AZUL, width=3)
    d.text((W / 2, 190), "Quinta · 20h", font=SERIF_I(84), fill=BRANCO, anchor="mm")
    d.text((W / 2, 300), "Domingo · 19h", font=SERIF_I(84), fill=BRANCO, anchor="mm")
    espacado(d, W / 2, 400, "@CIDADEFORTECHURCH_", ISB(32), AZUL, 6)
    colar(fr, t, 0, 1000, sm((p - 0.35) / 0.5))
    return fr

# ---------------- montagem ----------------
def base_frames():
    for k, (d, tipo, par, txt) in enumerate(SEG):
        n = int(round(INI[k + 1] * FPS)) - int(round(INI[k] * FPS))
        if tipo == "v": yield from ((k, f) for f in frames_video(*par, n))
        elif tipo == "f": yield from ((k, f) for f in frames_foto916(par[0], n))
        elif tipo == "l": yield from ((k, f) for f in frames_horizontal(par[0], n))
        elif tipo == "arte": yield from ((k, f) for f in frames_horizontal(F(par[0]), n, y_foto=880 if txt == "inicio" else 640))
        else: yield from ((k, None) for _ in range(n))

TR = 0.2   # (0.12 nos flashes dos departamentos)
# transição "zoom blur": o plano que sai acelera para dentro e desfoca, o que entra chega desfocando e assentando
def zoom_blur(im, e, sentido):
    e = float(e)
    if e <= 0.01: return im
    z = 1 + 0.14 * e if sentido > 0 else 1 + 0.10 * e
    cw, ch = W / z, H / z
    im = im.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    pq = im.resize((W // 3, H // 3), Image.BILINEAR).filter(ImageFilter.GaussianBlur(7 * e)).resize((W, H), Image.BILINEAR)
    im = Image.blend(im, pq, min(1, e * 1.6))
    if e > 0.5: im = Image.blend(im, Image.new("RGB", (W, H), (255, 255, 255)), 0.10 * (e - 0.5) * 2)
    return im
def compor(t, k, base, anterior):
    d, tipo, par, txt = SEG[k]; p = t - INI[k]
    if tipo == "fim": fr = fim_card(p)
    else:
        tr = 0.12 if tipo == "l" else TR
        if k > 0 and p < tr: base = zoom_blur(base, 1 - sm(p / tr), -1)
        if k + 1 < len(SEG) and SEG[k + 1][1] != "fim" and p > d - tr: base = zoom_blur(base, sm((p - (d - tr)) / tr), 1)
        fr = base.convert("RGBA")
        if tipo in ("v", "f"): fr.alpha_composite(GRAD_LEG)
    if txt == "titulo":
        a = sm(p / 0.5) * (1 - sm((p - (d - 0.35)) / 0.35)); colar(fr, TIT, (W - TIT.width) // 2, 760 + 30 * (1 - sm(p / 0.6)), a)
    elif tipo == "l":
        a = sm(p / 0.15) * (1 - sm((p - (d - 0.1)) / 0.1)); im = txt_dep(txt); colar(fr, im, (W - im.width) // 2, 300 + 20 * (1 - sm(p / 0.5)), a)
    elif txt == "inicio":
        colar(fr, ABER, (W - ABER.width) // 2, 330 + 25 * (1 - sm(p / 0.6)), sm(p / 0.5))
    elif tipo == "arte":
        q = p - 0.5; colar(fr, VERS_IM, (W - VERS_IM.width) // 2, 1080 + 20 * (1 - sm(q / 0.6)), sm(q / 0.6))   # versículo entra quando a fala termina
    if tipo != "fim": colar(fr, ASSIN, 0, 1745, 1)   # CIDADE FORTE CHURCH em todas as imagens
    leg = legenda(t)
    if leg is not None and tipo in ("v", "f"): colar(fr, leg, (W - leg.width) // 2, 1480, 1)
    elif leg is not None and tipo == "l": colar(fr, leg, (W - leg.width) // 2, 1330, 1)
    elif leg is not None and tipo == "arte" and txt != "inicio": colar(fr, leg, (W - leg.width) // 2, 1180, 1)
    # transição suave: mistura com o último quadro do plano anterior
    if anterior is not None and p < 0.35 and tipo == "fim":
        fr = Image.blend(anterior.convert("RGBA"), fr, sm(p / 0.35))
    return fr

if __name__ == "__main__":
    out = sys.stdout.buffer; prev_set = sorted(float(x) for x in PREV.split(",")) if PREV else []
    i = 0; ult_k = -1; anterior = None; ultimo = None
    for k, b in base_frames():
        t = i / FPS
        if k != ult_k: anterior = ultimo; ult_k = k
        fr = compor(t, k, b, anterior)
        if PREV:
            for x in prev_set:
                if abs(t - x) < 0.5 / FPS: fr.convert("RGB").save(f"prev_{x}.jpg", quality=88)
        else: out.write(fr.convert("RGB").tobytes())
        ultimo = fr; i += 1
    if PREV: print("dur", DUR)
