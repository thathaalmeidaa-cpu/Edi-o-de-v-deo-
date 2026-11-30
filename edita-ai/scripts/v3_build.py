"""v3 · teste de força do cílio de LED: edição simples (processo acelerado + teste em tempo real)."""
import sys, math, subprocess
_a = sys.argv; sys.argv = [_a[0]]
from v1_overlay import *
from v2_overlay import ROXO, ROXO_LUZ
sys.argv = _a

V = "/home/user/Edi-o-de-v-deo-/edita-ai/v3/"
# (novo_ini, novo_fim, orig_ini, orig_fim)
SEG = [(0.0, 3.0, 15.0, 18.0), (3.0, 9.0, 18.0, 64.0), (9.0, 23.0, 70.5, 84.5), (23.0, 26.0, 85.0, 90.0), (26.0, 28.5, 90.0, 92.5)]
DUR = SEG[-1][1]

def build_base():
    ins, fc, lab = [], [], []
    for i, (a, b, oa, ob) in enumerate(SEG):
        sp = (ob - oa) / (b - a)
        ins += ["-ss", f"{oa}", "-t", f"{ob - oa:.3f}", "-i", V + "original.mov"]
        fc.append(f"[{i}:v]scale=1080:1920:flags=lanczos,setpts=(PTS-STARTPTS)/{sp:.4f},fps=30,setsar=1,trim=duration={b - a:.3f}[v{i}]")
        lab.append(f"[v{i}]")
    fc.append("".join(lab) + f"concat=n={len(SEG)}:v=1:a=0,format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "4", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-r", "30",
                    "-c:v", "libx264", "-crf", "15", "-preset", "fast", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", V + "base.mp4"], check=True)

scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(scrim)
for y in range(0, 700): sd.line([(0, y), (W, y)], fill=(0, 0, 0, int(120 * (1 - y / 700) ** 1.3)))
for y in range(1300, H): sd.line([(0, y), (W, y)], fill=(0, 0, 0, int(200 * ((y - 1300) / (H - 1300)) ** 1.1)))

def faixa(im, px=36, py=14):
    out = Image.new("RGBA", (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((0, 0, out.width - 1, out.height - 1), radius=22, fill=MARROM + (230,))
    out.alpha_composite(im, (px, py)); return out

def led_runs(parts, size):
    """texto com 'LED' roxo e brilhando (padrão aprovado)"""
    f, fi = PF(size), PFI(size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    fonts = [fi if hl else f for _, hl in parts]
    wsum = sum(tmp.textlength(t, font=ft) for (t, _), ft in zip(parts, fonts)); asc, desc = f.getmetrics(); P = 30
    img = Image.new("RGBA", (int(wsum) + 2 * P, asc + desc + 2 * P), (0, 0, 0, 0)); glow = img.copy()
    d, gd = ImageDraw.Draw(img), ImageDraw.Draw(glow); x = P
    for (t, hl), ft in zip(parts, fonts):
        if t.strip().upper().startswith("LED"):
            gd.text((x, P), t, font=ft, fill=ROXO_LUZ + (255,), stroke_width=4, stroke_fill=ROXO_LUZ + (255,)); d.text((x, P), t, font=ft, fill=ROXO)
        else: d.text((x, P), t, font=ft, fill=(NUDE if hl else BRANCO) + (255,))
        x += d.textlength(t, font=ft)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 130), (0, 4), img.split()[3])
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    for r in (18, 7): out.alpha_composite(glow.filter(ImageFilter.GaussianBlur(r)))
    out.alpha_composite(img); return out

HOOK = stack([etiqueta("•  TESTE DE FORÇA"), led_runs([("Cílios de ", False), ("LED", True), (":", False)], 96),
              led_runs([("será que ", False), ("aguenta", True), ("?", False)], 96)], gap=-28)
def tag(txt):
    f = IN("Bold", 30); w = ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(txt, font=f)
    im = Image.new("RGBA", (int(w) + 40, 54), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 53), radius=27, fill=NUDE); d.text((20, 9), txt, font=f, fill=FUNDO); return im
TEXTS = [  # (ini, fim, imagem)
    (3.2, 8.8, faixa(stack([led_runs([("Colagem e secagem", False)], 54), led_runs([("com luz de ", False), ("LED", True)], 54)], gap=-40))),
    (9.4, 14.2, faixa(stack([led_runs([("Agora só os ", False), ("fios", True)], 56), led_runs([("segurando a pinça", False)], 56)], gap=-40))),
    (14.4, 19.5, faixa(led_runs([("E ", False), ("não solta", True), ("!", False)], 62))),
    (23.1, 28.5, faixa(stack([led_runs([("Durabilidade de", False)], 56), led_runs([("30 a 40 dias", True)], 64)], gap=-40))),
]
TAG8 = tag("ACELERADO")
def cta():
    c = card(700, 150, 238); d = ImageDraw.Draw(c)
    d.text((350, 52), "Agende pelo link da bio", font=PF(46), fill=BRANCO, anchor="mm")
    d.text((350, 108), "@thaisalmeidaabeauty", font=IN("SemiBold", 30), fill=NUDE, anchor="mm"); return shadow(c)
CTA, CTA_PAD = cta()

def frame_at(t):
    fr = scrim.copy()
    if t < 3.0:
        a = min(ease(t / 0.15), 1 - max(0, (t - 2.8) / 0.2)); place(fr, HOOK, W / 2, 250, a, scale=0.9 + 0.1 * ease(t / 0.12))
    for a0, b0, im in TEXTS:
        if a0 <= t <= b0:
            al = min(ease((t - a0) / 0.2), 1 - max(0, (t - (b0 - 0.15)) / 0.15)); place(fr, im, W / 2, 270, al, dy=20 * (1 - ease((t - a0) / 0.25)))
    if 3.0 <= t < 9.0: place(fr, TAG8, W - 30 - TAG8.width / 2, 1460, min(1, (t - 3) / 0.2, (9 - t) / 0.2))
    if t >= 26.0:
        p = ease((t - 26.0) / 0.3); place(fr, CTA, W / 2, 1300 - CTA_PAD, p, dy=30 * (1 - p))
    return fr

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "base": build_base(); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == "prev":
        for ts in sys.argv[2].split(","): frame_at(float(ts)).save(V + f"prev_{ts}.png")
        sys.exit()
    out = sys.stdout.buffer
    for i in range(int(round(DUR * FPS))): out.write(frame_at(i / FPS).tobytes())
