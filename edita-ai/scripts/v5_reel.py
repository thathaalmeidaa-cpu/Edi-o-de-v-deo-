"""Reels de ensinamento (IMG_0960) no padrão aprovado do 'Mapeamento Gatinho'.
uso: v5_reel.py A|B base|audio|sfx|info|prev t1,t2|render-frames"""
import sys, math, subprocess, json
REEL = sys.argv[1]; _a = sys.argv; sys.argv = [_a[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
sys.argv = _a
import numpy as np
V = "/home/user/Edi-o-de-v-deo-/edita-ai/v5/"; SRC = V + "brutos/IMG_0960.mov"
CARAMELO = (168, 116, 63)

# ---------------- textos (fala corrigida, tempos do original) ----------------
if REEL == "A":
    RANGE = (83.30, 106.45); OUT = "inicio_menor_que_9"
    W_ORIG = [("Aqui,", 83.36), ("que", 83.92), ("é", 84.2), ("o", 84.26), ("início,", 84.36), ("a", 84.78), ("gente", 85.04), ("precisa", 85.18),
        ("fazer", 85.54), ("sempre", 85.86), ("menor", 86.28), ("que", 87.14), ("9.", 87.62), ("Então", 87.88), ("8,", 88.34), ("pode", 89.16),
        ("descer", 89.82), ("mais:", 90.18), ("7,", 90.42), ("6.", 91.16), ("Ele", 91.42), ("tem", 91.84), ("que", 92.12), ("ser", 92.26),
        ("menor", 92.46), ("que", 92.72), ("9.", 93.02), ("Por", 93.24), ("quê?", 93.5), ("Porque", 94.1), ("senão", 94.34), ("ele", 94.5),
        ("fica", 94.62), ("muito", 94.7), ("artificial.", 94.86), ("Quando", 96.08), ("a", 96.22), ("cliente", 96.3), ("abre", 96.66),
        ("o", 96.94), ("olho,", 97.12), ("vai", 97.4), ("pegar", 97.98), ("aqui", 98.22), ("em", 98.5), ("cima,", 98.64), ("se", 98.92),
        ("for", 99.36), ("muito", 99.52), ("grande.", 99.68), ("Então", 100.0), ("o", 100.58), ("nosso", 100.88), ("cílio,", 101.12),
        ("ele", 101.5), ("começa", 101.64), ("assim,", 102.02), ("menor,", 102.38), ("e", 102.72), ("vai", 103.0), ("aumentando.", 103.08),
        ("Então", 103.58), ("a", 104.0), ("gente", 104.08), ("precisa", 104.18), ("fazer", 104.56), ("desse", 104.96), ("jeito", 105.32),
        ("para", 105.58), ("ficar", 105.76), ("mais", 105.92), ("natural.", 106.16)]
    KEY = {"início", "9", "8", "7", "6", "menor", "artificial", "olho", "grande", "aumentando", "natural"}
    HOOK_PILL = "DICA DE MAPEAMENTO"; HOOK1 = [("Por que o início", 0)]; HOOK2 = [("nunca passa do ", 0), ("9", 1), ("?", 0)]
    CENTER = lambda t: 0.52
else:
    RANGE = (4.25, 30.95); OUT = "como_comecar_mapeamento"
    W_ORIG = [("Como", 4.3), ("que", 4.54), ("a", 4.7), ("gente", 4.78), ("vai", 4.86), ("marcar?", 5.12), ("A", 6.06), ("sua", 6.14),
        ("cliente", 6.24), ("chegou.", 6.62), ("A", 8.18), ("gente", 8.38), ("vai", 8.48), ("fazer", 8.62), ("esse", 8.8), ("mapeamento,", 9.22),
        ("que", 10.82), ("a", 11.04), ("gente", 11.06), ("vai", 11.16), ("usar", 11.32), ("o", 11.42), ("pad.", 11.64), ("O", 12.02), ("que", 12.1),
        ("é", 12.16), ("o", 12.3), ("pad?", 12.38), ("O", 12.7), ("que", 12.76), ("a", 12.86), ("gente", 13.04), ("usa", 13.16), ("para", 13.4),
        ("proteger", 13.6), ("os", 14.0), ("cílios", 14.24), ("de", 14.5), ("baixo.", 14.6), ("Então", 15.68), ("a", 15.88), ("gente", 15.94),
        ("vai", 16.04), ("marcar", 16.24), ("aqui", 16.64), ("o", 17.0), ("primeiro", 17.3), ("fio", 17.56), ("bom", 17.88), ("da", 18.08),
        ("cliente,", 18.2), ("que", 18.74), ("é", 18.84), ("o", 18.92), ("início", 18.98), ("do", 19.24), ("olho.", 19.5), ("E", 21.38),
        ("o", 21.78), ("último", 21.88), ("fio", 22.12), ("bom", 22.44), ("da", 22.66), ("cliente,", 22.82), ("que", 23.34), ("é", 23.36),
        ("o", 23.44), ("final", 23.54), ("do", 23.74), ("olho.", 24.1), ("Então,", 25.66), ("marcamos.", 26.06), ("E", 26.92), ("aí", 27.08),
        ("você", 27.18), ("vai", 27.36), ("definir", 27.54), ("o", 28.1), ("que", 28.22), ("você", 28.3), ("vai", 28.62), ("fazer:", 28.74),
        ("é", 29.02), ("um", 29.38), ("gatinho?", 29.48), ("É", 30.04), ("uma", 30.14), ("boneca?", 30.24)]
    KEY = {"marcar", "mapeamento", "pad", "cílios", "baixo", "primeiro", "início", "último", "final", "olho", "gatinho", "boneca"}
    HOOK_PILL = "MAPEAMENTO"; HOOK1 = [("Por onde ", 0), ("começar", 1), ("?", 0)]; HOOK2 = None
    CENTER = lambda t: 0.50 if t < 7.0 else 0.60

# ---------------- cortes automáticos pelas pausas ----------------
def speech_segments():
    a, b = RANGE
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", SRC, "-vn", "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(float) / 32768; hop = 160
    db = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + 480] ** 2)) + 1e-9) for i in range(0, len(x) - 480, hop)])
    sp = db > -47
    segs, start, last = [], None, None
    for i, s in enumerate(sp):
        t = a + i * 0.01
        if s:
            if start is None: start = t
            last = t
        elif start is not None and t - last > 0.32:
            segs.append((start, last)); start = None
    if start is not None: segs.append((start, last))
    out = []
    for s, e in segs:
        s, e = max(a, s - 0.07), min(b, e + 0.12)
        if out and s - out[-1][1] < 0.12: out[-1] = (out[-1][0], e)
        elif e - s > 0.12: out.append((s, e))
    return out
