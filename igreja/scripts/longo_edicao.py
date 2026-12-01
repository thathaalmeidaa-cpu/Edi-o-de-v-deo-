"""Igreja · vídeos de ~1 min montados por ROTEIRO (config): começo, meio e fim.
uso: python3 longo_edicao.py BASE.mov PALAVRAS.json CONFIG.py [sfx | dur | prev t1,t2]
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
import ilustracoes as IL
GELO = (150, 200, 255)
CFG = {}; exec(open(_args[2]).read(), CFG)

# ---------------- palavras (com correções do roteiro) ----------------
_raw = json.load(open(_args[1])); WORDS = []; _skip = False
for k, w in enumerate(_raw):
    if _skip: _skip = False; continue
    t = CFG["FIX"].get(f'{w["w"]}@{int(w["a"])}', CFG["FIX"].get(w["w"], w["w"]))  # "palavra@segundo" vale só ali
    if t is None: continue
    if isinstance(t, tuple):  # ("+", nova): junta com a próxima palavra
        WORDS.append((t[1], w["a"], _raw[k + 1]["b"])); _skip = True; continue
    WORDS.append((t, w["a"], w["b"]))
BASE_DUR = WORDS[-1][2] + 0.4

def T(palavra, n=0, fim=False):
    xs = [(a, b) for w, a, b in WORDS if w.lower().strip(",.?!\"“”") == palavra]
    return xs[n][1] if fim else xs[n][0]
FALA_FIM = WORDS[-1][2]
EV = CFG["eventos"](T, FALA_FIM)
BIG, INS, LISTA = EV["BIG"], EV["INS"], EV.get("LISTAS", [])
LISTA_A, LISTA_B = -1, -1
FRIO_A, FRIO_B, FRIO = -1, -1, []
FIM_A = EV["FIM_A"]; DUR = FIM_A + 2.6
ILUS = {k: v for k, v in EV["ILUS"].items()}

def blocked(t):
    """legenda escondida quando há palavra grande, tela branca, lista ou 'frio'"""
    if any(a <= t < b for a, b, *_ in BIG) or any(a <= t < b for a, b, *_ in INS): return True
    if any(a <= t < b for a, b, *_ in LISTA) or t >= FIM_A: return True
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

# ---------------- lista "sem tempo para" ----------------
def lista_img(t, LA, LB, HEAD, ITENS):
    im = Image.new("RGBA", (W, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    a = 1.0 if LA == 0 else ease((t - LA) / 0.25)
    hd = Image.new("RGBA", (W, 130), (0, 0, 0, 0)); hdd = ImageDraw.Draw(hd)
    hs = 72
    while hdd.textlength(HEAD, font=IN("Black", hs)) > 980: hs -= 4
    hdd.text((W / 2, 65), HEAD, font=IN("Black", hs), fill=BRANCO, anchor="mm")
    place(im, soft_shadow(hd, r=14, op=0.7), W / 2, 40, a)
    rw = max(520, int(max(d.textlength(x, font=IN("Black", 58)) for _, x in ITENS)) + 200)
    for k, (tk, txt) in enumerate(ITENS):
        q = ease((t - tk) / 0.25)
        if q <= 0: continue
        f = IN("Black", 58); tw = d.textlength(txt, font=f)
        row = Image.new("RGBA", (rw, 120), (0, 0, 0, 0)); rd = ImageDraw.Draw(row)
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
    l1, l2 = EV["FIM"]
    return marca.fim_card(t, FIM_A, l1, l2, sub="Venha ao culto · Qui 20h · Dom 19h")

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
    for LA, LB, HEAD, ITENS in LISTA:
        if LA <= t < LB:
            al = 1 - max(0, (t - (LB - 0.15)) / 0.15)
            place(fr, lista_img(t, LA, LB, HEAD, ITENS), W / 2, 1390, al)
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
       [("pop", tk + 0.02) for *_, IT in LISTA for tk, _ in IT] + [("boom", tk) for tk in FRIO] + [("whoosh", FIM_A - 0.1), ("ding", FIM_A + 0.85)])

def read_frames(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", "eq=contrast=1.05:saturation=0.95", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield Image.frombytes("RGB", (W, H), b)

if __name__ == "__main__":
    base_path = _args[0]
    if len(_args) > 3 and _args[3] == "dur":
        print(round(DUR, 2)); sys.exit()
    if len(_args) > 3 and _args[3] == "sfx":
        print(" ".join(f"{n}:{int(t * 1000)}" for n, t in SFX)); sys.exit()
    if len(_args) > 4 and _args[3] == "prev":
        ts = sorted(float(x) for x in _args[4].split(",")); last = None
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
