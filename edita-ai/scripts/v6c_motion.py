"""Motion 'Mapeamento gatinho passo a passo' — só animação + voz da aula (IMG_0960).
uso: v6_motion.py audio|sfx|info|prev t1,t2|(frames no stdout)"""
import sys, math, subprocess, json, os
_a = sys.argv; sys.argv = [_a[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
sys.argv = _a
import numpy as np
V = "/home/user/Edi-o-de-v-deo-/edita-ai/v6/"; SRC = V + "narracao2.m4a"
CARAMELO, CREME2 = (168, 116, 63), (240, 230, 220)
CLARO = os.environ.get("TEMA", "claro") == "claro"
if CLARO:
    BG_IN, BG_OUT = (248, 241, 233), (226, 208, 190)
    C_LINE, C_PAD, C_PADL, C_GUIDE, C_LASH = (59, 36, 24), (253, 249, 245), (205, 180, 160), (150, 108, 76), (59, 36, 24)
    C_TEXT, C_ACTIVE, C_PILL_BG, C_PILL_FG, C_PADTXT = (59, 36, 24), (168, 116, 63), (59, 36, 24), (230, 207, 191), (150, 108, 76)
else:
    BG_IN, BG_OUT = (70, 44, 30), (16, 10, 7)
    C_LINE, C_PAD, C_PADL, C_GUIDE, C_LASH = (240, 230, 220), (230, 207, 191), (230, 207, 191), (230, 207, 191), (168, 116, 63)
    C_TEXT, C_ACTIVE, C_PILL_BG, C_PILL_FG, C_PADTXT = (255, 255, 255), (230, 207, 191), (230, 207, 191), (59, 36, 24), (59, 36, 24)

RANGES = [(1.95, 17.70), (17.88, 27.74), (28.24, 29.40), (31.30, 37.55), (46.08, 48.45), (50.35, 60.20), (60.65, 64.10), (64.45, 72.40)]
W_ORIG = [("Você", 2.06), ("sabe", 2.56), ("fazer", 2.84), ("o", 3.1), ("mapeamento", 3.24), ("gatinho?", 3.64), ("Se", 4.6), ("não", 4.82), ("sabe,", 4.94),
    ("presta", 5.42), ("atenção", 5.64), ("nesse", 6.02), ("vídeo,", 6.3), ("que", 6.62), ("eu", 6.76), ("vou", 6.82), ("te", 6.9), ("ensinar", 7.02), ("passo", 7.3), ("a", 7.7), ("passo.", 7.86),
    ("Primeira", 8.68), ("coisa:", 9.18), ("você", 9.66), ("tem", 9.74), ("que", 10.0), ("definir", 10.12), ("onde", 10.66), ("começa", 11.14), ("e", 11.78), ("onde", 11.9), ("termina", 12.04),
    ("o", 12.46), ("seu", 12.58), ("mapeamento.", 12.62), ("Então", 13.44), ("marca", 13.72), ("o", 14.0), ("primeiro", 14.06), ("fio", 14.32), ("bom", 14.56), ("da", 14.74), ("sua", 14.88), ("cliente", 15.0),
    ("e", 15.58), ("o", 16.0), ("último", 16.12), ("fio", 16.32), ("bom", 16.56), ("da", 16.74), ("sua", 16.88), ("cliente.", 17.02),
    ("No", 17.92), ("mapeamento", 18.22), ("gatinho,", 18.62), ("o", 19.22), ("maior", 19.36), ("tamanho", 19.52), ("fica", 20.04), ("sempre", 20.2), ("no", 20.92), ("final", 21.52), ("do", 21.82), ("olho.", 22.06),
    ("Então", 22.54), ("você", 22.8), ("vai", 23.04), ("marcar", 23.2), ("do", 23.66), ("final", 23.9), ("da", 24.34), ("íris", 24.64), ("até", 24.98), ("o", 25.3), ("final", 25.48), ("do", 25.74), ("olho.", 26.06),
    ("O", 26.8), ("que", 27.0), ("é", 27.12), ("íris?", 27.38), ("É", 28.26), ("o", 28.36), ("colorido", 28.46), ("do", 28.94), ("olho.", 29.16),
    ("Depois", 31.36), ("de", 31.66), ("marcar", 31.86), ("esse", 32.18), ("pedaço,", 32.44), ("defina", 33.02), ("qual", 33.26), ("a", 33.78), ("numeração", 34.02), ("você", 34.3), ("vai", 34.54), ("usar.", 34.68),
    ("Aqui", 35.44), ("eu", 35.7), ("vou", 35.8), ("dar", 35.9), ("o", 35.96), ("exemplo", 36.06), ("com", 36.34), ("a", 36.54), ("numeração", 36.6), ("12.", 37.04),
    ("O", 46.12), ("restante", 46.18), ("do", 46.54), ("quadrante,", 46.7), ("você", 47.06), ("vai", 47.34), ("dividir", 47.46), ("ele", 47.82), ("no", 47.96), ("meio.", 48.1),
    ("Você", 50.4), ("vai", 50.58), ("dividir", 50.68), ("no", 51.02), ("meio", 51.16), ("de", 51.36), ("novo,", 51.52), ("e", 51.88), ("no", 52.16), ("meio", 52.28), ("de", 52.5), ("novo.", 52.68),
    ("E", 53.38), ("descendo", 53.54), ("sempre", 53.92), ("de", 54.2), ("1", 54.52), ("em", 54.68), ("1.", 54.82), ("Então,", 55.04), ("onde", 55.26), ("está", 55.5), ("o", 55.6), ("12,", 55.68),
    ("depois", 56.0), ("o", 56.52), ("11,", 56.62), ("depois", 56.9), ("o", 57.26), ("10,", 57.48), ("depois", 57.74), ("o", 58.54), ("9,", 58.76), ("depois", 59.06), ("o", 59.52), ("8.", 59.82),
    ("Pronto!", 60.72), ("Esse", 60.92), ("é", 61.52), ("o", 61.64), ("seu", 61.72), ("mapeamento", 61.78), ("gatinho", 62.32), ("sem", 62.92), ("complicação.", 63.3),
    ("Gostou", 64.47), ("desse", 64.84), ("vídeo?", 65.04), ("Então", 65.38), ("já", 65.64), ("salva", 65.84), ("pra", 66.28), ("quando", 66.42), ("você", 66.64), ("for", 66.94), ("fazer", 67.24),
    ("esse", 67.84), ("mapeamento", 68.08), ("na", 68.54), ("sua", 68.72), ("cliente,", 68.86), ("você", 69.3), ("ter", 69.44), ("esse", 69.7), ("vídeo", 70.16), ("como", 70.38), ("referência", 70.58),
    ("e", 71.34), ("poder", 71.5), ("copiar!", 71.74)]
KEY = {"mapeamento", "gatinho", "início", "final", "último", "primeiro", "olho", "maior", "íris", "colorido", "numeração",
       "12", "11", "10", "9", "8", "meio", "dividir", "salva", "referência", "complicação"}
def iskey(w): return w.rstrip(".,!?:") in KEY

# cortes internos de pausa dentro de cada trecho
def cuts():
    out = []
    for a, b in RANGES:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", SRC, "-vn", "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.int16).astype(float) / 32768
        db = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + 480] ** 2)) + 1e-9) for i in range(0, len(x) - 480, 160)])
        sp = db > -47; segs, st, last = [], None, None
        for i, s in enumerate(sp):
            t = a + i * 0.01
            if s:
                st = t if st is None else st; last = t
            elif st is not None and t - last > 0.35: segs.append([st, last]); st = None
        if st is not None: segs.append([st, last])
        if not segs: segs = [[a, b]]
        segs[0][0] = a; segs[-1][1] = b
        for k in range(1, len(segs)): segs[k][0] -= 0.08
        for k in range(len(segs) - 1): segs[k][1] += 0.12
        out += [s for s in segs if s[1] - s[0] > 0.1]
    return out
