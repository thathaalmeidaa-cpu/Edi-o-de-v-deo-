"""Anúncio do curso: legenda palavra por palavra + cartões (rostos ficam na metade de cima)."""
import sys, math, json
_a = sys.argv; sys.argv = [_a[0]]
from v1_overlay import *
sys.argv = _a

TJ = json.load(open("/home/user/Edi-o-de-v-deo-/edita-ai/curso/tempos.json"))
DUR = TJ["DUR"]; WORDS = [tuple(w) for w in TJ["WORDS"]]
CARD_Y, CAP_Y = 1000, 1440

# grupos de legenda: quebra na pontuação ou a cada 4 palavras
groups, cur = [], []
for w in WORDS:
    cur.append(w)
    if w[0][-1] in ".,?!" or len(cur) == 4: groups.append(cur); cur = []
if cur: groups.append(cur)
cap_cache = {}
def caption(gi, wi):
    if (gi, wi) not in cap_cache:
        g = groups[gi]
        parts = [(w + (" " if i < len(g) - 1 else ""), i == wi) for i, (w, _, _) in enumerate(g)]
        cap_cache[(gi, wi)] = faixa(text_runs(parts, 58), px=40, py=16)
    return cap_cache[(gi, wi)]
def faixa(im, px=34, py=14):
    out = Image.new("RGBA", (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((0, 0, out.width - 1, out.height - 1), radius=22, fill=MARROM + (230,))
    out.alpha_composite(im, (px, py)); return out
def cur_caption(t):
    for gi, g in enumerate(groups):
        a = g[0][1]; nxt = groups[gi + 1][0][1] if gi + 1 < len(groups) else g[-1][2] + 0.4
        if a - 0.05 <= t < min(nxt, g[-1][2] + 0.5):
            wi = max([i for i, (_, wa, _) in enumerate(g) if t >= wa - 0.03] or [0])
            return caption(gi, wi)
def at(word, nth=0): return [a for w, a, _ in WORDS if w.rstrip(".,?!") == word][nth]

# sombras: leve em cima, forte embaixo (padrão aprovado)
scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(scrim)
for y in range(0, 420): sd.line([(0, y), (W, y)], fill=(0, 0, 0, int(60 * (1 - y / 420) ** 1.5)))
for y in range(900, H): sd.line([(0, y), (W, y)], fill=(0, 0, 0, int(225 * ((y - 900) / (H - 900)) ** 1.1)))

def spaced(d, cx, y, txt, font, fill, track=5):
    w = sum(d.textlength(c, font=font) for c in txt) + track * (len(txt) - 1); x = cx - w / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + track

# 1) gancho
def pin(size=34):
    im = Image.new("RGBA", (size, int(size * 1.35)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, size - 1, size - 1), fill=NUDE); d.polygon([(4, size * 0.62), (size - 4, size * 0.62), (size / 2, size * 1.33)], fill=NUDE)
    d.ellipse((size * 0.3, size * 0.3, size * 0.7, size * 0.7), fill=FUNDO); return im
lab = etiqueta("•  CURSO PARA INICIANTES")
l1 = text_runs(parse("Você que é de"), 92)
l2 = text_runs(parse("*Belo Horizonte*"), 110)
p = pin(40); l2p = Image.new("RGBA", (l2.width + 60, l2.height), (0, 0, 0, 0)); l2p.alpha_composite(p, (0, 34)); l2p.alpha_composite(l2, (58, 0))
HOOK = stack([lab, l1, l2p], gap=-6)

# 2) área que mais cresce (gráfico subindo)
def growth(t, t0):
    c = card(760, 250); d = ImageDraw.Draw(c)
    hs = [0.35, 0.55, 0.75, 1.0]
    for i, hh in enumerate(hs):
        p = ease((t - t0 - 0.15 - i * 0.12) / 0.35)
        x = 50 + i * 58; h = 150 * hh * p
        d.rounded_rectangle((x, 200 - h, x + 40, 200), radius=6, fill=NUDE if i == 3 else (150, 120, 100))
    pa = ease((t - t0 - 0.7) / 0.3)
    if pa > 0:
        d.line([(50, 170), (130, 140), (190, 120), (270, 60)][:2 + int(pa * 2)], fill=BRANCO, width=5)
        d.polygon([(270, 45), (285, 75), (255, 72)], fill=BRANCO)
    d.text((330, 60), "A área que", font=PF(54), fill=BRANCO)
    d.text((330, 128), "mais ", font=PF(54), fill=BRANCO)
    d.text((330 + d.textlength("mais ", font=PF(54)), 128), "cresce", font=PFI(58), fill=NUDE)
    return c

# 3) cartão do curso
def curso_card(t, t0):
    w, h = 820, 440
    c = card(w, h, 238); d = ImageDraw.Draw(c)
    spaced(d, w / 2, 28, "CURSO", IN("Bold", 28), NUDE, 8)
    d.text((w / 2, 110), "Extensão de Cílios", font=PF(70), fill=BRANCO, anchor="mm")
    spaced(d, w / 2, 160, "PARA INICIANTES", IN("SemiBold", 28), (220, 210, 200), 6)
    d.line([(120, 214), (w - 120, 214)], fill=NUDE + (90,), width=2)
    items = ["Do zero, passo a passo", "Teoria + prática em modelo", "Materiais de apoio inclusos"]
    for i, txt in enumerate(items):
        ti = t0 + 0.35 + i * 0.4
        if t >= ti:
            q = ease((t - ti) / 0.2)
            pa = min(1, (t - ti) / 0.2); y0 = 236 + i * 64; x0 = 120 - 30 * (1 - q)
            d.ellipse((x0, y0 + 6, x0 + 44, y0 + 50), fill=NUDE + (int(40 * pa),))
            d.arc((x0, y0 + 6, x0 + 44, y0 + 50), -90, -90 + 360 * pa, fill=NUDE, width=4)
            if pa >= 1: d.line([(x0 + 12, y0 + 29), (x0 + 20, y0 + 37), (x0 + 33, y0 + 20)], fill=NUDE, width=5)
            d.text((x0 + 66, y0 + 4), txt, font=PF(42), fill=BRANCO + (int(255 * q),))
    return c

# 4) cartão do nome
def nome_card(t, t_dec):
    w, h = 700, 200
    c = card(w, h); d = ImageDraw.Draw(c)
    d.text((w / 2, 62), "Thaís Almeida", font=PF(66), fill=BRANCO, anchor="mm")
    spaced(d, w / 2, 112, "LASH E EDUCADORA", IN("SemiBold", 28), NUDE, 6)
    if t >= t_dec:
        q = ease((t - t_dec) / 0.25)
        f = IN("Medium", 28); txt = "há mais de uma década na beleza"
        d.text((w / 2, 170), txt, font=f, fill=(235, 228, 222, int(255 * q)), anchor="mm")
    return c

# 5) carimbo e 6) condição especial
def selo(txt, fill_bg=FUNDO, col=NUDE, size=76, rot=8):
    f = IN("ExtraBold", size)
    tw = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(txt, font=f)
    im = Image.new("RGBA", (int(tw) + 90, size + 84), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, im.width - 7, im.height - 7), radius=14, fill=fill_bg + (215,), outline=col, width=8)
    d.text((im.width / 2, im.height / 2 + 2), txt, font=f, fill=col, anchor="mm")
    return shadow(im.rotate(rot, resample=Image.BICUBIC, expand=True))
CERT, CERT_PAD = selo("CERTIFICADO")
def especial():
    w, h = 720, 130
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=NUDE)
    # presente
    d.rounded_rectangle((44, 42, 104, 100), radius=6, fill=FUNDO); d.rectangle((70, 42, 78, 100), fill=NUDE)
    d.rectangle((40, 36, 108, 52), fill=FUNDO); d.ellipse((56, 18, 74, 40), outline=FUNDO, width=6); d.ellipse((74, 18, 92, 40), outline=FUNDO, width=6)
    spaced(d, w / 2 + 40, 40, "CONDIÇÃO ESPECIAL", IN("ExtraBold", 42), FUNDO, 3)
    return shadow(im, r=18, op=0.45)
