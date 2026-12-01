"""WL Transportes · anúncio de fretes e mudanças (rascunho sem narração).
Paleta: azul-marinho / azul vivo / cinza / branco. Uso: python3 wl_build.py [prev t1,t2,...]"""
import sys, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

B = "/home/user/Edi-o-de-v-deo-/edita-ai/wl/"
R = B + "brutos/"
W, H, FPS = 1080, 1920, 30
INTER = "/usr/share/fonts/opentype/inter/"
IN = lambda w, s: ImageFont.truetype(INTER + f"Inter-{w}.otf", s)
NAVY = (9, 27, 54); AZUL = (30, 118, 255); AZUL_C = (120, 180, 255)
CINZA = (150, 160, 176); CINZA_C = (222, 227, 234); BRANCO = (255, 255, 255); ZAP = (37, 211, 102)

# (fonte, início no original, duração, zoom final)
SEG = [("wl6.mp4", 0.20, 2.4, 1.00),   # equipe WL no caminhão carregado
       ("wl6.mp4", 3.60, 2.2, 1.08),   # levando o micro-ondas
       ("wl2.mp4", 0.10, 2.3, 1.00),   # vista de cima, móvel nas costas
       ("wl6.mp4", 18.6, 3.0, 1.06),   # banqueta rosa até a garagem
       ("wl3.mp4", 2.60, 2.4, 1.06),   # mesa entrando no caminhão (recorte sem crianças)
       (None, 0, 3.9, 1.0)]            # cartão final
T0 = [0.0]
for s in SEG: T0.append(T0[-1] + s[2])
DUR = T0[-1]

def ease(p):
    p = max(0.0, min(1.0, p)); return 1 - (1 - p) ** 3

def shadow(img, r=18, op=0.35, dy=8):
    pad = r * 2
    out = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    a = img.split()[3].point(lambda v: int(v * op))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 255)); sh.putalpha(a)
    out.alpha_composite(sh, (pad, pad + dy)); out = out.filter(ImageFilter.GaussianBlur(r))
    out.alpha_composite(img, (pad, pad)); return out, pad

def place(fr, img, cx, y, alpha=1.0, dx=0, dy=0, scale=1.0):
    if alpha <= 0: return
    if scale != 1.0: img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.BICUBIC)
    if alpha < 1:
        img = img.copy(); img.putalpha(img.split()[3].point(lambda v: int(v * alpha)))
    fr.alpha_composite(img, (int(cx - img.width / 2 + dx), int(y + dy)))

def tw(txt, f): return ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(txt, font=f)

def spaced(d, cx, y, txt, font, fill, track=6, anchor_left=False):
    w = sum(d.textlength(c, font=font) for c in txt) + track * (len(txt) - 1)
    x = cx if anchor_left else cx - w / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + track
    return w

def pill(txt, bg=AZUL, col=BRANCO, size=34, track=5):
    f = IN("ExtraBold", size)
    w = int(sum(tw(c, f) for c in txt) + track * (len(txt) - 1)) + 64; h = size + 34
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=bg)
    spaced(d, w / 2, 13, txt, f, col, track); return im

