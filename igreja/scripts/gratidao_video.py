"""Reels "Por que você é grato?" (1080x1920, 30 qps): depoimentos curtos em sequência, legenda palavra a palavra,
abertura com a pergunta, 1 Tessalonicenses 5:18 e cartão final. Instrumental baixinho por baixo.
uso: python3 gratidao_video.py PASTA_UPLOADS PAL.json INSTRUMENTAL SAIDA.mp4 [prev t1,t2,...]
PAL.json = {arquivo_sem_ext: [[inicio, fim, palavra], ...]} (faster-whisper com word_timestamps)
"""
import sys, os, json, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
_m2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"); _src = open(_m2).read()
_g = {}; exec(_src[:_src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)), _g)
IL, ISB, SERIF_I, BRANCO, AZUL, sombra, espacado = _g["IL"], _g["ISB"], _g["SERIF_I"], _g["BRANCO"], _g["AZUL_LUZ"], _g["sombra"], _g["espacado"]
IM = lambda s: ImageFont.truetype(_g["INTER"] + "Inter-Medium.otf", s)
UP, PALF, MUS, OUT = sys.argv[1:5]; PREV = sys.argv[6] if len(sys.argv) > 6 and sys.argv[5] == "prev" else None
W, H, FPS = 1080, 1920, 30
PAL = json.load(open(PALF))
# o whisper juntou o "posso falar?" ao "Eu": tempos reais do "Eu sou" medidos na energia do áudio
for arq, i, t in [("4a34eb48-IMG_7777", 0, 1.70), ("4a34eb48-IMG_7777", 1, 1.84)]: PAL[arq][i][0] = t

# depoimentos: (arquivo, início, fim) -- cortes nas pausas, sem a pergunta de quem filmava
CLIPES = [
    ("4a34eb48-IMG_7777", 1.60, 8.95),    # o Senhor me encontrou, hoje eu tenho vida (sem o "posso falar?" do início)
    ("6e54a53b-IMG_7781", 0.45, 8.35),    # Deus transformou a minha família, o meu casamento
    ("6188c6fd-IMG_7785", 0.60, 12.20),   # por tudo que Deus fez... não conseguiria descrever
    ("bc5ce5a9-IMG_7779", 1.55, 14.00),   # pela vida do Pedro... estamos colhendo frutos
    ("822b0729-IMG_7772", 4.00, 15.80),   # nosso crescimento como igreja
]
D_ABER, D_VERS, D_FIM = 2.6, 4.2, 3.0
SEG = [("aber", D_ABER, None)] + [("v", b - a, c) for c in CLIPES for (_, a, b) in [c]] + [("vers", D_VERS, None), ("fim", D_FIM, None)]
INI = np.cumsum([0] + [s[1] for s in SEG]); DUR = float(INI[-1])
ENTRA = {c[0]: INI[i + 1] for i, c in enumerate(CLIPES)}   # onde cada depoimento entra na linha do tempo

# ---------------- legenda ----------------
FIX = {}
pal = []
for arq, a, b in CLIPES:
    for s, e, w in PAL[arq]:
        if a - 0.1 <= s < b - 0.15:
            off = ENTRA[arq] - a; pal.append({"w": FIX.get(f"{w}@{s}", w), "a": max(ENTRA[arq], s + off), "b": min(e + off, ENTRA[arq] + b - a), "clip": arq})
grupos, g = [], []
for i, w in enumerate(pal):
    g.append(w)
    nxt = pal[i + 1] if i + 1 < len(pal) else None
    if len(g) == 4 or w["w"][-1] in ".,?" or nxt is None or nxt["clip"] != w["clip"]: grupos.append(g); g = []
def legenda(t):
    for gi, g in enumerate(grupos):
        prox = grupos[gi + 1][0]["a"] if gi + 1 < len(grupos) and grupos[gi + 1][0]["clip"] == g[0]["clip"] else 1e9
        if g[0]["a"] - 0.05 <= t < min(prox, g[-1]["b"] + 0.6):
            im = Image.new("RGBA", (W, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = IM(52)
            tot = sum(d.textlength(w["w"] + " ", font=f) for w in g); x = (W - tot) / 2
            atual = ([w for w in g if w["a"] <= t] or [None])[-1]
            for w in g:
                d.text((x, 40), w["w"], font=f, fill=AZUL if w is atual else BRANCO); x += d.textlength(w["w"] + " ", font=f)
            return sombra(im, r=10, op=0.85)

# ---------------- utilidades ----------------
def sm(p): p = max(0.0, min(1.0, float(p))); return p * p * (3 - 2 * p)
def colar(fr, im, x, y, a):
    if a <= 0: return
    if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(x), int(y)))
_ys = np.arange(H, dtype=np.float32)[:, None] / H
def grad(top, base, forca):
    a = np.maximum(np.clip((top - _ys) / top, 0, 1) ** 1.3, np.clip((_ys - (1 - base)) / base, 0, 1) ** 1.2)
    m = Image.new("RGBA", (W, H), (0, 0, 0, 255)); m.putalpha(Image.fromarray((a * forca * 255 * np.ones((1, W))).astype(np.uint8))); return m