ESP, ESP_PAD = especial()

# 7) chamada final
def cta(t, t0):
    w, h = 840, 300
    c = card(w, h, 242); d = ImageDraw.Draw(c)
    d.ellipse((40, 52, 160, 172), fill=NUDE)
    d.polygon([(70, 112), (138, 80), (112, 148), (100, 120)], fill=FUNDO)   # aviãozinho (Direct)
    d.line([(100, 120), (138, 80)], fill=NUDE, width=3)
    d.text((190, 50), "Me chame no", font=PF(60), fill=BRANCO)
    d.text((190, 118), "Direct", font=PFI(66), fill=NUDE)
    d.text((40, 228), "@thaisalmeidaabeauty", font=IN("SemiBold", 34), fill=NUDE)
    pul = 1 + 0.045 * math.sin(max(0, t - t0 - 0.6) * 2 * math.pi / 1.1)
    bw, bh = 300 * pul, 66 * pul; bx, by = w - 40 - 300 + (300 - bw) / 2, 212 + (66 - bh) / 2
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=33, fill=NUDE)
    d.text((bx + bw / 2, by + bh / 2), "ENVIAR MENSAGEM", font=IN("Bold", 26), fill=FUNDO, anchor="mm")
    return c

HOOK_B = 3.0
import os
VAR = os.environ.get("VAR", "a")

