"""Igreja v3 · Pastor Pedro · "A porta estreita".
Lê base.mov (cortado, 1080x1920) + palavras.json (transcrição da base) e escreve quadros RGB em stdout.
uso: python3 v2_edicao.py BASE.mov PALAVRAS.json [sfx | prev t1,t2,...]
"""
import sys, math, json, subprocess
_args = sys.argv[1:]; sys.argv = sys.argv[:1]
from v1_edicao import (IN, BRANCO, PRETO, AZUL, CINZA, ease, back, soft_shadow, place, spaced,
                       insert_card, il_biblia, il_cruz, canvas, finish, rays, S2, LW, SOMBRA_BAIXO)
from PIL import Image, ImageDraw
import numpy as np

W, H, FPS = 1080, 1920, 30
BASE_DUR = 43.57
DUR = 47.2
GELO = (150, 200, 255)

# ---------------- palavras (transcrição da base, com correções) ----------------
FIX = {"Por": "No", "façam": "passa", "foque": "Foque"}
WORDS = [(FIX.get(w["w"], w["w"]), w["a"], w["b"]) for w in json.load(open(_args[1]))]

# ---------------- eventos ----------------
BIG = [  # (início, fim, linha de cima, faixa azul)
    (2.20, 3.50, "DAR A MÃO A", "30 PESSOAS"),
    (17.08, 19.20, "FOQUE NA", "PORTA ESTREITA"),
    (34.10, 35.88, "RESPONSABILIDADE", "SUA"),
    (37.90, 39.20, "SALVAÇÃO É", "INDIVIDUAL"),
    (40.40, 43.57, "SALVAÇÃO É", "INDIVIDUAL"),
]
INS = [  # (início, fim, ilustração, título, subtítulo, referência)
    (5.84, 9.84, "estreita", "A PORTA DA SALVAÇÃO\nÉ *ESTREITA*", "só passa uma pessoa de cada vez", ""),
    (12.98, 16.18, "portas", "LARGA × *ESTREITA*", "“Estreita é a porta que conduz à vida.”", "MATEUS 7:13-14"),
    (23.92, 27.56, "presente", "SALVAÇÃO É UM\n*PRESENTE*", "“Pela graça sois salvos… é dom de Deus.”", "EFÉSIOS 2:8"),
]
LISTA_A, LISTA_B = -1, -1
LISTA = []
FRIO_A, FRIO_B = -1, -1
FRIO = []
FIM_A = 43.57

def blocked(t):
    """legenda escondida quando há palavra grande, tela branca, lista ou 'frio'"""
    if any(a <= t < b for a, b, *_ in BIG) or any(a <= t < b for a, b, *_ in INS): return True
    if LISTA_A <= t < LISTA_B or FRIO_A <= t < FRIO_B or t >= FIM_A: return True
    return False

# grupos de legenda: até 4 palavras, quebra em pontuação ou pausa
GRUPOS = []; cur = []
for i, (w, a, b) in enumerate(WORDS):
    if cur and (len(cur) >= 4 or WORDS[cur[-1]][0][-1] in ",.?!" or a - WORDS[cur[-1]][2] > 0.35):
        GRUPOS.append(cur); cur = []
    cur.append(i)
GRUPOS.append(cur)

def cur_caption(t):
    if blocked(t): return None
    for gi, idx in enumerate(GRUPOS):
        a = WORDS[idx[0]][1]
        nxt = WORDS[GRUPOS[gi + 1][0]][1] if gi + 1 < len(GRUPOS) else BASE_DUR
        if a <= t < nxt:
            vis = [k for k in idx if not blocked(WORDS[k][1] + 0.01)]
            if not vis: return None
            wi = max([j for j, k in enumerate(vis) if WORDS[k][1] <= t] or [0])
            return tuple(vis), wi, t - a
    return None

