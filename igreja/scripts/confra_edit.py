"""Confraternização de Ano Novo 2027 — "Família Cidade Forte · Como é bom estarmos juntos" (Reels 1080x1920, 30 qps).
Duas versões:
  B = "recap": cortes no ritmo (120 bpm), zoom-punch, whip, flash, tremida; falas originais nos momentos engraçados.
  A = "polaroid": mesmos momentos, mas cada bloco termina num clique de câmera -> o quadro congela e vira uma polaroid
      com palavra escrita à mão; no fim as polaroids caem num mural de folhas e entra Salmos 133:1.
Som: trilha (wav, 120 bpm) + falas originais (música abaixa nelas) + efeitos (clique, whoosh, pop).
uso: python3 confra_edit.py A|B PASTA_VIDEOS TRILHA.wav SAIDA.mp4 [prev t1,t2,...]"""
import sys, os, subprocess, tempfile, math, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
_m2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"); _src = open(_m2).read()
_g = {}; exec(_src[:_src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)), _g)
IL, ISB, SERIF_I, BRANCO, AZUL, sombra, espacado = _g["IL"], _g["ISB"], _g["SERIF_I"], _g["BRANCO"], _g["AZUL_LUZ"], _g["sombra"], _g["espacado"]
CAVEAT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fontes_extra", "Caveat.ttf")
def MAO(s):
    f = ImageFont.truetype(CAVEAT, s)
    try: f.set_variation_by_name("Bold")
    except Exception: pass
    return f
MODO, SRC, MUS, OUT = sys.argv[1:5]; PREV = sys.argv[6] if len(sys.argv) > 6 and sys.argv[5] == "prev" else None
W, H, FPS = 1080, 1920, 30
BPM = float(os.environ.get("BPM", 128)); B = 60 / BPM   # 1 batida (padrão 128 bpm da trilha provisória)

# ---------------- roteiro (durações em batidas) ----------------
# v: vídeo {vel, z, cx, cy, tr: punch/whip/flash/shake/none, voz: (ini, fim) na fonte -> fala original}
# titulo: vídeo com o título por cima | snap: polaroid do último quadro {leg} | mural | fim
def v(b, arq, ini, **o): return (b, "v", arq, ini, o)
ABRE = [v(5, "IMG_8560.mov", 0.6, voz=(0.6, 2.95), tr="none"),
        v(3, "IMG_8569.mov", 4.3, voz=(4.3, 5.85), tr="punch")]
TIT = [(8, "titulo", "IMG_8426.MOV", 0.0, dict(tr="flash"))]
CHEGADA = [v(2, "IMG_8417.MOV", 0.5, vel=1.5, tr="whip"), v(2, "IMG_8424.MOV", 1.8, vel=1.5, tr="whip"),
           v(2, "IMG_8428.MOV", 1.0, vel=1.5, tr="whip"), v(2, "IMG_8418.MOV", 2.5, vel=1.5, tr="whip")]
DECO = [v(1, "IMG_8422.MOV", 0.0, tr="punch"), v(1, "IMG_8420.MOV", 0.8, tr="punch"), v(1, "IMG_8421.MOV", 0.2, tr="punch"),
        v(1, "IMG_8423.MOV", 0.5, tr="punch"), v(3, "IMG_8447.MOV", 0.5, vel=1.5, tr="flash")]
COMIDA = [v(1, "IMG_8544.mov", 0.0, tr="punch"), v(1, "IMG_8544.mov", 2.0, tr="punch"), v(1, "IMG_8552.mov", 0.3, tr="punch"),
          v(1, "IMG_8545.mov", 1.6, tr="punch"), v(1, "IMG_8544.mov", 6.0, tr="punch"), v(1, "IMG_8552.mov", 4.5, tr="punch"),
          v(3, "IMG_8551.mov", 0.5, tr="whip")]
SALAO = [v(3, "IMG_8554.mov", 0.0, tr="whip"), v(3, "IMG_8566.mov", 10.5, tr="whip")]
LEILAO = [v(6, "IMG_8588.mov", 6.0, voz=(6.15, 10.7), tr="flash"), v(5, "IMG_8582.mov", 1.0, tr="punch")]
REACAO = [v(4, "IMG_8555.mov", 12.9, voz=(12.9, 14.9), tr="whip"), v(3, "IMG_8576.mov", 14.2, tr="whip"),
          v(3, "IMG_8564.mov", 24.0, tr="whip"), v(3, "IMG_8579.mov", 14.0, tr="whip"), v(3, "IMG_8577.mov", 13.0, tr="whip")]