# ---- opção 2: gancho em tarjas + Direct sendo digitado ----
def tarja(txt, font, bg, col, padx=34, pady=16, rot=-2):
    tw = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(txt, font=font)
    asc, desc = font.getmetrics()
    im = Image.new("RGBA", (int(tw) + 2 * padx, asc + desc + 2 * pady), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width, im.height), fill=bg)
    d.text((padx, pady), txt, font=font, fill=col)
    return shadow(im.rotate(rot, resample=Image.BICUBIC, expand=True), r=14, op=0.4)
TJ1 = tarja("VOCÊ QUE É DE", IN("ExtraBold", 66), NUDE + (255,), FUNDO)
TJ2 = tarja("Belo Horizonte", PFI(104), MARROM + (255,), BRANCO, rot=-2)
TJ3 = tarja("e quer começar na beleza?", IN("Bold", 50), BRANCO + (255,), FUNDO, rot=-1)
def hook_b(fr, t):
    for i, ((im, pad), t0, y) in enumerate(((TJ1, 0.05, 930), (TJ2, 0.35, 1040), (TJ3, 0.75, 1210))):
        if t < t0: continue
        p = ease((t - t0) / 0.25); a = min(p, 1 - max(0, (t - (HOOK_B - 0.2)) / 0.2))
        place(fr, im, W / 2, y - pad, a, dx=-120 * (1 - p))

MSG = "Oi, Thaís! Quero saber do curso"
def dm(t, t0):
    w, h = 840, 330
    c = card(w, h, 242); d = ImageDraw.Draw(c)
    d.ellipse((36, 30, 100, 94), fill=MARROM); d.text((68, 62), "TA", font=PF(30), fill=NUDE, anchor="mm")
    d.text((118, 34), "thaisalmeidaabeauty", font=IN("Bold", 30), fill=BRANCO)
    d.text((118, 70), "Me chame no Direct", font=IN("Medium", 26), fill=NUDE)
    d.line([(36, 116), (w - 36, 116)], fill=NUDE + (70,), width=2)
    n = int(max(0, (t - t0 - 0.35)) / 0.05); txt = MSG[:n]
    d.rounded_rectangle((36, 150, w - 150, 230), radius=40, fill=(40, 34, 30), outline=NUDE + (90,), width=2)
    d.text((70, 172), txt if txt else "Mensagem...", font=IN("Medium", 32), fill=BRANCO if txt else (150, 140, 132))
    if txt and int(t * 3) % 2 == 0 and n < len(MSG): d.line([(72 + d.textlength(txt, font=IN("Medium", 32)), 172), (72 + d.textlength(txt, font=IN("Medium", 32)), 208)], fill=NUDE, width=3)
    done = n >= len(MSG); pul = 1.0 + (0.08 * math.sin((t - t0) * 9) if done else 0)
    r = 40 * pul; cx_, cy_ = w - 88, 190
    d.ellipse((cx_ - r, cy_ - r, cx_ + r, cy_ + r), fill=NUDE if done else (110, 95, 85))
    d.polygon([(cx_ - 18, cy_ + 2), (cx_ + 20, cy_ - 16), (cx_ + 6, cy_ + 20), (cx_, cy_ + 6)], fill=FUNDO)
    spaced(d, w / 2, 262, "ME CHAME NO DIRECT", IN("Bold", 30), NUDE, 5)
    return c
