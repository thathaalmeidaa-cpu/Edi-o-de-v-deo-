"""Vídeo de boas-vindas ("Quem somos") NARRADO: mesmo visual do quem_somos.py, refeito no tempo da narração (64,5 s).
uso: python3 quem_somos_narrado.py PASTA | ffmpeg -f rawvideo ... (ver quem_somos_narrado.sh)  ;  ... PASTA prev t1,t2"""
import sys, os
_a = sys.argv[1:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import quem_somos as Q
# (fim do plano no tempo da narração, plano)   plano: ("v", arquivo, início) | ("f", foto, zoom_de, zoom_até, desloc_x)
PLANOS = [   # v3: sem nenhuma imagem repetida (material novo de 22/12)
    (3.40,  ("v", "IMG_5316.MOV", 0.4)),            # fachada · seja bem-vindo
    (6.25,  ("v", "IMG_5330.mov", 0.2)),            # porta · mais do que um lugar
    (8.50,  ("f", "IMG_5404", 1.00, 1.08, 0)),      # família
    (10.65, ("f", "IMG_5400", 1.08, 1.00, 0)),
    (13.65, ("v", "IMG_6826.MOV", 4.6)),            # Palavra: Bíblia erguida no púlpito
    (16.25, ("f", "foto_1a98", 1.00, 1.08, 0)),
    (18.95, ("f", "foto_ad9d", 1.08, 1.00, 0)),
    (21.85, ("f", "IMG_5324", 1.00, 1.08, 0)),      # amor
    (24.75, ("f", "IMG_5382", 1.08, 1.00, 0)),
    (27.70, ("f", "IMG_5405", 1.00, 1.08, 0)),
    (29.90, ("v", "IMG_6807.MOV", 0.0)),            # Espírito Santo: mãos levantadas
    (32.80, ("v", "IMG_5339.MOV", 0.0)),
    (35.10, ("v", "IMG_7687.MOV", 7.0)),            # ministração no louvor
    (37.40, ("f", "IMG_5374", 1.08, 1.00, 0)),
    (40.00, ("f", "nova_homem_orando", 1.00, 1.08, 0)),  # testemunho
    (42.50, ("f", "n_IMG_7679", 1.08, 1.00, 0)),
    (45.50, ("v", "IMG_7708.MOV", 4.4)),            # crianças orando de joelhos
    (47.90, ("f", "n_IMG_7712", 1.00, 1.08, 0)),
    (50.00, ("v", "IMG_7656.MOV", 0.0)),            # servimos (louvor, teclado)
    (51.55, ("f", "nova_grupo_orando", 1.00, 1.10, 0)),  # comunhão
    (53.20, ("f", "n_foto_cdc4", 1.10, 1.00, 0)),   # adoramos
    (56.25, ("v", "IMG_7655.MOV", 5.0, 0.42)),      # caminhamos juntos (igreja cheia, horizontal recortado)
    (58.50, ("v", "IMG_7687.MOV", 26.6)),           # somos a Cidade Forte (banda)
    (59.60, ("f", "IMG_5377", 1.00, 1.06, 0)),      # uma igreja
    (60.60, ("f", "IMG_5402", 1.06, 1.00, 0)),      # uma família
    (61.60, ("f", "nova_ministracao", 1.00, 1.06, 0)),  # um propósito
    (64.80, ("v", "IMG_5321.MOV", 0.45)),           # você também pode fazer parte (pega o olhar dela p/ ele + os dois chamando)
]
SHOTS = []; ini = 0.0
for fim, pl in PLANOS:
    d = round(fim - ini, 3)
    SHOTS.append(("v", pl[1], pl[2], d) if pl[0] == "v" else ("f", pl[1], d, pl[2], pl[3], pl[4])); ini = fim
Q.SHOTS = SHOTS
CX = {pl[1] + str(pl[2]): pl[3] for _, pl in PLANOS if pl[0] == "v" and len(pl) > 3}
import subprocess
from PIL import Image as _I
def video_frames(shot):   # preenche 9:16 cortando (vídeos horizontais também), CX = posição do corte
    _, arq, ini, d = shot; n = int(round(d * Q.FPS)); cx = CX.get(arq + str(ini), 0.5)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(ini), "-t", f"{d + 0.2:.2f}", "-i", os.path.join(Q.PASTA, "raw", arq),
        "-vf", f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920:(iw-1080)*{cx}:(ih-1920)/2,fps=30,eq=contrast=1.05:saturation=0.97",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last = None
    for i in range(n):
        b = p.stdout.read(1080 * 1920 * 3)
        if len(b) == 1080 * 1920 * 3: last = _I.frombytes("RGB", (1080, 1920), b)
        yield last
    p.kill()
Q.video_frames = video_frames
Q.TEMPOS = []; acc = 0
for s in SHOTS:
    d = s[3] if s[0] == "v" else s[2]; Q.TEMPOS.append((acc, acc + d)); acc += d
Q.FIM_A = acc; Q.DUR = acc + 3.6
Q.TEXTOS = [
    (0.25, 6.05, "BEM-VINDO À", "Cidade Forte"),
    (6.35, 10.55, "SOMOS UMA", "Família"),
    (10.75, 18.85, "UMA IGREJA DA", "Palavra"),
    (19.0, 27.6, "UMA IGREJA DO", "Amor"),
    (27.75, 37.25, "UMA IGREJA DO", "Espírito Santo"),
    (37.45, 47.7, "UMA IGREJA DE", "Testemunho"),
    (48.6, 50.0, "SERVIMOS COM", "Alegria"),
    (50.05, 51.5, "CRESCEMOS EM", "Comunhão"),
    (51.55, 53.15, "ADORAMOS COM", "Intensidade"),
    (53.2, 56.2, "CAMINHAMOS", "Juntos"),
    (56.3, 58.45, "SOMOS A", "Cidade Forte"),
    (58.55, 59.6, "UMA", "Igreja"),
    (59.62, 60.6, "UMA", "Família"),
    (60.62, 61.55, "UM", "Propósito"),
    (61.65, 64.7, "VOCÊ TAMBÉM PODE", "Fazer parte"),
]
# ---- estilo atual da igreja: linha de cima Inter Light espaçada (branco) + palavra em Playfair itálico azul; cartão final escuro
_m2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"); _src = open(_m2).read()
_g = {}; exec(_src[:_src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)), _g)
from PIL import Image, ImageDraw
import numpy as np
W, H = 1080, 1920
_cache = {}
def texto(top, main):
    if (top, main) not in _cache:
        im = Image.new("RGBA", (W, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        _g["espacado"](d, W / 2, 30, top, _g["IL"](42), _g["BRANCO"], 12)
        sz = 150
        while d.textlength(main, font=_g["SERIF_I"](sz)) > 940: sz -= 6
        d.text((W / 2, 200), main, font=_g["SERIF_I"](sz), fill=_g["AZUL_LUZ"], anchor="mm")
        _cache[(top, main)] = _g["sombra"](im, r=18, op=0.8)
    return _cache[(top, main)]
_ys = np.arange(H, dtype=np.float32)[:, None] / H
_grad = Image.new("RGBA", (W, H), (0, 0, 0, 255))
_grad.putalpha(Image.fromarray((np.clip((_ys - 0.45) / 0.45, 0, 1) ** 1.3 * 0.75 * 255 * np.ones((1, W))).astype(np.uint8)))
def sm(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
def colar(fr, im, y, a):
    if a <= 0: return
    if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    fr.alpha_composite(im, ((W - im.width) // 2 - 54 if im.width > W else (W - im.width) // 2, int(y)))
_lg = _g["logo_branca"](300)
def fim_card(t):
    p = t - Q.FIM_A
    fr = Image.new("RGBA", (W, H), (8, 10, 16, 255))
    colar(fr, _lg, 420, sm((p - 0.1) / 0.6))
    im = Image.new("RGBA", (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    _g["espacado"](d, W / 2, 20, "CULTOS", _g["IL"](34), _g["AZUL_LUZ"], 14)
    d.text((W / 2, 150), "Quinta · 20h", font=_g["SERIF_I"](92), fill=_g["BRANCO"], anchor="mm")
    d.text((W / 2, 270), "Domingo · 19h", font=_g["SERIF_I"](92), fill=_g["BRANCO"], anchor="mm")
    d.line((W / 2 - 45, 360, W / 2 + 45, 360), fill=_g["AZUL_LUZ"], width=3)
    _g["espacado"](d, W / 2, 395, "RUA PADRE FAUSTINO, 245 · NOVA VISTA · BH", _g["IL"](28), (200, 202, 210), 5)
    colar(fr, im, 930, sm((p - 0.5) / 0.6))
    im2 = Image.new("RGBA", (W, 220), (0, 0, 0, 0)); d2 = ImageDraw.Draw(im2)
    _g["espacado"](d2, W / 2, 20, "@CIDADEFORTECHURCH_", _g["ISB"](34), _g["BRANCO"], 6)
    d2.text((W / 2, 130), "Venha nos visitar. Tem lugar para você!", font=_g["SERIF_I"](52), fill=_g["AZUL_LUZ"], anchor="mm")
    colar(fr, im2, 1480, sm((p - 1.0) / 0.6))
    return fr
def frame_at(t, base):
    if t >= Q.FIM_A + 0.35: return fim_card(t)
    fr = base.convert("RGBA"); fr.alpha_composite(_grad)
    for a, b, top, main in Q.TEXTOS:
        if a <= t < b:
            al = sm((t - a) / 0.3) * (1 - sm((t - (b - 0.15)) / 0.15))
            colar(fr, texto(top, main), 1230 + 25 * (1 - sm((t - a) / 0.4)), al)
    if t >= Q.FIM_A:   # passagem suave para o cartão final
        fr.alpha_composite(Image.new("RGBA", (W, H), (8, 10, 16, int(255 * sm((t - Q.FIM_A) / 0.35)))))
    return fr
Q.frame_at = frame_at; Q.fim_card = fim_card
if __name__ == "__main__":
    if len(_a) > 2 and _a[1] == "prev":
        ts = sorted(float(x) for x in _a[2].split(",")); last = None
        for i, b in enumerate(Q.base_frames()):
            t = i / Q.FPS
            for x in ts:
                if abs(t - x) < 0.5 / Q.FPS: frame_at(x, b).convert("RGB").save(f"prev_{x}.jpg", quality=88)
            last = b
        for x in ts:
            if x >= Q.FIM_A: frame_at(x, last).convert("RGB").save(f"prev_{x}.jpg", quality=88)
        print("dur", Q.DUR); sys.exit()
    out = sys.stdout.buffer; i = 0; last = None
    for b in Q.base_frames():
        out.write(frame_at(i / Q.FPS, b).convert("RGB").tobytes()); last = b; i += 1
    while i < int(Q.DUR * Q.FPS):
        out.write(frame_at(i / Q.FPS, last).convert("RGB").tobytes()); i += 1