cap_cache = {}
def caption(idx, wi):
    key = (idx, wi)
    if key in cap_cache: return cap_cache[key]
    f = IN("ExtraBold", 54)
    ws = [WORDS[i][0].upper().rstrip(",.") for i in idx]
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    sp = 18; px, py = 15, 8
    widths = [d0.textlength(w, font=f) for w in ws]
    tot = sum(widths) + sp * (len(ws) - 1) + 2 * px + 20
    im = Image.new("RGBA", (int(tot), 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 10 + px
    for i, (w, ww) in enumerate(zip(ws, widths)):
        if i == wi: d.rounded_rectangle((x - px, 60 - 34 - py + 6, x + ww + px, 60 + 34 + py - 2), 14, fill=AZUL)
        if i <= wi: d.text((x, 62), w, font=f, fill=BRANCO, anchor="lm")
        x += ww + sp
    out = soft_shadow(im, r=14, op=0.6, dy=4); cap_cache[key] = out; return out

# ---------------- palavra grande ----------------
_big = {}
def big2(top, pill):
    if (top, pill) in _big: return _big[(top, pill)]
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    size = 150
    while d0.textlength(pill, font=IN("Black", size)) > 860: size -= 6
    f = IN("Black", size); bw = d0.textlength(pill, font=f) + 70; hh = int(size * 1.27)
    im = Image.new("RGBA", (int(max(bw, 900)) + 20, 160 + hh + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = im.width / 2
    ts = 90
    while d.textlength(top, font=IN("Black", ts)) > im.width - 40: ts -= 4
    d.text((cx, 70), top, font=IN("Black", ts), fill=BRANCO, anchor="mm")
    d.rounded_rectangle((cx - bw / 2, 140, cx + bw / 2, 140 + hh), 26, fill=AZUL)
    d.text((cx, 140 + hh / 2 + 4), pill, font=f, fill=BRANCO, anchor="mm")
    _big[(top, pill)] = soft_shadow(im, r=22, op=0.55); return _big[(top, pill)]

# ---------------- ilustrações novas ----------------
def pessoa(d, x, y, h, col):
    """bonequinho simples: cabeça + corpo (x = centro, y = pés)"""
    s = h / 10
    d.ellipse((x - 1.6 * s, y - 10 * s, x + 1.6 * s, y - 6.8 * s), fill=col)
    d.rounded_rectangle((x - 2.4 * s, y - 6.3 * s, x + 2.4 * s, y), 2 * s, fill=col)

def porta(d, x0, x1, ytop, ybot, luz=False, s=S2):
    if luz:
        d.rectangle((x0, ytop, x1, ybot), fill=(225, 234, 255))
        rays(d, (x0 + x1) / 2, ytop + (ybot - ytop) * 0.35, (x1 - x0) * 0.9, (x1 - x0) * 0.9 + 60 * s, 7, 20, 160, AZUL, 6 * s)
    d.rectangle((x0, ytop, x1, ybot), outline=PRETO, width=LW)

def il_estreita(p=1.0):
    im, d = canvas(); s = S2
    d.line((60 * s, 500 * s, 700 * s, 500 * s), fill=PRETO, width=LW)
    porta(d, 430 * s, 520 * s, 110 * s, 500 * s, luz=True)
    x = 160 + ease(p) * 200
    pessoa(d, x * s, 500 * s, 150 * s, AZUL)
    for k in range(3):  # passos
        xx = x - 60 - k * 55
        if xx > 80: d.ellipse(((xx - 8) * s, 488 * s, (xx + 8) * s, 498 * s), fill=CINZA)
    return finish(im)

def il_portas(p=1.0):
    im, d = canvas(); s = S2
    d.line((30 * s, 470 * s, 730 * s, 470 * s), fill=PRETO, width=LW)
    porta(d, 60 * s, 330 * s, 150 * s, 470 * s)
    for k, x in enumerate([100, 150, 200, 250, 300, 125, 225, 275]):
        h = 95 if k < 5 else 80
        pessoa(d, x * s, (470 - (0 if k < 5 else 0)) * s, h * s, CINZA if k < 5 else (170, 174, 184))
    porta(d, 520 * s, 590 * s, 150 * s, 470 * s, luz=True)
    pessoa(d, 555 * s, 470 * s, 100 * s, AZUL)
    f = IN("Black", 34 * s)
    d.text((195 * s, 525 * s), "LARGA", font=f, fill=PRETO, anchor="mm")
    d.text((555 * s, 525 * s), "ESTREITA", font=f, fill=AZUL, anchor="mm")
    return finish(im)

def il_presente(p=1.0):
    im, d = canvas(); s = S2; cx = 380 * s
    q = ease(p / 0.8)
    rays(d, cx, 260 * s, 170 * s + q * 30 * s, 230 * s + q * 40 * s, 9, 15, 165, AZUL, 8 * s)
    d.rectangle((cx - 190 * s, 290 * s, cx + 190 * s, 520 * s), fill=BRANCO, outline=PRETO, width=LW)
    d.rectangle((cx - 28 * s, 290 * s, cx + 28 * s, 520 * s), fill=AZUL)
    ly = 230 * s - q * 35 * s; tilt = q * 8 * s
    d.polygon([(cx - 215 * s, ly + tilt), (cx + 215 * s, ly - tilt), (cx + 215 * s, ly + 60 * s - tilt), (cx - 215 * s, ly + 60 * s + tilt)], fill=BRANCO, outline=PRETO, width=LW)
    d.polygon([(cx - 28 * s, ly + 2 * s), (cx + 28 * s, ly - 2 * s), (cx + 28 * s, ly + 58 * s), (cx - 28 * s, ly + 62 * s)], fill=AZUL)
    # laço
    for k in (-1, 1):
        d.ellipse((cx + k * 70 * s - 60 * s, ly - 85 * s, cx + k * 70 * s + 60 * s, ly - 5 * s), outline=AZUL, width=14 * s)
    d.ellipse((cx - 22 * s, ly - 40 * s, cx + 22 * s, ly + 4 * s), fill=AZUL)
    return finish(im)

ILUS = {"estreita": lambda k: il_estreita(p=k / 2.0), "portas": lambda k: il_portas(),
        "presente": lambda k: il_presente(p=k / 1.2)}

# ---------------- lista "sem tempo para" ----------------
def lista_img(t):
    im = Image.new("RGBA", (W, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    a = ease((t - LISTA_A) / 0.25)
    hd = Image.new("RGBA", (W, 90), (0, 0, 0, 0)); hdd = ImageDraw.Draw(hd)
    spaced(hdd, (W / 2, 20), "VOCÊ JÁ NÃO TEM TEMPO PARA", IN("ExtraBold", 36), BRANCO, 5)
    place(im, soft_shadow(hd, r=10, op=0.7), W / 2, 50, a)
    for k, (tk, txt) in enumerate(LISTA):
        q = ease((t - tk) / 0.25)
        if q <= 0: continue
        f = IN("Black", 58); tw = d.textlength(txt, font=f)
        row = Image.new("RGBA", (640, 120), (0, 0, 0, 0)); rd = ImageDraw.Draw(row)
        rd.rounded_rectangle((0, 0, row.width - 1, 119), 30, fill=BRANCO)
        rd.ellipse((26, 28, 90, 92), fill=AZUL)
        rd.line((44, 46, 72, 74), fill=BRANCO, width=9); rd.line((72, 46, 44, 74), fill=BRANCO, width=9)
        rd.text((115, 62), txt, font=f, fill=PRETO, anchor="lm")
        # risco atravessando a palavra
        r = ease((t - tk - 0.35) / 0.3)
        if r > 0: rd.line((110, 64, 110 + (tw + 10) * r, 64), fill=AZUL, width=10)
        place(im, soft_shadow(row, r=14, op=0.45), W / 2, 170 + k * 140, q, dx=-60 * (1 - q))
    return im

def frio_img(t):
    im = Image.new("RGBA", (W, 600), (0, 0, 0, 0))
    for k, tk in enumerate(FRIO):
        q = (t - tk) / 0.18
        if q <= 0: continue
        sz = [120, 140, 165][k]
        txt = Image.new("RGBA", (W, 220), (0, 0, 0, 0)); td = ImageDraw.Draw(txt)
        td.text((W / 2, 110), "FRIO", font=IN("Black", sz), fill=[BRANCO, GELO, AZUL][k] if k < 2 else (110, 170, 255), anchor="mm")
        place(im, soft_shadow(txt, r=18, op=0.6), W / 2, 100 + k * 170, min(1, q * 2), scale=1.4 - 0.4 * ease(q))
    return im

# ---------------- final ----------------
import marca
def fim_card(t):
    return marca.fim_card(t, FIM_A, "A PORTA ESTÁ ABERTA:", "JESUS É A PORTA.", ref="JOÃO 10:9")

# ---------------- zoom ----------------
def zoom_at(t):
    for a, b, *_ in BIG:
        if a <= t < b + 1.2:
            k = t - a; return 1.14 - 0.10 * ease(k / 0.25) + 0.02 * min(1, k / 1.4)
    if FRIO_A <= t < FRIO_B + 1.0:
        k = t - FRIO_A; return 1.0 + 0.10 * ease(k / 1.2)
    return 1.0 + 0.025 * (0.5 + 0.5 * math.sin(t * 0.35))

def frame_at(t, base):
    if t >= FIM_A + 0.12: return fim_card(t)
    for a, b, il, tit, sub, ref in INS:
        if a <= t < b:
            fr = insert_card(a, t, ILUS[il](t - a), tit, sub, ref)
            if not ref:  # etiqueta "SEGUNDO A BÍBLIA" só na tela com versículo
                d = ImageDraw.Draw(fr); d.rectangle((0, 310, W, 380), fill=BRANCO)
                spaced(d, (W / 2, 330), "PRESTE ATENÇÃO", IN("Bold", 30), AZUL, 9)
            return fr
    z = zoom_at(t)
    if z > 1.001:
        cw, ch = W / z, H / z; cx, cy = W / 2, H * 0.36
        x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
        base = base.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    fr = base.convert("RGBA"); fr.alpha_composite(SOMBRA_BAIXO)
    for a, b, top, pill in BIG:
        if a <= t < b + 0.12:
            p = (t - a) / 0.22
            al = min(1, p * 2) * (1 - max(0, (t - b) / 0.12))
            place(fr, big2(top, pill), W / 2, 1380, al, scale=1.5 - 0.5 * ease(p))
    if LISTA_A <= t < LISTA_B:
        al = 1 - max(0, (t - (LISTA_B - 0.15)) / 0.15)
        place(fr, lista_img(t), W / 2, 1390, al)
    if FRIO_A <= t < FRIO_B:
        al = 1 - max(0, (t - (FRIO_B - 0.12)) / 0.12)
        place(fr, frio_img(t), W / 2, 1360, al)
    cc = cur_caption(t)
    if cc:
        idx, wi, k = cc
        place(fr, caption(idx, wi), W / 2, 1420, min(1, k / 0.1), dy=14 * (1 - ease(k / 0.15)))
    for a, b, *_ in INS:  # flash branco ao sair da tela branca
        if b <= t < b + 0.1: fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - (t - b) / 0.1)))))
    if FIM_A <= t < FIM_A + 0.12:
        fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (t - FIM_A) / 0.12))))
    return fr

