"""Igreja v7 · Felipe · "A Bíblia é a nossa munição" (~1 min: começo, meio e fim).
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
BASE_DUR = 59.47
GELO = (150, 200, 255)

# ---------------- palavras (transcrição da base, com correções) ----------------
FIX = {"Palada": "Palavra", "entralhadora,": "metralhadora,"}
WORDS = [(FIX.get(w["w"], w["w"]), w["a"], w["b"]) for w in json.load(open(_args[1]))]

# ---------------- eventos ----------------
def T(palavra, n=0, fim=False):
    """tempo (início ou fim) da n-ésima ocorrência de uma palavra na base"""
    xs = [(a, b) for w, a, b in WORDS if w.lower().strip(",.?!") == palavra]
    return xs[n][1] if fim else xs[n][0]
FALA_FIM = T("corações", fim=True)
BIG = [  # (início, fim, linha de cima, faixa azul)
    (0.0, T("estão", 1) - 0.05, "PARANDO DE ACREDITAR", "NA PALAVRA"),
    (T("inimigo"), T("e", 0) - 0.05, "O INIMIGO ESTÁ", "GRITANDO LÁ FORA"),
    (T("muitas"), T("é", 1) - 0.05, "E NÓS ESTAMOS", "RECUANDO"),
    (T("cheio"), T("chegar") - 0.05, "CHEIO DE", "MUNIÇÃO"),
    (T("com", 0), T("com", 1) - 0.05, "COM MEDO DE", "ATIRAR"),
    (T("tirar"), FALA_FIM + 0.15, "TIRA TODO O MEDO", "DO SEU CORAÇÃO"),
]
INS = [  # (início, fim, ilustração, título, subtítulo, referência, etiqueta)
    (T("estão", 1), T("é", 0) - 0.05, "biblia_celular", "A BÍBLIA FICA,\n*O CELULAR NÃO*", "“...mas o telefone não esquece.”", "", "UMA VERDADE QUE DÓI"),
    (T("porque", 1), T("a", 5) - 0.05, "escudo", "A BÍBLIA É A NOSSA\n*MUNIÇÃO DIÁRIA*", "“...a espada do Espírito, que é a palavra de Deus.”", "EFÉSIOS 6:17", ""),
    (FALA_FIM + 0.15, FALA_FIM + 2.65, "biblia", "A PALAVRA É\n*VIVA E EFICAZ*", "“...e penetra até o ponto de dividir alma e espírito.”", "HEBREUS 4:12", ""),
]
LISTA_A, LISTA_B = T("a", 7), T("bíblia", 3) - 0.05
LISTA = [(T("viva"), "VIVA"), (T("eficaz"), "EFICAZ"), (T("poderosa"), "PODEROSA")]
FRIO_A, FRIO_B = -1, -1
FRIO = []
FIM_A = FALA_FIM + 2.65
DUR = FIM_A + 2.6

def blocked(t):
    """legenda escondida quando há palavra grande, tela branca, lista ou 'frio'"""
    if any(a <= t < b for a, b, *_ in BIG) or any(a <= t < b for a, b, *_ in INS): return True
    if LISTA_A <= t < LISTA_B or FRIO_A <= t < FRIO_B or t >= FIM_A: return True
    return False

# grupos de legenda: até 4 palavras, quebra em pontuação ou pausa
GRUPOS = []; cur = []
for i, (w, a, b) in enumerate(WORDS):
    _d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    _wid = sum(_d0.textlength(WORDS[k][0].upper(), font=IN("ExtraBold", 54)) + 18 for k in cur + [i])
    if cur and (len(cur) >= 4 or _wid > 860 or WORDS[cur[-1]][0][-1] in ",.?!" or a - WORDS[cur[-1]][2] > 0.35):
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
def il_celular(p=1.0):
    im, d = canvas(); s = S2; cx = 380 * s
    # vibração
    for k in (1, -1):
        for j in range(2):
            x = cx + k * (150 + j * 35) * s
            d.arc((x - 30 * s, 220 * s, x + 30 * s, 340 * s), 300 if k > 0 else 120, 60 if k > 0 else 240, fill=AZUL, width=7 * s)
    d.rounded_rectangle((cx - 120 * s, 40 * s, cx + 120 * s, 520 * s), 36 * s, fill=BRANCO, outline=PRETO, width=LW)
    d.rounded_rectangle((cx - 40 * s, 62 * s, cx + 40 * s, 76 * s), 7 * s, fill=PRETO)
    # notificações caindo
    for k in range(4):
        q = ease((p - k * 0.18) / 0.3)
        if q <= 0: continue
        y = 110 * s + k * 92 * s - (1 - q) * 40 * s
        col = AZUL if k % 2 == 0 else PRETO
        d.rounded_rectangle((cx - 100 * s, y, cx + 100 * s, y + 72 * s), 16 * s, outline=col, width=6 * s)
        d.ellipse((cx - 85 * s, y + 18 * s, cx - 49 * s, y + 54 * s), fill=col)
        d.line((cx - 35 * s, y + 26 * s, cx + 80 * s, y + 26 * s), fill=CINZA, width=6 * s)
        d.line((cx - 35 * s, y + 48 * s, cx + 40 * s, y + 48 * s), fill=CINZA, width=6 * s)
    # selo com número
    n = min(99, int(3 + p * 96))
    d.ellipse((cx + 70 * s, 10 * s, cx + 160 * s, 100 * s), fill=AZUL)
    d.text((cx + 115 * s, 55 * s), f"{n}+" if n >= 99 else str(n), font=IN("Black", 34 * s), fill=BRANCO, anchor="mm")
    return finish(im)

def il_termometro(p=1.0):
    im, d = canvas(); s = S2; cx = 330 * s
    d.rounded_rectangle((cx - 42 * s, 40 * s, cx + 42 * s, 420 * s), 42 * s, fill=BRANCO, outline=PRETO, width=LW)
    d.ellipse((cx - 80 * s, 380 * s, cx + 80 * s, 540 * s), fill=BRANCO, outline=PRETO, width=LW)
    top = 90 * s + ease(p) * 260 * s  # nível descendo
    col = tuple(int(a + (b - a) * ease(p)) for a, b in zip((230, 60, 60), AZUL))
    d.rounded_rectangle((cx - 20 * s, top, cx + 20 * s, 440 * s), 20 * s, fill=col)
    d.ellipse((cx - 58 * s, 402 * s, cx + 58 * s, 518 * s), fill=col)
    for k in range(6):
        y = 90 * s + k * 52 * s
        d.line((cx + 42 * s, y, cx + 70 * s, y), fill=PRETO, width=5 * s)
    # flocos de neve
    def floco(x, y, r):
        for a in range(0, 180, 60):
            ra = math.radians(a)
            d.line((x - r * math.cos(ra), y - r * math.sin(ra), x + r * math.cos(ra), y + r * math.sin(ra)), fill=AZUL, width=6 * s)
    for k, (x, y, r) in enumerate([(530, 140, 46), (620, 300, 34), (500, 400, 28), (150, 200, 30)]):
        if p > 0.15 + k * 0.15: floco(x * s, (y + 20 * math.sin(p * 3 + k)) * s, r * s)
    return finish(im)

def il_brecha(p=1.0):
    im, d = canvas(); s = S2
    # muro de tijolos
    x0, y0, bw, bh = 110, 120, 135, 62
    for r in range(6):
        off = 0 if r % 2 == 0 else -bw // 2
        for c in range(-1, 5):
            x = x0 + off + c * bw; y = y0 + r * bh
            xa, xb = max(x, x0), min(x + bw, x0 + 4 * bw + 0)
            if xb - xa < 10: continue
            d.rectangle((xa * s, y * s, xb * s, (y + bh) * s), fill=BRANCO, outline=PRETO, width=6 * s)
    # rachadura (aparece com p)
    pts = [(390, 120), (360, 190), (405, 250), (350, 320), (400, 390), (370, 492)]
    n = max(2, int(len(pts) * min(1, p * 1.5)))
    for w, col in ((26, BRANCO), (9, AZUL)):
        d.line([(x * s, y * s) for x, y in pts[:n]], fill=col, width=w * s, joint="curve")
    # luz saindo
    if p > 0.6:
        rays(d, 378 * s, 300 * s, 40 * s, 90 * s, 5, -40, 40, AZUL, 6 * s)
    d.line((60 * s, 500 * s, 700 * s, 500 * s), fill=PRETO, width=LW)
    return finish(im)

def chave(d, cx, cy, ang, L, col, s):
    """chave: argola + haste + dentes, girada 'ang' graus em torno da argola"""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    R = lambda x, y: (cx + (x * ca - y * sa) * s, cy + (x * sa + y * ca) * s)
    r = L * 0.22
    d.ellipse((cx - r * s, cy - r * s, cx + r * s, cy + r * s), outline=col, width=int(16 * s))
    d.line([R(r, 0), R(L, 0)], fill=col, width=int(18 * s))
    for k, (x, h) in enumerate([(L * 0.78, 38), (L * 0.92, 52)]):
        d.line([R(x, 0), R(x, h)], fill=col, width=int(18 * s))

def il_biblia_celular(p=1.0):
    im, d = canvas(); s = S2
    q = ease(p / 0.6)
    # Bíblia fechada, deixada de lado (cinza)
    x0, y0 = 120, 250
    d.rounded_rectangle((x0 * s, y0 * s, (x0 + 230) * s, (y0 + 290) * s), 18 * s, fill=(236, 238, 242), outline=CINZA, width=LW)
    d.rectangle(((x0 + 108) * s, (y0 + 60) * s, (x0 + 122) * s, (y0 + 170) * s), fill=CINZA)
    d.rectangle(((x0 + 75) * s, (y0 + 92) * s, (x0 + 155) * s, (y0 + 106) * s), fill=CINZA)
    for k in range(3):  # poeira
        d.arc(((x0 + 40 + k * 60) * s, (y0 - 50) * s, (x0 + 80 + k * 60) * s, (y0 - 10) * s), 200, 340, fill=CINZA, width=5 * s)
    # celular em destaque (sobe)
    cx, top = 520, 70 + 40 * (1 - q)
    d.rounded_rectangle(((cx - 110) * s, top * s, (cx + 110) * s, (top + 440) * s), 34 * s, fill=BRANCO, outline=PRETO, width=LW)
    d.rounded_rectangle(((cx - 36) * s, (top + 20) * s, (cx + 36) * s, (top + 33) * s), 6 * s, fill=PRETO)
    for k in range(3):
        y = top + 70 + k * 100
        d.rounded_rectangle(((cx - 85) * s, y * s, (cx + 85) * s, (y + 70) * s), 14 * s, outline=AZUL if k % 2 == 0 else PRETO, width=6 * s)
        d.ellipse(((cx - 70) * s, (y + 18) * s, (cx - 36) * s, (y + 52) * s), fill=AZUL if k % 2 == 0 else PRETO)
    d.ellipse(((cx + 60) * s, (top - 30) * s, (cx + 140) * s, (top + 50) * s), fill=AZUL)
    d.text(((cx + 100) * s, (top + 10) * s), "99+", font=IN("Black", 30 * s), fill=BRANCO, anchor="mm")
    return finish(im)

def il_escudo(p=1.0):
    im, d = canvas(); s = S2; cx = 380 * s
    q = ease(p / 0.6)
    rays(d, cx, 300 * s, 220 * s + 20 * s * q, 270 * s + 30 * s * q, 11, 10, 170, AZUL, 7 * s)
    pts = [(-170, 80), (0, 40), (170, 80), (160, 300), (0, 500), (-160, 300)]
    sh = [(cx + x * s, y * s) for x, y in pts]
    d.polygon(sh, fill=BRANCO); d.line(sh + [sh[0]], fill=PRETO, width=LW, joint="curve")
    # Bíblia aberta pequena dentro do escudo
    L = [(0, 200), (-40, 185), (-110, 195), (-115, 330), (-40, 320), (0, 335)]
    R = [(-x, y) for x, y in L]
    for P in (L, R):
        pp = [(cx + x * s, y * s) for x, y in P]; d.polygon(pp, fill=BRANCO); d.line(pp + [pp[0]], fill=AZUL, width=10 * s, joint="curve")
    d.line((cx, 200 * s, cx, 335 * s), fill=AZUL, width=10 * s)
    d.rectangle((cx + 52 * s, 225 * s, cx + 64 * s, 290 * s), fill=AZUL); d.rectangle((cx + 35 * s, 243 * s, cx + 81 * s, 255 * s), fill=AZUL)
    return finish(im)

ILUS = {"biblia_celular": lambda k: il_biblia_celular(p=k / 1.0), "escudo": lambda k: il_escudo(p=k / 1.0), "biblia": lambda k: il_biblia(rot=math.sin(k * 2) * 3)}

# ---------------- lista "sem tempo para" ----------------
def lista_img(t):
    im = Image.new("RGBA", (W, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    a = ease((t - LISTA_A) / 0.25)
    hd = Image.new("RGBA", (W, 130), (0, 0, 0, 0)); hdd = ImageDraw.Draw(hd)
    hdd.text((W / 2, 65), "A PALAVRA DO SENHOR É", font=IN("Black", 66), fill=BRANCO, anchor="mm")
    place(im, soft_shadow(hd, r=14, op=0.7), W / 2, 40, a)
    for k, (tk, txt) in enumerate(LISTA):
        q = ease((t - tk) / 0.25)
        if q <= 0: continue
        f = IN("Black", 58); tw = d.textlength(txt, font=f)
        row = Image.new("RGBA", (520, 120), (0, 0, 0, 0)); rd = ImageDraw.Draw(row)
        rd.rounded_rectangle((0, 0, row.width - 1, 119), 30, fill=BRANCO)
        rd.ellipse((26, 28, 90, 92), fill=AZUL)
        rd.line([(42, 61), (54, 74), (75, 47)], fill=BRANCO, width=8, joint="curve")
        rd.text((115, 62), txt, font=f, fill=PRETO, anchor="lm")
        # risco atravessando a palavra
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
    return marca.fim_card(t, FIM_A, "NÃO DEIXE SUA", "BÍBLIA PARA TRÁS.", sub="Venha ao culto · Qui 20h · Dom 19h")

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
    for a, b, il, tit, sub, ref, etq in INS:
        if a <= t < b:
            fr = insert_card(a, t, ILUS[il](t - a), tit, sub, ref)
            if etq:
                d = ImageDraw.Draw(fr); d.rectangle((0, 310, W, 380), fill=BRANCO)
                spaced(d, (W / 2, 330), etq, IN("Bold", 30), AZUL, 9)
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

SFX = ([("boom", a + 0.02) for a, *_ in BIG] + [("whoosh", a - 0.12) for a, *_ in INS if a > 0.2] +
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