SEGS = json.load(open(V + f"segs_{REEL}.json")) if __import__("os").path.exists(V + f"segs_{REEL}.json") else None
if SEGS is None:
    SEGS = speech_segments(); json.dump(SEGS, open(V + f"segs_{REEL}.json", "w"))
ZL, ZH, YA = (1.28, 1.50, 0.0) if REEL == "A" else (1.45, 1.70, 0.03)
SEG, z = [], ZL
for i, (a, b) in enumerate(SEGS):
    if b - a >= 0.8 or i == 0: z = ZH if z == ZL else ZL
    SEG.append((a, b, z, CENTER(a - RANGE[0])))
OFF = []; acc = 0.0
for a, b, _, _ in SEG: OFF.append((a, b, a - acc)); acc += b - a
FALA = acc; TAIL = 2.2 if REEL == "A" else 3.6; DUR = round(FALA + TAIL, 2)
def m(t):
    for a, b, off in OFF:
        if t <= b + 1e-3: return max(a, t) - off
    return OFF[-1][1] - OFF[-1][2]
WORDS = []
for i, (w, a) in enumerate(W_ORIG):
    nb = W_ORIG[i + 1][1] if i + 1 < len(W_ORIG) else RANGE[1]
    WORDS.append((w, m(a), min(m(nb), m(a) + 0.9)))
def iskey(w): return w.rstrip(".,!?:") in KEY
def at(word, n=0): return [a for w, a, _ in WORDS if w.rstrip(".,!?:") == word][n]

