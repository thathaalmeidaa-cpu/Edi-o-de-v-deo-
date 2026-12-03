"""Motion 'Mapeamento gatinho passo a passo' — só animação + voz da aula (IMG_0960).
uso: v6_motion.py audio|sfx|info|prev t1,t2|(frames no stdout)"""
import sys, math, subprocess, json, os
_a = sys.argv; sys.argv = [_a[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
sys.argv = _a
import numpy as np
V = "/home/user/Edi-o-de-v-deo-/edita-ai/v6/"; SRC = V + "narracao.m4a"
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

RANGES = [(0.0, 11.12), (11.52, 52.35)]
W_ORIG = [("Você", 0.40), ("sabe", 0.94), ("fazer", 1.16), ("o", 1.42), ("mapeamento", 1.6), ("gatinho?", 2.02), ("Então,", 2.78), ("presta", 3.06), ("atenção", 3.36),
    ("que", 3.66), ("eu", 3.82), ("vou", 3.9), ("te", 4.0), ("ensinar", 4.1), ("passo", 4.3), ("a", 4.62), ("passo.", 4.78),
    ("Primeiro,", 5.54), ("você", 6.02), ("posiciona", 6.18), ("o", 6.7), ("pad", 6.76), ("para", 7.04), ("proteger", 7.26), ("os", 7.74), ("cílios", 8.0), ("inferiores.", 8.22),
    ("Agora", 9.0), ("você", 9.16), ("vai", 9.46), ("marcar", 9.58), ("o", 9.94), ("início", 10.12), ("do", 10.36), ("olho,", 10.6),
    ("que", 11.56), ("é", 12.04), ("o", 12.18), ("primeiro", 12.24), ("fio", 12.54), ("saudável", 12.86), ("da", 13.46), ("sua", 13.64), ("cliente,", 13.8),
    ("e", 14.38), ("o", 14.58), ("final", 14.68), ("do", 14.92), ("olho,", 15.18), ("que", 15.52), ("é", 15.6), ("o", 15.72), ("último", 15.84), ("fio", 16.08), ("saudável.", 16.4),
    ("No", 17.52), ("gatinho,", 17.8), ("o", 18.15), ("maior", 18.2), ("tamanho", 18.48), ("fica", 18.9), ("no", 19.22), ("final", 19.4), ("do", 19.64), ("olho.", 19.92),
    ("Então,", 20.66), ("no", 21.06), ("final", 21.18), ("da", 21.48), ("íris,", 21.72), ("que", 22.12), ("é", 22.2), ("a", 22.28), ("parte", 22.34), ("colorida", 22.54), ("do", 23.04), ("olho,", 23.22),
    ("até", 23.46), ("o", 23.84), ("final", 24.02), ("você", 24.3), ("vai", 24.64), ("colocar", 24.76), ("o", 25.06), ("maior", 25.32), ("fio.", 25.52),
    ("Por", 26.0), ("exemplo,", 26.28), ("aqui", 26.6), ("eu", 27.0), ("vou", 27.64), ("usar", 27.78), ("o", 28.3), ("fio", 28.68), ("12.", 29.0),
    ("O", 29.68), ("restante", 30.5), ("você", 30.88), ("vai", 31.14), ("dividir", 31.32), ("em", 32.16), ("quatro", 32.86), ("quadrantes", 33.24),
    ("e", 33.9), ("vai", 34.08), ("descendo", 34.3), ("a", 34.98), ("numeração", 35.1), ("de", 35.62), ("1", 35.86), ("em", 36.02), ("1.", 36.16),
    ("Então,", 36.36), ("onde", 36.58), ("você", 36.82), ("colocou", 37.04), ("12,", 37.4), ("no", 37.68), ("próximo", 37.84), ("quadrante", 38.12), ("é", 38.56), ("o", 38.72), ("11,", 38.84),
    ("no", 39.1), ("próximo", 39.3), ("10,", 39.66), ("no", 40.0), ("próximo", 40.26), ("o", 40.58), ("9.", 40.92),
    ("Deu", 41.6), ("para", 42.18), ("entender?", 42.32), ("Assim", 42.6), ("ficou", 43.4), ("fácil,", 43.68), ("né?", 44.06),
    ("Então", 44.28), ("já", 44.58), ("salva", 44.74), ("esse", 45.1), ("vídeo", 45.26), ("para", 45.46), ("quando", 45.62), ("você", 45.78), ("for", 46.06), ("fazer", 46.18),
    ("a", 46.4), ("sua", 46.54), ("cliente,", 46.66), ("você", 47.36), ("ter", 47.76), ("uma", 48.04), ("cola", 48.74), ("de", 49.44), ("como", 49.54), ("fazer", 49.74),
    ("esse", 50.08), ("efeito.", 50.52), ("E", 50.92), ("já", 51.18), ("segue", 51.32), ("esse", 51.56), ("perfil!", 51.78)]
KEY = {"mapeamento", "gatinho", "pad", "cílios", "inferiores", "início", "final", "último", "primeiro", "olho", "maior", "íris", "colorida",
       "12", "11", "10", "9", "quadrantes", "quatro", "salva", "segue", "efeito"}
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
    nb = W_ORIG[i + 1][1] if i + 1 < len(W_ORIG) else 52.2
    WORDS.append((w, m(a), min(m(nb), m(a) + 0.9)))
def at(word, n=0): return [a for w, a, _ in WORDS if w.rstrip(".,!?:") == word][n]

def build_audio():
    ins, fc, lab = [], [], []
    for i, (a, b) in enumerate(SEG):
        d = b - a; ins += ["-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", SRC]
        fo = 0.15 if i == len(SEG) - 1 else 0.02
        fc.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={d - fo:.3f}:d={fo}[a{i}]"); lab.append(f"[a{i}]")
    fc.append("".join(lab) + f"concat=n={len(SEG)}:v=0:a=1,highpass=f=90,afftdn=nf=-30,acompressor=threshold=-24dB:ratio=3:attack=5:release=120,apad=whole_dur={DUR}[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[a]", "-ar", "48000", V + "voz_motion2.wav"], check=True)

# ---------------- tempos-chave ----------------
T_PAD = at("pad"); T_INI = at("início"); T_FIN = at("final"); T_GAT = at("gatinho", 1); T_IRIS = at("íris"); T_MAIOR = at("maior", 1)
T_12A = at("12"); T_QUAD = at("quadrantes"); T_DESC = at("descendo"); T_FIM = at("Deu"); T_SALVA = at("salva"); T_SEGUE = at("segue")
NUMS = {12: at("12", 1), 11: at("11"), 10: at("10"), 9: at("9")}
STEPS = [(T_PAD - 1.2, "PASSO 1", "Posicione o ", "pad"), (T_INI - 1.1, "PASSO 2", "Marque o ", "início e o final"),
         (T_GAT - 0.3, "PASSO 3", "Defina o ", "maior tamanho"), (at("dividir") - 0.1, "PASSO 4", "Divida em ", "quadrantes"),
         (T_DESC - 0.1, "PASSO 5", "Desça de ", "1 em 1"), (T_FIM - 0.1, "PRONTO", "Efeito ", "gatinho"), (T_SALVA - 0.1, None, None, None)]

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
_T = (U_IRIS - U_INI) / 3
ZONES = {9: (U_INI, U_INI + _T), 10: (U_INI + _T, U_INI + 2 * _T), 11: (U_INI + 2 * _T, U_IRIS), 12: (U_IRIS, U_FIN)}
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
    a, b = ZONES[n]; L = (50 + 22 * (n - 9)) * p; k = 5 if n != 12 else 6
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
    for tt, us in ((T_QUAD, [U_INI + _T, U_INI + 2 * _T]),):
        if t >= tt - 0.05:
            p = ease((t - tt + 0.05) / 0.3)
            for u in us:
                x, y = upper(u); nx, ny = normal(u)
                d.line([(x - nx * 10, y - ny * 10), (x + nx * 90 * p, y + ny * 90 * p)], fill=C_GUIDE, width=4)
    # números + fios
    first12 = T_12A
    for n in (12, 11, 10, 9):
        tn = first12 if n == 12 else NUMS[n]
        if t >= tn - 0.05:
            p = ease((t - tn + 0.05) / 0.3); lashes(d, n, p)
            a, b = ZONES[n]; u = (a + b) / 2; x, y = upper(u); nx, ny = normal(u)
            L = 50 + 22 * (n - 9) + 50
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
    d.text((w / 2, 150), "e siga o perfil", font=PFI(66), fill=CARAMELO, anchor="mm")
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

SFX = [("whoosh", 0.0, .2), ("whoosh", T_PAD, .18), ("pop", T_INI, .2), ("pop", T_FIN, .2), ("whoosh", T_GAT, .18), ("pop", T_IRIS, .18),
       ("pop", T_12A, .22), ("tique", T_QUAD, .25)] + [("pop", NUMS[n], .2) for n in (12, 11, 10, 9)] + [("ding", T_SALVA, .22)]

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
