"""Stories de rotina: cortes rápidos, sem som; versão com e sem texto."""
import sys, subprocess
_a = sys.argv; sys.argv = [_a[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
sys.argv = _a
V = "/home/user/Edi-o-de-v-deo-/edita-ai/v7/"
CARAMELO = (168, 116, 63)
# (arquivo, início, duração, zoom, centro_x, centro_y, texto)
SP = 1.5  # luta acelerada
LUTA = [("6570", 22.9), ("6572", 15.7), ("6570", 24.9), ("6573", 44.6), ("6574", 12.6), ("6570", 26.4), ("6572", 17.4), ("6574", 16.3)]
POS = {"6570": (1.15, 0.80), "6572": (1.25, 0.60), "6573": (1.30, 0.55), "6574": (1.35, 0.48)}
CL = [(f, a, round(2.0 / SP, 3), POS[f][0], POS[f][1], 0.55, "Treino" if i == 0 else None, SP) for i, (f, a) in enumerate(LUTA)] + [
      ("6578", 1.2, 1.5, 1.0, 0.5, 0.5, "Comida de verdade", 1), ("6576", 2.6, 1.3, 1.0, 0.5, 0.5, None, 1), ("6579", 1.0, 1.2, 1.0, 0.5, 0.5, None, 1),
      ("6582", 2.0, 1.6, 1.0, 0.5, 0.5, "A caminho", 1), ("6584", 3.2, 1.7, 1.0, 0.5, 0.5, "Organizando o espaço", 1), ("6586", 0.1, 2.4, 1.0, 0.5, 0.5, "Pronta pra atender", 1)]
T0 = []; acc = 0
for c in CL: T0.append(acc); acc += c[2]
DUR = round(acc, 2)

def base():
    ins, fc, lab = [], [], []
    for i, (f, a, d, z, cx, cy, _, sp) in enumerate(CL):
        ins += ["-ss", str(a), "-t", f"{d * sp:.3f}", "-i", V + f"brutos/{f}.mov"]
        W2, H2 = int(1080 * z), int(1920 * z)
        fc.append(f"[{i}:v]scale={W2}:{H2}:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920:'(iw-1080)*{cx}':'(ih-1920)*{cy}',setpts=(PTS-STARTPTS)/{sp},fps=30,setsar=1,trim=duration={d:.3f},setpts=PTS-STARTPTS[v{i}]")
        lab.append(f"[v{i}]")
    fc.append("".join(lab) + f"concat=n={len(CL)}:v=1:a=0,eq=contrast=1.04:saturation=0.97:gamma=1.02,colorbalance=rs=0.015:bs=-0.015,fade=t=out:st={DUR - 0.35}:d=0.35,format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "4", *ins, "-f", "lavfi", "-t", str(DUR), "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex", ";".join(fc),
                    "-map", "[v]", "-map", f"{len(CL)}:a", "-r", "30", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-colorspace", "bt709", "-c:a", "aac", "-shortest", "-movflags", "+faststart", V + "rotina_sem_texto.mp4"], check=True)

def spaced(d, cx, y, txt, font, fill, track=5):
    w = sum(d.textlength(c, font=font) for c in txt) + track * (len(txt) - 1); x = cx - w / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + track
def pill(txt, size=34):
    f = IN("Bold", size); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1))); w = sum(tmp.textlength(c, font=f) for c in txt.upper()) + 5 * (len(txt) - 1)
    im = Image.new("RGBA", (int(w) + 80, size + 38), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=NUDE); spaced(d, im.width / 2, 17, txt.upper(), f, MARROM); return shadow(im, r=12, op=0.35)
def titulo():
    f, fi = PF(72), PFI(78); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lines = [[("Antes de ", 0), ("atender", 1), ("...", 0)]]
    im = Image.new("RGBA", (W, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for parts in lines:
        w = sum(tmp.textlength(t, font=fi if a else f) for t, a in parts); x = (W - w) / 2
        for t, a in parts: d.text((x, 100), t, font=fi if a else f, fill=(CARAMELO if a else BRANCO) + (255,), anchor="ls"); x += tmp.textlength(t, font=fi if a else f)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((10, 6, 4, 200), (0, 4), im.split()[3]); out = sh.filter(ImageFilter.GaussianBlur(8)); out.alpha_composite(im); return out
TIT = titulo()
PILLS = [(T0[i], (shadow_p := pill(c[6]))) for i, c in enumerate(CL) if c[6]]
scr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(scr)
for y in range(0, 520): sd.line([(0, y), (W, y)], fill=(14, 9, 6, int(120 * (1 - y / 520) ** 1.4)))
def frame_at(t):
    fr = scr.copy()
    if t < DUR - 0.35:
        place(fr, TIT, W / 2, 250, min(1, ease(t / 0.3)))
    for k, (a, (im, pad)) in enumerate(PILLS):
        b = PILLS[k + 1][0] if k + 1 < len(PILLS) else DUR
        if a <= t < b:
            p = ease((t - a) / 0.25); al = min(p, 1 - max(0, (t - (b - 0.15)) / 0.15)) if k + 1 < len(PILLS) else p
            place(fr, im, W / 2, 400 - pad, al, dy=14 * (1 - p))
    return fr
if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "base": base(); print(DUR); sys.exit()
    if arg == "prev":
        for ts in sys.argv[2].split(","): frame_at(float(ts)).save(V + f"sp_{ts}.png")
        sys.exit()
    out = sys.stdout.buffer
    for i in range(int(round(DUR * FPS))): out.write(frame_at(i / FPS).tobytes())