SFX = ([("boom", a + 0.02) for a, *_ in BIG] + [("whoosh", a - 0.12) for a, *_ in INS] +
       [("pop", tk + 0.02) for tk, _ in LISTA] + [("boom", tk) for tk in FRIO] + [("whoosh", FIM_A - 0.1), ("ding", FIM_A + 0.85)])

def read_frames(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", "eq=contrast=1.05:saturation=0.95", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield Image.frombytes("RGB", (W, H), b)

if __name__ == "__main__":
    base_path = _args[0]
    if len(_args) > 2 and _args[2] == "sfx":
        print(" ".join(f"{n}:{int(t * 1000)}" for n, t in SFX)); sys.exit()
    if len(_args) > 3 and _args[2] == "prev":
        ts = sorted(float(x) for x in _args[3].split(",")); last = None
        for i, b in enumerate(read_frames(base_path)):
            t = i / FPS
            for x in ts:
                if abs(t - x) < 0.5 / FPS: frame_at(x, b).convert("RGB").save(f"prev_{x}.jpg", quality=88)
            last = b
        for x in ts:
            if x >= BASE_DUR - 0.05: frame_at(x, last).convert("RGB").save(f"prev_{x}.jpg", quality=88)
        sys.exit()
    out = sys.stdout.buffer; i = 0; last = None
    for b in read_frames(base_path):
        t = i / FPS
        if t >= DUR: break
        out.write(frame_at(t, b).convert("RGB").tobytes()); last = b; i += 1
    while i < int(DUR * FPS):
        out.write(frame_at(i / FPS, last).convert("RGB").tobytes()); i += 1