DANCA = [v(5, "IMG_8567.mov", 0.5, tr="flash"), v(4, "IMG_8589.mov", 1.0, tr="whip"), v(4, "IMG_8565.mov", 35.0, tr="whip")]
FINAL = [v(5, "IMG_8565.mov", 57.0, tr="whip")]
FIM = [(12, "fim", None, 0, {})]
def snap(leg, ref=None, b=5): return [(b, "snap", None, 0, dict(leg=leg, ref=ref))]
if MODO == "B":
    ROT = (ABRE + TIT + CHEGADA + DECO + COMIDA + SALAO + LEILAO + REACAO + [v(3, "IMG_8560.mov", 3.2, tr="whip")] + DANCA + FINAL
           + [v(4, "IMG_8566.mov", 29.0, tr="punch")] + FIM)
else:                                     # ordem da noite: balões/título -> chegada -> entrada -> comida -> salão -> brincadeiras
    TIT_A = [(8, "titulo", "IMG_8426.MOV", 0.0, dict(tr="none"))]
    CHEGADA = [v(2, "IMG_8417.MOV", 0.5, vel=1.5, tr="slide"), v(2, "IMG_8424.MOV", 1.8, vel=1.5, tr="slide"),
               v(2, "IMG_8428.MOV", 1.0, vel=1.5, tr="slide"), v(2, "IMG_8418.MOV", 2.5, vel=1.5, tr="slide")]
    ENTRADA = [v(2, "IMG_8420.MOV", 0.0, tr="zoom"), v(1, "IMG_8421.MOV", 0.2, tr="punch"), v(1, "IMG_8422.MOV", 0.0, tr="punch"),
               v(1, "IMG_8423.MOV", 0.5, tr="punch"), v(3, "IMG_8447.MOV", 0.5, vel=1.5, tr="spin")]
    COMIDA = [v(2, "IMG_8544.mov", 0.0, tr="zoom"), v(1, "IMG_8544.mov", 2.0, tr="punch"),
              v(1, "IMG_8545.mov", 1.6, tr="punch"), v(1, "IMG_8544.mov", 6.0, tr="punch"), v(1, "IMG_8552.mov", 4.5, tr="punch"),
              v(3, "IMG_8551.mov", 0.5, tr="slide")]
    SALAO = [v(3, "IMG_8554.mov", 0.0, tr="zoom"), v(3, "IMG_8566.mov", 10.5, tr="leak")]
    ABRE = [v(5, "IMG_8560.mov", 0.6, voz=(0.6, 2.95), tr="zoom"), v(3, "IMG_8569.mov", 4.3, voz=(4.3, 5.85), tr="punch")]
    LEILAO = [v(6, "IMG_8588.mov", 6.0, voz=(6.15, 10.7), tr="zoom"), v(5, "IMG_8582.mov", 1.0, tr="spin")]
    REACAO = [v(4, "IMG_8555.mov", 12.9, voz=(12.9, 14.9), tr="zoom"), v(3, "IMG_8576.mov", 14.2, tr="slide"),
              v(3, "IMG_8564.mov", 24.0, tr="spin"), v(3, "IMG_8579.mov", 14.0, tr="slide")]
    DANCA = [v(5, "IMG_8567.mov", 0.5, tr="leak"), v(4, "IMG_8589.mov", 1.0, tr="spin")]
    FINAL = [v(5, "IMG_8565.mov", 57.0, tr="zoom")]
    COMIDA_A = COMIDA
    ROT = (TIT_A + CHEGADA + snap("Feliz 2027!") + ENTRADA + snap("Eis que faço coisa nova", "Isaías 43:19")
           + COMIDA_A + snap("Coroas o ano da tua bondade", "Salmos 65:11")
           + SALAO + snap("O SENHOR te abençoe e te guarde", "Números 6:24")
           + ABRE + snap("Regozijemo-nos e alegremo-nos nele", "Salmos 118:24")
           + LEILAO + snap("Faço votos por tua prosperidade", "3 João 1:2")
           + REACAO[:4] + DANCA[:2] + FINAL + snap("As coisas antigas já passaram; eis que se fizeram novas", "2 Coríntios 5:17")
           + [(8, "mural", None, 0, {})] + FIM)
