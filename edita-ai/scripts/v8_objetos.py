"""Cartões com objetos (rímel / cílios postiços) com X, no 'antes' da trend Grinch."""
import sys, math
sys.argv = [sys.argv[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
O = "/home/user/Edi-o-de-v-deo-/edita-ai/v8/obj/"
VERM = (205, 70, 60)
def cartao(png, nome):
    cw, chh = 340, 430; c = Image.new("RGBA", (cw, chh), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, cw - 1, chh - 1), radius=28, fill=(255, 255, 255, 250))
    im = Image.open(O + png).convert("RGBA"); im.thumbnail((cw - 60, 300), Image.LANCZOS)
    c.alpha_composite(im, ((cw - im.width) // 2, 30 + (300 - im.height) // 2))
    d.text((cw / 2, 385), nome, font=IN("Bold", 34), fill=MARROM, anchor="mm")
    return c
def xis(c, p):
    d = ImageDraw.Draw(c); cx, cy, r = c.width / 2, 180, 120 * p
    if p > 0:
        d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=VERM, width=22); d.line([(cx - r, cy + r), (cx + r, cy - r)], fill=VERM, width=22)
CARDS = [("rimel.png", "Rímel", 1.9, 5.0, (60, 330)), ("cilios.png", "Cílios postiços", 5.1, 9.2, (735, 600))]
BASE = {n: cartao(p, n) for p, n, *_ in CARDS}
def frame_at(t):
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for p, n, a, b, (x, y) in CARDS:
        if a <= t <= b:
            q = ease((t - a) / 0.3); al = min(1, q * 1.5, (b - t) / 0.25)
            c = BASE[n].copy(); xis(c, ease((t - a - 1.2) / 0.25) if t > a + 1.2 else 0)
            rot = c.rotate(-6 if x < 500 else 6, resample=Image.BICUBIC, expand=True)
            sc, pad = shadow(rot, r=16, op=0.4)
            place(fr, sc, x + rot.width / 2, y - pad, al, scale=0.85 * (0.6 + 0.4 * q))
    return fr
if __name__ == "__main__":
    if len(sys.argv) > 1: pass
    import subprocess
    DUR = 26.1; out = sys.stdout.buffer
    for i in range(int(DUR * FPS)): out.write(frame_at(i / FPS).tobytes())
