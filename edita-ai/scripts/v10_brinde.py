"""Brinde de Natal: passo a passo das xícaras, mudo (narração dela), transições em fade, fontes da marca."""
import sys, subprocess
_a = sys.argv; sys.argv = [_a[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
sys.argv = _a
V = "/home/user/Edi-o-de-v-deo-/edita-ai/v10/"; B = V + "brutos/"
CARAMELO = (168, 116, 63); XF = 0.35
# (arquivo, início, fim, velocidade, etiqueta)
SEG = [("7274.mov", 0.0, 3.4, 1.0, None),
       ("7272.mov", 0.0, 5.6, 1.4, "AS XÍCARAS"),
       ("7268.mov", 0.0, 8.0, 2.0, "O ADESIVO"),
       ("7269.mov", 10.0, 58.0, 6.0, "APLICAÇÃO"),
       ("7270.mov", 0.0, 48.0, 6.0, "ACABAMENTO"),
       ("7271.mov", 0.0, 3.2, 1.0, "PRONTA!"),
       ("7275.mov", 0.0, 5.0, 1.0, None),
       ("7274.mov", 9.0, 14.5, 1.0, None)]
DURS = [(b - a) / s for _, a, b, s, _ in SEG]
T0, acc = [], 0.0
for i, d in enumerate(DURS): T0.append(acc); acc += d - (XF if i < len(DURS) - 1 else 0)
DUR = round(acc, 2); T_END = T0[-1]

def base():
    ins, fc = [], []
    for i, (f, a, b, sp, _) in enumerate(SEG):
        ins += ["-ss", str(a), "-t", f"{b - a:.3f}", "-i", B + f]
        fc.append(f"[{i}:v]scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setpts=(PTS-STARTPTS)/{sp},fps=30,setsar=1,format=yuv420p,trim=duration={DURS[i]:.3f}[v{i}]")
    prev = "v0"
    for i in range(1, len(SEG)):
        fc.append(f"[{prev}][v{i}]xfade=transition=fade:duration={XF}:offset={T0[i]:.3f}[x{i}]"); prev = f"x{i}"
    fc.append(f"[{prev}]eq=contrast=1.05:saturation=1.02:gamma=1.01,colorbalance=rs=0.02:bs=-0.02,format=yuv420p[v]")
    open(V + "base.txt", "w").write(";\n".join(fc))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "4", *ins, "-filter_complex_script", V + "base.txt", "-map", "[v]", "-r", "30",
                    "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", V + "base.mp4"], check=True)

def spaced(d, cx, y, txt, font, fill, track=5):
    w = sum(d.textlength(c, font=font) for c in txt) + track * (len(txt) - 1); x = cx - w / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + track
def pill(txt, size=32, bg=NUDE, fg=MARROM):
    f = IN("Bold", size); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); w = sum(tmp.textlength(c, font=f) for c in txt) + 5 * (len(txt) - 1)
    im = Image.new("RGBA", (int(w) + 76, size + 36), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=bg); spaced(d, im.width / 2, 16, txt, f, fg); return shadow(im, r=12, op=0.35)
def bloco(lines, size=96):
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); f, fi = PF(size), PFI(int(size * 1.08))
    im = Image.new("RGBA", (W, int(size * 1.25 * len(lines)) + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = size + 20
    for parts in lines:
        w = sum(tmp.textlength(t, font=fi if a else f) for t, a in parts); x = (W - w) / 2
        for t, a in parts: d.text((x, y), t, font=fi if a else f, fill=(CARAMELO if a else BRANCO) + (255,), anchor="ls"); x += tmp.textlength(t, font=fi if a else f)
        y += int(size * 1.2)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((10, 6, 4, 220), (0, 4), im.split()[3]); out = sh.filter(ImageFilter.GaussianBlur(9)); out.alpha_composite(im); return out
TIT = bloco([[("Brinde de ", 0), ("Natal", 1)]], 104)
TOPO = pill("FEITO POR MIM", 30)
FIM = bloco([[("Links dos ", 0), ("materiais", 1)], [("na ", 0), ("bio", 1)]], 84)
SHOPEE = pill("ACHADINHOS SHOPEE", 30)
ARR = pill("@THAISALMEIDAABEAUTY", 30, MARROM, NUDE)
PILLS = [(T0[i] + 0.1, T0[i] + DURS[i] - XF, pill(s[4])) for i, s in enumerate(SEG) if s[4]]
scr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(scr)
for y in range(0, 720): sd.line([(0, y), (W, y)], fill=(14, 9, 6, int(185 * (1 - y / 720) ** 1.3)))
fimbg = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fimbg)
for y in range(H): fd.line([(0, y), (W, y)], fill=(20, 12, 8, int(200 * (1 - abs(y - 1000) / 1000) ** 0.8)))
import os
SO_TITULO = os.environ.get("SO_TITULO") == "1"
def frame_at(t):
    fr = scr.copy() if (not SO_TITULO or t < T0[1]) else Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if SO_TITULO and t >= T0[1]: return fr
    if t < T0[1]:
        p = ease(t / 0.4); a = min(p, (T0[1] - t) / 0.25)
        if not SO_TITULO: place(fr, TOPO[0], W / 2, 230 - TOPO[1], max(0, a), dy=14 * (1 - p))
        place(fr, TIT, W / 2, 300, max(0, a), dy=20 * (1 - p))
    for a0, b0, (im, pad) in PILLS:
        if a0 <= t < b0:
            p = ease((t - a0) / 0.25); al = min(p, 1, (b0 - t) / 0.15); place(fr, im, W / 2, 300 - pad, al, dy=14 * (1 - p), scale=0.9 + 0.1 * p)
    if t >= T_END:
        p = ease((t - T_END) / 0.5)
        fb = fimbg.copy(); fb.putalpha(fb.split()[3].point(lambda v: int(v * p))); fr.alpha_composite(fb)
        place(fr, SHOPEE[0], W / 2, 760 - SHOPEE[1], p, dy=14 * (1 - p)); place(fr, FIM, W / 2, 830, p, dy=24 * (1 - p))
        place(fr, ARR[0], W / 2, 1150 - ARR[1], ease((t - T_END - 0.4) / 0.4) if t > T_END + 0.4 else 0)
    return fr
if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "base": base(); print(DUR); sys.exit()
    if arg == "info": print(DUR, [round(t, 2) for t in T0]); sys.exit()
    out = sys.stdout.buffer
    for i in range(int(round(DUR * FPS))): out.write(frame_at(i / FPS).tobytes())
