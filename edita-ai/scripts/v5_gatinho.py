"""Reels 'Mapeamento Gatinho' — edição cinematográfica no padrão da marca.
uso: v5_gatinho.py base | audio | prev t1,t2 | (sem args → frames RGBA no stdout)"""
import sys, math, subprocess, json
_a = sys.argv; sys.argv = [_a[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
sys.argv = _a
V = "/home/user/Edi-o-de-v-deo-/edita-ai/v5/"; SRC = V + "brutos/IMG_1929.mov"
CARAMELO = (168, 116, 63)

# trechos mantidos (tempo original): (ini, fim, zoom, centro_x)
SEG = [(0.00, 6.62, 1.40, 0.60), (7.36, 10.72, 1.70, 0.56), (12.22, 15.62, 1.45, 0.58), (16.05, 17.85, 1.70, 0.60),
       (18.12, 18.42, 1.70, 0.62), (19.33, 22.06, 1.45, 0.58), (22.58, 24.80, 1.70, 0.55), (25.22, 26.02, 1.45, 0.55),
       (26.38, 28.92, 1.70, 0.56), (29.22, 29.92, 1.45, 0.55), (30.78, 31.42, 1.70, 0.55), (32.73, 33.52, 1.45, 0.55),
       (35.18, 35.72, 1.70, 0.56), (38.22, 38.74, 1.45, 0.68), (38.74, 39.45, 1.45, 0.68)]
OFF = []; acc = 0.0
for a, b, z, cx in SEG: OFF.append((a, b, a - acc)); acc += b - a
FALA = acc - (39.45 - 38.74); TAIL = 1.6; DUR = round(acc + TAIL, 2)
def m(t):
    for a, b, off in OFF:
        if t <= b + 1e-3: return max(a, t) - off
    return OFF[-1][1] - OFF[-1][2]

W_ORIG = [("A", 0.02), ("gente", 0.08), ("vai", 0.14), ("deixar", 0.36), ("o", 0.78), ("final", 1.38), ("do", 1.70), ("olho", 1.96), ("destacado.", 2.12),
    ("Então", 3.54), ("a", 3.66), ("gente", 3.70), ("vai", 3.74), ("colocar", 3.90), ("o", 4.24), ("maior", 4.52), ("tamanho", 4.70),
    ("do", 5.24), ("final", 5.44), ("da", 5.72), ("íris", 5.96), ("para", 6.40), ("o", 7.48), ("final", 7.56), ("do", 7.76), ("olho.", 7.98),
    ("Íris", 8.62), ("é", 8.98), ("o", 9.20), ("colorido", 9.32), ("do", 9.76), ("olho.", 9.92), ("Então", 10.28), ("aqui.", 10.36),
    ("Marquei", 12.24), ("aqui.", 12.72), ("Imagina", 13.22), ("que", 13.48), ("aqui", 13.66), ("eu", 13.94), ("vou", 14.06), ("colocar", 14.12),
    ("meu", 14.34), ("tamanho", 14.54), ("12.", 14.76),
    ("O", 16.06), ("restante", 16.18), ("eu", 16.62), ("vou", 16.78), ("dividir", 16.84), ("no", 17.20), ("meio,", 17.32), ("dividir", 18.13),
    ("no", 19.40), ("meio", 19.84), ("de", 20.06), ("novo", 20.24), ("e", 20.56), ("no", 21.10), ("meio", 21.24), ("de", 21.42), ("novo.", 21.58),
    ("Vão", 22.60), ("dar", 22.82), ("uma", 23.00), ("média", 23.20), ("de", 23.42), ("quatro", 23.62), ("quadrantes,", 23.98),
    ("quase", 25.25), ("sempre.", 25.50),
    ("E", 26.44), ("a", 26.54), ("gente", 26.58), ("vai", 26.70), ("descendo", 26.90), ("de", 27.32), ("1", 27.56), ("em", 27.74), ("1.", 27.86),
    ("Então", 28.04), ("aqui,", 28.12), ("12,", 28.50), ("11,", 29.25), ("10,", 30.80), ("9,", 32.75), ("8.", 35.20), ("Entendeu?", 38.25)]
WORDS = []
for i, (w, a) in enumerate(W_ORIG):
    nb = W_ORIG[i + 1][1] if i + 1 < len(W_ORIG) else 38.72
    WORDS.append((w, m(a), min(m(nb), m(a) + 0.9)))
KEY = {"final", "olho", "destacado", "maior", "íris", "Íris", "colorido", "12", "11", "10", "9", "8", "quadrantes", "meio", "quatro"}
def iskey(w): return w.rstrip(".,!?") in KEY

# ---------------- base (cortes + enquadramento + cor + retoque) ----------------
def build_base():
    ins, fc, lab = [], [], []
    for i, (a, b, z, cx) in enumerate(SEG):
        d = b - a; n = int(round(d * 30)); ins += ["-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", SRC]
        z1 = z + 0.04  # push-in lento dentro do trecho
        fc.append(f"[{i}:v]scale=1620:2880:flags=lanczos,fps=30,"
                  f"zoompan=z='{z}+({z1}-{z})*on/{max(n,1)}':x='max(0,min(iw-iw/zoom,iw*{cx}-iw/zoom/2))':y='ih*0.03':d=1:s=1080x1920:fps=30,"
                  f"setsar=1,trim=duration={d:.3f},setpts=PTS-STARTPTS[v{i}]")
        lab.append(f"[v{i}]")
    fc.append("".join(lab) + f"concat=n={len(SEG)}:v=1:a=0,tpad=stop_mode=clone:stop_duration={TAIL},"
              "eq=contrast=1.04:saturation=0.95:gamma=1.04:brightness=0.015,colorbalance=rs=0.02:bs=-0.02:rm=0.015:bm=-0.02,"
              "vignette=PI/7,noise=alls=2:allf=t,format=yuv420p,scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24[v]")
    open(V + "base.txt", "w").write(";\n".join(fc))
    cmd = (f"ffmpeg -v error -y -threads 4 {' '.join(ins)} -filter_complex_script {V}base.txt -map '[v]' -r 30 -f rawvideo -pix_fmt bgr24 - | "
           f"RET_FORCA=0.45 RET_SIGMA=22 python3 /home/user/Edi-o-de-v-deo-/edita-ai/scripts/v2_retoque_pipe.py | ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - "
           f"-vf 'scale=out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p' -c:v libx264 -crf 15 -preset fast "
           f"-color_primaries bt709 -color_trc bt709 -colorspace bt709 {V}base.mp4")
    subprocess.run(cmd, shell=True, check=True)

def build_audio():
    ins, fc, lab = [], [], []
    for i, (a, b, z, cx) in enumerate(SEG):
        d = b - a; ins += ["-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", SRC]
        mute = ",volume=0" if a >= 38.74 else ""
        fo = 0.12 if abs(b - 38.74) < 1e-3 else 0.02
        fc.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={d - fo:.3f}:d={fo}{mute}[a{i}]")
        lab.append(f"[a{i}]")
    fc.append("".join(lab) + f"concat=n={len(SEG)}:v=0:a=1,highpass=f=90,afftdn=nf=-30,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,apad=whole_dur={DUR}[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[a]", "-ar", "48000", V + "voz.wav"], check=True)

# ---------------- camada gráfica ----------------
scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(scrim)
for y in range(0, 260): sd.line([(0, y), (W, y)], fill=(14, 9, 6, int(90 * (1 - y / 260) ** 1.4)))
for y in range(980, H): sd.line([(0, y), (W, y)], fill=(14, 9, 6, int(238 * min(1, (y - 980) / 620) ** 1.05)))

def spaced(d, cx, y, txt, font, fill, track=6):
    w = sum(d.textlength(c, font=font) for c in txt) + track * (len(txt) - 1); x = cx - w / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + track
def pill_img(txt, size=30):
    f = IN("Bold", size); tw = ImageDraw.Draw(Image.new("RGBA", (1, 1))); w = sum(tw.textlength(c, font=f) for c in txt) + 5 * (len(txt) - 1)
    im = Image.new("RGBA", (int(w) + 72, size + 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=NUDE); spaced(d, im.width / 2, 15, txt, f, MARROM, 5); return im

def titulo(parts, size):
    f, fi = PF(size), PFI(int(size * 1.06)); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = sum(tmp.textlength(t, font=fi if a else f) for t, a in parts); asc, desc = f.getmetrics()
    im = Image.new("RGBA", (int(w) + 60, asc + desc + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 30
    for t, a in parts:
        d.text((x, 25 + asc), t, font=fi if a else f, fill=(CARAMELO if a else BRANCO) + (255,), anchor="ls"); x += d.textlength(t, font=fi if a else f)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((10, 6, 4, 170), (0, 4), im.split()[3])
    out = sh.filter(ImageFilter.GaussianBlur(8)); out.alpha_composite(im); return out
HOOK = [pill_img("MAPEAMENTO GATINHO"), titulo([("Como destacar o ", 0)], 82), titulo([("final do olho", 1)], 96)]

# legenda: grupos de até 4 palavras, palavra falada em nude, palavras-chave em Playfair caramelo
groups, cur = [], []
for w in WORDS:
    cur.append(w)
    if w[0][-1] in ".,!?" or len(cur) == 4: groups.append(cur); cur = []
if cur: groups.append(cur)
cap_cache = {}
def caption(gi, wi):
    if (gi, wi) in cap_cache: return cap_cache[(gi, wi)]
    g = groups[gi]; fI, fK = IN("Bold", 60), PFI(74); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    toks = [(w.rstrip(",.") if iskey(w) and w.rstrip(",.!?").isdigit() else (w.rstrip(",") if iskey(w) else w)) for w, _, _ in g]
    sp = tmp.textlength(" ", font=fI)
    ws = [tmp.textlength(t, font=fK if iskey(t) else fI) for t in toks]
    tw = sum(ws) + sp * (len(toks) - 1)
    im = Image.new("RGBA", (int(tw) + 60, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 30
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
            p = ease((t - g[wi][1] + 0.03) / 0.12); return caption(gi, wi), p
    return None, 1

def at(word, n=0): return [a for w, a, _ in WORDS if w.rstrip(".,!?") == word][n]
T_IRIS = at("Íris"); T_12 = at("12"); T_QUAD = at("Vão"); NUMS = [(n, at(str(n), 1 if n == 12 else 0)) for n in (12, 11, 10, 9, 8)]
T_FIM = FALA

# diagrama do olho (cartão)
def olho(t):
    w, h = 820, 360; c = card(w, h, 236); d = ImageDraw.Draw(c)
    spaced(d, w / 2, 24, "MAPEAMENTO GATINHO", IN("Bold", 26), NUDE, 6)
    x0, x1, by = 120, 680, 300
    pts = [(x0 + (x1 - x0) * i / 60, by - 70 * math.sin(math.pi * i / 60) ** 0.8 - 10 * (i / 60) ** 2) for i in range(61)]
    d.line(pts, fill=BRANCO, width=6, joint="curve")
    d.line([pts[-1], (x1 + 46, by - 30)], fill=BRANCO, width=6)          # puxadinho do gatinho
    qa = ease((t - T_QUAD) / 0.5) if t >= T_QUAD else 0
    nd = dict(NUMS)
    for k, n in enumerate((8, 9, 10, 11, 12)):
        px, py = pts[int(6 + 54 * k / 4)]
        if qa > 0: d.ellipse((px - 6, py - 6, px + 6, py + 6), fill=NUDE + (int(255 * qa),))
        ts = T_12 if (n == 12 and t < nd[12]) else nd[n]
        if t >= ts:
            p = ease((t - ts) / 0.25); L = (70 + 22 * (n - 8)) * p
            ang = math.radians(-100 + (n - 8) * 9)
            ex, ey = px + L * math.cos(ang), py + L * math.sin(ang)
            d.line([(px, py), (ex, ey)], fill=CARAMELO, width=8)
            if p > 0.6:
                fnt = PF(44) if n == 12 else PF(36)
                d.text((ex + 10 * math.cos(ang), ey - 26), str(n), font=fnt, fill=(CARAMELO if n == 12 else BRANCO), anchor="mm")
    return c

def iris_tag():
    return pill_img("ÍRIS = PARTE COLORIDA DO OLHO", 26)
IRIS = iris_tag()

def cta(t, t0):
    w, h = 860, 330; c = card(w, h, 244); d = ImageDraw.Draw(c)
    d.text((w / 2, 74), "Quer aprender comigo?", font=PF(58), fill=BRANCO, anchor="mm")
    d.text((w / 2, 150), "Me chame no Direct", font=PFI(66), fill=CARAMELO, anchor="mm")
    d.line([(220, 205), (w - 220, 205)], fill=NUDE + (110,), width=2)
    spaced(d, w / 2, 232, "CURSO DE EXTENSÃO DE CÍLIOS", IN("Bold", 26), NUDE, 5)
    d.text((w / 2, 292), "@thaisalmeidaabeauty", font=IN("SemiBold", 30), fill=(235, 228, 222), anchor="mm")
    return c

CAP_Y = 1610
DIA_A, DIA_B = T_12 - 0.1, T_FIM - 0.25
def frame_at(t):
    fr = scrim.copy()
    if t < 3.2:  # gancho
        y = 1120
        for k, im in enumerate(HOOK):
            p = ease((t - 0.08 * k) / 0.35); a = min(p, 1 - max(0, (t - 3.0) / 0.2))
            if a > 0: place(fr, im, W / 2, y, a, dy=24 * (1 - p))
            y += im.height - (6 if k == 0 else 30)
    if T_IRIS - 0.05 <= t <= T_IRIS + 2.0:
        p = ease((t - T_IRIS + 0.05) / 0.25); a = min(p, 1 - max(0, (t - T_IRIS - 1.8) / 0.2)); place(fr, IRIS, W / 2, 1440, a, scale=0.9 + 0.1 * p)
    if DIA_A <= t <= DIA_B:
        p = ease((t - DIA_A) / 0.35); a = min(p, 1 - max(0, (t - DIA_B + 0.25) / 0.25))
        sc, pad = shadow(olho(t)); place(fr, sc, W / 2, 1180 - pad, a, dy=30 * (1 - p))
    if t < T_FIM:
        cap, p = cur_caption(t)
        if cap is not None: place(fr, cap, W / 2, CAP_Y, 1.0, scale=0.97 + 0.03 * p)
    if t >= T_FIM - 0.1:
        p = ease((t - T_FIM + 0.1) / 0.4); sc, pad = shadow(cta(t, T_FIM)); place(fr, sc, W / 2, 1240 - pad, p, dy=40 * (1 - p))
    return fr

SFX = [("whoosh", 0.0, .22), ("pop", T_IRIS, .22), ("whoosh", DIA_A, .2)] + [("pop", tn, .22) for n, tn in NUMS] + [("ding", T_FIM, .22)]

if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "base": build_base(); sys.exit()
    if arg == "audio": build_audio(); print(DUR); sys.exit()
    if arg == "sfx": print(" ".join(f"{n}:{int(t*1000)}:{v}" for n, t, v in SFX)); sys.exit()
    if arg == "info": print(json.dumps({"DUR": DUR, "FALA": FALA, "iris": T_IRIS, "t12": T_12, "quad": T_QUAD, "nums": NUMS})); sys.exit()
    if arg == "prev":
        for ts in sys.argv[2].split(","): frame_at(float(ts)).save(V + f"prev_{ts}.png")
        sys.exit()
    out = sys.stdout.buffer
    for i in range(int(round(DUR * FPS))): out.write(frame_at(i / FPS).tobytes())
