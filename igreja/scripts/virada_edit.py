"""Culto da Virada 2027 — edição "com bastante efeito" (1080x1920, 30 qps).
Roteiro: abertura animada "Culto da Virada 2027" -> ADORAÇÃO (cortes no ritmo, zoom-punch, zoom-blur, RGB split)
-> ORAÇÃO (câmera lenta com interpolação, fusões, fala do pastor) -> "estamos a poucos minutos" -> contagem 3-2-1
-> FELIZ 2027 (telão, brilhos dourados, flash + impacto) -> frase final -> cartão.
Som: "Bondade de Deus" (enviada por ela), cortes na batida, Feliz 2027 em "Eu cantarei da bondade de Deus".
uso: python3 virada_edit.py PASTA_CLIPES PAL.json INSTRUMENTAL SAIDA.mp4 [prev t1,t2]"""
import sys, os, json, subprocess, tempfile, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageChops
_m2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"); _src = open(_m2).read()
_g = {}; exec(_src[:_src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)), _g)
IL, ISB, SERIF_I, BRANCO, AZUL, sombra, espacado = _g["IL"], _g["ISB"], _g["SERIF_I"], _g["BRANCO"], _g["AZUL_LUZ"], _g["sombra"], _g["espacado"]
IM = lambda s: ImageFont.truetype(_g["INTER"] + "Inter-Medium.otf", s)
SRC, PALF, MUS, OUT = sys.argv[1:5]; PREV = sys.argv[6] if len(sys.argv) > 6 and sys.argv[5] == "prev" else None
PAL = json.load(open(PALF))
W, H, FPS = 1080, 1920, 30
BT = 0.44125                     # meia batida de "Bondade de Deus" (68 bpm -> 0,8825 s); número par = corte na batida
OURO = (242, 196, 110)
try:
    import pillow_heif; pillow_heif.register_heif_opener()
except ImportError: pass

# ---------------- roteiro ----------------
# (batidas, tipo, arquivo, início, parâmetros)
#   v: vídeo  {z: zoom, cx, cy, vel (<1 = câmera lenta), fx: punch/whip/rgb/dissolve, voz: (ini,fim) usa o áudio, cap: capítulo}
#   f: foto   tipos especiais: intro, conta, feliz, frase, fim
S = lambda b: b * BT
ROT = [   # durações em meias batidas
    (8,  "intro", "IMG_8308.mov", 2.0, {}),
    # chegada (acelerada 2x)
    (2,  "v", "IMG_3254.MOV", 7.0, dict(vel=2.0, fx="punch")),
    (2,  "v", "IMG_3257.MOV", 4.8, dict(vel=2.0, fx="whip")),
    (2,  "v", "IMG_3242.MOV", 1.5, dict(vel=2.0, fx="punch")),
    (2,  "v", "IMG_3251.MOV", 1.0, dict(vel=2.0, fx="rgb")),
    # adoração
    (4,  "v", "IMG_3265.MOV", 0.5, dict(z=1.1, fx="punch", cap="ADORAÇÃO")),
    (4,  "v", "IMG_8308.mov", 7.5, dict(z=1.45, cx=.62, cy=.40, fx="whip")),
    (4,  "v", "IMG_3279.MOV", 4.0, dict(fx="rgb")),
    (4,  "v", "IMG_3281.MOV", 1.0, dict(z=1.15, fx="punch")),
    (4,  "v", "IMG_8311.mov", 3.6, dict(z=1.25, cy=.45, fx="whip")),
    (4,  "v", "IMG_3273.MOV", 3.0, dict(fx="punch")),
    (4,  "v", "IMG_3279.MOV", 6.6, dict(fx="rgb")),
    (4,  "v", "IMG_3301.MOV", 0.3, dict(fx="punch")),
    # oração
    (6,  "f", "IMG_3246.HEIC", 0, dict(fx="dissolve", cap="ORAÇÃO")),
    (6,  "v", "IMG_8343.MOV", 0.3, dict(vel=.6, fx="dissolve")),
    (4,  "f", "IMG_3277.HEIC", 0, dict(fx="dissolve")),
    (6,  "v", "IMG_8378.MOV", 0.4, dict(vel=.6, fx="dissolve")),
    (6,  "v", "IMG_3316.MOV", 2.0, dict(vel=.6, fx="dissolve")),
    # famílias
    (6,  "v", "IMG_8375.MOV", 0.2, dict(vel=.6, fx="dissolve")),
    (6,  "v", "IMG_3315.MOV", 0.2, dict(vel=.6, fx="dissolve")),
    (6,  "v", "IMG_8405.MOV", 0.3, dict(vel=.6, fx="dissolve")),
    (6,  "v", "IMG_8383.MOV", 0.1, dict(vel=.6, fx="dissolve")),
    (4,  "f", "IMG_3323.HEIC", 0, dict(fx="dissolve")),
    (6,  "v", "IMG_8399.MOV", 0.2, dict(vel=.6, fx="dissolve")),
    (6,  "v", "IMG_8394.MOV", 0.0, dict(vel=.6, fx="dissolve")),
    (6,  "v", "IMG_8401.MOV", 0.1, dict(vel=.6, fx="dissolve")),
    (6,  "v", "IMG_8411.MOV", 0.3, dict(vel=.6, fx="dissolve")),
    (4,  "f", "IMG_3326.HEIC", 0, dict(fx="dissolve")),
    (6,  "v", "IMG_3319.MOV", 2.0, dict(vel=.6, fx="dissolve")),
    (6,  "v", "IMG_8381.MOV", 1.0, dict(vel=.6, fx="dissolve")),
    (8,  "f", "IMG_3298.HEIC", 0, dict(fx="whip")),
    (6,  "conta", "IMG_8414.MOV", 0.0, {}),          # 3-2-1, um número por batida
    (14, "feliz", "IMG_8414.MOV", 0.0, {}),          # entra em "Eu cantarei da bondade de Deus"
    (8,  "frase", "IMG_8315.heic", 0, {}),           # "Tu és fiel, Jesus"
    (8,  "fim", None, 0, {}),
]
INI = np.cumsum([0] + [S(r[0]) for r in ROT]); DUR = float(INI[-1])
def seg_de(nome): return [k for k, r in enumerate(ROT) if r[1] == nome][0]