# ---------------- base / áudio ----------------
def build_base():
    ins, fc, lab = [], [], []
    for i, (a, b, z, cx) in enumerate(SEG):
        d = b - a; n = int(round(d * 30)); ins += ["-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", SRC]
        fc.append(f"[{i}:v]scale=1620:2880:flags=lanczos,fps=30,zoompan=z='{z}+0.04*on/{max(n,1)}':x='max(0,min(iw-iw/zoom,iw*{cx}-iw/zoom/2))':y='ih*{YA}':d=1:s=1080x1920:fps=30,"
                  f"setsar=1,trim=duration={d:.3f},setpts=PTS-STARTPTS[v{i}]")
        lab.append(f"[v{i}]")
    fc.append("".join(lab) + f"concat=n={len(SEG)}:v=1:a=0,tpad=stop_mode=clone:stop_duration={TAIL},"
              "eq=contrast=1.04:saturation=0.95:gamma=1.04:brightness=0.015,colorbalance=rs=0.02:bs=-0.02:rm=0.015:bm=-0.02,"
              "vignette=PI/7,noise=alls=2:allf=t,format=yuv420p,scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24[v]")
    open(V + f"base_{REEL}.txt", "w").write(";\n".join(fc))
    cmd = (f"ffmpeg -v error -y -threads 4 {' '.join(ins)} -filter_complex_script {V}base_{REEL}.txt -map '[v]' -r 30 -f rawvideo -pix_fmt bgr24 - | "
           f"RET_FORCA=0.45 RET_SIGMA=22 python3 /home/user/Edi-o-de-v-deo-/edita-ai/scripts/v2_retoque_pipe.py | ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - "
           f"-vf 'scale=out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p' -c:v libx264 -crf 15 -preset fast -color_primaries bt709 -color_trc bt709 -colorspace bt709 {V}base_{REEL}.mp4")
    subprocess.run(cmd, shell=True, check=True)
def build_audio():
    ins, fc, lab = [], [], []
    for i, (a, b, _, _) in enumerate(SEG):
        d = b - a; ins += ["-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", SRC]
        fo = 0.15 if i == len(SEG) - 1 else 0.02
        fc.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={d - fo:.3f}:d={fo}[a{i}]"); lab.append(f"[a{i}]")
    fc.append("".join(lab) + f"concat=n={len(SEG)}:v=0:a=1,highpass=f=90,afftdn=nf=-30,acompressor=threshold=-24dB:ratio=3:attack=5:release=120,apad=whole_dur={DUR}[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[a]", "-ar", "48000", V + f"voz_{REEL}.wav"], check=True)

# ---------------- camada gráfica ----------------
scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(scrim)
for y in range(0, 260): sd.line([(0, y), (W, y)], fill=(14, 9, 6, int(90 * (1 - y / 260) ** 1.4)))
for y in range(980, H): sd.line([(0, y), (W, y)], fill=(14, 9, 6, int(238 * min(1, (y - 980) / 620) ** 1.05)))
def spaced(d, cx, y, txt, font, fill, track=6):
    w = sum(d.textlength(c, font=font) for c in txt) + track * (len(txt) - 1); x = cx - w / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + track