SEG = [list(r) for r in RANGES]
OFF, acc = [], 0.0
for a, b in SEG: OFF.append((a, b, a - acc)); acc += b - a
FALA = acc; TAIL = 2.6; DUR = round(FALA + TAIL, 2)
def m(t):
    for a, b, off in OFF:
        if t <= b + 1e-3: return max(a, t) - off
    return OFF[-1][1] - OFF[-1][2]
WORDS = []
for i, (w, a) in enumerate(W_ORIG):
    nb = W_ORIG[i + 1][1] if i + 1 < len(W_ORIG) else 72.3
    WORDS.append((w, m(a), min(m(nb), m(a) + 0.9)))
def at(word, n=0): return [a for w, a, _ in WORDS if w.rstrip(".,!?:") == word][n]

def build_audio():
    ins, fc, lab = [], [], []
    for i, (a, b) in enumerate(SEG):
        d = b - a; ins += ["-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", SRC]
        fo = 0.15 if i == len(SEG) - 1 else 0.02
        fc.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={d - fo:.3f}:d={fo}[a{i}]"); lab.append(f"[a{i}]")
    fc.append("".join(lab) + f"concat=n={len(SEG)}:v=0:a=1,highpass=f=90,afftdn=nf=-30,acompressor=threshold=-24dB:ratio=3:attack=5:release=120,apad=whole_dur={DUR}[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[a]", "-ar", "48000", V + "voz_motion3.wav"], check=True)

