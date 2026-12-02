"""Melhorias no vídeo "Momento culto" (editado no CapCut):
- início sem o preto: as flores já aparecem claras desde o 1º quadro (quadro de 1,9 s congelado com aproximação lenta, emendando no vídeo)
- título "Momentos do culto" em azul claro (mesmo estilo do vídeo cinematográfico), que também serve de capa
- final com cartão: logo branca + @ + horários, em vez de sumir no preto de repente
uso: python3 momentos_culto.py VIDEO.mp4 [capa SAIDA.jpg | dur]  (sem opção: escreve quadros RGB em stdout)
"""
import sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = sys.argv[1]; MODO = sys.argv[2] if len(sys.argv) > 2 else "video"
W, H, FPS = 1080, 1920, 30
DUR_SRC = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC], capture_output=True, text=True).stdout)
INTER = "/usr/share/fonts/opentype/inter/"
PF = os.path.join(os.path.dirname(__file__), "..", "..", "edita-ai", "fontes", "pf1.ttf")
IL = lambda s: ImageFont.truetype(INTER + "Inter-Light.otf", s)
ISB = lambda s: ImageFont.truetype(INTER + "Inter-SemiBold.otf", s)
SERIF_I = lambda s: ImageFont.truetype(PF, s)
BRANCO = (255, 255, 255); AZUL_LUZ = (120, 165, 255)

ABRE = 1.9          # até aqui o original ainda está escurecendo (vem do preto)
TIT_A, TIT_B = 0.0, 7.83   # título fica até o fim da cena do diaconato de mãos dadas (4,7-7,83 s)
TIT_Y = 0.255             # mais alto, para deixar as mãos dadas à mostra
CAPA_T = 6.2              # quadro da capa: diaconato de mãos dadas
FIM_A = DUR_SRC - 1.4   # cartão final entra por cima do último abraço
DUR = DUR_SRC + 1.6

def smooth(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)

def espacado(d, cx, y, txt, font, fill, sp):
    tw = sum(d.textlength(c, font=font) for c in txt) + sp * (len(txt) - 1); x = cx - tw / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + sp

def sombra(img, r=18, op=0.6):
    pad = r * 3
    big = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 255)); sh.putalpha(img.split()[3].point(lambda v: int(v * op)))
    big.paste(sh, (pad, pad + 3), sh); big = big.filter(ImageFilter.GaussianBlur(r))
    big.alpha_composite(img, (pad, pad)); return big

def titulo():
    im = Image.new("RGBA", (W, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    espacado(d, W / 2, 40, "CIDADE FORTE", IL(40), BRANCO, 12)
    d.text((W / 2, 220), "Momentos", font=SERIF_I(170), fill=AZUL_LUZ, anchor="mm")
    d.text((W / 2, 380), "do culto", font=SERIF_I(120), fill=AZUL_LUZ, anchor="mm")
    d.line((W / 2 - 50, 480, W / 2 + 50, 480), fill=AZUL_LUZ, width=3)
    return sombra(im, r=22, op=0.75)
TIT = titulo()
# escurecido suave no centro, para o título aparecer sobre as flores claras
_y = (np.arange(H) - H * TIT_Y) / (H * 0.26); _x = (np.arange(W) - W / 2) / (W * 0.75)
VEU = Image.new("RGBA", (W, H), (0, 0, 0, 255))
VEU.putalpha(Image.fromarray((np.exp(-(_y[:, None] ** 2 + _x[None, :] ** 2)) * 150).astype(np.uint8), "L"))

def cartao(p):
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lg = Image.open(os.path.join(os.path.dirname(__file__), "..", "marca", "logo_preta.png")).convert("RGBA")
    a = lg.split()[3]; lw = Image.new("RGBA", lg.size, BRANCO + (255,)); lw.putalpha(a)
    lw = lw.resize((300, int(lg.height * 300 / lg.width)), Image.LANCZOS)
    def colar(im, cy, al):
        if al <= 0.01: return
        im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * al))); fr.alpha_composite(im, ((W - im.width) // 2, int(cy - im.height / 2)))
    colar(lw, 760, smooth(p / 0.6))
    im = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((W / 2, 80), "Venha viver isso", font=SERIF_I(84), fill=AZUL_LUZ, anchor="mm")
    d.text((W / 2, 180), "com a gente.", font=SERIF_I(84), fill=AZUL_LUZ, anchor="mm")
    colar(im, 1090, smooth((p - 0.3) / 0.6))
    im2 = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); d2 = ImageDraw.Draw(im2)
    espacado(d2, W / 2, 20, "@CIDADEFORTECHURCH_", ISB(34), BRANCO, 6)
    espacado(d2, W / 2, 90, "CULTOS · QUI 20H · DOM 19H", IL(28), (205, 205, 210), 6)
    colar(im2, 1400, smooth((p - 0.7) / 0.6))
    return fr

def frames_src():
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3; last = None
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        last = Image.frombytes("RGB", (W, H), b); yield last
    while True: yield last

def quadro_abertura():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ABRE), "-i", SRC, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (W, H), raw)

def compor(t, src, abertura):
    im = src
    if t < ABRE:   # em vez de vir do preto: quadro claro congelado com aproximação lenta, emendando no vídeo
        z = 1.06 - 0.06 * (t / ABRE)
        cw, ch = W / z, H / z
        ab = abertura.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
        im = Image.blend(ab, src, smooth((t - (ABRE - 0.5)) / 0.5)) if t > ABRE - 0.5 else ab
    fr = im.convert("RGBA")
    if TIT_A <= t < TIT_B:
        al = min(1, smooth((TIT_B - t) / 0.6)) if t > 0.05 else 1
        veu = VEU.copy(); veu.putalpha(veu.split()[3].point(lambda v: int(v * al))); fr.alpha_composite(veu)
        tt = TIT.copy(); tt.putalpha(tt.split()[3].point(lambda v: int(v * al)))
        fr.alpha_composite(tt, ((W - tt.width) // 2, int(H * TIT_Y - tt.height / 2)))
    if t >= FIM_A:
        p = t - FIM_A
        fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * smooth(p / 0.8)))))
        fr.alpha_composite(cartao(p - 0.5))
    return fr.convert("RGB")

if __name__ == "__main__":
    if MODO == "dur": print(round(DUR, 2)); sys.exit()
    ab = quadro_abertura()
    if MODO == "capa":
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(CAPA_T), "-i", SRC, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        compor(CAPA_T, Image.frombytes("RGB", (W, H), raw), ab).save(sys.argv[3], quality=95); sys.exit()
    if MODO == "prev":
        ts = [float(x) for x in sys.argv[3].split(",")]
        for i, s in zip(range(int(DUR * FPS)), frames_src()):
            for x in ts:
                if abs(i / FPS - x) < 0.5 / FPS: compor(x, s, ab).save(f"prev_{x}.jpg", quality=88)
        sys.exit()
    out = sys.stdout.buffer
    for i, s in zip(range(int(round(DUR * FPS))), frames_src()):
        out.write(compor(i / FPS, s, ab).tobytes())