def pill_img(txt, size=30, bg=NUDE, fg=MARROM):
    f = IN("Bold", size); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); w = sum(tmp.textlength(c, font=f) for c in txt) + 5 * (len(txt) - 1)
    im = Image.new("RGBA", (int(w) + 72, size + 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=bg); spaced(d, im.width / 2, 15, txt, f, fg, 5); return im
def titulo(parts, size):
    f, fi = PF(size), PFI(int(size * 1.06)); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = sum(tmp.textlength(t, font=fi if a else f) for t, a in parts); asc, desc = f.getmetrics()
    im = Image.new("RGBA", (int(w) + 60, asc + desc + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 30
    for t, a in parts:
        d.text((x, 25 + asc), t, font=fi if a else f, fill=(CARAMELO if a else BRANCO) + (255,), anchor="ls"); x += d.textlength(t, font=fi if a else f)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((10, 6, 4, 170), (0, 4), im.split()[3])
    out = sh.filter(ImageFilter.GaussianBlur(8)); out.alpha_composite(im); return out
HOOK = [pill_img(HOOK_PILL), titulo(HOOK1, 84)] + ([titulo(HOOK2, 96)] if HOOK2 else [])

groups, cur = [], []
for w in WORDS:
    cur.append(w)
    if w[0][-1] in ".,!?:" or len(cur) == 4: groups.append(cur); cur = []
if cur: groups.append(cur)
cap_cache = {}
def caption(gi, wi):
    if (gi, wi) in cap_cache: return cap_cache[(gi, wi)]
    g = groups[gi]; fI, fK = IN("Bold", 60), PFI(74); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    toks = []
    for w, _, _ in g:
        core = w.rstrip(".,!?:")
        toks.append(core if core.isdigit() else (w.rstrip(",") if iskey(w) else w))
    sp = tmp.textlength(" ", font=fI); ws = [tmp.textlength(t, font=fK if iskey(t) else fI) for t in toks]
    im = Image.new("RGBA", (int(sum(ws) + sp * (len(toks) - 1)) + 60, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 30
    for i, t in enumerate(toks):
        k = iskey(t); col = CARAMELO if k else (NUDE if i == wi else BRANCO)
        if k and i == wi: col = (196, 140, 80)
        d.text((x, 92), t, font=fK if k else fI, fill=col + (255,), anchor="ls"); x += ws[i] + sp
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((10, 6, 4, 220), (0, 3), im.split()[3])
    out = sh.filter(ImageFilter.GaussianBlur(6)); out.alpha_composite(im); cap_cache[(gi, wi)] = out; return out
def cur_caption(t):
    for gi, g in enumerate(groups):
        a = g[0][1]; nxt = groups[gi + 1][0][1] if gi + 1 < len(groups) else g[-1][2] + 0.3
        if a - 0.04 <= t < min(nxt, g[-1][2] + 0.5):
            wi = max([i for i, (_, wa, _) in enumerate(g) if t >= wa - 0.03] or [0])
            return caption(gi, wi), ease((t - g[wi][1] + 0.03) / 0.12)
    return None, 1

def eye(d, x0, x1, by, lens, col_l=CARAMELO, prog=None, lid=BRANCO, wl=6):
    """desenha pálpebra + fios com comprimentos 'lens' (do canto interno p/ externo)"""
    pts = [(x0 + (x1 - x0) * i / 40, by - 52 * math.sin(math.pi * i / 40) ** 0.8) for i in range(41)]
    d.line(pts, fill=lid, width=5, joint="curve")
    n = len(lens)
    for k, L in enumerate(lens):
        p = 1 if prog is None else prog[k]
        if p <= 0: continue
        px, py = pts[int(3 + 34 * k / max(1, n - 1))]
        ang = math.radians(-115 + 50 * k / max(1, n - 1))
        d.line([(px, py), (px + L * p * math.cos(ang), py + L * p * math.sin(ang))], fill=col_l, width=wl)
    return pts

# ---- gráficos específicos ----
if REEL == "A":
    T9 = at("9"); T8, T7, T6 = at("8"), at("7"), at("6"); TPQ = at("Por"); TART = at("artificial"); TAUM = at("aumentando"); TNAT = at("natural")
    def card_inicio(t):
        w, h = 760, 300; c = card(w, h, 238); d = ImageDraw.Draw(c)
        spaced(d, w / 2, 26, "INÍCIO DO OLHO", IN("Bold", 26), NUDE, 6)
        d.text((w / 2, 130), "menor que 9", font=PFI(80), fill=CARAMELO, anchor="mm")
        xs = [w / 2 - 150, w / 2, w / 2 + 150]
        for (n, tn), x in zip(((8, T8), (7, T7), (6, T6)), xs):
            if t >= tn:
                p = ease((t - tn) / 0.25); d.text((x, 232), str(n), font=PF(int(60 * (0.7 + 0.3 * p))), fill=BRANCO + (int(255 * p),), anchor="mm")
        return c
    def card_comp(t):
        w, h = 860, 380; c = card(w, h, 238); d = ImageDraw.Draw(c)
        # esquerda: início grande (artificial)
        spaced(d, 215, 26, "INÍCIO GRANDE", IN("Bold", 24), NUDE, 4)
        eye(d, 80, 350, 230, [95, 92, 90, 92, 95], col_l=(150, 140, 135))
        # direita: começa menor e aumenta (natural)
        spaced(d, 645, 26, "COMEÇA MENOR", IN("Bold", 24), NUDE, 4)
        pa = ease((t - TAUM + 0.6) / 0.8) if t >= TAUM - 0.6 else 0
        eye(d, 510, 780, 230, [45, 60, 75, 88, 100], prog=[min(1, pa * 5 - k * 0.8) for k in range(5)])
        d.line([(430, 70), (430, 340)], fill=NUDE + (80,), width=2)
        if t >= TART:
            p = ease((t - TART) / 0.25); d.text((215, 310), "artificial", font=PFI(int(50 * (0.8 + 0.2 * p))), fill=(200, 190, 182, int(255 * p)), anchor="mm")
            r = 18; cx, cy = 215, 88
            d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=(214, 120, 110, int(255 * p)), width=7); d.line([(cx - r, cy + r), (cx + r, cy - r)], fill=(214, 120, 110, int(255 * p)), width=7)
        if t >= TNAT - 0.1:
            p = ease((t - TNAT + 0.1) / 0.25); d.text((645, 310), "natural", font=PFI(int(50 * (0.8 + 0.2 * p))), fill=CARAMELO + (int(255 * p),), anchor="mm")
            cx, cy = 645, 88; d.line([(cx - 22, cy), (cx - 6, cy + 18), (cx + 26, cy - 20)], fill=CARAMELO + (int(255 * p),), width=8)
        return c
    CARDS = [(T9 - 0.1, TPQ - 0.15, card_inicio, 1160), (TPQ - 0.05, FALA - 0.2, card_comp, 1120)]
    TAGS = []
else:
    TPAD = at("pad"); TINI = at("início"); TFIN = at("final"); TGAT = at("gatinho"); TBON = at("boneca"); TMAR = at("marcar", 1)
    def card_marca(t):
        w, h = 800, 350; c = card(w, h, 238); d = ImageDraw.Draw(c)
        spaced(d, w / 2, 26, "MARCAÇÃO", IN("Bold", 26), NUDE, 6)
        pts = eye(d, 140, 660, 230, [])
        for (lbl, tt, idx) in (("INÍCIO", TINI, 3), ("FINAL", TFIN, 37)):
            if t >= tt:
                p = ease((t - tt) / 0.3); px, py = pts[idx]
                r = 14 * p; d.ellipse((px - r, py - r, px + r, py + r), fill=CARAMELO)
                d.line([(px, py - 18), (px, py - 70 * p)], fill=CARAMELO, width=4)
                d.text((px, py - 92), lbl, font=IN("Bold", 30), fill=BRANCO + (int(255 * p),), anchor="mm")
        if t >= TGAT - 0.05:
            for k, (txt, tt) in enumerate((("GATINHO?", TGAT), ("BONECA?", TBON))):
                if t >= tt - 0.05:
                    p = ease((t - tt + 0.05) / 0.22); pi = pill_img(txt, 28)
                    pi = pi.resize((int(pi.width * (0.7 + 0.3 * p)), int(pi.height * (0.7 + 0.3 * p))))
                    c.alpha_composite(pi, (int(w / 2 + (-pi.width - 12 if k == 0 else 12)), 262))
        return c
    CARDS = [(TMAR - 0.1, FALA - 0.2, card_marca, 1150)]
    TAGS = [(TPAD - 0.05, TPAD + 2.4, pill_img("PAD = PROTEGE OS CÍLIOS DE BAIXO", 26), 1440)]

def cta():
    w, h = 860, 330; c = card(w, h, 244); d = ImageDraw.Draw(c)
    d.text((w / 2, 74), "Quer aprender comigo?", font=PF(58), fill=BRANCO, anchor="mm")
    d.text((w / 2, 150), "Me chame no Direct", font=PFI(66), fill=CARAMELO, anchor="mm")
    d.line([(220, 205), (w - 220, 205)], fill=NUDE + (110,), width=2)
    spaced(d, w / 2, 232, "CURSO DE EXTENSÃO DE CÍLIOS", IN("Bold", 26), NUDE, 5)
    d.text((w / 2, 292), "@thaisalmeidaabeauty", font=IN("SemiBold", 30), fill=(235, 228, 222), anchor="mm")
    return shadow(c)
def resumo():
    w, h = 880, 560; c = card(w, h, 244); d = ImageDraw.Draw(c)
    spaced(d, w / 2, 34, "PASSO A PASSO", IN("Bold", 28), NUDE, 6)
    passos = [("1", "Coloque o ", "pad"), ("2", "Marque o ", "início"), ("3", "Marque o ", "final"), ("4", "Escolha o ", "efeito")]
    for k, (n, a, b) in enumerate(passos):
        y = 96 + k * 72
        d.ellipse((90, y, 142, y + 52), fill=NUDE); d.text((116, y + 27), n, font=PF(34), fill=MARROM, anchor="mm")
        d.text((170, y + 40), a, font=IN("SemiBold", 40), fill=BRANCO, anchor="ls")
        d.text((170 + d.textlength(a, font=IN("SemiBold", 40)), y + 42), b, font=PFI(48), fill=CARAMELO, anchor="ls")
    d.line([(160, 400), (w - 160, 400)], fill=NUDE + (110,), width=2)
    d.text((w / 2, 448), "Comenta GATINHO ou BONECA", font=IN("Bold", 38), fill=BRANCO, anchor="mm")
    d.text((w / 2, 505), "que eu te mostro o próximo passo", font=PFI(40), fill=CARAMELO, anchor="mm")
    return shadow(c)
CTA, CTA_PAD = cta() if REEL == "A" else resumo()
CAP_Y = 1610

def frame_at(t):
    fr = scrim.copy()
    if t < 3.2:
        y = 1120
        for k, im in enumerate(HOOK):
            p = ease((t - 0.08 * k) / 0.35); a = min(p, 1 - max(0, (t - 3.0) / 0.2))
            if a > 0: place(fr, im, W / 2, y, a, dy=24 * (1 - p))
            y += im.height - (6 if k == 0 else 30)
    for a0, b0, im, y in TAGS:
        if a0 <= t <= b0:
            p = ease((t - a0) / 0.25); a = min(p, 1 - max(0, (t - b0 + 0.2) / 0.2)); place(fr, im, W / 2, y, a, scale=0.9 + 0.1 * p)
    for a0, b0, fn, y in CARDS:
        if a0 <= t <= b0 and t >= 3.0:
            p = ease((t - a0) / 0.35); a = min(p, 1 - max(0, (t - b0 + 0.25) / 0.25))
            sc, pad = shadow(fn(t)); place(fr, sc, W / 2, y - pad, a, dy=30 * (1 - p))
    if t < FALA:
        cap, p = cur_caption(t)
        if cap is not None: place(fr, cap, W / 2, CAP_Y, 1.0, scale=0.97 + 0.03 * p)
    if t >= FALA - 0.05:
        p = ease((t - FALA + 0.05) / 0.4); place(fr, CTA, W / 2, (1240 if REEL == "A" else 1020) - CTA_PAD, p, dy=40 * (1 - p))
    return fr

SFX = [("whoosh", 0.0, .22)] + [("whoosh", a0, .18) for a0, _, _, _ in CARDS] + [("pop", a0, .2) for a0, _, _, _ in TAGS] + [("ding", FALA, .22)]
if REEL == "A": SFX += [("pop", x, .2) for x in (T8, T7, T6)] + [("impacto", TART, .25), ("pop", TNAT, .2)]
else: SFX += [("pop", x, .2) for x in (TINI, TFIN, TGAT, TBON)]

if __name__ == "__main__":
    arg = sys.argv[2] if len(sys.argv) > 2 else ""
    if arg == "base": build_base(); sys.exit()
    if arg == "audio": build_audio(); print(DUR); sys.exit()
    if arg == "sfx": print(" ".join(f"{n}:{int(t*1000)}:{v}" for n, t, v in SFX)); sys.exit()
    if arg == "info": print(json.dumps({"DUR": DUR, "FALA": FALA, "nseg": len(SEG), "segs": [(round(a, 2), round(b, 2)) for a, b, _, _ in SEG]})); sys.exit()
    if arg == "prev":
        for ts in sys.argv[3].split(","): frame_at(float(ts)).save(V + f"prev{REEL}_{ts}.png")
        sys.exit()
    out = sys.stdout.buffer
    for i in range(int(round(DUR * FPS))): out.write(frame_at(i / FPS).tobytes())
