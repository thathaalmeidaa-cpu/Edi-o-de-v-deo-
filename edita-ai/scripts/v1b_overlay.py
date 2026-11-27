"""v1 com a narração real: legenda palavra por palavra + animações no tempo da fala."""
import sys, math
sys.argv_backup = sys.argv; sys.argv = [sys.argv[0]]
from v1_overlay import *  # helpers e estilos
sys.argv = sys.argv_backup

DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 15.2
# trechos mantidos da narração (original -> novo): (ini, fim, deslocamento)
NARR = [(0.82, 6.55, 0.82), (6.80, 10.10, 1.07), (10.35, 12.38, 1.32), (12.70, 14.85, 1.64)]
def m(t):
    for a, b, off in NARR:
        if t <= b + 0.001: return max(0.0, t - off)
    return t - NARR[-1][2]

W_ORIG = [  # palavra, início, fim (tempos do áudio original, corrigidos)
    ("Não", .88, 1.36), ("quer", 1.36, 1.64), ("ser", 1.64, 1.86), ("refém", 1.86, 2.24), ("de", 2.24, 2.38), ("manutenção?", 2.38, 2.94),
    ("Cílios", 3.12, 3.38), ("que", 3.38, 3.52), ("durem", 3.52, 3.72), ("até", 3.72, 3.9), ("mais", 3.9, 4.18), ("de", 4.18, 4.32), ("40", 4.32, 4.58), ("dias.", 4.58, 5.06),
    ("Isso", 5.24, 5.42), ("mesmo", 5.42, 5.64), ("que", 5.64, 5.88), ("você", 5.88, 6.1), ("ouviu:", 6.1, 6.48),
    ("mais", 6.85, 7.14), ("de", 7.14, 7.3), ("40", 7.3, 7.54), ("dias,", 7.54, 7.96),
    ("é", 7.96, 8.12), ("o", 8.12, 8.26), ("cílios", 8.26, 8.52), ("de", 8.52, 8.62), ("LED,", 8.62, 8.86),
    ("já", 9.0, 9.14), ("está", 9.14, 9.26), ("disponível", 9.26, 9.94), ("no", 10.4, 10.48), ("nosso", 10.48, 10.7), ("espaço.", 10.7, 11.12),
    ("O", 11.4, 11.45), ("link", 11.45, 11.55), ("está", 11.55, 11.74), ("na", 11.74, 11.84), ("bio,", 11.84, 12.28),
    ("agende", 12.78, 13.26), ("seu", 13.26, 13.44), ("horário", 13.44, 13.78), ("pela", 13.78, 13.98), ("agenda", 13.98, 14.34), ("online.", 14.34, 14.7),
]
WORDS = [(w, m(a), m(b)) for w, a, b in W_ORIG]
GROUPS = [4, 2, 3, 5, 5, 4, 5, 3, 3, 5, 3, 3]
groups = []; k = 0
for n in GROUPS:
    groups.append(WORDS[k:k + n]); k += n
assert k == len(WORDS)

cap_cache = {}
def caption(gi, wi):
    key = (gi, wi)
    if key not in cap_cache:
        g = groups[gi]
        txt = "".join((f"*{w}*" if i == wi else w) + " " for i, (w, _, _) in enumerate(g)).strip().replace("* ", "*  ").replace("  ", " ")
        parts = []
        for i, (w, _, _) in enumerate(g):
            parts.append((w + (" " if i < len(g) - 1 else ""), i == wi))
        cap_cache[key] = faixa(text_runs(parts, 58))
    return cap_cache[key]

def cur_caption(t):
    for gi, g in enumerate(groups):
        a = g[0][1]
        nxt = groups[gi + 1][0][1] if gi + 1 < len(groups) else g[-1][2] + 0.4
        end = min(nxt, g[-1][2] + 0.5)
        if a - 0.05 <= t < end:
            wi = 0
            for i, (_, wa, _) in enumerate(g):
                if t >= wa - 0.03: wi = i
            return caption(gi, wi)
    return None

T = {w: [] for w, _, _ in WORDS}
for w, a, b in WORDS: T[w].append(a)
T40a, T40b = T["40"]
T_LED = T["LED,"][0]; T_DISP = T["disponível"][0]; T_AGENDE = T["agende"][0]; T_AGENDA = T["agenda"][0]

hook2 = stack([etiqueta("•  NOVIDADE"), text_runs(parse("Cílios que *duram*"), 104), text_runs(parse("mais de 40 dias"), 104)])

def num40(t):
    c = card(700, 300); d = ImageDraw.Draw(c)
    p = ease((t - T40a) / 0.8); n = round(40 * p)
    s = f"+{n:02d}"; f = PF(170)
    d.text((350, 125), s, font=f, fill=BRANCO, anchor="mm")
    l = IN("SemiBold", 34); txt = "DIAS DE DURAÇÃO"; tw = d.textlength(txt, font=l) + 3 * len(txt); x = (700 - tw) / 2
    for ch in txt:
        d.text((x, 228), ch, font=l, fill=NUDE); x += d.textlength(ch, font=l) + 3
    return c

def led_word():
    im = Image.new("RGBA", (700, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    l = IN("Bold", 34); txt = "CÍLIOS DE"; tw = d.textlength(txt, font=l) + 8 * len(txt); x = (700 - tw) / 2
    for ch in txt:
        d.text((x, 10), ch, font=l, fill=NUDE); x += d.textlength(ch, font=l) + 8
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.text((350, 190), "LED", font=PFI(190), fill=NUDE + (255,), anchor="mm")
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    im.alpha_composite(glow); d = ImageDraw.Draw(im)
    d.text((350, 190), "LED", font=PFI(190), fill=BRANCO, anchor="mm")
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 110), (0, 4), im.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(8)); sh.alpha_composite(im)
    return sh