GRAD_LEG = grad(0.14, 0.38, 0.7)
def escuro(im, k=0.3, blur=36):
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(blur))).astype(np.float32) * k; a[..., 2] += 10; a[..., 0] -= 3
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

TR = 0.2
def zoom_blur(im, e, sentido):
    e = float(e)
    if e <= 0.01: return im
    z = 1 + (0.14 if sentido > 0 else 0.10) * e; cw, ch = W / z, H / z
    im = im.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    pq = im.resize((W // 3, H // 3), Image.BILINEAR).filter(ImageFilter.GaussianBlur(7 * e)).resize((W, H), Image.BILINEAR)
    im = Image.blend(im, pq, min(1, e * 1.6))
    if e > 0.5: im = Image.blend(im, Image.new("RGB", (W, H), (255, 255, 255)), 0.10 * (e - 0.5) * 2)
    return im

def frames_video(arq, ini, n):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ini), "-i", os.path.join(UP, arq + ".mp4"), "-t", f"{n / FPS + 0.3:.2f}",
                          "-vf", f"fps=30,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}", "-an",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last = None
    for i in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: last = Image.frombytes("RGB", (W, H), b)
        z = 1.0 + 0.035 * i / max(1, n - 1)          # aproximação lenta, dá vida ao plano fixo
        cw, ch = W / z, H / z
        yield last.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) * 0.42, (W + cw) / 2, (H - ch) * 0.42 + ch))
    p.kill()
def quadro(arq, t):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", os.path.join(UP, arq + ".mp4"), "-frames:v", "1",
                        "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (W, H), b)

