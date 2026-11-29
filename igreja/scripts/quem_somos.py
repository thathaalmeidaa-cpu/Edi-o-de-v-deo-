"""Vídeo "Quem somos" da Cidade Forte (fotos + vídeos curtos, textos na tela, sem áudio: música/narração depois).
uso: python3 quem_somos.py PASTA (com raw/*.MOV e fotos/*.jpg) | ffmpeg ... ;  python3 quem_somos.py PASTA prev t1,t2
"""
import sys, os, math, subprocess
_a = sys.argv[1:]; sys.argv = sys.argv[:1]
from v1_edicao import IN, BRANCO, PRETO, AZUL, CINZA, ease, back, soft_shadow, place, SOMBRA_BAIXO
import marca
from PIL import Image, ImageDraw, ImageEnhance, ImageOps

PASTA = _a[0]
W, H, FPS = 1080, 1920, 30

# ---------------- roteiro ----------------
# ("v", arquivo, início no clipe, duração)  |  ("f", foto, duração, zoom de, zoom até, deslocamento x)
SHOTS = [
    ("v", "IMG_5316.MOV", 0.4, 3.2),
    ("v", "IMG_5330.mov", 0.2, 3.6),
    ("v", "IMG_5339.MOV", 0.0, 2.9),
    ("f", "IMG_5374", 1.3, 1.00, 1.08, 0),
    ("f", "IMG_5377", 1.2, 1.08, 1.00, 0),
    ("f", "IMG_5402", 1.2, 1.00, 1.08, 30),
    ("f", "IMG_5405", 1.3, 1.08, 1.00, 0),
    ("f", "IMG_5404", 1.3, 1.00, 1.08, 0),
    ("f", "IMG_5400", 1.2, 1.08, 1.00, 0),
    ("f", "IMG_5324", 1.3, 1.00, 1.08, 0),
    ("f", "foto_1a98", 1.4, 1.00, 1.08, 0),
    ("f", "foto_ad9d", 1.3, 1.08, 1.00, 0),
    ("f", "foto_37c4", 1.4, 1.00, 1.08, 0),
    ("v", "IMG_5321.MOV", 0.0, 3.6),
]
TEMPOS = []; acc = 0
for s in SHOTS:
    d = s[3] if s[0] == "v" else s[2]; TEMPOS.append((acc, acc + d)); acc += d
FIM_A = acc
DUR = FIM_A + 4.5

def shot_ini(i): return TEMPOS[i][0]
TEXTOS = [  # (início, fim, linha de cima, faixa azul)
    (0.25, shot_ini(1), "BEM-VINDO À", "CIDADE FORTE"),
    (shot_ini(1) + 0.2, shot_ini(2), "AQUI VOCÊ É", "BEM-RECEBIDO"),
    (shot_ini(2) + 0.1, shot_ini(3), "UM LUGAR DE", "ADORAÇÃO"),
    (shot_ini(3) + 0.1, shot_ini(7), "UM LUGAR DE", "ORAÇÃO"),
    (shot_ini(7) + 0.1, shot_ini(10), "UM LUGAR DE", "FAMÍLIA"),
    (shot_ini(10) + 0.1, shot_ini(13), "PARA TODAS AS", "IDADES"),
    (shot_ini(13) + 0.1, FIM_A, "TE ESPERAMOS DE", "BRAÇOS ABERTOS"),
]

# ---------------- texto grande ----------------
_big = {}
def big2(top, pill):
    if (top, pill) in _big: return _big[(top, pill)]
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    size = 140
    while d0.textlength(pill, font=IN("Black", size)) > 820: size -= 6
    f = IN("Black", size); bw = d0.textlength(pill, font=f) + 70; hh = int(size * 1.27)
    im = Image.new("RGBA", (int(max(bw, 900)) + 20, 160 + hh + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = im.width / 2; ts = 84
    while d.textlength(top, font=IN("Black", ts)) > 860: ts -= 4
    d.text((cx, 70), top, font=IN("Black", ts), fill=BRANCO, anchor="mm")
    d.rounded_rectangle((cx - bw / 2, 140, cx + bw / 2, 140 + hh), 26, fill=AZUL)
    d.text((cx, 140 + hh / 2 + 4), pill, font=f, fill=BRANCO, anchor="mm")
    _big[(top, pill)] = soft_shadow(im, r=22, op=0.55); return _big[(top, pill)]

# ---------------- fontes de imagem ----------------
def grade(im):
    im = ImageEnhance.Contrast(im).enhance(1.05); return ImageEnhance.Color(im).enhance(0.97)

def foto_cover(nome, extra=1.12):
    im = Image.open(os.path.join(PASTA, "fotos", nome + ".jpg")).convert("RGB")
    tw, th = int(W * extra), int(H * extra)
    s = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
    x0 = (im.width - tw) // 2; y0 = (im.height - th) // 2
    return grade(im.crop((x0, y0, x0 + tw, y0 + th)))

def foto_frames(shot):
    _, nome, d, z0, z1, dx = shot
    big = foto_cover(nome); n = int(round(d * FPS))
    for i in range(n):
        p = i / max(1, n - 1); z = z0 + (z1 - z0) * p
        cw, ch = big.width / 1.12 / z, big.height / 1.12 / z
        cx = big.width / 2 + dx * (p - 0.5) * 2; cy = big.height / 2
        yield big.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))