S = lambda b: b * B
INI = np.cumsum([0] + [S(r[0]) for r in ROT]); DUR = float(INI[-1])

# ---------------- utilidades ----------------
def sm(p): p = max(0.0, min(1.0, float(p))); return p * p * (3 - 2 * p)
def eo(p): p = max(0.0, min(1.0, float(p))); return 1 - (1 - p) ** 3
def ei(p): p = max(0.0, min(1.0, float(p))); return p ** 3
def zoom(im, z, dx=0, dy=0):
    if abs(z - 1) < 1e-3 and dx == 0 and dy == 0: return im
    w, h = W / z, H / z; x0 = (W - w) / 2 - dx / z; y0 = (H - h) / 2 - dy / z
    return im.transform((W, H), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BILINEAR)
def borrao_h(im, forca):                     # motion blur horizontal
    if forca < 1: return im
    a = np.asarray(im).astype(np.float32); k = int(forca); acc = np.zeros_like(a)
    for s in range(-k, k + 1, max(1, k // 6)): acc += np.roll(a, s, axis=1)
    return Image.fromarray((acc / len(range(-k, k + 1, max(1, k // 6)))).astype(np.uint8))
def expo(im, g):
    if g <= 0.01: return im
    a = np.asarray(im).astype(np.float32); a = 255 - (255 - a) * (1 - g); return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def escurece(im, k): return Image.fromarray((np.asarray(im).astype(np.float32) * k).astype(np.uint8))
def camada_txt(desenho, h=700):
    im = Image.new("RGBA", (W, h), (0, 0, 0, 0)); desenho(ImageDraw.Draw(im)); return im
def colar(fr, im, x, y, a=1.0):
    if a <= 0.01: return
    if a < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda q: int(q * a)))
    fr.alpha_composite(im, (int(x), int(y)))
_ys = np.linspace(0, 1, H)[:, None, None]
GRAD_TIT = (np.clip((_ys - 0.30) / 0.25, 0, 1) * np.clip((0.80 - _ys) / 0.15, 0, 1) * 0.55 + np.clip((_ys - 0.75) / 0.25, 0, 1) * 0.35)
def grad(im, G):
    return Image.fromarray((np.asarray(im).astype(np.float32) * (1 - G)).astype(np.uint8))

# ---------------- textos ----------------
LOGO = _g["logo_branca"](260)
T_FAM = sombra(camada_txt(lambda d: d.text((W / 2, 150), "Família", font=SERIF_I(230), fill=BRANCO, anchor="mm"), 320), r=18, op=0.7)
T_CF = sombra(camada_txt(lambda d: espacado(d, W / 2, 30, "CIDADE FORTE", IL(66), BRANCO, 30), 110), r=12, op=0.7)
T_SUB = sombra(camada_txt(lambda d: d.text((W / 2, 60), "Como é bom estarmos juntos", font=SERIF_I(70), fill=AZUL, anchor="mm"), 130), r=12, op=0.8)
def titulo(fr, tl):
    fr = grad(fr, GRAD_TIT * sm(tl / 0.4)).convert("RGBA")
    p1 = eo((tl - 0.15) / 0.5); colar(fr, T_FAM, 0, 640 + 60 * (1 - p1), p1)
    p2 = eo((tl - 0.55) / 0.5); colar(fr, T_CF, 0, 940 + 30 * (1 - p2), p2)
    ln = eo((tl - 0.8) / 0.5); d = ImageDraw.Draw(fr); cx = W / 2
    if ln > 0: d.line((cx - 140 * ln, 1112, cx + 140 * ln, 1112), fill=AZUL + (255,), width=3)
    p3 = eo((tl - 1.0) / 0.6); colar(fr, T_SUB, 0, 1130 + 30 * (1 - p3), p3)
    return fr
VERSO = ["Oh! Como é bom", "e agradável viverem", "unidos os irmãos!"]
T_VL = [sombra(camada_txt(lambda d, s=s: d.text((W / 2, 70), s, font=SERIF_I(86), fill=BRANCO, anchor="mm"), 140), r=12, op=0.8) for s in VERSO]
T_REF = camada_txt(lambda d: espacado(d, W / 2, 20, "SALMOS 133:1", IL(34), AZUL, 14), 80)
T_ASS = camada_txt(lambda d: espacado(d, W / 2, 20, "CIDADE FORTE CHURCH", IL(36), BRANCO, 14), 80)
T_CTA = sombra(camada_txt(lambda d: d.text((W / 2, 50), "Marque quem estava com você", font=SERIF_I(58), fill=BRANCO, anchor="mm"), 110), r=10, op=0.8)
def fim_card(bg, tl):
    fr = bg.convert("RGBA")
    for i, im in enumerate(T_VL):
        p = eo((tl - 0.3 - 0.45 * i) / 0.6); colar(fr, im, 0, 560 + i * 118 + 40 * (1 - p), p)
    p = eo((tl - 1.8) / 0.6); colar(fr, T_REF, 0, 955, p)
    p = eo((tl - 2.4) / 0.6); colar(fr, T_CTA, 0, 1080 + 20 * (1 - p), p)
    p = eo((tl - 3.0) / 0.7)
    colar(fr, LOGO, (W - LOGO.width) / 2, 1330 + 30 * (1 - p), p)
    colar(fr, T_ASS, 0, 1330 + LOGO.height + 30, p)
    return fr

# ---------------- polaroid ----------------
PW, PH_, BORDA, BASE = 640, 720, 40, 300
def _quebra(txt, f, larg):
    linhas, l = [], ""
    for w in txt.split():
        if f.getlength((l + " " + w).strip()) <= larg: l = (l + " " + w).strip()
        else: linhas.append(l); l = w
    return linhas + [l]
def polaroid(quadro, leg, ref=None):
    q = quadro.convert("RGB"); h = int(W * PH_ / PW); y0 = int((H - h) * 0.42)
    foto = q.crop((0, y0, W, y0 + h)).resize((PW, PH_), Image.LANCZOS)
    card = Image.new("RGBA", (PW + 2 * BORDA, PH_ + BORDA + BASE), (250, 248, 243, 255)); card.paste(foto, (BORDA, BORDA))
    d = ImageDraw.Draw(card); cx = card.width / 2; top = PH_ + BORDA
    for tam in ((104,) if ref is None else (80, 72, 64, 56)):
        f = MAO(tam); ls = _quebra(leg, f, PW - 30)
        if len(ls) <= 2: break
    fr_ = MAO(46); lh = tam * 1.0; hb = len(ls) * lh + (58 if ref else 0); y = top + (BASE - hb) / 2 + lh / 2 - 6
    for l in ls: d.text((cx, y), l, font=f, fill=(40, 40, 58), anchor="mm"); y += lh
    if ref: d.text((cx, y + 6), ref, font=fr_, fill=(70, 105, 190), anchor="mm")
    m = 60; sh = Image.new("RGBA", (card.width + 2 * m, card.height + 2 * m), (0, 0, 0, 0))
    a = Image.new("L", sh.size, 0); a.paste(200, (m + 8, m + 14, m + 8 + card.width, m + 14 + card.height)); a = a.filter(ImageFilter.GaussianBlur(22))
    sh.putalpha(a); sh.alpha_composite(card, (m, m)); return sh
def por_card(fr, card, cx, cy, esc, ang):
    c = card.resize((max(1, int(card.width * esc)), max(1, int(card.height * esc))), Image.BILINEAR).rotate(ang, Image.BICUBIC, expand=True)
    fr.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2)))
CARDS = []
rng = np.random.default_rng(11)
MURAL_POS = [(300, 430, -7), (790, 470, 6), (250, 880, 5), (820, 930, -5), (330, 1350, -4), (800, 1390, 7), (540, 700, 2), (540, 1150, -3)]


# ---------------- transições (A = plano anterior continuando, B = novo plano) ----------------
TD = dict(zoom=0.34, slide=0.30, spin=0.40, leak=0.60)
def zoom_blur(im, z, forca):
    if forca < 0.02: return zoom(im, z)
    acc = None; n = 5
    for j in range(n):
        q = np.asarray(zoom(im, z * (1 + forca * 0.18 * j / (n - 1)))).astype(np.float32); acc = q if acc is None else acc + q
    return Image.fromarray((acc / n).astype(np.uint8))
def borrao_v(im, forca):
    if forca < 1: return im
    a = np.asarray(im).astype(np.float32); k = int(forca); st = max(1, k // 6); rr = range(-k, k + 1, st); acc = np.zeros_like(a)
    for s_ in rr: acc += np.roll(a, s_, axis=0)
    return Image.fromarray((acc / len(rr)).astype(np.uint8))
def girar(im, ang, z):
    return zoom(im, z).rotate(ang, Image.BICUBIC, expand=False)
_xx = np.linspace(0, 1, W)[None, :, None]; _yy = np.linspace(0, 1, H)[:, None, None]
def vazamento(forca, fase):
    cx = 0.2 + 0.6 * fase; g = np.exp(-(((_xx - cx) / 0.35) ** 2 + ((_yy - 0.35) / 0.5) ** 2)) * forca
    return np.concatenate([g * 255, g * 170, g * 90], 2)
def transicao(A, Bq, e, tipo):
    if tipo == "zoom":
        if e < 0.5: p = ei(e / 0.5); return zoom_blur(A, 1 + 0.9 * p, p)
        p = 1 - eo((e - 0.5) / 0.5); return zoom_blur(Bq, 1 + 0.9 * p, p)
    if tipo == "slide":
        p = sm(e); off = H * p; bl = 90 * math.sin(math.pi * e)
        fr = Image.new("RGB", (W, H)); fr.paste(A, (0, int(-off))); fr.paste(Bq, (0, int(H - off))); return borrao_v(fr, bl)
    if tipo == "spin":
        if e < 0.5: p = ei(e / 0.5); im = girar(A, 25 * p, 1.02 + 0.8 * p)
        else: p = 1 - eo((e - 0.5) / 0.5); im = girar(Bq, -25 * p, 1.02 + 0.8 * p)
        return zoom_blur(im, 1.0, 0.8 * math.sin(math.pi * e))
    if tipo == "leak":
        p = sm(e); a = np.asarray(A).astype(np.float32) * (1 - p) + np.asarray(Bq).astype(np.float32) * p
        l = vazamento(1.1 * math.sin(math.pi * e), e); a = 255 - (255 - a) * (255 - l) / 255; return Image.fromarray(a.clip(0, 255).astype(np.uint8))
    return Bq

# ---------------- leitura ----------------
class Fonte:
    def __init__(self, arq, ini, nfr, vel=1.0, z=1.0, cx=.5, cy=.5):
        vf = (f"setpts=PTS/{vel}," if vel != 1 else "") + f"fps={FPS},scale={int(W*z)}:{int(H*z)}:force_original_aspect_ratio=increase:flags=bicubic," \
             f"crop={W}:{H}:(iw-{W})*{cx}:(ih-{H})*{cy}"
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ini), "-i", os.path.join(SRC, arq), "-t", f"{nfr / FPS * vel + 0.5:.2f}",
                                   "-vf", vf, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.last = None
    def quadro(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: self.last = Image.frombytes("RGB", (W, H), b)
        return self.last
    def fechar(self): self.p.kill(); self.p.wait()
def quadro_de(arq, t):
    f = Fonte(arq, t, 1); q = f.quadro(); f.fechar(); return q

# ---------------- quadros ----------------
def frames():
    ultimo = None; ncard = 0; ant = None
    fundo_mural = escurece(quadro_de("IMG_8569.mov", 0.2).crop((200, 0, 880, 1209)).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(4)), 0.7)
    for k, (b, tipo, arq, ini, o) in enumerate(ROT):
        nfr = int(round(INI[k + 1] * FPS)) - int(round(INI[k] * FPS)); t0 = INI[k]
        prox = ROT[k + 1] if k + 1 < len(ROT) else None
        sai_whip = prox is not None and prox[4].get("tr") == "whip"
        if tipo in ("v", "titulo"):
            src = Fonte(arq, ini, nfr + 24, o.get("vel", 1.0), o.get("z", 1.0), o.get("cx", .5), o.get("cy", .5)); tr = o.get("tr", "none")
            nT = int(round(TD.get(tr, 0) * FPS)); estatico = ultimo
            for i in range(nfr):
                tl = i / FPS; t = t0 + tl; fr = src.quadro() or ultimo
                z = 1 + 0.028 * math.exp(-((t % B) / 0.08)); dx = dy = 0
                if tr == "punch": z *= 1 + 0.16 * (1 - eo(tl / 0.22))
                if tr == "flash" and tipo == "v":
                    a_ = 26 * max(0, 1 - tl / 0.35); dx, dy = rng.uniform(-a_, a_), rng.uniform(-a_, a_); z *= 1 + a_ / 500
                im = zoom(fr, z, dx, dy)
                if i < nT:
                    A = (ant.quadro() if ant is not None else None) or estatico
                    if A is not None: im = transicao(A, im, (i + 0.5) / nT, tr)
                if tr == "flash": im = expo(im, 0.85 * max(0, 1 - tl / 0.3))
                ultimo_limpo = fr
                if tipo == "titulo": im = titulo(im, tl)
                ultimo = im.convert("RGB")
                yield t, ultimo
            if ant is not None: ant.fechar()
            ant = src; ultimo_limpo_k = ultimo_limpo
        elif tipo == "snap":
            if ant is not None: ant.fechar(); ant = None
            base = ultimo_limpo_k; card = polaroid(base, o["leg"], o.get("ref")); CARDS.append(card)
            bg = escurece(base.filter(ImageFilter.GaussianBlur(28)), 0.5)
            ang = float(rng.choice([-1, 1]) * rng.uniform(4, 8)); ncard += 1
            for i in range(nfr):
                tl = i / FPS; t = t0 + tl; dur = nfr / FPS
                pin = eo((tl - 0.06) / 0.38)
                fr = Image.blend(base, bg, min(1.0, pin * 1.2)).convert("RGBA")
                esc0 = W / PW * 1.0; esc = esc0 + (0.98 - esc0) * pin
                cx, cy = W / 2, H * 0.47 + 10 * math.sin(tl * 2)
                sai = ei((tl - (dur - 0.22)) / 0.22)
                cy -= 1500 * sai; a = ang * pin + 12 * sai
                if pin < 1e-3: fr = base.convert("RGBA")
                else: por_card(fr, card, cx, cy, esc, a)
                g = 0.95 * max(0, 1 - tl / 0.14)
                yield t, expo(fr.convert("RGB"), g)
        elif tipo == "mural":
            for i in range(nfr):
                tl = i / FPS; t = t0 + tl; fr = fundo_mural.convert("RGBA")
                for j, card in enumerate(CARDS[:len(MURAL_POS)]):
                    x, y, ang = MURAL_POS[j]; p = eo((tl - 0.12 - j * 0.2) / 0.3)
                    if p <= 0: continue
                    por_card(fr, card, x, y - 0 * p, 0.44 * (1.5 - 0.5 * p), ang)
                ultimo = fr.convert("RGB"); yield t, ultimo
        elif tipo == "fim":
            bg0 = ultimo
            for i in range(nfr):
                tl = i / FPS; t = t0 + tl; p = sm(tl / 0.8)
                bg = Image.blend(bg0, escurece(bg0.filter(ImageFilter.GaussianBlur(24)), 0.42), p)
                fr = fim_card(bg, tl).convert("RGB")
                if tl > S(b) - 0.6: fr = escurece(fr, max(0, (S(b) - tl) / 0.6) ** 0.7)
                yield t, fr

# ---------------- som ----------------
SR = 48000
def le_audio(arq, a, b, T, nome):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(b - a), "-i", os.path.join(SRC, arq), "-vn", "-ac", "2", "-ar", str(SR),
                    "-af", "highpass=f=90,loudnorm=I=-15:TP=-2:LRA=9", "-f", "s16le", f"{T}/{nome}.raw"], check=True)
    return np.fromfile(f"{T}/{nome}.raw", np.int16).reshape(-1, 2).astype(np.float32) / 32768