# ---------------- textos ----------------
def txt_aber():
    t = Image.new("RGBA", (W, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    espacado(d, W / 2, 40, "CIDADE FORTE CHURCH · 2026", IL(32), BRANCO, 12)
    d.line((W / 2 - 40, 105, W / 2 + 40, 105), fill=AZUL, width=3)
    d.text((W / 2, 250), "Por que você", font=SERIF_I(128), fill=BRANCO, anchor="mm")
    d.text((W / 2, 400), "é grato?", font=SERIF_I(150), fill=AZUL, anchor="mm")
    return sombra(t, r=18, op=0.8)
ABER = txt_aber()
VERS = ["\u201cEm tudo, dai graças,", "porque esta é a vontade", "de Deus em Cristo Jesus", "para convosco.\u201d"]
def txt_vers():
    t = Image.new("RGBA", (W, 480), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    for k, ln in enumerate(VERS): d.text((W / 2, 60 + k * 86), ln, font=SERIF_I(64), fill=BRANCO, anchor="mm")
    espacado(d, W / 2, 410, "1 TESSALONICENSES 5:18", IL(30), AZUL, 9)
    return sombra(t, r=14, op=0.8)
VERS_IM = txt_vers()
LOGO = _g["logo_branca"](300); LOGO_P = _g["logo_branca"](150)
def _assin():
    t = Image.new("RGBA", (W, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    espacado(d, W / 2, 30, "CIDADE FORTE CHURCH", IL(28), (225, 228, 236), 9)
    return sombra(t, r=8, op=0.8).crop((24, 24, 24 + W, 24 + 90))
ASSIN = _assin()
def fim_card(p):
    fr = Image.new("RGBA", (W, H), (8, 10, 16, 255))
    colar(fr, LOGO, (W - LOGO.width) // 2, 520, sm(p / 0.5))
    t = Image.new("RGBA", (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    espacado(d, W / 2, 20, "CIDADE FORTE CHURCH", IL(36), BRANCO, 12)
    d.line((W / 2 - 45, 100, W / 2 + 45, 100), fill=AZUL, width=3)
    d.text((W / 2, 190), "Quinta · 20h", font=SERIF_I(84), fill=BRANCO, anchor="mm")
    d.text((W / 2, 300), "Domingo · 19h", font=SERIF_I(84), fill=BRANCO, anchor="mm")
    espacado(d, W / 2, 400, "@CIDADEFORTECHURCH_", ISB(32), AZUL, 6)
    colar(fr, t, 0, 1000, sm((p - 0.35) / 0.5))
    return fr

# ---------------- montagem ----------------
BG_ABER = escuro(quadro(*CLIPES[0][:2])).convert("RGBA")
BG_VERS = escuro(quadro(CLIPES[-1][0], CLIPES[-1][2] - 0.3), 0.25).convert("RGBA")
def frames():
    anterior = None
    for k, (tipo, d, par) in enumerate(SEG):
        n = int(round(INI[k + 1] * FPS)) - int(round(INI[k] * FPS)); t0 = int(round(INI[k] * FPS))
        src = frames_video(par[0], par[1], n) if tipo == "v" else iter([None] * n)
        for i, base in enumerate(src):
            t = (t0 + i) / FPS; p = t - INI[k]
            if tipo == "v":
                if p < TR and k > 0: base = zoom_blur(base, 1 - sm(p / TR), -1)
                if p > d - TR and SEG[k + 1][0] == "v": base = zoom_blur(base, sm((p - (d - TR)) / TR), 1)
                fr = base.convert("RGBA"); fr.alpha_composite(GRAD_LEG)
                leg = legenda(t)
                if leg is not None: colar(fr, leg, (W - leg.width) // 2, 1480, 1)
            elif tipo == "aber":
                fr = BG_ABER.copy(); colar(fr, ABER, (W - ABER.width) // 2, 600 + 30 * (1 - sm(p / 0.7)), sm(p / 0.6) * (1 - sm((p - (d - 0.3)) / 0.3)))
                colar(fr, LOGO_P, (W - LOGO_P.width) // 2, 1250, sm((p - 0.4) / 0.6) * (1 - sm((p - (d - 0.3)) / 0.3)))
            elif tipo == "vers":
                fr = BG_VERS.copy(); colar(fr, VERS_IM, (W - VERS_IM.width) // 2, 700 + 20 * (1 - sm((p - 0.2) / 0.6)), sm((p - 0.2) / 0.6))
            else:
                fr = fim_card(p)
            if tipo != "fim": colar(fr, ASSIN, 0, 1745, 1)
            if tipo in ("vers", "fim") and p < 0.35 and anterior is not None: fr = Image.blend(anterior.convert("RGBA"), fr, sm(p / 0.35))
            if tipo == "v" and k == 1 and p < 0.35: fr = Image.blend(anterior.convert("RGBA"), fr, sm(p / 0.35))
            if i == n - 1: anterior = fr
            yield t, fr

# ---------------- áudio ----------------
LIMPA = ("highpass=f=100,lowpass=f=12000,afftdn=nf=-25:nr=12:tn=1,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=2.5,"
         "deesser=i=0.4,acompressor=threshold=-22dB:ratio=3:attack=6:release=180:makeup=2,loudnorm=I=-16:TP=-2:LRA=6")
def audio(T):
    # instrumental: emendas no ponto de loop (0,65 ~ 19,35 s); nunca passar de 19,95 s (vinheta do TikTok)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", MUS, "-vn", "-ar", "48000", "-ac", "2", f"{T}/m.wav"], check=True)
    sub = ["-ss", "0", "-to", "19.35", "-i", f"{T}/m.wav"] + ["-ss", "0.65", "-to", "19.35", "-i", f"{T}/m.wav"] * 2 + ["-ss", "0.65", "-to", "7.2", "-i", f"{T}/m.wav"]
    v1 = INI[1]; vf = INI[-3]   # fala entre v1 e vf
    vol = f"if(lt(t,{v1-0.6:.2f}),0.5,if(lt(t,{v1:.2f}),0.5-0.4*(t-{v1-0.6:.2f})/0.6,if(lt(t,{vf:.2f}),0.10,0.10+0.42*clip((t-{vf:.2f})/1.0,0,1))))"
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + sub + ["-filter_complex",
        f"[0:a][1:a]acrossfade=d=0.3[q];[q][2:a]acrossfade=d=0.3[r];[r][3:a]acrossfade=d=0.3,afade=t=in:d=0.6,afade=t=out:st={DUR-1.8:.2f}:d=1.8,"
        f"apad=whole_dur={DUR:.2f},atrim=0:{DUR:.2f},volume='{vol}':eval=frame", f"{T}/mus.wav"], check=True)
    ins, fc, labs = [], [], []
    for i, (arq, a, b) in enumerate(CLIPES):
        ins += ["-i", os.path.join(UP, arq + ".mp4")]; ms = int(round(ENTRA[arq] * 1000))
        fc.append(f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,{LIMPA},"
                  f"afade=t=in:d=0.08,afade=t=out:st={b-a-0.15:.2f}:d=0.15,adelay={ms}|{ms}[c{i}]"); labs.append(f"[c{i}]")
    n = len(CLIPES)
    fc.append(f"{''.join(labs)}amix=inputs={n}:duration=longest:normalize=0,apad=whole_dur={DUR:.2f}[voz];"
              f"[{n}:a]anull[m];[voz][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.9[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + ins + ["-i", f"{T}/mus.wav", "-filter_complex", ";".join(fc), "-map", "[a]", "-t", f"{DUR:.2f}", f"{T}/audio.wav"], check=True)

if __name__ == "__main__":
    if PREV:
        alvo = sorted(float(x) for x in PREV.split(","))
        for t, fr in frames():
            for x in alvo:
                if abs(t - x) < 0.5 / FPS: fr.convert("RGB").save(f"prev_{x}.jpg", quality=88)
        print("dur", DUR); sys.exit()
    T = tempfile.mkdtemp(); audio(T)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", f"{T}/audio.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for t, fr in frames(): enc.stdin.write(fr.convert("RGB").tobytes())
    enc.stdin.close(); enc.wait(); print("dur", DUR)
