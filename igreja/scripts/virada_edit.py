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
ROT = [   # durações em meias batidas (par = corte na batida). tr = transição de entrada no plano
    (8,  "intro", None, 0, dict(clipes=[("IMG_8414.MOV", 3.0), ("IMG_3281.MOV", 1.0), ("IMG_8375.MOV", 0.3), ("IMG_3265.MOV", 0.5)])),
    # chegada (acelerada 2x)
    (2,  "v", "IMG_3254.MOV", 7.0, dict(vel=2.0, tr="zoom", pulse=1)),
    (2,  "v", "IMG_3257.MOV", 4.8, dict(vel=2.0, tr="slide", pulse=1)),
    (6,  "tri", None, 0, dict(tr="glitch", vel=1.3, paineis=[[("IMG_3239.MOV", 3.5, 570), ("IMG_3253.MOV", 3.0, 540)],
                                                          [("IMG_3252.MOV", 1.5, 480), ("IMG_3255.MOV", 7.6, 300)],
                                                          [("IMG_3256.MOV", 4.0, 510), ("IMG_3241.MOV", 4.0, 470)]])),
    # adoração
    (4,  "v", "IMG_3265.MOV", 0.5, dict(z=1.1, tr="flash", cap="ADORAÇÃO", pulse=1)),
    (4,  "v", "IMG_8308.mov", 7.5, dict(z=1.45, cx=.62, cy=.40, tr="spin", pulse=1)),
    (4,  "v", "IMG_3279.MOV", 4.0, dict(tr="zoom", pulse=1, verso="sl16")),
    (4,  "v", "IMG_3281.MOV", 1.0, dict(z=1.15, tr="glitch", pulse=1)),
    (4,  "v", "IMG_8311.mov", 3.6, dict(z=1.25, cy=.45, tr="slide", pulse=1)),
    (4,  "v", "IMG_3273.MOV", 3.0, dict(tr="spin", pulse=1)),
    (4,  "v", "IMG_3279.MOV", 6.6, dict(tr="flash", pulse=1)),
    (2,  "v", "IMG_3301.MOV", 0.3, dict(tr="zoom", pulse=1)),
    # oração (cinema: faixas pretas)
    (6,  "f", "IMG_3246.HEIC", 0, dict(tr="iris", cap="ORAÇÃO")),
    (6,  "v", "IMG_8343.MOV", 0.3, dict(vel=.6, tr="leak")),
    (10, "tri", None, 0, dict(tr="burn", paineis=[[("IMG_3294.HEIC", 0, 210), ("IMG_3314.HEIC", 0, 430)],
                                                  [("IMG_8406.heic", 0, 460), ("IMG_3283.HEIC", 0, 350)],
                                                  [("IMG_8408.heic", 0, 470), ("IMG_8390.jpg", 0, 160)]])),
    (6,  "v", "IMG_8378.MOV", 0.4, dict(vel=.6, tr="leak")),
    # famílias
    (6,  "v", "IMG_8375.MOV", 0.2, dict(vel=.6, tr="flash")),
    (6,  "v", "IMG_3315.MOV", 0.2, dict(vel=.6, tr="leak")),
    (6,  "v", "IMG_8405.MOV", 0.3, dict(vel=.6, tr="leak", verso="js24")),
    (6,  "v", "IMG_8383.MOV", 0.1, dict(vel=.6, tr="burn")),
    (4,  "f", "IMG_3323.HEIC", 0, dict(tr="leak")),
    (10, "tri", None, 0, dict(tr="iris", paineis=[[("IMG_8399.MOV", 0.2, 250), ("IMG_3288.HEIC", 0, 0)],
                                                  [("IMG_8394.MOV", 0.0, 330), ("IMG_3324.HEIC", 0, 140)],
                                                  [("IMG_8401.MOV", 0.1, 270), ("IMG_3289.HEIC", 0, 30)]])),
    (6,  "v", "IMG_8411.MOV", 0.3, dict(vel=.6, tr="leak")),
    (10, "tri", None, 0, dict(tr="flash", paineis=[[("IMG_8396.MOV", 0.0, 230), ("IMG_3325.HEIC", 0, 110)],
                                                   [("IMG_8398.MOV", 0.0, 280), ("IMG_3327.HEIC", 0, 250)],
                                                   [("IMG_8386.MOV", 0.4, 320), ("IMG_3322.HEIC", 0, 300)]])),
    (4,  "v", "IMG_8381.MOV", 1.0, dict(vel=.6, tr="burn")),
    (10, "tri", None, 0, dict(tr="slide", paineis=[[("IMG_8393.MOV", 0.2, 220), ("IMG_3290.HEIC", 0, 0)],
                                                   [("IMG_8395.MOV", 0.3, 500), ("IMG_3291.HEIC", 0, 0)],
                                                   [("IMG_3319.MOV", 2.0, 750), ("IMG_3330.HEIC", 0, 290)]])),
    (8,  "f", "IMG_3298.HEIC", 0, dict(tr="spin")),
    (6,  "conta", "IMG_8414.MOV", 0.0, dict(tr="zoom")),   # 3-2-1, um número por batida
    (14, "feliz", "IMG_8414.MOV", 0.0, {}),                # entra em "Eu cantarei da bondade de Deus"
    (8,  "frase", "IMG_8315.heic", 0, dict(tr="burn")),    # "Tu és fiel, Jesus"
    (8,  "fim", None, 0, dict(tr="leak")),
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
    c = Image.new("RGBA", (W, 120), (0, 0, 0, 0)); dc = ImageDraw.Draw(c)
    dc.text((W / 2, 40), "Envie para quem entrou 2027 com você.", font=SERIF_I(52), fill=OURO, anchor="mm")
    colar(fr, c, 0, 1560 + 20 * (1 - eo((p - .9) / .6)), sm((p - 0.9) / 0.5))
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
def abre(arq, ini, nfr, vel=1.0, z=1.0, cx=.5, cy=.5, banda=None):
    """ffmpeg -> quadros rgb24. banda=(altura, cy) recorta uma faixa horizontal (tela dividida)"""
    vf = f"scale={int(W*z)}:{int(H*z)}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-{W})*{cx}:(ih-{H})*{cy}"
    hh = H
    if banda: hh = banda[0]; vf += f",crop={W}:{hh}:0:({H}-{hh})*{banda[1]}"
    if vel < 1: vf += f",setpts=PTS/{vel},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
    else: vf = (f"setpts=PTS/{vel}," if vel > 1 else "") + f"fps={FPS}," + vf
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ini), "-i", os.path.join(SRC, arq), "-t", f"{nfr / FPS * vel + 0.4:.2f}",
                          "-vf", vf, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    return p, hh
