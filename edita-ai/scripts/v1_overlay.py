"""Gera a camada de textos/animações (RGBA cru, 30 qps) do vídeo v1 e escreve em stdout."""
import sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 25.5
F = "/home/user/Edi-o-de-v-deo-/edita-ai/fontes/"
INTER = "/usr/share/fonts/opentype/inter/"
PF = lambda s: ImageFont.truetype(F + "pf3.ttf", s)          # Playfair 700
PFI = lambda s: ImageFont.truetype(F + "pf2.ttf", s)         # Playfair 700 itálico
IN = lambda w, s: ImageFont.truetype(INTER + f"Inter-{w}.otf", s)

FUNDO = (20, 20, 20); BRANCO = (255, 255, 255); NUDE = (230, 207, 191); MARROM = (59, 36, 24)

def ease(p):
    p = max(0.0, min(1.0, p)); return 1 - (1 - p) ** 3

def shadow(img, r=16, op=0.30, dy=6):
    """devolve imagem maior com sombra suave por baixo"""
    pad = r * 3
    big = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    a = img.split()[3].point(lambda v: int(v * op))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 255)); sh.putalpha(a)
    big.paste(sh, (pad, pad + dy), sh)
    big = big.filter(ImageFilter.GaussianBlur(r))
    big.alpha_composite(img, (pad, pad))
    return big, pad

def text_runs(parts, size, color=BRANCO, accent=NUDE):
    """parts: lista de (texto, destaque?) -> imagem com sombra de texto"""
    f, fi = PF(size), PFI(size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    wsum = sum(tmp.textlength(t, font=fi if d else f) for t, d in parts)
    asc, desc = f.getmetrics()
    img = Image.new("RGBA", (int(wsum) + 20, asc + desc + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img); x = 10
    for t, hl in parts:
        ft = fi if hl else f
        d.text((x, 10), t, font=ft, fill=(accent if hl else color) + (255,)); x += d.textlength(t, font=ft)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 120), (0, 3), img.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(6)); sh.alpha_composite(img)
    return sh

def parse(s):
    """'texto *destaque* texto' -> parts"""
    out = []
    for i, chunk in enumerate(s.split("*")):
        if chunk: out.append((chunk, i % 2 == 1))
    return out

def stack(lines, gap=0):
    ims = [l for l in lines]
    w = max(i.width for i in ims); h = sum(i.height for i in ims) + gap * (len(ims) - 1)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); y = 0
    for i in ims:
        out.alpha_composite(i, ((w - i.width) // 2, y)); y += i.height + gap
    return out

def card(w, h, alpha=230):
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=28, fill=FUNDO + (alpha,), outline=NUDE + (90,), width=2)
    return c

def place(frame, img, cx, y, alpha=1.0, dx=0, dy=0, scale=1.0):
    if alpha <= 0: return
    if scale != 1.0:
        img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.LANCZOS)
    if alpha < 1:
        img = img.copy(); img.putalpha(img.split()[3].point(lambda v: int(v * alpha)))
    frame.alpha_composite(img, (int(cx - img.width / 2 + dx), int(y + dy - (img.height * (scale - 1) / 2 if scale != 1 else 0))))

def inout(t, a, b, tin=0.3, tout=0.2):
    if t < a or t > b: return 0.0, 1.0
    pin = ease((t - a) / tin); pout = 1 - max(0.0, (t - (b - tout)) / tout)
    return min(pin, pout), pin

# ---------- elementos pré-desenhados ----------
scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(scrim)
for y in range(0, 860):
    a = int(150 * (1 - y / 860) ** 1.4); sd.line([(0, y), (W, y)], fill=(0, 0, 0, a))