# ---------------- utilidades ----------------
def sm(p): p = max(0.0, min(1.0, float(p))); return p * p * (3 - 2 * p)
def eo(p): p = max(0.0, min(1.0, float(p))); return 1 - (1 - p) ** 3
def colar(fr, im, x, y, a=1.0):
    if a <= 0: return
    if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(x), int(y)))
def zoom(im, z, cx=.5, cy=.5):
    if abs(z - 1) < 1e-3: return im
    cw, ch = W / z, H / z; x0 = (W - cw) * cx; y0 = (H - ch) * cy
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
def zoom_blur(im, e, sentido):
    e = float(e)
    if e <= 0.01: return im
    im = zoom(im, 1 + (0.16 if sentido > 0 else 0.10) * e)
    pq = im.resize((W // 3, H // 3), Image.BILINEAR).filter(ImageFilter.GaussianBlur(8 * e)).resize((W, H), Image.BILINEAR)
    im = Image.blend(im, pq, min(1, e * 1.6))
    if e > 0.5: im = Image.blend(im, Image.new("RGB", (W, H), (255, 255, 255)), 0.12 * (e - 0.5) * 2)
    return im
def rgb_split(im, e):
    if e <= 0.01: return im
    r, g, b = im.split(); d = int(24 * e)
    return Image.merge("RGB", (ImageChops.offset(r, d, 0), g, ImageChops.offset(b, -d, 0)))
_ys = np.arange(H, dtype=np.float32)[:, None] / H; _xs = np.arange(W, dtype=np.float32)[None, :] / W
VIN = np.clip(1 - 0.45 * (((_xs - .5) / .75) ** 2 + ((_ys - .5) / .85) ** 2), 0, 1)[..., None]
def grade(im, quente=0.0):
    a = np.asarray(im).astype(np.float32)
    a = (a - 128) * 1.07 + 128 + 4                      # contraste leve
    m = a.mean(2, keepdims=True); a = m + (a - m) * 1.06
    a[..., 2] += 6 - 10 * quente; a[..., 0] += 10 * quente
    a *= 0.82 + 0.18 * VIN
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def grad(top, base, forca):
    a = np.maximum(np.clip((top - _ys) / top, 0, 1) ** 1.3, np.clip((_ys - (1 - base)) / base, 0, 1) ** 1.2) * forca
    m = Image.new("RGBA", (W, H), (0, 0, 0, 255)); m.putalpha(Image.fromarray((a * 255 * np.ones((1, W))).astype(np.uint8))); return m
GRAD = grad(0.2, 0.34, 0.6)
def brilho(t, txt_im, cor, raio, forca):
    g = txt_im.filter(ImageFilter.GaussianBlur(raio)); c = Image.new("RGBA", txt_im.size, cor + (0,)); c.putalpha(g.split()[3].point(lambda v: min(255, int(v * forca))))
    return c
def luz_vazando(t, forca):                  # "light leak" que atravessa a tela
    x = (t * 0.23) % 1.6 - 0.3
    a = np.exp(-(((_xs - x) / 0.28) ** 2 + ((_ys - 0.3 - 0.2 * math.sin(t)) / 0.5) ** 2)) * forca
    c = np.dstack([np.full((H, W), 255), np.full((H, W), 170), np.full((H, W), 90), (a * 255 * np.ones((1, 1)))]).astype(np.uint8)
    return Image.fromarray(c, "RGBA")

# ---------------- textos ----------------
def camada_txt(desenho, h=700):
    t = Image.new("RGBA", (W, h), (0, 0, 0, 0)); desenho(ImageDraw.Draw(t)); return t
def _cap(nome):
    return sombra(camada_txt(lambda d: (espacado(d, W / 2, 30, nome, IL(38), BRANCO, 18), d.line((W / 2 - 40, 95, W / 2 + 40, 95), fill=AZUL, width=3)), 140), r=12, op=.8)
CAPS = {}
LOGO = _g["logo_branca"](300); LOGO_P = _g["logo_branca"](130)
def _assin():
    t = Image.new("RGBA", (W, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    espacado(d, W / 2, 30, "CIDADE FORTE CHURCH", IL(28), (235, 238, 244), 9)
    return sombra(t, r=8, op=0.85).crop((24, 24, 24 + W, 24 + 90))
ASSIN = _assin()
T_CULTO = camada_txt(lambda d: espacado(d, W / 2, 50, "CULTO DA", IL(58), BRANCO, 26), 140)
T_VIRADA = camada_txt(lambda d: d.text((W / 2, 150), "Virada", font=SERIF_I(250), fill=AZUL, anchor="mm"), 320)
TEXTURA_OURO = os.environ.get("OURO_TEX", os.path.join(os.path.dirname(os.path.abspath(__file__)), "textura_ouro.png"))
def ouro_txt(txt, font, sp):
    """texto recortado do tamanho certo (sem cortar) e preenchido com a textura dourada"""
    c = Image.new("L", (W, 600), 0); espacado(ImageDraw.Draw(c), W / 2, 150, txt, font, 255, sp)
    x0, y0, x1, y1 = c.getbbox(); m = 14; c = c.crop((x0 - m, y0 - m, x1 + m, y1 + m))
    tex = Image.open(TEXTURA_OURO).convert("RGB") if os.path.exists(TEXTURA_OURO) else Image.new("RGB", (10, 10), OURO)
    s = max(c.width / tex.width, c.height / tex.height) * 1.05; tex = tex.resize((int(tex.width * s) + 1, int(tex.height * s) + 1), Image.LANCZOS)
    tex = tex.crop((0, 0, c.width, c.height))
    a = np.asarray(tex).astype(np.float32); a = (a - 128) * 1.25 + 128 - 6          # um pouco mais de contraste = reflexo metálico
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA"); im.putalpha(c)
    borda = c.filter(ImageFilter.MaxFilter(3)); fio = Image.new("RGBA", c.size, (120, 80, 30, 255)); fio.putalpha(borda)
    fio.alpha_composite(im); return fio
T_2027 = ouro_txt("2027", ISB(190), 30)
NUM = {n: camada_txt(lambda d, n=n: d.text((W / 2, 400), str(n), font=SERIF_I(720), fill=BRANCO, anchor="mm"), 800) for n in (3, 2, 1)}
T_FELIZ = camada_txt(lambda d: d.text((W / 2, 140), "Feliz", font=SERIF_I(190), fill=BRANCO, anchor="mm"), 260)
T_F2027 = ouro_txt("2027", ISB(210), 26)
T_FRASE = sombra(camada_txt(lambda d: (d.text((W / 2, 90), "Que 2027 seja", font=SERIF_I(92), fill=BRANCO, anchor="mm"),
                                          d.text((W / 2, 205), "o ano da frutificação.", font=SERIF_I(92), fill=AZUL, anchor="mm"),
                                          espacado(d, W / 2, 320, "JOÃO 15:8", IL(32), BRANCO, 10)), 380), r=16, op=.85)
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

# legenda das falas
pal = []
for k, r in enumerate(ROT):
    voz = r[4].get("voz")
    if not voz: continue
    for s, e, w in PAL[r[2]]:
        if voz[0] - 0.05 <= s < voz[1]: pal.append({"w": w, "a": INI[k] + s - r[3], "b": INI[k] + e - r[3]})
grupos, g = [], []
for i, w in enumerate(pal):
    g.append(w)
    if len(g) == 3 or w["w"][-1] in ".,?" or i + 1 == len(pal) or pal[i + 1]["a"] - w["b"] > 0.6: grupos.append(g); g = []
def legenda(t):
    for gi, g in enumerate(grupos):
        prox = grupos[gi + 1][0]["a"] if gi + 1 < len(grupos) else 1e9
        if g[0]["a"] - 0.05 <= t < min(prox, g[-1]["b"] + 0.5):
            im = Image.new("RGBA", (W, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = IM(58)
            tot = sum(d.textlength(w["w"] + " ", font=f) for w in g); x = (W - tot) / 2
            atual = ([w for w in g if w["a"] <= t] or [None])[-1]
            for w in g: d.text((x, 40), w["w"], font=f, fill=AZUL if w is atual else BRANCO); x += d.textlength(w["w"] + " ", font=f)
            return sombra(im, r=10, op=0.9)

# ---------------- leitura das fontes ----------------
class Leitor:
    """lê quadros 1080x1920 de um trecho (vídeo 4K vertical, opcional câmera lenta interpolada) ou foto com Ken Burns"""
    def __init__(self, k):
        d, tipo, arq, ini, par = ROT[k]; self.k = k; self.n = int(round(S(d) * FPS)) + 18; self.i = 0; self.last = None
        self.par = par; self.foto = None; self.p = None
        if arq is None: return
        if tipo == "f" or arq.lower().endswith((".heic", ".jpg")):
            im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, arq))).convert("RGB")
            s = max(W / im.width, H / im.height) * 1.12; self.foto = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS); return
        vel = par.get("vel", 1.0); z = par.get("z", 1.0); cx, cy = par.get("cx", .5), par.get("cy", .5)
        vf = f"scale={int(W*z)}:{int(H*z)}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-{W})*{cx}:(ih-{H})*{cy}"
        if vel < 1: vf += f",setpts=PTS/{vel},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
        else: vf = (f"setpts=PTS/{vel}," if vel > 1 else "") + f"fps={FPS}," + vf
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ini), "-i", os.path.join(SRC, arq), "-t", f"{self.n / FPS * vel + 0.4:.2f}",
                                   "-vf", vf, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    def quadro(self):
        if self.foto is not None:
            q = self.i / max(1, self.n - 1); z = 1.12 - 0.09 * q; big = self.foto
            cw = W * 1.12 / z; ch = cw * H / W          # Ken Burns: afasta devagar
            x0, y0 = (big.width - cw) / 2, (big.height - ch) * 0.45
            self.i += 1; return big.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        if self.p is None: return None
        b = self.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: self.last = Image.frombytes("RGB", (W, H), b)
        self.i += 1; return self.last
    def fechar(self):
        if self.p: self.p.kill()

# ---------------- brilhos (Feliz 2027) ----------------
rng = np.random.default_rng(27)
PART = [dict(x=rng.uniform(0, W), y=rng.uniform(0, H), vy=rng.uniform(-90, -25), vx=rng.uniform(-20, 20), r=rng.uniform(2, 7),
             f=rng.uniform(1.5, 5), fase=rng.uniform(0, 6.28), cor=OURO if rng.random() < .7 else (255, 255, 255)) for _ in range(170)]
def brilhos(p, forca):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for q in PART:
        y = (q["y"] + q["vy"] * p) % H; x = q["x"] + q["vx"] * p + 12 * math.sin(p * 1.3 + q["fase"])
        a = (0.5 + 0.5 * math.sin(p * q["f"] + q["fase"])) * forca
        if a < 0.05: continue
        r = q["r"]; d.ellipse((x - r, y - r, x + r, y + r), fill=q["cor"] + (int(255 * a),))
    gl = lay.filter(ImageFilter.GaussianBlur(6)); out = Image.alpha_composite(gl, gl); out.alpha_composite(lay); return out

# ---------------- composição ----------------
def frames():
    leit = {}
    def L(k):
        if k not in leit: leit[k] = Leitor(k)
        return leit[k]
    nframes = int(round(DUR * FPS)); k = 0; ult = None
    for fi in range(nframes):
        t = fi / FPS
        while k + 1 < len(ROT) and t >= INI[k + 1] - 1e-6:
            velho = leit.pop(k - 2, None)
            if velho: velho.fechar()
            k += 1
        d, tipo, arq, ini, par = ROT[k]; p = t - INI[k]; dd = S(d)
        fx = par.get("fx")
        if tipo in ("v", "f", "intro", "conta", "feliz", "frase"):
            base = L(k).quadro()
        if tipo in ("v", "f"):
            if fx == "punch" and p < 0.35: base = zoom(base, 1 + 0.14 * (1 - eo(p / 0.35)))
            if fx == "rgb" and p < 0.2: base = rgb_split(base, 1 - p / 0.2)
            if fx == "whip" and p < 0.18: base = zoom_blur(base, 1 - sm(p / 0.18), -1)
            nxt = ROT[k + 1][4].get("fx") if k + 1 < len(ROT) else None
            if nxt == "whip" and p > dd - 0.18: base = zoom_blur(base, sm((p - (dd - 0.18)) / 0.18), 1)
            lenta = par.get("vel", 1) < 1 or fx == "dissolve"
            fr = grade(base, quente=0.35 if lenta else 0.0).convert("RGBA")
            if fx == "dissolve" and p < 0.45 and ult is not None:   # fusão: o plano anterior continua por baixo
                prev = L(k - 1).quadro() if ROT[k - 1][1] in ("v", "f") else None
                if prev is not None:
                    pr = grade(prev, 0.35).convert("RGBA"); fr = Image.blend(pr, fr, sm(p / 0.45))
            if lenta: fr.alpha_composite(luz_vazando(t, 0.22))
            fr.alpha_composite(GRAD)
            cap = par.get("cap")
            if cap:
                CAPS.setdefault(cap, _cap(cap)); a = sm(p / 0.3) * (1 - sm((p - min(1.9, dd - 0.45)) / 0.35)); colar(fr, CAPS[cap], (W - CAPS[cap].width) // 2, 230 + 20 * (1 - eo(p / 0.5)), a)
            leg = legenda(t)
            if leg is not None: colar(fr, leg, (W - leg.width) // 2, 1440)
            colar(fr, ASSIN, 0, 1760)
            if fx == "punch" and p < 0.08: fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.5 * (1 - p / 0.08))
        elif tipo == "intro":
            b = zoom(base, 1.15 - 0.08 * p / dd); a = np.asarray(grade(b)).astype(np.float32) * (0.3 + 0.12 * sm(p / 1.5))
            fr = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")
            # CULTO DA: letras entram com espaçamento
            a1 = sm((p - 0.15) / 0.5); colar(fr, sombra(T_CULTO, 12, .8), -36, 560 - 36 + 20 * (1 - eo((p - 0.15) / 0.6)), a1)
            # Virada: escala + desfoque -> nítido, brilho azul
            q = eo((p - 0.45) / 0.7)
            if q > 0:
                s = 1.25 - 0.25 * q; v = T_VIRADA.resize((int(W * s), int(T_VIRADA.height * s)), Image.BICUBIC)
                if q < 1: v = v.filter(ImageFilter.GaussianBlur(10 * (1 - q)))
                gl = brilho(t, v, AZUL, 30, 0.9 * (0.6 + 0.4 * math.sin(p * 3)))
                colar(fr, gl, (W - v.width) // 2, 700 - (v.height - T_VIRADA.height) // 2, q); colar(fr, v, (W - v.width) // 2, 700 - (v.height - T_VIRADA.height) // 2, q)
            # 2027 com faixa de luz passando
            q2 = sm((p - 1.0) / 0.5)
            if q2 > 0:
                n = T_2027.copy(); al = np.asarray(n.split()[3]).astype(np.float32)
                xs = np.arange(n.width)[None, :]; faixa = np.exp(-((xs - (-200 + (p - 1.2) * 1100)) / 70) ** 2)   # brilho passando
                cor = np.asarray(n).astype(np.float32); cor[..., :3] = np.clip(cor[..., :3] + 120 * faixa[..., None], 0, 255)
                n = Image.fromarray(cor.astype(np.uint8), "RGBA"); ns = sombra(n, 12, .7)
                colar(fr, brilho(t, n, OURO, 26, .55 * q2), (W - n.width) // 2, 1040, q2); colar(fr, ns, (W - ns.width) // 2, 1040 - 36, q2)
            colar(fr, LOGO_P, (W - LOGO_P.width) // 2, 1560, sm((p - 1.6) / 0.6))
            if p > dd - 0.25: fr = zoom_blur(fr.convert("RGB"), sm((p - (dd - 0.25)) / 0.25), 1).convert("RGBA")
            if p < 0.1: fr = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), fr, p / 0.1)
        elif tipo == "conta":
            b = base.filter(ImageFilter.GaussianBlur(14)); a = np.asarray(b).astype(np.float32) * 0.32; a[..., 2] += 12
            fr = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")
            idx = min(2, int(p / S(2))); n = 3 - idx; q = (p - idx * S(2)) / S(2)
            s = 1.45 - 0.45 * eo(q / 0.35); im = NUM[n].resize((int(W * s), int(NUM[n].height * s)), Image.BICUBIC)
            sh = 14 * (1 - eo(q / 0.3)); dx, dy = rng.uniform(-sh, sh), rng.uniform(-sh, sh)
            gl = brilho(t, im, AZUL, 40, 1.0); x0 = (W - im.width) // 2 + dx; y0 = 560 - (im.height - NUM[n].height) // 2 + dy
            colar(fr, gl, x0, y0, 1 - 0.3 * q); colar(fr, im, x0, y0, 1 - 0.25 * max(0, q - 0.7) / 0.3)
            if q < 0.07: fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.35 * (1 - q / 0.07))
            colar(fr, ASSIN, 0, 1760)
        elif tipo == "feliz":
            fr = grade(base, 0.15).convert("RGBA"); fr.alpha_composite(GRAD)
            fr.alpha_composite(brilhos(p, min(1, p / 0.6) * (1 - sm((p - dd + 0.6) / 0.6)) + 0.001))
            q = eo(p / 0.6); s = 1.3 - 0.3 * q
            fz = T_FELIZ.resize((int(W * s), int(T_FELIZ.height * s)), Image.BICUBIC)
            colar(fr, brilho(t, fz, (255, 255, 255), 24, .6), (W - fz.width) // 2, 330 - (fz.height - T_FELIZ.height) // 2, q)
            colar(fr, fz, (W - fz.width) // 2, 330 - (fz.height - T_FELIZ.height) // 2, q)
            q2 = eo((p - 0.25) / 0.6)
            if q2 > 0:
                sc = 1.3 - .3 * q2; f2 = T_F2027.resize((int(T_F2027.width * sc), int(T_F2027.height * sc)), Image.BICUBIC)
                x2, y2 = (W - f2.width) // 2, 600 - (f2.height - T_F2027.height) // 2
                colar(fr, brilho(t, f2, OURO, 30, 0.8 * (0.7 + 0.3 * math.sin(p * 4))), x2, y2, q2)
                colar(fr, sombra(f2, 12, .6), x2 - 36, y2 - 36, q2)
            colar(fr, ASSIN, 0, 1760)
            if p < 0.25: fr = Image.blend(fr, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.9 * (1 - p / 0.25))
        elif tipo == "frase":
            a = np.asarray(grade(base)).astype(np.float32) * 0.45; a[..., 2] += 8
            fr = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")
            colar(fr, T_FRASE, (W - T_FRASE.width) // 2, 760 + 20 * (1 - eo((p - .2) / .7)), sm((p - 0.2) / 0.6))
            colar(fr, ASSIN, 0, 1760)
            if p < 0.4 and ult is not None: fr = Image.blend(ult, fr, sm(p / 0.4))
        else:
            fr = fim_card(p)
            if p < 0.4 and ult is not None: fr = Image.blend(ult, fr, sm(p / 0.4))
        ult = fr
        yield t, fr
    for l in leit.values(): l.fechar()

# ---------------- som ----------------
SR = 48000
def sintetiza(T):
    n = int(DUR * SR); sfx = np.zeros(n, np.float32); rg = np.random.default_rng(5)
    def add(t0, x):
        i = int(t0 * SR); x = x[: max(0, n - i)]; sfx[i:i + len(x)] += x
    def whoosh(d=0.4):
        m = int(d * SR); x = rg.normal(0, 1, m).astype(np.float32); env = np.sin(np.linspace(0, np.pi, m)) ** 2
        X = np.fft.rfft(x); f = np.fft.rfftfreq(m, 1 / SR); X *= np.exp(-((np.log(f + 1) - np.log(1800)) / 0.9) ** 2); return np.fft.irfft(X, m).astype(np.float32) * env * 0.5
    def impacto(forte=1.0):
        m = int(1.4 * SR); tt = np.arange(m) / SR; f = 38 + 60 * np.exp(-tt * 18)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 3.2) + rg.normal(0, 1, m) * np.exp(-tt * 40) * 0.25
        return (x * 0.9 * forte).astype(np.float32)
    def subida(d):
        m = int(d * SR); tt = np.arange(m) / SR; x = rg.normal(0, 1, m).astype(np.float32)
        X = np.fft.rfft(x); f = np.fft.rfftfreq(m, 1 / SR); X *= (f > 300) * (f < 9000); x = np.fft.irfft(X, m).astype(np.float32)
        return x * (tt / d) ** 2.2 * 0.22
    ki = seg_de("intro"); add(INI[ki] + 0.45, impacto(0.8)); add(INI[ki + 1] - 0.25, whoosh(0.35)); add(INI[ki + 1], impacto(0.6))
    for k, r in enumerate(ROT):
        fx = r[4].get("fx")
        if fx in ("whip", "rgb") and k > 0: add(INI[k] - 0.2, whoosh(0.4))
    kc = seg_de("conta"); add(INI[kc] - 1.6, subida(1.6 + S(6)))
    for j in range(3): add(INI[kc] + j * S(2), impacto(0.7))
    kf = seg_de("feliz"); add(INI[kf], impacto(1.2))
    return sfx
# mapa da música "Bondade de Deus" (vídeo TikTok; vinheta depois de 59,3 s — nunca usar)
#   grade: batida 0,8825 s com fase 0,33; ciclo do refrão 28,24 s (32 batidas)
#   trechos (origem -> vídeo): 7,39-40,925 | volta um ciclo: 12,685-58,20 | 29,96 em diante com fade no cartão
MUS_TRECHOS = [(7.39, 40.925), (12.685, 58.20), (29.96, 36.0)]
def audio(T):
    import wave
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", MUS, "-vn", "-ar", str(SR), "-ac", "2",
                    "-af", "highpass=f=30,loudnorm=I=-14:TP=-1.5:LRA=11", "-f", "s16le", f"{T}/m.raw"], check=True)
    m = np.fromfile(f"{T}/m.raw", np.int16).reshape(-1, 2).astype(np.float32)
    n = int(DUR * SR); out = np.zeros((n, 2), np.float32); pos = 0; xf = int(0.08 * SR)
    for a, b in MUS_TRECHOS:
        seg = m[int(a * SR) - xf // 2: int(b * SR) + xf // 2].copy(); L = min(len(seg), n - pos + xf // 2)
        seg = seg[:L]; r = np.linspace(0, 1, xf)[:, None]
        if pos > 0: seg[:xf] *= r
        seg[-xf:] *= r[::-1]
        i0 = max(0, pos - xf // 2); out[i0:i0 + len(seg)] += seg[: n - i0]
        pos = i0 + len(seg) - xf // 2
        if pos >= n: break
    f0 = int((DUR - 3.2) * SR); out[f0:] *= np.linspace(1, 0, n - f0)[:, None] ** 1.5
    out[: int(0.25 * SR)] *= np.linspace(0, 1, int(0.25 * SR))[:, None]
    w = wave.open(f"{T}/audio.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(np.clip(out, -32767, 32767).astype(np.int16).tobytes()); w.close()

if __name__ == "__main__":
    print(f"duração {DUR:.1f}s, {len(ROT)} blocos")
    if PREV:
        alvo = [float(x) for x in PREV.split(",")]
        for t, fr in frames():
            for x in alvo:
                if abs(t - x) < 0.5 / FPS: fr.convert("RGB").save(f"prev_{x}.jpg", quality=88)
            if t > max(alvo): break
        sys.exit()
    T = tempfile.mkdtemp(); audio(T)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", f"{T}/audio.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for t, fr in frames(): enc.stdin.write(fr.convert("RGB").tobytes())
    enc.stdin.close(); enc.wait(); print("ok", DUR)