class Fonte:
    def __init__(self, arq, ini, nfr, **kw):
        self.p, self.h = abre(arq, ini, nfr, **kw); self.last = None
    def quadro(self):
        b = self.p.stdout.read(W * self.h * 3)
        if len(b) == W * self.h * 3: self.last = Image.frombytes("RGB", (W, self.h), b)
        return self.last
    def fechar(self): self.p.kill()
GAP = 14; PH = (H - 2 * GAP) // 3
class Leitor:
    """quadros 1080x1920 de um bloco: vídeo (câmera lenta interpolada / acelerado), foto (Ken Burns),
    intro (cortes rápidos, 1 por batida) ou tri (tela dividida em 3 faixas que entram deslizando)"""
    def __init__(self, k):
        d, tipo, arq, ini, par = ROT[k]; self.k = k; self.n = int(round(S(d) * FPS)) + 30; self.i = 0; self.last = None
        self.par = par; self.foto = None; self.src = []; self.tipo = tipo
        if tipo == "intro":
            self.seq = par["clipes"]; self.por = int(round(S(2) * FPS)); self.cur = None; return
        if tipo == "tri":
            self.paineis = [[list(it) + [None] for it in pn] for pn in par["paineis"]]; self.vel = par.get("vel", .6); return
        if arq is None: return
        if tipo == "f" or arq.lower().endswith((".heic", ".jpg")):
            im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, arq))).convert("RGB")
            s = max(W / im.width, H / im.height) * 1.12; self.foto = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS); return
        self.src = [Fonte(arq, ini, self.n, vel=par.get("vel", 1.0), z=par.get("z", 1.0), cx=par.get("cx", .5), cy=par.get("cy", .5))]
    def quadro(self):
        i = self.i; self.i += 1
        if self.foto is not None:
            q = i / max(1, self.n - 1); z = 1.12 - 0.09 * q; big = self.foto
            cw = W * 1.12 / z; ch = cw * H / W
            x0, y0 = (big.width - cw) / 2, (big.height - ch) * 0.45
            return big.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        if self.tipo == "intro":
            j = min(len(self.seq) - 1, i // self.por)
            if self.cur is None or self.cur[0] != j:
                if self.cur: self.cur[1].fechar()
                self.cur = (j, Fonte(self.seq[j][0], self.seq[j][1], self.por + 4, z=1.1))
            return self.cur[1].quadro()
        if self.tipo == "tri":
            fr = Image.new("RGB", (W, H), (6, 8, 14)); t = i / FPS; meio = (self.n - 30) / FPS / 2
            for j, pn in enumerate(self.paineis):
                ts = meio + 0.12 * j                      # troca de família, escalonada entre as faixas
                idx = 0 if t < ts else 1; q = eo((t - 0.16 * j) / 0.45) if idx == 0 else eo((t - ts) / 0.4)
                im = self._painel(pn[idx], t if idx == 0 else t - ts)
                if im is None or q <= 0: continue
                lado = (-1 if j % 2 == 0 else 1) * (1 if idx == 0 else -1); x = int(lado * W * (1 - q))
                if q < 1: im = im.filter(ImageFilter.BoxBlur(int(12 * (1 - q))))
                if idx == 1 and q < 1:                    # a família anterior sai pelo outro lado
                    old = self._painel(pn[0], t)
                    if old is not None: fr.paste(old, (x - lado * W, j * (PH + GAP)))
                fr.paste(im, (x, j * (PH + GAP)))
            return fr
        if not self.src: return None
        return self.src[0].quadro()
    def _painel(self, it, t):
        arq, ini, y0, obj = it
        if obj is None:
            if arq.lower().endswith((".heic", ".jpg")):
                im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, arq))).convert("RGB")
                im = im.resize((int(W * 1.06), int(im.height * W * 1.06 / im.width)), Image.LANCZOS); obj = ("foto", im)
            else:
                obj = ("vid", Fonte(arq, ini, self.n, vel=self.vel, banda=(PH, y0 / (H - PH))))
            it[3] = obj
        if obj[0] == "vid": return obj[1].quadro()
        im = obj[1]; z = 1.06 - 0.05 * min(1, t / 3.0)            # foto: aproxima devagar
        cw = min(im.width, W * 1.06 / z); ch = min(im.height, cw * PH / W); cw = ch * W / PH
        yc = (y0 + PH / 2) * 1.06; y = min(max(0, yc - ch / 2), im.height - ch); x = (im.width - cw) / 2
        return im.resize((W, PH), Image.BICUBIC, box=(x, y, x + cw, y + ch))
    def fechar(self):
        for f in self.src: f.fechar()
        for pn in getattr(self, "paineis", []):
            for it in pn:
                if it[3] and it[3][0] == "vid": it[3][1].fechar()
        if self.tipo == "intro" and self.cur: self.cur[1].fechar()