def video_frames(shot):
    _, arq, ini, d = shot; n = int(round(d * FPS))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ini), "-t", f"{d + 0.2:.2f}", "-i", os.path.join(PASTA, "raw", arq),
                          "-vf", "scale=1080:1920:flags=lanczos,fps=30,eq=contrast=1.05:saturation=0.97", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    last = None
    for i in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: last = Image.frombytes("RGB", (W, H), b)
        yield last
    p.kill()

def base_frames():
    for s in SHOTS:
        yield from (foto_frames(s) if s[0] == "f" else video_frames(s))

# ---------------- final ----------------
def fim_card(t):
    p = t - FIM_A
    fr = Image.new("RGBA", (W, H), BRANCO + (255,)); d = ImageDraw.Draw(fr)
    place(fr, marca.logo(440), W / 2, 470, ease(p / 0.35), scale=0.9 + 0.1 * back(p / 0.45))
    a = ease((p - 0.2) / 0.3)
    t1 = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); td = ImageDraw.Draw(t1)
    td.text((W / 2, 50), "CULTOS", font=IN("Bold", 34), fill=AZUL, anchor="mm")
    td.text((W / 2, 130), "QUINTA · 20H", font=IN("Black", 78), fill=PRETO, anchor="mm")
    td.text((W / 2, 230), "DOMINGO · 19H", font=IN("Black", 78), fill=PRETO, anchor="mm")
    td.text((W / 2, 330), "Rua Padre Faustino, 245 · Nova Vista · BH", font=IN("Medium", 36), fill=CINZA, anchor="mm")
    place(fr, t1, W / 2, 1000, a, dy=30 * (1 - a))
    q = ease((p - 0.9) / 0.3)
    if q > 0:
        pulse = 1 + 0.035 * math.sin(max(0, p - 1.2) * 6) if p > 1.2 else 1
        b = Image.new("RGBA", (820, 300), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
        bd.rounded_rectangle((40, 40, 780, 160), 60, fill=PRETO)
        bd.text((410, 100), "SIGA @cidadefortechurch_", font=IN("ExtraBold", 44), fill=BRANCO, anchor="mm")
        bd.text((410, 215), "Venha nos visitar. Tem lugar para você!", font=IN("Medium", 34), fill=CINZA, anchor="mm")
        place(fr, b, W / 2, 1400, q, scale=pulse * (0.92 + 0.08 * back(q)))
    return fr

def frame_at(t, base):
    if t >= FIM_A + 0.12: return fim_card(t)
    fr = base.convert("RGBA"); fr.alpha_composite(SOMBRA_BAIXO)
    for a, b, top, pill in TEXTOS:
        if a <= t < b:
            p = (t - a) / 0.25
            al = min(1, p * 2) * (1 - max(0, (t - (b - 0.1)) / 0.1))
            place(fr, big2(top, pill), W / 2, 1400, al, scale=1.35 - 0.35 * ease(p))
    # flash branco curto em cada troca de cena
    for a, _ in TEMPOS[1:]:
        if a <= t < a + 0.08: fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - (t - a) / 0.08)))))
    if FIM_A <= t < FIM_A + 0.12:
        fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (t - FIM_A) / 0.12))))
    return fr

if __name__ == "__main__":
    if len(_a) > 2 and _a[1] == "prev":
        ts = sorted(float(x) for x in _a[2].split(",")); last = None
        for i, b in enumerate(base_frames()):
            t = i / FPS
            for x in ts:
                if abs(t - x) < 0.5 / FPS: frame_at(x, b).convert("RGB").save(f"prev_{x}.jpg", quality=88)
            last = b
        for x in ts:
            if x >= FIM_A: frame_at(x, last).convert("RGB").save(f"prev_{x}.jpg", quality=88)
        print("dur", DUR); sys.exit()
    out = sys.stdout.buffer; i = 0; last = None
    for b in base_frames():
        out.write(frame_at(i / FPS, b).convert("RGB").tobytes()); last = b; i += 1
    while i < int(DUR * FPS):
        out.write(frame_at(i / FPS, last).convert("RGB").tobytes()); i += 1