GROW_A, GROW_B = at("que", 1) - 0.05, at("te") - 0.15
CUR_A, CUR_B = at("te") - 0.05, at("Prazer") - 0.1
NOM_A, NOM_B = at("Thaís") - 0.1, at("se") - 0.25
T_DEC = at("mais", 1)
CER_A, CER_B = at("iniciante") - 0.05, at("eu") + 0.1
ESP_A, ESP_B = at("condição") - 0.1, at("me", 1) - 0.12
CTA_A = at("me", 1) - 0.08
CAP_HIDE = [(CUR_A, CUR_B), (CTA_A, 99)]

def frame_at(t):
    fr = scrim.copy()
    if t < HOOK_B and VAR == "b": hook_b(fr, t)
    elif t < HOOK_B:
        a = min(ease(t / 0.15), 1 - max(0, (t - (HOOK_B - 0.2)) / 0.2))
        place(fr, HOOK, W / 2, CARD_Y - 40, a, scale=0.9 + 0.1 * ease(t / 0.12))
    if t >= at("e") - 0.05 and not any(a <= t <= b for a, b in CAP_HIDE):
        cap = cur_caption(t)
        if cap is not None: place(fr, cap, W / 2, CAP_Y)
    for (A, Bb, fn) in ((GROW_A, GROW_B, lambda t: growth(t, GROW_A)), (CUR_A, CUR_B, lambda t: curso_card(t, CUR_A)),
                        (NOM_A, NOM_B, lambda t: nome_card(t, T_DEC))):
        al, pin_ = inout(t, A, Bb)
        if al > 0:
            sc, pad = shadow(fn(t)); place(fr, sc, W / 2, CARD_Y - pad, al, dy=30 * (1 - pin_))
    for (A, Bb, im, pad) in ((CER_A, CER_B, CERT, CERT_PAD), (ESP_A, ESP_B, ESP, ESP_PAD)):
        if A <= t <= Bb:
            p = (t - A) / 0.18
            s = 1.6 - 0.65 * ease(p) if p < 1 else (0.95 + 0.05 * ease((t - A - 0.18) / 0.08))
            al = min(1, p * 2, 1 - max(0, (t - (Bb - 0.12)) / 0.12))
            place(fr, im, W / 2, CARD_Y + 60 - pad, al, scale=s)
    if t >= CTA_A:
        p = ease((t - CTA_A) / 0.3)
        sc, pad = shadow(dm(t, CTA_A) if VAR == "b" else cta(t, CTA_A)); place(fr, sc, W / 2, 1180 - pad, p, dy=40 * (1 - p))
    return fr

SFX = [("whoosh", 0.0, .3), ("pop", GROW_A + 0.3, .3), ("pop", CUR_A + 0.4, .28), ("pop", CUR_A + 1.2, .28),
       ("ding", NOM_A + 0.1, .26), ("impacto", CER_A + 0.18, .35), ("pop", ESP_A + 0.18, .32), ("ding", CTA_A + 0.15, .28)]

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "sfx":
        print(" ".join(f"{n}:{int(t*1000)}:{v}" for n, t, v in SFX)); sys.exit()
    if len(sys.argv) > 2:
        for ts in sys.argv[2].split(","): frame_at(float(ts)).save(f"prev_{ts}.png")
        print(dict(grow=(GROW_A, GROW_B), curso=(CUR_A, CUR_B), nome=(NOM_A, NOM_B), cert=(CER_A, CER_B), esp=(ESP_A, ESP_B), cta=CTA_A)); sys.exit()
    out = sys.stdout.buffer
    for i in range(int(round(DUR * FPS))): out.write(frame_at(i / FPS).tobytes())
