"""v2 (Vídeo led + Áudio 'Cílios led 2'): legenda palavra por palavra, animações, sombra embaixo."""
import sys, math
_a = sys.argv; sys.argv = [_a[0]]
from v1_overlay import *
from v1b_overlay import LED_IMG, STAMP, STAMP_PAD, cal2
sys.argv = _a

DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 24.45
import json, os
_cj = os.path.join(os.getcwd(), "cortes.json")
SEG = json.load(open(_cj))["KEEP"] if os.path.exists(_cj) else \
    [(1.17, 5.48), (5.86, 8.74), (9.14, 12.02), (15.10, 18.34), (18.62, 20.10), (20.50, 25.46), (25.62, 28.32)]
OFF = []; acc = 0
for a, b in SEG: OFF.append((a, b, a - acc)); acc += b - a
FALA = acc
def m(t):
    """tempo do áudio original -> tempo no vídeo (dentro de um corte, vai para o próximo trecho)"""
    for a, b, off in OFF:
        if t <= b + 0.001: return max(a, t) - off
    return OFF[-1][1] - OFF[-1][2]

W_ORIG = [("Gosta", 1.23, 1.48), ("de", 1.48, 1.66), ("ficar", 1.66, 1.94), ("com", 1.94, 2.12), ("cílios", 2.12, 2.52), ("impecáveis,", 2.52, 3.22),
    ("mas", 3.3, 3.46), ("não", 3.46, 3.68), ("quer", 3.68, 3.9), ("ficar", 3.9, 4.14), ("refém", 4.14, 4.58), ("de", 4.58, 4.72), ("manutenção?", 4.72, 5.38),
    ("Eu", 5.92, 6.04), ("tenho", 6.04, 6.18), ("uma", 6.18, 6.32), ("novidade", 6.32, 6.7), ("para", 6.7, 6.96), ("te", 6.96, 7.1), ("contar.", 7.1, 7.44),
    ("Chegou", 7.68, 7.9), ("o", 7.9, 8.06), ("cílios", 8.06, 8.34), ("de", 8.34, 8.46), ("LED.", 8.46, 8.64),
    ("Ele", 9.2, 9.38), ("tem", 9.38, 9.54), ("a", 9.54, 9.64), ("durabilidade", 9.64, 10.24), ("de", 10.24, 10.46), ("30", 10.46, 10.84), ("a", 10.84, 11.16), ("40", 11.16, 11.44), ("dias.", 11.44, 11.96),
    ("Sem", 15.16, 15.52), ("você", 15.52, 15.78), ("precisar", 15.78, 16.54), ("ficar", 16.54, 16.9), ("fazendo", 16.9, 17.4), ("manutenções.", 17.4, 18.24),
    ("É", 18.68, 18.82), ("isso", 18.82, 18.98), ("mesmo", 18.98, 19.18), ("que", 19.18, 19.4), ("você", 19.4, 19.68), ("ouviu.", 19.68, 20.04),
    ("Ele", 20.56, 20.8), ("já", 20.8, 20.98), ("está", 20.98, 21.12), ("disponível", 21.12, 21.7), ("na", 21.7, 21.9), ("nossa", 21.9, 22.14), ("agenda", 22.14, 22.62),
    ("e", 22.62, 23.08), ("o", 23.08, 23.16), ("agendamento", 23.16, 23.54), ("pode", 23.54, 23.86), ("ser", 23.86, 24.1), ("feito", 24.1, 24.38), ("pelo", 24.38, 24.6), ("link", 24.6, 24.88), ("da", 24.88, 25.08), ("bio.", 25.08, 25.36),
    ("Então,", 25.68, 25.86), ("se", 25.86, 25.92), ("você", 25.92, 26.16), ("gostou,", 26.16, 26.78), ("já", 26.98, 27.28), ("marca", 27.28, 27.58), ("seu", 27.58, 27.84), ("horário.", 27.84, 28.22)]
WORDS = [(w, m(a), m(b)) for w, a, b in W_ORIG]
GROUPS = [3, 3, 4, 3, 4, 3, 5, 4, 5, 3, 3, 3, 3, 4, 3, 3, 3, 4, 4, 4]
assert sum(GROUPS) == len(WORDS), (sum(GROUPS), len(WORDS))
groups = []; k = 0
for n in GROUPS: groups.append(WORDS[k:k + n]); k += n

def at(word, nth=0):
    return [a for w, a, _ in WORDS if w == word][nth]

cap_cache = {}
def caption(gi, wi):
    if (gi, wi) not in cap_cache:
        g = groups[gi]
        parts = [(w + (" " if i < len(g) - 1 else ""), i == wi) for i, (w, _, _) in enumerate(g)]
        cap_cache[(gi, wi)] = faixa(runs_led(parts, 58), px=40, py=18)
    return cap_cache[(gi, wi)]