# ---------------- tempos-chave ----------------
T_PAD = 9999; T_INI = at("primeiro"); T_FIN = at("último"); T_GAT = at("gatinho", 1); T_IRIS = at("íris"); T_MAIOR = at("até")
T_12A = at("12"); T_DIV1 = at("meio", 0); T_DIV2 = at("meio", 1); T_QUAD = T_DIV1; T_DESC = at("descendo"); T_FIM = at("Pronto"); T_SALVA = at("salva")
NUMS = {12: at("12", 1), 11: at("11"), 10: at("10"), 9: at("9"), 8: at("8")}
STEPS = [(at("Primeira") - 0.1, "PASSO 1", "Marque o ", "início e o final"), (at("No") - 0.1, "PASSO 2", "Defina o ", "maior tamanho"),
         (at("Depois") - 0.1, "PASSO 3", "Escolha a ", "numeração"), (at("restante") - 0.15, "PASSO 4", "Divida em ", "partes"),
         (T_DESC - 0.1, "PASSO 5", "Desça de ", "1 em 1"), (T_FIM - 0.1, "PRONTO", "Sem ", "complicação"), (T_SALVA - 0.1, None, None, None)]

# ---------------- desenho ----------------
BG = Image.new("RGBA", (W, H)); bd = ImageDraw.Draw(BG)
for r in range(1400, 0, -10):
    k = r / 1400; c = tuple(int(a * (1 - k) + b * k) for a, b in zip(BG_IN, BG_OUT)); bd.ellipse((W / 2 - r, 820 - r * 1.15, W / 2 + r, 820 + r * 1.15), fill=c + (255,))
CX, CY, EW = W / 2, 900, 820
X0, X1 = CX - EW / 2, CX + EW / 2
def upper(u): return (X0 + EW * u, CY - 170 * math.sin(math.pi * u) ** 0.85 - 40 * u ** 3)
def lower(u): return (X0 + EW * u, CY + 95 * math.sin(math.pi * u) ** 1.1 - 40 * u ** 3)
IR = 118; ICX, ICY = CX - 10, CY - 30
U_INI, U_FIN, U_IRIS = 0.06, 0.965, (ICX + IR - X0) / EW
_H = (U_IRIS - U_INI) / 4
ZONES = {8: (U_INI, U_INI + _H), 9: (U_INI + _H, U_INI + 2 * _H), 10: (U_INI + 2 * _H, U_INI + 3 * _H), 11: (U_INI + 3 * _H, U_IRIS), 12: (U_IRIS, U_FIN)}
def normal(u):
    (x1, y1), (x2, y2) = upper(max(0, u - 0.01)), upper(min(1, u + 0.01)); dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1
    return dy / L, -dx / L
EYE_MASK = Image.new("L", (W, H), 0)
ImageDraw.Draw(EYE_MASK).polygon([upper(i / 80) for i in range(81)] + [lower(1 - i / 80) for i in range(81)], fill=255)

def draw_eye(fr, t):
    d = ImageDraw.Draw(fr)
    p = ease((t - 0.25) / 1.3)
    if p <= 0: return
    n = int(80 * p)
    # íris (dentro do olho)
    if p > 0.5:
        ir = Image.new("RGBA", (W, H), (0, 0, 0, 0)); idr = ImageDraw.Draw(ir); a = int(255 * min(1, (p - 0.5) * 2))
        idr.ellipse((ICX - IR, ICY - IR, ICX + IR, ICY + IR), fill=(92, 60, 38, a)); idr.ellipse((ICX - 52, ICY - 52, ICX + 52, ICY + 52), fill=(28, 18, 12, a))
        idr.ellipse((ICX - 60, ICY - 70, ICX - 30, ICY - 40), fill=(255, 255, 255, int(a * 0.8)))
        m_ = EYE_MASK.copy(); ir.putalpha(ImageChops.multiply(ir.split()[3], m_)); fr.alpha_composite(ir)
    d = ImageDraw.Draw(fr)
    d.line([upper(i / 80) for i in range(n + 1)], fill=C_LINE, width=7, joint="curve")
    d.line([lower(i / 80) for i in range(n + 1)], fill=C_LINE + (200,), width=4, joint="curve")
    if p >= 1: d.line([upper(1), (upper(1)[0] + 70, upper(1)[1] - 46)], fill=C_LINE, width=7)  # puxadinho gatinho