lab = IN("Bold", 30)
def etiqueta(txt):
    sp = "  ".join(txt) if False else txt
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    # letras espaçadas
    chars = list(sp); track = 7
    w = int(sum(tmp.textlength(c, font=lab) for c in chars) + track * len(chars)) + 20
    im = Image.new("RGBA", (w, 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 10
    for c in chars:
        d.text((x, 6), c, font=lab, fill=NUDE + (255,)); x += d.textlength(c, font=lab) + track
    return im

hook = stack([etiqueta("•  NOVIDADE"), text_runs(parse("Cílios que *duram*"), 104), text_runs(parse("até 40 dias?"), 104)], gap=0)

CAPS = [  # (início, fim, linhas)
    (0.25, 2.9, ["Você já conhece os", "*cílios de LED*?"]),
    (3.0, 4.6, ["É a técnica", "mais *nova*"]),
    (4.6, 6.1, ["da extensão", "de *cílios*"]),
    (6.2, 8.1, ["a cola seca *na hora*,"]),
    (8.1, 10.0, ["com a luz de LED,", "*sem ardor*"]),
    (10.2, 12.3, ["os fios ficam", "mais *firmes*"]),
    (12.3, 14.8, ["e duram de", "*30 a 40 dias*"]),
    (15.0, 16.9, ["E a novidade:"]),
    (16.9, 19.5, ["já tenho horários", "*disponíveis* na agenda"]),
]
def faixa(im, px=34, py=14):
    out = Image.new("RGBA", (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((0, 0, out.width - 1, out.height - 1), radius=22, fill=MARROM + (225,))
    out.alpha_composite(im, (px, py))
    return out
caps = [(a, b, faixa(stack([text_runs(parse(l), 56) for l in ls], gap=-16))) for a, b, ls in CAPS]
CAP_Y = 700

# lista com check
LIST = [("Seca na hora", 6.5), ("Luz de LED", 8.1), ("Sem ardor", 9.1)]
LIST_A, LIST_B = 6.2, 10.0
row_font = PF(54)
def check_row(txt, p_arc, p_txt):
    im = Image.new("RGBA", (640, 86), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if p_arc > 0:
        d.ellipse((4, 13, 64, 73), fill=NUDE + (int(40 * p_arc),))
        d.arc((4, 13, 64, 73), -90, -90 + 360 * p_arc, fill=NUDE + (255,), width=5)
        if p_arc >= 1:
            d.line([(20, 44), (31, 56), (50, 31)], fill=NUDE + (255,), width=6, joint="curve")
    if p_txt > 0:
        d.text((92, 6), txt, font=row_font, fill=BRANCO + (int(255 * p_txt),))
    return im

# número contando
NUM_A, NUM_B, NUM_COUNT = 12.1, 14.8, 12.35
num_font, numi_font = PF(150), PFI(80)
def num_card(t):
    c = card(760, 330); d = ImageDraw.Draw(c)
    p = ease((t - NUM_COUNT) / 0.8)
    a, b = round(30 * p), round(40 * p)
    s1, s2, s3 = f"{a:02d}", " a ", f"{b:02d}"
    w = d.textlength(s1, font=num_font) + d.textlength(s2, font=numi_font) + d.textlength(s3, font=num_font)
    x = (760 - w) / 2
    d.text((x, 22), s1, font=num_font, fill=BRANCO); x += d.textlength(s1, font=num_font)
    d.text((x, 80), s2, font=numi_font, fill=NUDE); x += d.textlength(s2, font=numi_font)
    d.text((x, 22), s3, font=num_font, fill=BRANCO)
    l = IN("SemiBold", 34); txt = "DIAS DE DURABILIDADE"
    tw = d.textlength(txt, font=l) + 3 * len(txt)
    x = (760 - tw) / 2
    for ch in txt:
        d.text((x, 252), ch, font=l, fill=NUDE); x += d.textlength(ch, font=l) + 3
    return c

# calendário
CAL_A, CAL_B = 15.0, 19.5
DISP = [3, 4, 7, 9, 10, 11, 14, 16, 17, 18, 21, 23]
cal_font = IN("Medium", 28); cal_head = IN("Bold", 26)
def cal_card(t):
    w, h = 760, 420
    c = card(w, h); d = ImageDraw.Draw(c)
    hd = "AGENDA ABERTA"; x = 40
    for ch in hd:
        d.text((x, 28), ch, font=cal_head, fill=NUDE); x += d.textlength(ch, font=cal_head) + 5
    # ícone calendário
    d.rounded_rectangle((w - 92, 22, w - 42, 68), radius=8, outline=NUDE, width=3)
    d.line([(w - 92, 36), (w - 43, 36)], fill=NUDE, width=3)
    for xx in (w - 80, w - 55): d.line([(xx, 16), (xx, 28)], fill=NUDE, width=4)
    cols = ["D", "S", "T", "Q", "Q", "S", "S"]; cw = (w - 80) / 7
    for i, s in enumerate(cols):
        d.text((40 + cw * i + cw / 2, 96), s, font=cal_head, fill=(170, 160, 150), anchor="mm")
    start = 2  # dia 1 cai numa terça
    for day in range(1, 32):
        k = day - 1 + start; r, col = divmod(k, 7)
        cx, cy = 40 + cw * col + cw / 2, 140 + r * 52
        if day in DISP:
            i = DISP.index(day); p = (t - (CAL_A + 0.6 + i * 0.12)) / 0.18
            if p > 0:
                s = 1.0 + 0.25 * math.sin(min(1, p) * math.pi) if p < 1 else 1.0
                rr = 22 * min(1, p * 1.5) * s
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=NUDE)
                d.text((cx, cy), str(day), font=cal_font, fill=FUNDO, anchor="mm"); continue
        d.text((cx, cy), str(day), font=cal_font, fill=(235, 235, 235), anchor="mm")
    return c

# chamada final
CTA_A = 19.7
def cta_card(t):
    w, h = 820, 300
    c = card(w, h, 240); d = ImageDraw.Draw(c)
    # ícone
    d.ellipse((40, 60, 160, 180), fill=NUDE)
    d.rounded_rectangle((70, 92, 130, 150), radius=8, outline=FUNDO, width=4)
    d.line([(70, 108), (130, 108)], fill=FUNDO, width=4)
    for xx in (84, 116): d.line([(xx, 84), (xx, 98)], fill=FUNDO, width=5)
    d.line([(88, 128), (97, 137), (113, 118)], fill=FUNDO, width=5)
    d.text((190, 52), "Agende pelo", font=PF(58), fill=BRANCO)
    d.text((190, 118), "link da ", font=PF(58), fill=BRANCO)
    d.text((190 + d.textlength("link da ", font=PF(58)), 118), "bio", font=PFI(58), fill=NUDE)
    d.text((40, 222), "@thaisalmeidaabeauty", font=IN("SemiBold", 34), fill=NUDE)
    # botão pulsando
    pul = 1 + 0.04 * math.sin(max(0, t - CTA_A - 0.6) * 2 * math.pi / 1.2)
    bw, bh = 200 * pul, 64 * pul; bx, by = w - 40 - 200 + (200 - bw) / 2, 212 + (64 - bh) / 2
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=32, fill=NUDE)
    d.text((bx + bw / 2, by + bh / 2), "AGENDAR", font=IN("Bold", 28), fill=FUNDO, anchor="mm")
    return c

TOP = 250  # topo dos cartões (zona livre acima do rosto)

def frame_at(t):
    fr = scrim.copy()
    # gancho
    if t < 3.0:
        a = min(ease(t / 0.15), 1 - max(0, (t - 2.8) / 0.2))
        sc = 0.9 + 0.1 * ease(t / 0.12)
        place(fr, hook, W / 2, TOP, a, scale=sc)
    # legendas
    for a0, b0, im in caps:
        if a0 <= t <= b0:
            al = min(ease((t - a0) / 0.1), 1 - max(0, (t - (b0 - 0.08)) / 0.08))
            place(fr, im, W / 2, CAP_Y, al)
    # lista
    al, pin = inout(t, LIST_A, LIST_B)
    if al > 0:
        c = card(760, 330)
        for i, (txt, ti) in enumerate(LIST):
            p = ease((t - ti) / 0.2)
            if t >= ti:
                row = check_row(txt, min(1, (t - ti) / 0.2), p)
                c.alpha_composite(row, (int(50 - 40 * (1 - p)), 22 + i * 98))
        sc, pad = shadow(c)
        place(fr, sc, W / 2, TOP - pad, al, dy=30 * (1 - pin))
    # número
    al, pin = inout(t, NUM_A, NUM_B)
    if al > 0:
        sc, pad = shadow(num_card(t))
        place(fr, sc, W / 2, TOP - pad, al, dy=30 * (1 - pin))
    # calendário
    al, pin = inout(t, CAL_A, CAL_B)
    if al > 0:
        sc, pad = shadow(cal_card(t))
        place(fr, sc, W / 2, TOP - pad, al, dy=30 * (1 - pin))
    # chamada final
    if t >= CTA_A:
        p = ease((t - CTA_A) / 0.3)
        sc, pad = shadow(cta_card(t))
        place(fr, sc, W / 2, TOP - pad, p, dy=40 * (1 - p))
    return fr

if __name__ == "__main__":
    if len(sys.argv) > 2:  # modo prévia: salva quadros
        for ts in sys.argv[2].split(","):
            frame_at(float(ts)).save(f"prev_{ts}.png")
        sys.exit()
    n = int(round(DUR * FPS))
    out = sys.stdout.buffer
    for i in range(n):
        out.write(frame_at(i / FPS).tobytes())
