"""Mini aula Fox: base muda seguindo o roteiro, com etiquetas de etapa (narração dela entra depois)."""
import sys, subprocess
_a = sys.argv; sys.argv = [_a[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
sys.argv = _a
V = "/home/user/Edi-o-de-v-deo-/edita-ai/v9/"; B = V + "brutos/"
CARAMELO = (168, 116, 63)
# (arquivo, início, fim, velocidade, zoom, etiqueta)
SEG = [("7238.mov", 0.0, 3.5, 1.0, 1.0, None),
       ("7225.mov", 6.0, 13.0, 2.0, 1.15, "PAD"),
       ("7225.mov", 30.0, 39.0, 3.0, 1.15, "FITAS"),
       ("7225.mov", 44.0, 52.0, 1.6, 1.25, "MAPEAMENTO"),
       ("7228.mov", 0.0, 4.0, 1.0, 1.0, "CANTO EXTERNO"),
       ("7230.mov", 19.0, 24.0, 1.0, 1.0, "CAMADAS"),
       ("7226.mov", 162.5, 166.5, 1.0, 1.0, "LED"),
       ("7234.mov", 0.0, 3.3, 1.0, 1.0, None),
       ("7238.mov", 1.5, 6.2, 1.0, 1.0, "RESULTADO")]
FOTO = ("7235.jpg", 2.6)
T0, acc = [], 0.0
for s in SEG: T0.append(acc); acc += (s[2] - s[1]) / s[3]
FALA = acc; DUR = round(acc + FOTO[1], 2)

def base():
    ins, fc, lab = [], [], []
    for i, (f, a, b, sp, z, _) in enumerate(SEG):
        d = (b - a) / sp; ins += ["-ss", str(a), "-t", f"{b - a:.3f}", "-i", B + f]
        W2, H2 = int(1080 * z), int(1920 * z)
        fc.append(f"[{i}:v]scale={W2}:{H2}:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setpts=(PTS-STARTPTS)/{sp},fps=30,setsar=1,trim=duration={d:.3f}[v{i}]")
        lab.append(f"[v{i}]")
    n = len(SEG); ins += ["-loop", "1", "-framerate", "30", "-t", str(FOTO[1]), "-i", V + FOTO[0]]
    fr = int(FOTO[1] * 30)
    fc.append(f"[{n}:v]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=z='1+0.05*on/{fr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setsar=1[v{n}]")
    lab.append(f"[v{n}]")
    fc.append("".join(lab) + f"concat=n={n + 1}:v=1:a=0,eq=contrast=1.04:saturation=0.97:gamma=1.02,colorbalance=rs=0.015:bs=-0.015,format=yuv420p,scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24[v]")
    open(V + "base.txt", "w").write(";\n".join(fc))
    cmd = (f"ffmpeg -v error -y -threads 4 {' '.join(ins)} -filter_complex_script {V}base.txt -map '[v]' -r 30 -f rawvideo -pix_fmt bgr24 - | "
           f"RET_FORCA=0.3 RET_SIGMA=18 python3 /home/user/Edi-o-de-v-deo-/edita-ai/scripts/v2_retoque_pipe.py | ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - "
           f"-vf 'scale=out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p' -c:v libx264 -crf 16 -preset fast -color_primaries bt709 -color_trc bt709 -colorspace bt709 {V}base.mp4")
    subprocess.run(cmd, shell=True, check=True)

def spaced(d, cx, y, txt, font, fill, track=5):
    w = sum(d.textlength(c, font=font) for c in txt) + track * (len(txt) - 1); x = cx - w / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + track
def pill(txt, size=32):
    f = IN("Bold", size); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); w = sum(tmp.textlength(c, font=f) for c in txt) + 5 * (len(txt) - 1)
    im = Image.new("RGBA", (int(w) + 76, size + 36), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=NUDE); spaced(d, im.width / 2, 16, txt, f, MARROM); return shadow(im, r=12, op=0.35)
def titulo():
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); f1, f2 = PF(96), PFI(104)
    im = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    spaced(d, W / 2, 20, "MINI AULA", IN("Bold", 34), NUDE + (255,), 8)
    t1, t2 = "Efeito ", "Fox"; w = tmp.textlength(t1, font=f1) + tmp.textlength(t2, font=f2); x = (W - w) / 2
    d.text((x, 180), t1, font=f1, fill=BRANCO, anchor="ls"); d.text((x + tmp.textlength(t1, font=f1), 180), t2, font=f2, fill=CARAMELO, anchor="ls")
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((10, 6, 4, 210), (0, 4), im.split()[3]); out = sh.filter(ImageFilter.GaussianBlur(8)); out.alpha_composite(im); return out
TIT = titulo()
PILLS = [(T0[i], T0[i] + (s[2] - s[1]) / s[3], pill(s[5])) for i, s in enumerate(SEG) if s[5]]
def arroba():
    f = IN("Bold", 32); txt = "@THAISALMEIDAABEAUTY"; tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); w = sum(tmp.textlength(c, font=f) for c in txt) + 5 * (len(txt) - 1)
    im = Image.new("RGBA", (int(w) + 80, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 69), radius=35, fill=MARROM); spaced(d, im.width / 2, 17, txt, f, NUDE); return shadow(im, r=12, op=0.35)
ARR = arroba()
scr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(scr)
for y in range(0, 520): sd.line([(0, y), (W, y)], fill=(14, 9, 6, int(110 * (1 - y / 520) ** 1.4)))
for y in range(1500, H): sd.line([(0, y), (W, y)], fill=(14, 9, 6, int(170 * ((y - 1500) / (H - 1500)) ** 1.2)))
def frame_at(t):
    fr = scr.copy()
    if t < T0[1] - 0.1:
        p = ease(t / 0.4); a = min(p, (T0[1] - 0.1 - t) / 0.25); place(fr, TIT, W / 2, 230, max(0, a), dy=20 * (1 - p))
    for a0, b0, (im, pad) in PILLS:
        if a0 <= t < b0:
            p = ease((t - a0) / 0.25); al = min(p, 1, (b0 - t) / 0.15); place(fr, im, W / 2, 300 - pad, al, dy=14 * (1 - p), scale=0.9 + 0.1 * p)
    if t >= FALA:
        p = ease((t - FALA) / 0.35); place(fr, ARR[0], W / 2, 1640 - ARR[1], p, dy=20 * (1 - p))
    return fr
if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "base": base(); print(DUR); sys.exit()
    if arg == "info": print(DUR, [round(t, 2) for t in T0]); sys.exit()
    if arg == "prev":
        for ts in sys.argv[2].split(","): frame_at(float(ts)).save(V + f"p_{ts}.png")
        sys.exit()
    out = sys.stdout.buffer
    for i in range(int(round(DUR * FPS))): out.write(frame_at(i / FPS).tobytes())