LED_IMG = led_word()

def carimbo():
    f = IN("ExtraBold", 84); txt = "DISPONÍVEL"
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); tw = tmp.textlength(txt, font=f)
    im = Image.new("RGBA", (int(tw) + 90, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, im.width - 7, im.height - 7), radius=14, fill=FUNDO + (200,), outline=NUDE, width=9)
    d.text((im.width / 2, im.height / 2 + 2), txt, font=f, fill=NUDE, anchor="mm")
    im = im.rotate(8, resample=Image.BICUBIC, expand=True)
    sc, pad = shadow(im)
    return sc, pad
STAMP, STAMP_PAD = carimbo()

def cal2(t, t0):
    w, h = 760, 420
    c = card(w, h); d = ImageDraw.Draw(c)
    x = 40
    for ch in "AGENDA ONLINE":
        d.text((x, 28), ch, font=cal_head, fill=NUDE); x += d.textlength(ch, font=cal_head) + 5
    d.rounded_rectangle((w - 92, 22, w - 42, 68), radius=8, outline=NUDE, width=3)
    d.line([(w - 92, 36), (w - 43, 36)], fill=NUDE, width=3)
    for xx in (w - 80, w - 55): d.line([(xx, 16), (xx, 28)], fill=NUDE, width=4)
    cw = (w - 80) / 7
    for i, s in enumerate(["D", "S", "T", "Q", "Q", "S", "S"]):
        d.text((40 + cw * i + cw / 2, 96), s, font=cal_head, fill=(170, 160, 150), anchor="mm")
    for day in range(1, 32):
        k = day + 1; r, col = divmod(k, 7)
        cx, cy = 40 + cw * col + cw / 2, 140 + r * 52
        if day in DISP:
            i = DISP.index(day); p = (t - (t0 + 0.35 + i * 0.08)) / 0.18
            if p > 0:
                s = 1.0 + 0.25 * math.sin(min(1, p) * math.pi) if p < 1 else 1.0
                rr = 22 * min(1, p * 1.5) * s
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=NUDE)
                d.text((cx, cy), str(day), font=cal_font, fill=FUNDO, anchor="mm"); continue
        d.text((cx, cy), str(day), font=cal_font, fill=(235, 235, 235), anchor="mm")
    return c

# janelas
NUM_A, NUM_B = 3.15, T40b + 0.75          # até depois do 2º "40 dias"
LED_A, LED_B = T["cílios"][0] - 0.05, T_DISP - 0.12
ST_A, ST_B = T_DISP - 0.05, T["O"][0] - 0.1
CAL_A2, CAL_B2 = T_AGENDE - 0.1, WORDS[-1][2] + 0.15
CTA_A2 = CAL_B2

def frame_at2(t):
    fr = scrim.copy()
    if t < 3.0:
        a = min(ease(t / 0.15), 1 - max(0, (t - 2.8) / 0.2))
        place(fr, hook2, W / 2, TOP, a, scale=0.9 + 0.1 * ease(t / 0.12))
    cap = cur_caption(t)
    if cap is not None and t < CTA_A2:
        place(fr, cap, W / 2, CAP_Y)
    al, pin = inout(t, NUM_A, NUM_B)
    if al > 0:
        c = num40(t)
        pul = 1 + 0.08 * math.sin(math.pi * min(1, max(0, (t - T40b) / 0.3)))
        sc, pad = shadow(c)
        place(fr, sc, W / 2, TOP - pad, al, dy=30 * (1 - pin), scale=pul)
    if LED_A <= t <= LED_B:
        p = (t - LED_A) / 0.3
        s = 0.6 + 0.48 * ease(p / 0.7) if p < 0.7 else 1.08 - 0.08 * ease((p - 0.7) / 0.3)
        if p >= 1:
            s = 1.0; q = int((t - LED_A - 0.3) * 30)
            dx = [3, -2, 2, 0][q] if q < 3 else 0
        else: dx = 0
        al = min(1, p * 3, 1 - max(0, (t - (LED_B - 0.15)) / 0.15))
        place(fr, LED_IMG, W / 2, TOP + 10, al, dx=dx, scale=s)
    if ST_A <= t <= ST_B:
        p = (t - ST_A) / 0.18
        s = 1.6 - 0.65 * ease(p) if p < 1 else (0.95 + 0.05 * ease((t - ST_A - 0.18) / 0.08))
        al = min(1, p * 2, 1 - max(0, (t - (ST_B - 0.15)) / 0.15))
        place(fr, STAMP, W / 2, TOP + 40 - STAMP_PAD, al, scale=s)
    al, pin = inout(t, CAL_A2, CAL_B2, tout=0.15)
    if al > 0:
        sc, pad = shadow(cal2(t, CAL_A2))
        place(fr, sc, W / 2, TOP - pad, al, dy=30 * (1 - pin))
    if t >= CTA_A2:
        p = ease((t - CTA_A2) / 0.3)
        sc, pad = shadow(cta_card(t - CTA_A2 + CTA_A))
        place(fr, sc, W / 2, TOP - pad, p, dy=40 * (1 - p))
    return fr

if __name__ == "__main__":
    if len(sys.argv) > 2:
        for ts in sys.argv[2].split(","):
            frame_at2(float(ts)).save(f"prev_{ts}.png")
        print({"num": (NUM_A, NUM_B), "led": (LED_A, LED_B), "stamp": (ST_A, ST_B), "cal": (CAL_A2, CAL_B2), "40": (T40a, T40b), "fim_fala": WORDS[-1][2]})
        sys.exit()
    out = sys.stdout.buffer
    for i in range(int(round(DUR * FPS))):
        out.write(frame_at2(i / FPS).tobytes())