def audio(T):
    n = int(DUR * SR); rg = np.random.default_rng(3)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", MUS, "-ac", "2", "-ar", str(SR), "-af", "loudnorm=I=-14:TP=-1.5", "-f", "s16le", f"{T}/m.raw"], check=True)
    m = np.fromfile(f"{T}/m.raw", np.int16).reshape(-1, 2).astype(np.float32) / 32768
    mus = np.zeros((n, 2), np.float32); mus[: min(n, len(m))] = m[:n]
    voz = np.zeros((n, 2), np.float32); duck = np.ones(n, np.float32); sfx = np.zeros(n, np.float32)
    def add(t, x, g=1.0):
        i = int(t * SR); x = x[: max(0, n - i)]; sfx[i:i + len(x)] += x * g
    for k, (b, tipo, arq, ini, o) in enumerate(ROT):
        if "voz" in o:
            a, bb = o["voz"]; x = le_audio(arq, a, bb, T, f"v{k}"); i = int(INI[k] * SR); L = min(len(x), n - i)
            r = int(0.04 * SR); x[:r] *= np.linspace(0, 1, r)[:, None]; x[-r:] *= np.linspace(1, 0, r)[:, None]
            voz[i:i + L] += x[:L] * 1.1
            j0, j1 = max(0, i - int(0.12 * SR)), min(n, i + L + int(0.12 * SR)); duck[j0:j1] = 0.28
    duck = np.convolve(duck, np.ones(int(0.1 * SR)) / int(0.1 * SR), mode="same").astype(np.float32)
    def whoosh(d=0.3):
        mm = int(d * SR); x = rg.normal(0, 1, mm).astype(np.float32); X = np.fft.rfft(x); f = np.fft.rfftfreq(mm, 1 / SR)
        X *= np.exp(-((np.log(f + 1) - np.log(2200)) / 0.8) ** 2); return np.fft.irfft(X, mm).astype(np.float32) * np.sin(np.linspace(0, np.pi, mm)) ** 2 * 0.6
    def clique():
        mm = int(0.18 * SR); tt = np.arange(mm) / SR; x = rg.normal(0, 1, mm).astype(np.float32)
        e = np.exp(-tt * 180) + 0.7 * (tt > 0.06) * np.exp(-(tt - 0.06).clip(0) * 120)
        return x * e.astype(np.float32) * 0.55
    def pop():
        mm = int(0.12 * SR); tt = np.arange(mm) / SR; return (np.sin(2 * np.pi * (700 - 2200 * tt) * tt) * np.exp(-tt * 35)).astype(np.float32) * 0.5
    def impacto():
        mm = int(1.0 * SR); tt = np.arange(mm) / SR; f = 40 + 70 * np.exp(-tt * 20)
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 4) + rg.normal(0, 1, mm) * np.exp(-tt * 45) * 0.2).astype(np.float32) * 0.8
    for k, (b, tipo, arq, ini, o) in enumerate(ROT):
        tr = o.get("tr")
        if tr in ("whip", "slide", "spin", "zoom"): add(INI[k] - 0.08, whoosh(0.34), 0.7)
        if tipo == "titulo": add(INI[k], impacto(), 0.9)
        if tipo == "snap": add(INI[k], clique(), 1.0)
        if tipo == "mural":
            for j in range(min(len(CARDS_N()), len(MURAL_POS))): add(INI[k] + 0.12 + j * 0.2, pop(), 0.7)
    out = mus * duck[:, None] * 0.9 + voz + sfx[:, None] * 0.7
    f0 = int((DUR - 2.0) * SR); out[f0:] *= np.linspace(1, 0, n - f0)[:, None] ** 1.3
    out = np.tanh(out * 1.05)
    w = wave.open(f"{T}/audio.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
def CARDS_N(): return [r for r in ROT if r[1] == "snap"]

if __name__ == "__main__":
    print(f"{MODO}: duração {DUR:.1f}s, {len(ROT)} blocos")
    if PREV:
        alvo = [float(x) for x in PREV.split(",")]
        for t, fr in frames():
            for x in alvo:
                if abs(t - x) < 0.5 / FPS: fr.save(f"prev_{MODO}_{x}.jpg", quality=88)
            if t > max(alvo): break
        sys.exit()
    T = tempfile.mkdtemp(); audio(T)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", f"{T}/audio.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for t, fr in frames(): enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait(); print("ok", OUT)
