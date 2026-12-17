"""Ariel com a narração dela: cortes no tempo da fala + legenda palavra por palavra (padrão da marca)."""
import sys, subprocess, json
_a = sys.argv; sys.argv = [_a[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
import v11_ariel as A0
sys.argv = _a
V = A0.V; B = A0.B; CARAMELO = (168, 116, 63); XF = 0.3
# (arquivo, ini, fim, início no vídeo, fim no vídeo, girar)
PLAN = [("7298.mov", 0.3, 6.9, 0.0, 6.6, 0), ("7311.mov", 1.0, 4.4, 6.6, 10.0, 0), ("7297.mov", 0.0, 3.4, 10.0, 13.0, 0),
        ("7298.mov", 14.0, 46.0, 13.0, 22.2, 0), ("7299.mov", 0.0, 40.0, 22.2, 24.2, 1), ("7299.mov", 45.0, 50.0, 24.2, 26.6, 1),
        ("7302.mov", 0.0, 24.0, 26.6, 29.6, 0), ("7304.mov", 101.3, 103.5, 29.6, 31.5, 0), ("7307.mov", 0.0, 24.0, 31.5, 33.5, 0),
        ("7311.mov", 5.0, 12.0, 33.5, 40.2, 0)]
DUR = PLAN[-1][4]
def base():
    ins, fc = [], []
    for i, (f, a, b, t0, t1, rot) in enumerate(PLAN):
        d = (t1 - t0) + (XF if i < len(PLAN) - 1 else 0); sp = (b - a) / d
        ins += ["-ss", str(a), "-t", f"{b - a:.3f}", "-i", B + f]
        r = "hflip,vflip," if rot else ""
        fc.append(f"[{i}:v]{r}scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setpts=(PTS-STARTPTS)/{sp:.4f},fps=30,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=1,trim=duration={d:.3f}[v{i}]")
    prev = "v0"
    for i in range(1, len(PLAN)):
        fc.append(f"[{prev}][v{i}]xfade=transition=fade:duration={XF}:offset={PLAN[i][3]:.3f}[x{i}]"); prev = f"x{i}"
    fc.append(f"[{prev}]eq=contrast=1.04:saturation=0.98:gamma=1.02,colorbalance=rs=0.015:bs=-0.015,format=yuv420p,scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24[v]")
    open(V + "base2.txt", "w").write(";\n".join(fc))
    cmd = (f"ffmpeg -v error -y -threads 4 {' '.join(ins)} -filter_complex_script {V}base2.txt -map '[v]' -r 30 -t {DUR} -f rawvideo -pix_fmt bgr24 - | "
           f"RET_FORCA=0.3 RET_SIGMA=18 python3 /home/user/Edi-o-de-v-deo-/edita-ai/scripts/v2_retoque_pipe.py | ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - "
           f"-vf 'scale=out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p' -c:v libx264 -crf 16 -preset fast -color_primaries bt709 -color_trc bt709 -colorspace bt709 {V}base2.mp4")
    subprocess.run(cmd, shell=True, check=True)

FIX = {"acerearia": "a sereia", "eu.": "Ariel.", "mapa": "mapeamento", "em": "", "conto": "contem", "riel,": "Ariel,", "a": "a"}
raw = json.load(open(V + "palavras.json")); WORDS = []
for i, w in enumerate(raw):
    t = w["w"]
    if t == "acerearia": t = "a sereia"
    elif t == "eu." and i > 0 and raw[i - 1]["w"] == "e" and raw[i - 2]["w"] == "acerearia": t = "Ariel."
    elif t == "e" and i + 1 < len(raw) and raw[i + 1]["w"] == "eu." and raw[i - 1]["w"] == "acerearia": continue
    elif t == "mapa": t = "mapeamento"
    elif t == "em" and i > 0 and raw[i - 1]["w"] == "mapa": continue
    elif t == "conto": t = "contem"
    elif t == "riel,": t = "Ariel,"
    elif t == "a" and i + 1 < len(raw) and raw[i + 1]["w"] == "riel,": continue
    elif t == "e" and i + 2 < len(raw) and raw[i + 2]["w"] == "riel,": continue
    elif t == "Eu": t = "eu"
    WORDS.append((t, w["a"], w["b"]))
KEY = {"Ariel", "ruiva", "sereia", "cílios", "ruivo", "higienização", "durabilidade", "gatinho", "mapeamento", "preenchimento", "camada", "lado", "gostou", "parecido"}
def iskey(w): return w.strip(".,?!").lower() in {k.lower() for k in KEY}
groups, cur = [], []
for w in WORDS:
    cur.append(w)
    if w[0][-1] in ".,?!" or len(cur) == 4: groups.append(cur); cur = []
if cur: groups.append(cur)
cache = {}
def caption(gi, wi):
    if (gi, wi) in cache: return cache[(gi, wi)]
    g = groups[gi]; fI, fK = IN("Bold", 58), PFI(72); tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    toks = [w for w, _, _ in g]; sp = tmp.textlength(" ", font=fI); ws = [tmp.textlength(t, font=fK if iskey(t) else fI) for t in toks]
    im = Image.new("RGBA", (int(sum(ws) + sp * (len(toks) - 1)) + 60, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 30
    for i, t in enumerate(toks):
        k = iskey(t); col = CARAMELO if k else (NUDE if i == wi else BRANCO)
        d.text((x, 92), t, font=fK if k else fI, fill=col + (255,), anchor="ls"); x += ws[i] + sp
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((10, 6, 4, 220), (0, 3), im.split()[3]); out = sh.filter(ImageFilter.GaussianBlur(6)); out.alpha_composite(im)
    if out.width > 1040: out = out.resize((1040, int(out.height * 1040 / out.width)), Image.LANCZOS)
    cache[(gi, wi)] = out; return out
def cur_caption(t):
    for gi, g in enumerate(groups):
        a = g[0][1]; nxt = groups[gi + 1][0][1] if gi + 1 < len(groups) else g[-1][2] + 0.4
        if a - 0.04 <= t < min(nxt, g[-1][2] + 0.5):
            wi = max([i for i, (_, wa, _) in enumerate(g) if t >= wa - 0.03] or [0]); return caption(gi, wi)
    return None
bot = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(bot)
for y in range(1300, H): bd.line([(0, y), (W, y)], fill=(14, 9, 6, int(190 * ((y - 1300) / (H - 1300)) ** 1.1)))
T_ARR = 37.0
def _card():
    art = Image.open(V + "ariel.png").convert("RGBA"); art.thumbnail((250, 250), Image.LANCZOS)
    c = Image.new("RGBA", (280, 280), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, 279, 279), radius=30, fill=(253, 249, 245, 245), outline=NUDE, width=4)
    c.alpha_composite(art, ((280 - art.width) // 2, (280 - art.height) // 2)); return shadow(c, r=16, op=0.4)
CARD = _card()
def frame_at(t):
    fr = bot.copy()
    if t < 3.2:
        fr.alpha_composite(A0.scr); fr.alpha_composite(A0.scr); p = ease(t / 0.4); a = max(0, min(p, (3.2 - t) / 0.25))
        place(fr, CARD[0], W / 2, 50 - CARD[1], a, scale=0.85 + 0.15 * p)
        place(fr, A0.TOPO[0], W / 2, 355 - A0.TOPO[1], a, dy=14 * (1 - p)); place(fr, A0.TIT, W / 2, 395, a, dy=20 * (1 - p))
    c = cur_caption(t)
    if c is not None and t < T_ARR: place(fr, c, W / 2, 1580)
    if t >= T_ARR:
        p = ease((t - T_ARR) / 0.4); place(fr, A0.ARR[0], W / 2, 1640 - A0.ARR[1], p, dy=20 * (1 - p))
    return fr
if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "base": base(); sys.exit()
    if arg == "words": print(" ".join(w for w, _, _ in WORDS)); sys.exit()
    out = sys.stdout.buffer
    for i in range(int(round(DUR * FPS))): out.write(frame_at(i / FPS).tobytes())
