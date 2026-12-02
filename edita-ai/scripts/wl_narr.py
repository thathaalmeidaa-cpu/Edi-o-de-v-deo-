"""WL Transportes · versão com narração (áudio 2, pausas secas). Reaproveita o visual de wl_build.py.
Uso: python3 wl_narr.py            -> wl/wl_narracao.mp4
     python3 wl_narr.py prev t1,t2 -> quadros de prévia"""
import sys, math, subprocess, json
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
import wl_build as K
from wl_build import (Image, ImageDraw, IN, W, H, FPS, NAVY, AZUL, AZUL_C, CINZA, CINZA_C, BRANCO,
                      ease, shadow, place, spaced, pill, line, pin, card, scrim, inout)
B, R = K.B, K.R

# ---------- narração: blocos de fala do áudio 2 (início, fim) ----------
BLK0 = [(0.60, 2.02), (2.33, 3.22), (3.70, 6.96), (7.46, 10.40), (10.47, 12.60), (12.98, 14.62),
       (14.83, 16.42), (16.59, 18.05), (18.16, 19.97), (20.28, 21.36), (21.57, 22.86), (23.23, 24.91), (25.18, 26.44)]
# margem para não picar começo/fim das palavras (sem invadir o bloco vizinho)
PRE, POS = 0.07, 0.07
BLK = []
for k, (a, b) in enumerate(BLK0):
    a2 = max(0.0, a - PRE, (BLK0[k - 1][1] + a) / 2 if k else 0.0)
    b2 = min(b + POS, (b + BLK0[k + 1][0]) / 2) if k + 1 < len(BLK0) else b + 0.15
    BLK.append((round(a2, 3), round(b2, 3)))
GAP = {1: 0.14, 2: 0.08}          # pausa curta para "...de frete | ou viagem?"; o resto fica seco
GAP_STD = 0.04
NB = []; t = 0.0
for i, (a, b) in enumerate(BLK):
    if i: t += GAP.get(i, GAP_STD)
    NB.append((t, t + b - a)); t += b - a
FALA = t
DUR = round(FALA + 1.3, 2)        # respiro no final com o cartão
def nb(i, frac=0.0):               # tempo novo dentro do bloco i
    a, b = NB[i]; return a + (b - a) * frac

# cues (tempo novo)
C_SERV = nb(2, 0.55)     # "Trabalhamos com fretes"
C_MUD = nb(3, 0.0)       # "mudanças residenciais"
C_MOV = nb(3, 0.55)      # "transporte de móveis e objetos"
C_BH = nb(4, 0.55)       # "em Belo Horizonte"
C_RM = nb(5, 0.0)        # "região metropolitana"
C_EST = nb(6, 0.0)       # "e para outros estados"
C_PERG = nb(8, 0.0)      # "Precisou mudar ou transportar alguma coisa?"
C_FIM = nb(10, 0.0)      # "Entre em contato e peça seu orçamento"
C_CHAME = nb(12, 0.0)    # "Chame a gente!"

# ---------- vídeo: trechos sem crianças, cortes nos cues ----------
CUTS = [0, nb(2, 0.0) - 0.05, C_SERV, C_MUD, C_MOV, C_BH, C_EST, C_PERG, C_FIM, DUR]
SRC = [("wl6.mp4", 0.20, 1.00),   # equipe WL no caminhão carregado (gancho)
       ("wl6.mp4", 3.60, 1.08),   # micro-ondas saindo
       ("wl2.mp4", 0.10, 1.00),   # vista de cima ("fretes")
       ("wl6.mp4", 26.5, 1.06),   # caminhão cheio de móveis ("mudanças residenciais")
       ("wl3.mp4", 2.50, 1.06),   # mesa entrando no caminhão (recorte)
       ("wl6.mp4", 12.0, 1.05),   # camiseta 90 no caminhão
       ("wl6.mp4", 18.6, 1.06),   # banqueta rosa
       ("wl6.mp4", 6.00, 1.05),   # entrando na garagem
       (None, 0, 1.0)]            # cartão final
K.SEG = [(s, o, round(CUTS[i + 1] - CUTS[i], 3), z) for i, (s, o, z) in enumerate(SRC)]

# ---------- textos ----------
HK_TAG = pill("FRETES • MUDANÇAS • VIAGENS")
HK1 = line([("Precisando de", False)], 84)
HK2 = line([("frete", True), (" ou ", False), ("viagem", True), ("?", False)], 118)
def hook(fr, t):
    out = 1 - max(0, (t - (C_SERV - 0.15)) / 0.15)
    for im, t0, y in ((HK_TAG, 0.0, 1180), (HK1, 0.12, 1270), (HK2, nb(2, 0.0) - 0.05, 1370)):
        p = ease((t - t0) / 0.28)
        if p > 0: place(fr, im, W / 2, y, min(p, out), dx=-140 * (1 - p))