def line(parts, size):
    """parts: [(texto, destaque?)] -> linha branca com palavras em azul itálico."""
    fN, fA = IN("ExtraBold", size), IN("ExtraBoldItalic", size)
    w = int(sum(tw(t, fA if a else fN) for t, a in parts)) + 12
    asc, desc = fN.getmetrics()
    im = Image.new("RGBA", (w, asc + desc + 6), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 0
    for t, a in parts:
        f = fA if a else fN
        d.text((x + 3, 4), t, font=f, fill=(0, 0, 0, 110)); d.text((x, 0), t, font=f, fill=AZUL_C if a else BRANCO)
        x += tw(t, f)
    return im

def pin(s=60, col=AZUL):
    im = Image.new("RGBA", (s, int(s * 1.35)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=col); d.polygon([(5, s * 0.62), (s - 5, s * 0.62), (s / 2, s * 1.33)], fill=col)
    d.ellipse((s * 0.3, s * 0.3, s * 0.7, s * 0.7), fill=BRANCO); return im

def card(w, h, a=235):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=34, fill=NAVY + (a,))
    d.rounded_rectangle((0, 0, 14, h - 1), radius=7, fill=AZUL)  # filete azul à esquerda
    return im

def speed(d, x, y, n=3, ln=120, col=AZUL, p=1.0):
    for i in range(n):
        L = ln * (1 - i * 0.25) * p
        d.rounded_rectangle((x - L, y + i * 20, x, y + i * 20 + 8), radius=4, fill=col)

# ---------- sombras (padrão: leve em cima, forte embaixo) ----------
scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(scrim)
for y in range(0, 380): sd.line([(0, y), (W, y)], fill=NAVY + (int(70 * (1 - y / 380) ** 1.5),))
for y in range(950, H): sd.line([(0, y), (W, y)], fill=(4, 12, 26, int(230 * ((y - 950) / (H - 950)) ** 1.1)))

# ---------- 1) gancho ----------
HK_TAG = pill("FRETES E MUDANÇAS")
HK_L1 = line([("Vai se mudar em", False)], 82)
_bh = line([("BH", True), ("?", False)], 190)
_p = pin(78)
HK_L2 = Image.new("RGBA", (_bh.width + 110, _bh.height), (0, 0, 0, 0)); HK_L2.alpha_composite(_p, (0, 52)); HK_L2.alpha_composite(_bh, (106, 0))
def hook(fr, t):
    out = 1 - max(0, (t - (T0[1] - 0.18)) / 0.18)
    for im, t0, y in ((HK_TAG, 0.0, 1180), (HK_L1, 0.12, 1270), (HK_L2, 0.28, 1360)):
        p = ease((t - t0) / 0.28)
        if p > 0: place(fr, im, W / 2, y, min(p, out), dx=-140 * (1 - p))

# ---------- 2) frase ----------
FR1 = line([("Do frete ", False), ("pequeno", True)], 84)
FR2 = line([("à mudança ", False), ("completa", True)], 84)
def frase(fr, t):
    a, b = T0[1], T0[2]
    out = 1 - max(0, (t - (b - 0.15)) / 0.15)
    for im, t0, y in ((FR1, a + 0.05, 1300), (FR2, a + 0.35, 1405)):
        p = ease((t - t0) / 0.3)
        if p > 0: place(fr, im, W / 2, y, min(p, out), dy=40 * (1 - p))

# ---------- 3) checklist (slogan da própria logo) ----------
ITENS = ["Confiança", "Agilidade", "Segurança"]
def checklist(t, t0):
    w, h = 820, 420
    c = card(w, h); d = ImageDraw.Draw(c)
    spaced(d, 64, 40, "WL TRANSPORTES", IN("Bold", 28), CINZA, 7, anchor_left=True)
    d.line([(64, 92), (w - 64, 92)], fill=CINZA + (90,), width=2)
    for i, txt in enumerate(ITENS):
        ti = t0 + 0.35 + i * 0.45
        if t < ti: continue
        q = ease((t - ti) / 0.22); pa = min(1, (t - ti) / 0.22)
        y0 = 120 + i * 96; x0 = 64 - 30 * (1 - q)
        d.ellipse((x0, y0 + 8, x0 + 60, y0 + 68), fill=AZUL + (int(60 + 195 * pa),))
        if pa >= 1: d.line([(x0 + 16, y0 + 39), (x0 + 27, y0 + 50), (x0 + 45, y0 + 27)], fill=BRANCO, width=7, joint="curve")
        d.text((x0 + 92, y0 + 8), txt, font=IN("ExtraBold", 56), fill=BRANCO + (int(255 * q),))
    return c

# ---------- 4) região ----------
def regiao(t, t0):
    w, h = 860, 250
    c = card(w, h); d = ImageDraw.Draw(c)
    p = ease((t - t0 - 0.1) / 0.3); bounce = 1 - abs(math.sin(min(1, (t - t0) / 0.5) * math.pi)) * 0.25
    pi_ = pin(76); c.alpha_composite(pi_, (60, int(84 - 40 * (1 - p) * bounce)))
    spaced(d, 170, 52, "ATENDEMOS", IN("Bold", 30), CINZA, 7, anchor_left=True)
    d.text((168, 92), "BH e região", font=IN("ExtraBold", 64), fill=BRANCO)
    d.text((168, 160), "metropolitana", font=IN("ExtraBoldItalic", 64), fill=AZUL_C)
    return c

# ---------- 5) cartão final ----------
logo = Image.open(R + "logo.jpg").convert("RGB").crop((40, 170, 1225, 880))
LOGO = logo.resize((860, int(860 * logo.height / logo.width)), Image.LANCZOS).convert("RGBA")
def zap_icon(s=64):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=ZAP)
    d.ellipse((s * .2, s * .2, s * .8, s * .8), outline=BRANCO, width=max(3, s // 14))
    d.polygon([(s * .2, s * .86), (s * .26, s * .62), (s * .42, s * .76)], fill=BRANCO)
    d.ellipse((s * .37, s * .37, s * .63, s * .63), fill=BRANCO); return im
ZI = zap_icon(70)
NUMS = ["(31) 98714-0818", "(31) 98428-2919"]
end_bg = Image.new("RGBA", (W, H), NAVY + (255,)); ed = ImageDraw.Draw(end_bg)
for y in range(H): ed.line([(0, y), (W, y)], fill=(int(9 + 10 * y / H), int(27 + 22 * y / H), int(54 + 40 * y / H), 255))
_st = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _sd = ImageDraw.Draw(_st)
for i in range(7):  # faixas diagonais de velocidade
    x = -300 + i * 260; _sd.polygon([(x, H), (x + 60, H), (x + 760, 0), (x + 700, 0)], fill=(255, 255, 255, 9))
end_bg.alpha_composite(_st)
def final(fr, t, t0):
    k = t - t0
    fr.alpha_composite(end_bg)
    d = ImageDraw.Draw(fr)
    # logo num cartão branco
    p = ease(k / 0.35)
    lc = Image.new("RGBA", (940, LOGO.height + 80), (0, 0, 0, 0)); ld = ImageDraw.Draw(lc)
    ld.rounded_rectangle((0, 0, lc.width - 1, lc.height - 1), radius=40, fill=LOGO.getpixel((4, 4))[:3] + (255,))
    lc.alpha_composite(LOGO, (40, 40)); sc, pad = shadow(lc, r=26, op=0.5)
    place(fr, sc, W / 2, 250 - pad, p, scale=0.92 + 0.08 * p)
    y_tag = 250 + lc.height + 50
    if k > 0.3:
        q = ease((k - 0.3) / 0.3)
        t1 = Image.new("RGBA", (W, 60), (0, 0, 0, 0)); spaced(ImageDraw.Draw(t1), W / 2, 6, "CONFIANÇA  •  AGILIDADE  •  SEGURANÇA", IN("Bold", 32), CINZA_C, 5)
        place(fr, t1, W / 2, y_tag, q)
    # chamada + números
    y = y_tag + 120
    if k > 0.55:
        q = ease((k - 0.55) / 0.3)
        place(fr, line([("Peça seu ", False), ("orçamento", True)], 76), W / 2, y, q, dy=30 * (1 - q))
    for i, n in enumerate(NUMS):
        ti = 0.85 + i * 0.2
        if k < ti: continue
        q = ease((k - ti) / 0.3)
        row = Image.new("RGBA", (860, 120), (0, 0, 0, 0)); rd = ImageDraw.Draw(row)
        rd.rounded_rectangle((0, 0, 859, 119), radius=60, fill=(255, 255, 255, 26), outline=(255, 255, 255, 70), width=2)
        row.alpha_composite(ZI, (34, 25)); rd.text((136, 60), n, font=IN("ExtraBold", 62), fill=BRANCO, anchor="lm")
        place(fr, row, W / 2, y + 140 + i * 150, q, dx=120 * (1 - q))
    if k > 1.5:  # botão pulsando
        q = ease((k - 1.5) / 0.3); pul = 1 + 0.05 * math.sin((k - 1.5) * 2 * math.pi / 1.0)
        bt = Image.new("RGBA", (640, 116), (0, 0, 0, 0)); bd = ImageDraw.Draw(bt)
        bd.rounded_rectangle((0, 0, 639, 115), radius=58, fill=AZUL)
        spaced(bd, 320, 38, "CHAME NO WHATSAPP", IN("ExtraBold", 38), BRANCO, 4)
        sc, pad = shadow(bt, r=20, op=0.5); place(fr, sc, W / 2, y + 470 - pad, q, scale=pul)

def inout(t, a, b, tin=0.3, tout=0.2):
    if t < a or t > b: return 0, 0
    return min(ease((t - a) / tin), 1 - max(0, (t - (b - tout)) / tout)), ease((t - a) / tin)

def frame_at(t):
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t >= T0[5]: final(fr, t, T0[5]); return fr
    fr.alpha_composite(scrim)
    if t < T0[1]: hook(fr, t)
    elif t < T0[2]: frase(fr, t)
    elif t < T0[4]:
        al, pin_ = inout(t, T0[2] + 0.1, T0[4] - 0.05)
        if al > 0: sc, pad = shadow(checklist(t, T0[2] + 0.1)); place(fr, sc, W / 2, 240 - pad, al, dy=-40 * (1 - pin_))
    else:
        al, pin_ = inout(t, T0[4] + 0.1, T0[5])
        if al > 0: sc, pad = shadow(regiao(t, T0[4] + 0.1)); place(fr, sc, W / 2, 1300 - pad, al, dy=40 * (1 - pin_))
    return fr

def base_cmd():
    ins, fc, lab = [], [], []
    for i, (src, o, d, z) in enumerate(SEG):
        n = int(round(d * FPS))
        if src is None:
            ins += ["-f", "lavfi", "-t", f"{d}", "-i", f"color=c=0x091B36:s={W}x{H}:r={FPS}"]; f = f"[{i}:v]null"
        elif src.endswith(".jpg"):
            ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{d}", "-i", R + src]
            f = (f"[{i}:v]scale=-2:3840:flags=lanczos,crop=2160:3840:'(iw-2160)*0.62':0,"
                 f"zoompan=z='1+{z-1}*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}")
        else:
            ins += ["-ss", f"{o}", "-t", f"{d}", "-i", R + src]
            f = f"[{i}:v]fps={FPS}," + ("crop=318:565:162:150," if src == "wl3.mp4" else "") + f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"
            if z != 1.0:  # zoom suave ao longo do trecho
                f += f",scale=w='trunc({W}*(1+{z-1}*t/{d})/2)*2':h='trunc({H}*(1+{z-1}*t/{d})/2)*2':eval=frame,crop={W}:{H}"
            f += ",unsharp=5:5:0.6,eq=contrast=1.06:saturation=1.08"
        f += f",setsar=1,trim=end_frame={n},setpts=PTS-STARTPTS[v{i}]"
        fc.append(f); lab.append(f"[v{i}]")
    fc.append("".join(lab) + f"concat=n={len(SEG)}:v=1:a=0[bg];[bg][{len(SEG)}:v]overlay=format=auto,format=yuv420p[v]")
    return ins, ";".join(fc)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "prev":
        for ts in sys.argv[2].split(","): frame_at(float(ts)).save(B + f"prev_{ts}.png")
        print("T0", [round(x, 2) for x in T0]); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == "ov":
        out = sys.stdout.buffer
        for i in range(int(round(DUR * FPS))): out.write(frame_at(i / FPS).tobytes())
        sys.exit()
    ins, fc = base_cmd()
    ov = subprocess.Popen([sys.executable, __file__, "ov"], stdout=subprocess.PIPE)
    cmd = ["ffmpeg", "-v", "error", "-y", *ins, "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-filter_complex", fc, "-map", "[v]", "-r", str(FPS), "-c:v", "libx264", "-crf", "17", "-preset", "medium",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart",
           "-t", f"{DUR}", B + "wl_rascunho.mp4"]
    subprocess.run(cmd, stdin=ov.stdout, check=True); ov.wait(); print("ok", DUR)