ROXO, ROXO_LUZ = (196, 140, 255), (140, 60, 255)
def runs_led(parts, size):
    """como text_runs, mas a palavra LED fica roxa com luz saindo dela"""
    f, fi = PF(size), PFI(size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    fonts = [fi if hl else f for _, hl in parts]
    wsum = sum(tmp.textlength(t, font=ft) for (t, _), ft in zip(parts, fonts))
    asc, desc = f.getmetrics(); P = 24
    img = Image.new("RGBA", (int(wsum) + 2 * P, asc + desc + 2 * P), (0, 0, 0, 0))
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d, gd = ImageDraw.Draw(img), ImageDraw.Draw(glow); x = P
    for (t, hl), ft in zip(parts, fonts):
        if t.strip().rstrip(".,").upper() == "LED":
            gd.text((x, P), t, font=ft, fill=ROXO_LUZ + (255,), stroke_width=3, stroke_fill=ROXO_LUZ + (255,))
            d.text((x, P), t, font=ft, fill=ROXO + (255,))
        else:
            d.text((x, P), t, font=ft, fill=(NUDE if hl else BRANCO) + (255,))
        x += d.textlength(t, font=ft)
    g1 = glow.filter(ImageFilter.GaussianBlur(14)); g2 = glow.filter(ImageFilter.GaussianBlur(5))
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 120), (0, 3), img.split()[3])
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    for g in (g1, g1, g2): out.alpha_composite(g)
    out.alpha_composite(img)
    return out

def led_roxo():
    im = Image.new("RGBA", (760, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    l = IN("Bold", 34); txt = "CÍLIOS DE"; tw = d.textlength(txt, font=l) + 8 * len(txt); x = (760 - tw) / 2
    for ch in txt: d.text((x, 20), ch, font=l, fill=BRANCO); x += d.textlength(ch, font=l) + 8
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.text((380, 210), "LED", font=PFI(190), fill=ROXO_LUZ + (255,), anchor="mm", stroke_width=6, stroke_fill=ROXO_LUZ + (255,))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for r in (40, 22, 10): out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(r)))
    out.alpha_composite(im); d = ImageDraw.Draw(out)
    d.text((380, 210), "LED", font=PFI(190), fill=ROXO, anchor="mm")
    d.text((380, 210), "LED", font=PFI(190), fill=None, anchor="mm", stroke_width=1, stroke_fill=(235, 220, 255))
    return out
LED_IMG = led_roxo()
def cur_caption(t):
    for gi, g in enumerate(groups):
        a = g[0][1]; nxt = groups[gi + 1][0][1] if gi + 1 < len(groups) else g[-1][2] + 0.4
        if a - 0.05 <= t < min(nxt, g[-1][2] + 0.5):
            wi = max([i for i, (_, wa, _) in enumerate(g) if t >= wa - 0.03] or [0])
            return caption(gi, wi)
    return None

# sombra embaixo (como o "mascarar" do CapCut)
# (a sombra de cima fica bem leve; o escuro vai para baixo)
scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(scrim)
for y in range(0, 560):
    sd.line([(0, y), (W, y)], fill=(0, 0, 0, int(70 * (1 - y / 560) ** 1.5)))
for y in range(980, H):
    p = (y - 980) / (H - 980)
    sd.line([(0, y), (W, y)], fill=(0, 0, 0, int(235 * p ** 1.15)))

hook = stack([etiqueta("•  NOVIDADE"), text_runs(parse("Não quer ser refém"), 100), text_runs(parse("da *manutenção*?"), 100)])

def notif(t):
    w, h = 820, 170
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=34, fill=(245, 240, 236, 245))
    d.ellipse((30, 40, 120, 130), fill=MARROM)
    d.text((75, 85), "TA", font=PF(40), fill=NUDE, anchor="mm")
    d.text((145, 34), "Thaís Almeida Beauty", font=IN("Bold", 34), fill=FUNDO)
    d.text((w - 40, 38), "agora", font=IN("Medium", 26), fill=(130, 120, 112), anchor="ra")
    d.text((145, 88), "Tenho uma novidade pra te contar", font=IN("Medium", 32), fill=(60, 52, 46))
    return c
NOTIF = notif(0)

T30 = at("30"); T_SEM = at("Sem"); T_DISP = at("disponível"); T_AGENDA = at("agenda"); T_LINK = at("link"); T_MARCA = at("marca")
def num_card(t):
    c = card(760, 400); d = ImageDraw.Draw(c)
    p = ease((t - T30) / 0.8); a, b = round(30 * p), round(40 * p)
    f, fi = PF(150), PFI(80)
    s1, s2, s3 = f"{a:02d}", " a ", f"{b:02d}"
    w = d.textlength(s1, font=f) + d.textlength(s2, font=fi) + d.textlength(s3, font=f); x = (760 - w) / 2
    d.text((x, 14), s1, font=f, fill=BRANCO); x += d.textlength(s1, font=f)
    d.text((x, 72), s2, font=fi, fill=NUDE); x += d.textlength(s2, font=fi)
    d.text((x, 14), s3, font=f, fill=BRANCO)
    l = IN("SemiBold", 32); txt = "DIAS DE DURABILIDADE"; tw = d.textlength(txt, font=l) + 3 * len(txt); x = (760 - tw) / 2
    for ch in txt: d.text((x, 228), ch, font=l, fill=NUDE); x += d.textlength(ch, font=l) + 3
    if t >= T_SEM:
        q = ease((t - T_SEM) / 0.25)
        d.line([(80, 290), (680, 290)], fill=NUDE + (int(90 * q),), width=2)
        row = check_row("Sem manutenção", min(1, (t - T_SEM) / 0.2), q)
        c.alpha_composite(row, (int(170 - 40 * (1 - q)), 302))
    return c

