"""Vem fazer comigo: Cílios Efeito Ariel — passo a passo mudo (narração dela), título só no início e @ no fim."""
import sys, subprocess
_a = sys.argv; sys.argv = [_a[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
sys.argv = _a
V = "/home/user/Edi-o-de-v-deo-/edita-ai/v11/"; B = V + "brutos/"
CARAMELO = (168, 116, 63); XF = 0.3
# (arquivo, início, fim, velocidade, girar180)
SEG = [("7298.mov", 0.5, 3.8, 1.0, 0),     # antes (com título)
       ("7297.mov", 0.0, 3.5, 1.0, 0),     # cílios usados
       ("7298.mov", 14.0, 44.0, 6.0, 0),   # higienização
       ("7299.mov", 0.0, 40.0, 8.0, 1),    # pad e fitas
       ("7299.mov", 45.0, 53.0, 1.6, 1),   # mapeamento
       ("7302.mov", 0.0, 60.0, 8.0, 0),    # aplicação
       ("7304.mov", 96.0, 104.0, 1.6, 0),  # aplicação + LED
       ("7307.mov", 0.0, 49.0, 8.0, 0),    # retirando fitas
       ("7311.mov", 0.0, 7.0, 1.0, 0),     # resultado abrindo os olhos
       ("7311.mov", 7.0, 12.0, 1.0, 0)]    # resultado final (+ @)
FOTOS = [("7315.heic", 2.0), ("7316.heic", 2.2)]
DURS = [(b - a) / s for _, a, b, s, _ in SEG] + [d for _, d in FOTOS]
T0, acc = [], 0.0
for i, d in enumerate(DURS): T0.append(acc); acc += d - (XF if i < len(DURS) - 1 else 0)
DUR = round(acc, 2)

def base():
    import pillow_heif; pillow_heif.register_heif_opener()
    for f, _ in FOTOS: Image.open(B + f).convert("RGB").save(V + f.replace(".heic", ".jpg"), quality=95)
    ins, fc = [], []
    for i, (f, a, b, sp, rot) in enumerate(SEG):
        ins += ["-ss", str(a), "-t", f"{b - a:.3f}", "-i", B + f]
        r = "hflip,vflip," if rot else ""
        fc.append(f"[{i}:v]{r}scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setpts=(PTS-STARTPTS)/{sp},fps=30,setsar=1,format=yuv420p,trim=duration={DURS[i]:.3f}[v{i}]")
    n = len(SEG)
    for k, (f, d) in enumerate(FOTOS):
        j = n + k; fr = int(d * 30); ins += ["-loop", "1", "-framerate", "30", "-t", str(d), "-i", V + f.replace(".heic", ".jpg")]
        fc.append(f"[{j}:v]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=z='1+0.05*on/{fr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setsar=1,format=yuv420p,trim=duration={d}[v{j}]")
    prev = "v0"
    for i in range(1, len(DURS)):
        fc.append(f"[{prev}][v{i}]xfade=transition=fade:duration={XF}:offset={T0[i]:.3f}[x{i}]"); prev = f"x{i}"
    fc.append(f"[{prev}]eq=contrast=1.04:saturation=0.98:gamma=1.02,colorbalance=rs=0.015:bs=-0.015,format=yuv420p,scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24[v]")
    open(V + "base.txt", "w").write(";\n".join(fc))
    cmd = (f"ffmpeg -v error -y -threads 4 {' '.join(ins)} -filter_complex_script {V}base.txt -map '[v]' -r 30 -f rawvideo -pix_fmt bgr24 - | "
           f"RET_FORCA=0.3 RET_SIGMA=18 python3 /home/user/Edi-o-de-v-deo-/edita-ai/scripts/v2_retoque_pipe.py | ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - "
           f"-vf 'scale=out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p' -c:v libx264 -crf 16 -preset fast -color_primaries bt709 -color_trc bt709 -colorspace bt709 {V}base.mp4")
    subprocess.run(cmd, shell=True, check=True)

def spaced(d, cx, y, txt, font, fill, track=5):
    w = sum(d.textlength(c, font=font) for c in txt) + track * (len(txt) - 1); x = cx - w / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + track
def pill(txt, size=30, bg=NUDE, fg=MARROM):
    f = IN("Bold", size); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); w = sum(tmp.textlength(c, font=f) for c in txt) + 5 * (len(txt) - 1)
    im = Image.new("RGBA", (int(w) + 76, size + 36), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=bg); spaced(d, im.width / 2, 16, txt, f, fg); return shadow(im, r=12, op=0.35)
def titulo():
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); f, fi = PF(100), PFI(110)
    im = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y, parts in ((120, [("Cílios", 0)]), (250, [("Efeito ", 0), ("Ariel", 1)])):
        w = sum(tmp.textlength(t, font=fi if a else f) for t, a in parts); x = (W - w) / 2
        for t, a in parts: d.text((x, y), t, font=fi if a else f, fill=(CARAMELO if a else BRANCO) + (255,), anchor="ls"); x += tmp.textlength(t, font=fi if a else f)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((10, 6, 4, 220), (0, 4), im.split()[3]); out = sh.filter(ImageFilter.GaussianBlur(9)); out.alpha_composite(im); return out
TIT = titulo(); TOPO = pill("VEM FAZER COMIGO")
ARR = pill("@THAISALMEIDAABEAUTY", 30, MARROM, NUDE)
scr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(scr)
for y in range(0, 720): sd.line([(0, y), (W, y)], fill=(14, 9, 6, int(175 * (1 - y / 720) ** 1.3)))
T_AT = T0[len(SEG) - 1]
def frame_at(t):
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t < T0[1]:
        fr = scr.copy(); p = ease(t / 0.4); a = max(0, min(p, (T0[1] - t) / 0.25))
        place(fr, TOPO[0], W / 2, 210 - TOPO[1], a, dy=14 * (1 - p)); place(fr, TIT, W / 2, 260, a, dy=20 * (1 - p))
    if t >= T_AT:
        p = ease((t - T_AT) / 0.4); place(fr, ARR[0], W / 2, 1620 - ARR[1], p, dy=20 * (1 - p))
    return fr
if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "base": base(); print(DUR); sys.exit()
    if arg == "info": print(DUR, [round(t, 2) for t in T0]); sys.exit()
    out = sys.stdout.buffer
    for i in range(int(round(DUR * FPS))): out.write(frame_at(i / FPS).tobytes())