# ---------------- transições ----------------
_rg = np.random.default_rng(11)
_n1 = np.asarray(Image.fromarray((_rg.random((24, 14)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
_n2 = np.asarray(Image.fromarray((_rg.random((96, 54)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
RUIDO = (0.75 * _n1 + 0.25 * _n2); RUIDO = (RUIDO - RUIDO.min()) / (RUIDO.max() - RUIDO.min())
_dist = np.sqrt(((_xs - .5) * W) ** 2 + ((_ys - .5) * H) ** 2); DMAX = _dist.max()
TD = dict(zoom=0.34, spin=0.40, slide=0.30, glitch=0.22, flash=0.30, leak=0.70, burn=0.80, iris=0.55)
def _desf(im, r):
    if r < 0.5: return im
    return im.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r / 4)).resize((W, H), Image.BILINEAR)
def _rot(im, ang, z):
    im = zoom(im, z)
    return im.rotate(ang, resample=Image.BILINEAR) if abs(ang) > 0.1 else im
def _exp(im, g):              # sobre-exposição (não é branco chapado)
    a = np.asarray(im).astype(np.float32); a = 255 * (1 - np.exp(-a / 255 * (1 + 4 * g))) / (1 - math.exp(-(1 + 4 * g)))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def _luz(forca, cx=.5, cy=.45, raio=.6, cor=(255, 175, 90)):
    a = np.exp(-(((_xs - cx) / raio) ** 2 + ((_ys - cy) / (raio * 1.3)) ** 2)) * forca
    return a[..., None] * np.array(cor, np.float32)[None, None, :]
def _tela(im, luz):           # blend "screen"
    a = np.asarray(im).astype(np.float32); return Image.fromarray(np.clip(255 - (255 - a) * (255 - luz) / 255, 0, 255).astype(np.uint8))
def transicao(A, B, e, tipo):
    e = float(e)
    if tipo == "zoom":        # empurra para dentro de A e sai de dentro de B
        if e < .5: q = (e / .5) ** 2; return _exp(_desf(zoom(A, 1 + .9 * q), 26 * q), .5 * q)
        q = (1 - (e - .5) / .5) ** 2; return _exp(_desf(zoom(B, 1 + .45 * q), 22 * q), .5 * q)
    if tipo == "spin":
        if e < .5: q = (e / .5) ** 2; return _desf(_rot(A, 28 * q, 1.35 + .3 * q), 20 * q)
        q = (1 - (e - .5) / .5) ** 2; return _desf(_rot(B, -28 * q, 1.35 * q + (1 - q) + .3 * q), 20 * q) if q > 0.01 else B
    if tipo == "slide":       # empurrão vertical com borrão de movimento
        q = eo(e); off = int(q * H); fr = Image.new("RGB", (W, H))
        fr.paste(A, (0, -off)); fr.paste(B, (0, H - off))
        v = math.sin(math.pi * e)
        if v > 0.1:
            a = np.asarray(fr).astype(np.float32); acc = a.copy(); k = int(60 * v)
            for s_ in (k // 3, 2 * k // 3, k): acc += np.roll(a, s_, 0) + np.roll(a, -s_, 0)
            fr = Image.fromarray((acc / 7).astype(np.uint8))
        return fr
    if tipo == "glitch":
        im = A if e < .5 else B; v = 1 - abs(e - .5) * 2
        a = np.asarray(rgb_split(im, v * 1.2)).copy(); rg = np.random.default_rng(int(e * 1000))
        for _ in range(int(12 * v)):
            y0 = rg.integers(0, H - 40); h = rg.integers(8, 90); a[y0:y0 + h] = np.roll(a[y0:y0 + h], rg.integers(-80, 80), 1)
        return Image.fromarray(a)
    if tipo == "flash":
        g = math.exp(-((e - .5) / .2) ** 2); return _exp(A if e < .5 else B, 1.6 * g)
    if tipo == "leak":        # fusão com vazamento de luz dourada
        fr = Image.blend(A, B, sm(e)); g = math.sin(math.pi * e) ** 1.5
        return _tela(fr, _luz(0.95 * g, cx=.2 + .6 * e, cy=.35) + _luz(0.5 * g, cx=.9 - .5 * e, cy=.75, raio=.5, cor=(255, 120, 60)))
    if tipo == "burn":        # queimado de filme
        th = e * 1.25 - 0.12; m = np.clip((th - RUIDO) / 0.06, 0, 1)
        borda = np.exp(-((RUIDO - th) / 0.05) ** 2)
        a = np.asarray(A).astype(np.float32) * (1 - m[..., None]) + np.asarray(B).astype(np.float32) * m[..., None]
        a += borda[..., None] * np.array([255, 150, 60], np.float32) * 1.2
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if tipo == "iris":        # círculo que abre com anel de luz
        r = eo(e) * DMAX; m = np.clip((r - _dist) / 40, 0, 1)
        a = np.asarray(A).astype(np.float32) * (1 - m[..., None]) + np.asarray(B).astype(np.float32) * m[..., None]
        a += (np.exp(-((_dist - r) / 18) ** 2) * (1 - e))[..., None] * 255
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return B

# ---------------- versículos animados (palavra por palavra) ----------------
VERSOS = {
    "sl16": (["Na tua presença", "há plenitude", "de alegria."], {"plenitude", "alegria."}, "SALMOS 16:11", S(16)),
    "js24": (["Eu e a minha casa", "serviremos", "ao SENHOR."], {"casa", "SENHOR."}, "JOSUÉ 24:15", S(16)),
}
def _verso_pal(linhas, dest):
    f = SERIF_I(104); d0 = ImageDraw.Draw(Image.new("L", (1, 1))); pal = []
    for li, lin in enumerate(linhas):
        ws = lin.split(" "); tot = d0.textlength(lin, font=f); x = (W - tot) / 2
        for w in ws:
            im = Image.new("RGBA", (int(d0.textlength(w, font=f)) + 60, 190), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((30, 20), w, font=f, fill=AZUL if w in dest else BRANCO)
            pal.append((im, x - 30, li * 132)); x += d0.textlength(w + " ", font=f)
    return pal
VPAL = {k: _verso_pal(v[0], v[1]) for k, v in VERSOS.items()}
VREF = {k: camada_txt(lambda d, r=v[2]: espacado(d, W / 2, 20, r, IL(32), BRANCO, 12), 80) for k, v in VERSOS.items()}
VJAN = []
for k_, r_ in enumerate(ROT):
    if r_[4].get("verso"): VJAN.append((INI[k_], INI[k_] + VERSOS[r_[4]["verso"]][3], r_[4]["verso"]))
def verso(fr, t):
    for t0, t1, key in VJAN:
        if not (t0 <= t < t1): continue
        p = float(t - t0); fora = sm((p - (t1 - t0 - 0.5)) / 0.5); y0 = 640
        veu = Image.new("RGBA", (W, 620), (0, 0, 0, 0)); va = np.exp(-((np.arange(620) - 300) / 230.0) ** 2) * 150 * sm(p / 0.5) * (1 - fora)
        veu.putalpha(Image.fromarray((va[:, None] * np.ones((1, W))).astype(np.uint8))); fr.alpha_composite(veu, (0, y0 - 80))
        for j, (im, x, y) in enumerate(VPAL[key]):
            q = eo((p - 0.15 - 0.2 * j) / 0.45)
            if q <= 0: continue
            w_ = im if q >= 1 else im.filter(ImageFilter.GaussianBlur(8 * (1 - q)))
            colar(fr, sombra(w_, 10, .8), x - 30, y0 + y + 30 * (1 - q) - 30, q * (1 - fora))
        colar(fr, VREF[key], 0, y0 + 420, sm((p - 0.2 * len(VPAL[key]) - .2) / .5) * (1 - fora))
    return fr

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
def onda(p):                  # anel de choque no "Feliz 2027"
    if p > 0.9: return None
    r = eo(p / 0.9) * DMAX * 0.9; a = np.exp(-((_dist - r) / (30 + 60 * p)) ** 2) * (1 - p / 0.9) * 0.8
    return Image.fromarray(np.dstack([np.full((H, W), 255), np.full((H, W), 225), np.full((H, W), 160), a * 255]).astype(np.uint8), "RGBA")

# ---------------- composição ----------------
BEAT = 2 * BT
K_CINE0 = [k for k, r in enumerate(ROT) if r[4].get("cap") == "ORAÇÃO"][0]; K_CINE1 = seg_de("conta")
def barras(fr, t):
    t0, t1 = INI[K_CINE0], INI[K_CINE1]
    v = sm((t - t0) / 0.6) * (1 - sm((t - (t1 - 0.5)) / 0.5))
    if v <= 0: return fr
    h = int(92 * v); d = ImageDraw.Draw(fr); d.rectangle((0, 0, W, h), fill=(0, 0, 0, 255)); d.rectangle((0, H - h, W, H), fill=(0, 0, 0, 255)); return fr
def base_grad(im, lenta):
    return grade(im, quente=0.35 if lenta else 0.0)
def frames():
    leit = {}
    def L(k):
        if k not in leit: leit[k] = Leitor(k)
        return leit[k]
    nframes = int(round(DUR * FPS)); k = 0; ult = None; ult_base = None
    for fi in range(nframes):
        t = fi / FPS
        while k + 1 < len(ROT) and t >= INI[k + 1] - 1e-6:
            velho = leit.pop(k - 2, None)
            if velho: velho.fechar()
            k += 1
        d, tipo, arq, ini, par = ROT[k]; p = float(t - INI[k]); dd = float(S(d))
        tr = par.get("tr"); td = TD.get(tr, 0)
        if tipo in ("v", "f", "intro", "conta", "feliz", "frase", "tri"):
            base = L(k).quadro()
        # quadro "A" (plano anterior continuando) para a transição
        A = None
        if tr and p < td and k > 0:
            tp = ROT[k - 1][1]
            if tp in ("v", "f", "tri"):
                A = L(k - 1).quadro()
                if A is not None: A = base_grad(A, ROT[k - 1][4].get("vel", 1) < 1 or tp == "f")
            if A is None: A = ult.convert("RGB") if ult is not None else None
        if tipo in ("v", "f", "tri"):
            lenta = par.get("vel", 1) < 1 or tipo in ("f", "tri")
            if par.get("pulse"):
                bp = (t % BEAT); base = zoom(base, 1 + 0.045 * math.exp(-bp / 0.09))
            B = base_grad(base, lenta)
            if A is not None: B = transicao(A, B, p / td, tr)
            fr = B.convert("RGBA")
            if lenta: fr.alpha_composite(luz_vazando(t, 0.2))
            fr.alpha_composite(GRAD)
            cap = par.get("cap")
            if cap:
                CAPS.setdefault(cap, _cap(cap)); a = sm((p - .1) / 0.3) * (1 - sm((p - min(1.9, dd - 0.45)) / 0.35)); colar(fr, CAPS[cap], (W - CAPS[cap].width) // 2, 230 + 20 * (1 - eo(p / 0.5)), a)
            fr = verso(fr, t)
            fr = barras(fr, t)
            colar(fr, ASSIN, 0, 1745)
        elif tipo == "intro":
            j = int(p / BEAT); pj = p - j * BEAT
            b = zoom(base, 1.08 - 0.06 * pj / BEAT); a = np.asarray(grade(b)).astype(np.float32) * (0.36 + 0.5 * math.exp(-pj / 0.07))
            fr = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")
            a1 = sm((p - 0.15) / 0.5); colar(fr, sombra(T_CULTO, 12, .8), -36, 560 - 36 + 20 * (1 - eo((p - 0.15) / 0.6)), a1)
            q = eo((p - 0.45) / 0.7)
            if q > 0:
                s = 1.25 - 0.25 * q; v = T_VIRADA.resize((int(W * s), int(T_VIRADA.height * s)), Image.BICUBIC)
                if q < 1: v = v.filter(ImageFilter.GaussianBlur(10 * (1 - q)))
                gl = brilho(t, v, AZUL, 30, 0.9 * (0.6 + 0.4 * math.sin(p * 3)))
                colar(fr, gl, (W - v.width) // 2, 700 - (v.height - T_VIRADA.height) // 2, q); colar(fr, v, (W - v.width) // 2, 700 - (v.height - T_VIRADA.height) // 2, q)
            q2 = sm((p - 1.0) / 0.5)
            if q2 > 0:
                n = T_2027.copy()
                xs = np.arange(n.width)[None, :]; faixa = np.exp(-((xs - (-200 + (p - 1.2) * 1100)) / 70) ** 2)
                cor = np.asarray(n).astype(np.float32); cor[..., :3] = np.clip(cor[..., :3] + 120 * faixa[..., None], 0, 255)
                n = Image.fromarray(cor.astype(np.uint8), "RGBA"); ns = sombra(n, 12, .7)
                colar(fr, brilho(t, n, OURO, 26, .55 * q2), (W - n.width) // 2, 1040, q2); colar(fr, ns, (W - ns.width) // 2, 1040 - 36, q2)
            colar(fr, LOGO_P, (W - LOGO_P.width) // 2, 1560, sm((p - 1.6) / 0.6))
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
            colar(fr, ASSIN, 0, 1745)
        elif tipo == "feliz":
            sh = 18 * math.exp(-p / 0.25); b = zoom(base, 1.04 + 0.03 * p / dd, .5 + rng.uniform(-1, 1) * sh / W, .5 + rng.uniform(-1, 1) * sh / H)
            fr = grade(b, 0.15).convert("RGBA"); fr.alpha_composite(GRAD)
            fr.alpha_composite(brilhos(p, min(1, p / 0.6) * (1 - sm((p - dd + 0.6) / 0.6)) + 0.001))
            o = onda(p)
            if o is not None: fr.alpha_composite(o)
            q = eo(p / 0.6); s = 1.3 - 0.3 * q
            fz = T_FELIZ.resize((int(W * s), int(T_FELIZ.height * s)), Image.BICUBIC)
            colar(fr, brilho(t, fz, (255, 255, 255), 24, .6), (W - fz.width) // 2, 330 - (fz.height - T_FELIZ.height) // 2, q)
            colar(fr, fz, (W - fz.width) // 2, 330 - (fz.height - T_FELIZ.height) // 2, q)
            q2 = eo((p - 0.25) / 0.6)
            if q2 > 0:
                sc = (1.3 - .3 * q2) * (1 + 0.04 * p / dd); f2 = T_F2027.resize((int(T_F2027.width * sc), int(T_F2027.height * sc)), Image.BICUBIC)
                x2, y2 = (W - f2.width) // 2, 600 - (f2.height - T_F2027.height) // 2
                colar(fr, brilho(t, f2, OURO, 30, 0.8 * (0.7 + 0.3 * math.sin(p * 4))), x2, y2, q2)
                colar(fr, sombra(f2, 12, .6), x2 - 36, y2 - 36, q2)
            colar(fr, ASSIN, 0, 1745)
            if p < 0.25: fr = _exp(fr.convert("RGB"), 2.2 * (1 - p / 0.25)).convert("RGBA")
        elif tipo == "frase":
            a = np.asarray(grade(base)).astype(np.float32) * 0.45; a[..., 2] += 8
            fr = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")
            colar(fr, T_FRASE, (W - T_FRASE.width) // 2, 760 + 20 * (1 - eo((p - .2) / .7)), sm((p - 0.2) / 0.6))
            colar(fr, ASSIN, 0, 1745)
        else:
            fr = fim_card(p)
        if tipo in ("conta", "frase", "fim") and A is not None:
            fr = transicao(A, fr.convert("RGB"), p / td, tr).convert("RGBA")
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
