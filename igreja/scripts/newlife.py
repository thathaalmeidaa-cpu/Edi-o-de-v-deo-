"""Ajustes leves no vídeo "New life" (formatura New Life 2026, editado no CapCut) + capa.
- converte de HDR (HLG/BT.2020) para cor normal (SDR/BT.709): no Instagram o HDR fica lavado/diferente dos outros posts
- 1080x1920 · 30 qps (arquivo bem mais leve), contraste/cor levemente ajustados, som em -14 LUFS (fala mais clara)
- título do CapCut ("Formandos do New Life", 0-2,9 s) coberto e trocado pelo título no estilo novo
- cartão final curto (logo + parabéns + @ + cultos)
uso: python3 newlife.py VIDEO.mp4 [dur | capa T SAIDA.jpg | prev t1,t2]   (sem opção: quadros RGB em stdout)
"""
import sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

SRC = sys.argv[1]; MODO = sys.argv[2] if len(sys.argv) > 2 else "video"
W, H, FPS = 1080, 1920, 30
DUR_SRC = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC], capture_output=True, text=True).stdout)
TM = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
      "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,scale=1080:1920:flags=lanczos,fps=30,eq=contrast=1.03:saturation=1.06")
INTER = "/usr/share/fonts/opentype/inter/"
PF = os.path.join(os.path.dirname(__file__), "..", "..", "edita-ai", "fontes", "pf1.ttf")
IL = lambda s: ImageFont.truetype(INTER + "Inter-Light.otf", s)
ISB = lambda s: ImageFont.truetype(INTER + "Inter-SemiBold.otf", s)
SERIF_I = lambda s: ImageFont.truetype(PF, s)
BRANCO = (255, 255, 255); AZUL_LUZ = (120, 165, 255)
LOGO = os.path.join(os.path.dirname(__file__), "..", "marca", "logo_preta.png")

# FORMATO=45 no ambiente: título mais alto, para caber no recorte 4:5 (carrossel: y 285-1635)
TIT_Y = 1330 if os.environ.get("FORMATO") == "45" else 1560
TIT_B = 3.0                      # o título antigo some em ~2,9 s
VELHO = (0, 1400, 1080, 1860)   # área do título antigo (x0, y0, x1, y1)
FIM_A = DUR_SRC - 0.9
DUR = DUR_SRC + 2.4

def smooth(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
def espacado(d, cx, y, txt, font, fill, sp):
    tw = sum(d.textlength(c, font=font) for c in txt) + sp * (len(txt) - 1); x = cx - tw / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + sp
def sombra(img, r=18, op=0.7):
    pad = r * 3
    big = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 255)); sh.putalpha(img.split()[3].point(lambda v: int(v * op)))
    big.paste(sh, (pad, pad + 3), sh); big = big.filter(ImageFilter.GaussianBlur(r))
    big.alpha_composite(img, (pad, pad)); return big
def logo_branca(w):
    lg = Image.open(LOGO).convert("RGBA"); a = lg.split()[3]
    wh = Image.new("RGBA", lg.size, BRANCO + (255,)); wh.putalpha(a)
    return wh.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)