def lista(t, itens, titulo, icone="check"):
    """cartão com itens que entram no tempo [(texto, t_in)]"""
    vis = sum(ease((t - ti) / 0.22) for _, ti in itens if t >= ti)
    w = 860; h = int(120 + 100 * max(1.0, vis))
    c = card(w, h); d = ImageDraw.Draw(c)
    spaced(d, 64, 40, titulo, IN("Bold", 28), CINZA, 7, anchor_left=True)
    d.line([(64, 92), (w - 64, 92)], fill=CINZA + (90,), width=2)
    for i, (txt, ti) in enumerate(itens):
        if t < ti: continue
        q = ease((t - ti) / 0.22); pa = min(1, (t - ti) / 0.22)
        y0 = 116 + i * 100; x0 = 64 - 30 * (1 - q)
        if icone == "check":
            d.ellipse((x0, y0 + 8, x0 + 60, y0 + 68), fill=AZUL + (int(60 + 195 * pa),))
            if pa >= 1: d.line([(x0 + 16, y0 + 39), (x0 + 27, y0 + 50), (x0 + 45, y0 + 27)], fill=BRANCO, width=7, joint="curve")
        else:
            c.alpha_composite(pin(52), (int(x0 + 4), int(y0 + 4 - 20 * (1 - q))))
        d.text((x0 + 92, y0 + 10), txt, font=IN("ExtraBold", 54), fill=BRANCO + (int(255 * q),))
    return c

SERV = [("Fretes", C_SERV), ("Mudanças residenciais", C_MUD), ("Móveis e objetos", C_MOV)]
REG = [("Belo Horizonte", C_BH), ("Região metropolitana", C_RM), ("Outros estados", C_EST)]
PG1 = line([("Precisou ", False), ("mudar", True), (" ou", False)], 92)
PG2 = line([("transportar", True), (" algo?", False)], 92)

def final(fr, t):
    K.final(fr, t, C_FIM)
    if t >= C_CHAME:  # "Chame a gente!" sobre o cartão final
        q = ease((t - C_CHAME) / 0.25)
        im = line([("Chame a ", False), ("gente", True), ("!", False)], 88)
        place(fr, im, W / 2, 1640, q, scale=1.25 - 0.25 * q)

def frame_at(t):
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t >= C_FIM: final(fr, t); return fr
    fr.alpha_composite(scrim)
    if t < C_SERV: hook(fr, t)
    elif t < C_BH - 0.05:
        al, pi_ = inout(t, C_SERV - 0.05, C_BH - 0.05)
        sc, pad = shadow(lista(t, SERV, "TRABALHAMOS COM")); place(fr, sc, W / 2, 240 - pad, al, dy=-40 * (1 - pi_))
    elif t < C_PERG - 0.05:
        al, pi_ = inout(t, C_BH - 0.05, C_PERG - 0.05)
        sc, pad = shadow(lista(t, REG, "ATENDEMOS", "pin")); place(fr, sc, W / 2, 240 - pad, al, dy=-40 * (1 - pi_))
    else:
        out = 1 - max(0, (t - (C_FIM - 0.15)) / 0.15)
        for im, t0, y in ((PG1, C_PERG, 1290), (PG2, C_PERG + 0.25, 1400)):
            p = ease((t - t0) / 0.28)
            if p > 0: place(fr, im, W / 2, y, min(p, out), dy=40 * (1 - p))
    return fr

def voz():
    fc, lab = [], []
    for i, (a, b) in enumerate(BLK):
        d = b - a
        fc.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03:curve=qsin,afade=t=out:st={d-0.06:.3f}:d=0.06:curve=qsin[s{i}]")
        lab.append(f"[s{i}]")
        if i + 1 < len(BLK):
            g = GAP.get(i + 1, GAP_STD)
            fc.append(f"aevalsrc=0:d={g}:s=48000:c=mono[g{i}]"); lab.append(f"[g{i}]")
    fc.append("".join(lab) + f"concat=n={len(lab)}:v=0:a=1,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,"
              f"loudnorm=I=-14:TP=-1.5:LRA=7,apad,atrim=0:{DUR},aformat=sample_rates=48000:channel_layouts=stereo[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", R + "audio2.ogg", "-filter_complex", ";".join(fc),
                    "-map", "[a]", "-ar", "48000", B + "voz_wl.wav"], check=True)

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "prev":
        for ts in sys.argv[2].split(","): frame_at(float(ts)).save(B + f"prev_{ts}.png")
        print(json.dumps(dict(DUR=DUR, FALA=round(FALA, 2), cuts=[round(c, 2) for c in CUTS], NB=[(round(a, 2), round(b, 2)) for a, b in NB]))); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == "ov":
        out = sys.stdout.buffer
        for i in range(int(round(DUR * FPS))): out.write(frame_at(i / FPS).tobytes())
        sys.exit()
    voz()
    ins, fc = K.base_cmd()
    n = len(K.SEG)
    ov = subprocess.Popen([sys.executable, __file__, "ov"], stdout=subprocess.PIPE)
    cmd = ["ffmpeg", "-v", "error", "-y", *ins, "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", B + "voz_wl.wav", "-filter_complex", fc, "-map", "[v]", "-map", f"{n + 1}:a", "-r", str(FPS),
           "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart",
           "-t", f"{DUR}", B + "wl_narracao.mp4"]
    subprocess.run(cmd, stdin=ov.stdout, check=True); ov.wait(); print("ok", DUR)