from PIL import ImageChops

def draw_pad(fr, t):
    if t < T_PAD - 0.1: return
    p = ease((t - T_PAD + 0.1) / 0.5)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    top = [(x, y + 24) for x, y in (lower(0.04 + 0.92 * i / 60) for i in range(61))]
    bot = [(x, y + 24 + 150 * math.sin(math.pi * (0.04 + 0.92 * (60 - i) / 60)) ** 0.9) for i, (x, y) in enumerate(lower(0.04 + 0.92 * (60 - i) / 60) for i in range(61))]
    ld.polygon(top + bot, fill=C_PAD + (int(235 * p),), outline=C_PADL + (int(255 * p),), width=3)
    off = int(120 * (1 - p)); fr.alpha_composite(lay, (0, off))
    if t < T_INI - 1.0:
        a = min(1, (t - T_PAD) / 0.3, (T_INI - 1.0 - t) / 0.3)
        if a > 0: ImageDraw.Draw(fr).text((CX, CY + 175 + off), "PAD", font=IN("ExtraBold", 40), fill=C_PADTXT + (int(255 * a),), anchor="mm")

def marker(d, u, label, p, up=150):
    x, y = upper(u); nx, ny = normal(u)
    d.ellipse((x - 14 * p, y - 14 * p, x + 14 * p, y + 14 * p), fill=CARAMELO)
    ex, ey = x + nx * up * p, y + ny * up * p
    d.line([(x, y), (ex, ey)], fill=CARAMELO, width=4)
    if p > 0.5: d.text((ex, ey - 28), label, font=IN("Bold", 30), fill=C_TEXT + (int(255 * (p - 0.5) * 2),), anchor="mm")

def lashes(d, n, p):
    a, b = ZONES[n]; L = (46 + 20 * (n - 8)) * p; k = 4 if n != 12 else 6
    for j in range(k):
        u = a + (b - a) * (j + 0.5) / k; x, y = upper(u); nx, ny = normal(u)
        tilt = 0.25 + 0.5 * u; dx, dy = nx + tilt, ny - 0.1; ll = math.hypot(dx, dy); dx, dy = dx / ll, dy / ll
        d.line([(x, y), (x + dx * L, y + dy * L)], fill=C_LASH, width=5)

def draw_map(fr, t):
    d = ImageDraw.Draw(fr)
    # início / final (somem quando começa a numeração)
    fade = 1 - max(0, min(1, (t - T_QUAD + 0.3) / 0.4))
    if t >= T_INI and fade > 0: marker(d, U_INI, "INÍCIO", ease((t - T_INI) / 0.35) * fade)
    if t >= T_FIN and fade > 0: marker(d, U_FIN, "FINAL", ease((t - T_FIN) / 0.35) * fade)
    # fim da íris (linha tracejada)
    if t >= T_IRIS - 0.1:
        p = ease((t - T_IRIS + 0.1) / 0.35); x = ICX + IR
        for y in range(int(CY - 300), int(CY + 120), 22): d.line([(x, y), (x, min(y + 12, CY + 120))], fill=C_GUIDE + (int(200 * p),), width=3)
        if t < T_QUAD: d.text((x, CY - 320), "FIM DA ÍRIS", font=IN("Bold", 26), fill=C_GUIDE + (int(255 * p),), anchor="mm")
    # destaque da zona do maior tamanho
    if t >= T_MAIOR - 0.1:
        p = ease((t - T_MAIOR + 0.1) / 0.4); a, b = ZONES[12]
        pts = [upper(a + (b - a) * i / 20) for i in range(21)]
        d.line([(x + normal(a + (b - a) * i / 20)[0] * 26, y + normal(a + (b - a) * i / 20)[1] * 26) for i, (x, y) in enumerate(pts)][: max(2, int(21 * p))], fill=C_GUIDE, width=6, joint="curve")
    # divisões
    for tt, us in ((T_DIV1, [U_INI + 2 * _H]), (T_DIV2, [U_INI + _H, U_INI + 3 * _H])):
        if t >= tt - 0.05:
            p = ease((t - tt + 0.05) / 0.3)
            for u in us:
                x, y = upper(u); nx, ny = normal(u)
                d.line([(x - nx * 10, y - ny * 10), (x + nx * 90 * p, y + ny * 90 * p)], fill=C_GUIDE, width=4)
    # números + fios
    first12 = T_12A
    for n in (12, 11, 10, 9, 8):
        tn = first12 if n == 12 else NUMS[n]
        if t >= tn - 0.05:
            p = ease((t - tn + 0.05) / 0.3); lashes(d, n, p)
            a, b = ZONES[n]; u = (a + b) / 2; x, y = upper(u); nx, ny = normal(u)
            L = 46 + 20 * (n - 8) + 50
            pop = 1 + 0.25 * math.sin(math.pi * min(1, (t - (NUMS[n] if n != 12 or t > NUMS[12] else tn)) / 0.3)) if t < (NUMS[n] + 0.3) else 1
            f = PF(int((64 if n == 12 else 54) * max(1, pop)))
            d.text((x + nx * L + 14, y + ny * L - 6), str(n), font=f, fill=(CARAMELO if n == 12 else C_TEXT) + (int(255 * p),), anchor="mm")