HOOK_B = 3.0
NOT_A, NOT_B = at("novidade") - 0.1, at("Chegou") - 0.05
LED_A, LED_B = at("Chegou"), at("Ele") - 0.1
NUM_A, NUM_B = at("durabilidade") - 0.1, at("Ele", 1) - 0.15
ST_A, ST_B = T_DISP - 0.05, T_AGENDA - 0.1
CAL_A, CAL_B = T_AGENDA - 0.05, T_LINK - 0.1
CTA_T = T_LINK - 0.05

def frame_at(t):
    fr = scrim.copy()
    if t < HOOK_B:
        a = min(ease(t / 0.15), 1 - max(0, (t - (HOOK_B - 0.2)) / 0.2))
        place(fr, hook, W / 2, TOP, a, scale=0.9 + 0.1 * ease(t / 0.12))
    cap = cur_caption(t)
    if cap is not None: place(fr, cap, W / 2, CAP_Y)
    if NOT_A <= t <= NOT_B:  # notificação desce do topo
        p = ease((t - NOT_A) / 0.35); al = min(1, p * 2, 1 - max(0, (t - (NOT_B - 0.2)) / 0.2))
        sc, pad = shadow(NOTIF); place(fr, sc, W / 2, TOP - pad + 40, al, dy=-260 * (1 - p))
    if LED_A <= t <= LED_B:
        p = (t - LED_A) / 0.3
        s = (0.6 + 0.48 * ease(p / 0.7)) if p < 0.7 else (1.08 - 0.08 * ease((p - 0.7) / 0.3) if p < 1 else 1.0)
        q = int((t - LED_A - 0.3) * 30); dx = [3, -2, 2][q] if 0 <= q < 3 else 0
        al = min(1, p * 3, 1 - max(0, (t - (LED_B - 0.15)) / 0.15))
        place(fr, LED_IMG, W / 2, TOP + 10, al, dx=dx, scale=s)
    al, pin = inout(t, NUM_A, NUM_B)
    if al > 0:
        sc, pad = shadow(num_card(t)); place(fr, sc, W / 2, TOP - pad, al, dy=30 * (1 - pin))
    if ST_A <= t <= ST_B:
        p = (t - ST_A) / 0.18
        s = 1.6 - 0.65 * ease(p) if p < 1 else (0.95 + 0.05 * ease((t - ST_A - 0.18) / 0.08))
        al = min(1, p * 2, 1 - max(0, (t - (ST_B - 0.12)) / 0.12))
        place(fr, STAMP, W / 2, TOP + 40 - STAMP_PAD, al, scale=s)
    al, pin = inout(t, CAL_A, CAL_B, tout=0.15)
    if al > 0:
        sc, pad = shadow(cal2(t, CAL_A)); place(fr, sc, W / 2, TOP - pad, al, dy=30 * (1 - pin))
    if t >= CTA_T:
        p = ease((t - CTA_T) / 0.3)
        # botão "pulsa" mais forte quando ela fala "marca"
        tt = (t - CTA_T + CTA_A) if t < T_MARCA else (CTA_A + 0.6 + 0.3 + (t - T_MARCA) * 1.0)
        sc, pad = shadow(cta_card(tt)); place(fr, sc, W / 2, TOP - pad, p, dy=40 * (1 - p))
    return fr

SFX = [("whoosh", 0.0, .35), ("ding", NOT_A + 0.2, .3), ("impacto", LED_A + 0.21, .45), ("tique", T30, .35), ("pop", T30 + 0.8, .3),
       ("pop", T_SEM + 0.1, .3), ("impacto", ST_A + 0.18, .3), ("pop", CAL_A + 0.6, .3), ("ding", CTA_T + 0.15, .3), ("clique", T_MARCA + 0.05, .4)]

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "sfx":
        print(" ".join(f"{n}:{int(t*1000)}:{v}" for n, t, v in SFX)); sys.exit()
    if len(sys.argv) > 2:
        for ts in sys.argv[2].split(","): frame_at(float(ts)).save(f"prev_{ts}.png")
        print(dict(notif=(NOT_A, NOT_B), led=(LED_A, LED_B), num=(NUM_A, NUM_B), st=(ST_A, ST_B), cal=(CAL_A, CAL_B), cta=CTA_T, fim=WORDS[-1][2]))
        sys.exit()
    out = sys.stdout.buffer
    for i in range(int(round(DUR * FPS))): out.write(frame_at(i / FPS).tobytes())