def titulo():
    im = Image.new("RGBA", (W, 470), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    espacado(d, W / 2, 30, "CIDADE FORTE", IL(40), BRANCO, 12)
    d.text((W / 2, 190), "Formandos", font=SERIF_I(150), fill=AZUL_LUZ, anchor="mm")
    d.text((W / 2, 335), "New Life", font=SERIF_I(110), fill=AZUL_LUZ, anchor="mm")
    d.line((W / 2 - 45, 420, W / 2 + 45, 420), fill=AZUL_LUZ, width=3)
    espacado(d, W / 2, 438, "2026", IL(28), BRANCO, 10)
    return sombra(im, r=22, op=0.75)
TIT = titulo()
_g = np.clip((np.arange(H) - 950) / (H - 1250), 0, 1) ** 1.1 * 235
GRAD = Image.new("RGBA", (W, H), (0, 0, 0, 255)); GRAD.putalpha(Image.fromarray(np.repeat(_g[:, None], W, 1).astype(np.uint8), "L"))

def cobre_titulo_antigo(im, al):
    """borra e escurece a faixa onde o CapCut escreveu o título antigo"""
    box = VELHO
    reg = im.crop(box).filter(ImageFilter.GaussianBlur(28))
    reg = ImageEnhance.Brightness(reg).enhance(0.35)
    m = Image.new("L", reg.size, 0); ImageDraw.Draw(m).rectangle((0, 70, reg.width, reg.height), fill=int(255 * al))
    m = m.filter(ImageFilter.GaussianBlur(45))
    im.paste(reg, box[:2], m)

def cartao(p):
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    def colar(im, cy, al):
        if al <= 0.01: return
        im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * al))); fr.alpha_composite(im, ((W - im.width) // 2, int(cy - im.height / 2)))
    colar(logo_branca(300), 760, smooth(p / 0.6))
    im = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((W / 2, 80), "Parabéns,", font=SERIF_I(90), fill=AZUL_LUZ, anchor="mm")
    d.text((W / 2, 185), "formandos!", font=SERIF_I(90), fill=AZUL_LUZ, anchor="mm")
    colar(im, 1090, smooth((p - 0.3) / 0.6))
    im2 = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); d2 = ImageDraw.Draw(im2)
    espacado(d2, W / 2, 20, "@CIDADEFORTECHURCH_", ISB(34), BRANCO, 6)
    espacado(d2, W / 2, 90, "CULTOS · QUI 20H · DOM 19H", IL(28), (205, 205, 210), 6)
    colar(im2, 1400, smooth((p - 0.6) / 0.6))
    return fr

def compor(t, src):
    fr = src.copy()
    if t < TIT_B:
        al = 1 if t < TIT_B - 0.4 else smooth((TIT_B - t) / 0.4)
        cobre_titulo_antigo(fr, 1.0)          # o antigo some de vez; o novo faz o fade
        fr = fr.convert("RGBA")
        g = GRAD.copy(); g.putalpha(g.split()[3].point(lambda v: int(v * al))); fr.alpha_composite(g)
        tt = TIT.copy(); tt.putalpha(tt.split()[3].point(lambda v: int(v * al)))
        fr.alpha_composite(tt, ((W - tt.width) // 2, TIT_Y - tt.height // 2))
    fr = fr.convert("RGBA")
    if t >= FIM_A:
        p = t - FIM_A
        fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * smooth(p / 0.8)))))
        fr.alpha_composite(cartao(p - 0.6))
    return fr.convert("RGB")

def frames():
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-vf", TM, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3; last = None
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        last = Image.frombytes("RGB", (W, H), b); yield last
    while True: yield last

def quadro(t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", SRC, "-frames:v", "1", "-vf", TM, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (W, H), raw)

def capa(t, saida):
    """capa: quadro da turma reunida + título no alto (sobre a parede), sombreado suave"""
    im = quadro(t)
    z = 1.15; cw, ch = W / z, H / z
    im = im.resize((W, H), Image.LANCZOS, box=((W - cw) / 2, (H - ch) * 0.10, (W + cw) / 2, (H - ch) * 0.10 + ch))   # turma mais para baixo
    im = ImageEnhance.Contrast(im).enhance(1.05)
    fr = im.convert("RGBA")
    ys = np.arange(H) / H
    a = np.clip((0.48 - ys) / 0.48, 0, 1) ** 1.2 * 0.78 + np.clip((ys - 0.78) / 0.22, 0, 1) * 0.6
    xs = np.arange(W) / W; r = np.sqrt(((xs[None, :] - 0.5) / 0.75) ** 2 + ((ys[:, None] - 0.5) / 0.85) ** 2)
    a = np.maximum(a[:, None], np.clip(r - 0.5, 0, 1) * 0.6)
    m = Image.new("RGBA", (W, H), (0, 0, 0, 255)); m.putalpha(Image.fromarray((a * 255).astype(np.uint8))); fr.alpha_composite(m)
    tt = TIT.resize((int(TIT.width * 0.82), int(TIT.height * 0.82)), Image.LANCZOS); fr.alpha_composite(tt, ((W - tt.width) // 2, 455 - tt.height // 2))
    lg = logo_branca(110); fr.alpha_composite(lg, ((W - lg.width) // 2, 1560))
    fr.convert("RGB").save(saida, quality=95)

if __name__ == "__main__":
    if MODO == "dur": print(round(DUR, 2)); sys.exit()
    if MODO == "capa": capa(float(sys.argv[3]), sys.argv[4]); sys.exit()
    if MODO == "prev":
        for x in [float(v) for v in sys.argv[3].split(",")]:
            compor(x, quadro(min(x, DUR_SRC - 0.05))).save(f"prev_{x}.jpg", quality=88)
        sys.exit()
    out = sys.stdout.buffer
    for i, s in zip(range(int(round(DUR * FPS))), frames()):
        out.write(compor(i / FPS, s).tobytes())