def spaced(d, cx, y, txt, font, fill, track=6):
    w = sum(d.textlength(c, font=font) for c in txt) + track * (len(txt) - 1); x = cx - w / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + track
def pill_img(txt, size=30):
    f = IN("Bold", size); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); w = sum(tmp.textlength(c, font=f) for c in txt) + 5 * (len(txt) - 1)
    im = Image.new("RGBA", (int(w) + 72, size + 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=C_PILL_BG); spaced(d, im.width / 2, 15, txt, f, C_PILL_FG, 5); return im
def titulo(parts, size):
    f, fi = PF(size), PFI(int(size * 1.06)); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = sum(tmp.textlength(t, font=fi if a else f) for t, a in parts); asc, desc = f.getmetrics()
    im = Image.new("RGBA", (int(w) + 60, asc + desc + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 30
    for t, a in parts: d.text((x, 25 + asc), t, font=fi if a else f, fill=(CARAMELO if a else C_TEXT) + (255,), anchor="ls"); x += d.textlength(t, font=fi if a else f)
    return im
HOOK = [pill_img("MAPEAMENTO GATINHO"), titulo([("Passo a ", 0), ("passo", 1)], 100)]
STEP_IMG = [(a, (pill_img(k, 28), titulo([(t1, 0), (t2, 1)], 66)) if k else None) for a, k, t1, t2 in STEPS]

groups, cur = [], []
for w in WORDS:
    cur.append(w)
    if w[0][-1] in ".,!?:" or len(cur) == 4: groups.append(cur); cur = []
if cur: groups.append(cur)
cap_cache = {}
def caption(gi, wi):
    if (gi, wi) in cap_cache: return cap_cache[(gi, wi)]
    g = groups[gi]; fI, fK = IN("Bold", 58), PFI(72); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    toks = [(w.rstrip(".,!?:") if w.rstrip(".,!?:").isdigit() else (w.rstrip(",") if iskey(w) else w)) for w, _, _ in g]
    sp = tmp.textlength(" ", font=fI); ws = [tmp.textlength(t, font=fK if iskey(t) else fI) for t in toks]
    im = Image.new("RGBA", (int(sum(ws) + sp * (len(toks) - 1)) + 60, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 30
    for i, t in enumerate(toks):
        k = iskey(t); col = CARAMELO if k else (C_ACTIVE if i == wi else C_TEXT)
        if k and i == wi: col = (196, 140, 80) if not CLARO else (130, 84, 42)
        d.text((x, 92), t, font=fK if k else fI, fill=col + (255,), anchor="ls"); x += ws[i] + sp
    cap_cache[(gi, wi)] = im; return im
def cur_caption(t):
    for gi, g in enumerate(groups):
        a = g[0][1]; nxt = groups[gi + 1][0][1] if gi + 1 < len(groups) else g[-1][2] + 0.3
        if a - 0.04 <= t < min(nxt, g[-1][2] + 0.5):
            wi = max([i for i, (_, wa, _) in enumerate(g) if t >= wa - 0.03] or [0]); return caption(gi, wi), ease((t - g[wi][1] + 0.03) / 0.12)
    return None, 1

def cta():
    w, h = 860, 340; c = card(w, h, 244); d = ImageDraw.Draw(c)
    if CLARO: d.rounded_rectangle((0, 0, w - 1, h - 1), radius=28, fill=(59, 36, 24, 250))
    d.text((w / 2, 74), "Salve este vídeo", font=PF(60), fill=BRANCO, anchor="mm")
    d.text((w / 2, 150), "e use como referência", font=PFI(62), fill=CARAMELO, anchor="mm")
    d.text((w / 2, 222), "@thaisalmeidaabeauty", font=IN("SemiBold", 34), fill=(235, 228, 222), anchor="mm")
    d.line([(220, 262), (w - 220, 262)], fill=NUDE + (110,), width=2)
    spaced(d, w / 2, 284, "CURSO: ME CHAME NO DIRECT", IN("Bold", 26), NUDE, 5)
    return shadow(c)
CTA, CTA_PAD = cta()
LOGO = None
try:
    LOGO = Image.open("/home/user/Edi-o-de-v-deo-/edita-ai/feedback/capa_antiga.jpg").crop((690, 15, 1005, 112)).convert("L")
except Exception: pass

def frame_at(t):
    fr = BG.copy()
    # olho (sobe um pouco no final para dar lugar ao CTA)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_pad(lay, t); draw_eye(lay, t); draw_map(lay, t)
    sc = 1.0
    if t >= T_SALVA - 0.1:
        q = ease((t - T_SALVA + 0.1) / 0.5); sc = 1 - 0.28 * q; lay = lay.resize((int(W * sc), int(H * sc)), Image.LANCZOS)
        fr.alpha_composite(lay, (int((W - lay.width) / 2), int(-120 * q + (H - lay.height) * 0.25)))
    else: fr.alpha_composite(lay)
    # topo: gancho / passo atual
    if t < STEPS[0][0]:
        y = 230
        for k, im in enumerate(HOOK):
            p = ease((t - 0.08 * k) / 0.4); a = min(p, 1 - max(0, (t - STEPS[0][0] + 0.25) / 0.25))
            if a > 0: place(fr, im, W / 2, y, a, dy=20 * (1 - p))
            y += im.height - 4
    for i, (a0, imgs) in enumerate(STEP_IMG[:-1]):
        b0 = STEP_IMG[i + 1][0]
        if a0 <= t < b0:
            p = ease((t - a0) / 0.35); a = min(p, 1 - max(0, (t - b0 + 0.25) / 0.25))
            place(fr, imgs[0], W / 2, 230, a, dy=16 * (1 - p)); place(fr, imgs[1], W / 2, 300, a, dy=24 * (1 - p))
    if t < FALA:
        cap, p = cur_caption(t)
        if cap is not None: place(fr, cap, W / 2, 1600, 1.0, scale=0.97 + 0.03 * p)
    if t >= T_SALVA - 0.1:
        p = ease((t - T_SALVA + 0.1) / 0.45); place(fr, CTA, W / 2, 1130 - CTA_PAD, p, dy=40 * (1 - p))
    return fr

SFX = [("whoosh", 0.0, .2), ("pop", T_INI, .2), ("pop", T_FIN, .2), ("whoosh", T_GAT, .18), ("pop", T_IRIS, .18),
       ("pop", T_12A, .22), ("tique", T_QUAD, .25)] + [("pop", NUMS[n], .2) for n in (12, 11, 10, 9, 8)] + [("tique", T_DIV2, .25)] + [("ding", T_SALVA, .22)]

if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "audio": build_audio(); print(DUR); sys.exit()
    if arg == "sfx": print(" ".join(f"{n}:{int(t*1000)}:{v}" for n, t, v in SFX)); sys.exit()
    if arg == "info": print(json.dumps({"DUR": DUR, "FALA": FALA, "nseg": len(SEG), "steps": [round(s[0], 2) for s in STEPS], "nums": NUMS, "t12a": T_12A})); sys.exit()
    if arg == "prev":
        for ts in sys.argv[2].split(","): frame_at(float(ts)).save(V + f"mprev_{ts}.png")
        sys.exit()
    out = sys.stdout.buffer
    for i in range(int(round(DUR * FPS))): out.write(frame_at(i / FPS).convert("RGB").tobytes())
