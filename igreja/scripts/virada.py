"""Culto da Virada 2027: acabamento de um vídeo já editado no CapCut (720x1280) + capa.
 - tira a marca "CapCut" (faixa do topo: corta 54 px de cima e reenquadra 9:16), sobe para 1080x1920
 - 0-3,4 s: abertura "Culto da Virada · 2027" sobre um quadro limpo (cobre o "Momentos do Culto" gravado no vídeo)
 - CIDADE FORTE CHURCH em todo o vídeo, cartão final com horários; música original, normalizada e com fade
uso: python3 virada.py VIDEO SAIDA.mp4 CAPA.jpg [prev t1,t2]"""
import sys, os, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
_m2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capa_modelo2.py"); _src = open(_m2).read()
_g = {}; exec(_src[:_src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)), _g)
IL, ISB, SERIF_I, BRANCO, AZUL, sombra, espacado = _g["IL"], _g["ISB"], _g["SERIF_I"], _g["BRANCO"], _g["AZUL_LUZ"], _g["sombra"], _g["espacado"]
VID, OUT, CAPA = sys.argv[1:4]; PREV = sys.argv[5] if len(sys.argv) > 5 and sys.argv[4] == "prev" else None
W, H, FPS = 1080, 1920, 30
VF = f"fps={FPS},crop=690:1226:15:54,hqdn3d=1.2:1.2:4:4,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.7:5:5:0"   # limpa blocos da compressão e devolve nitidez
DV = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VID], capture_output=True, text=True).stdout)
ABER, T_LIMPO, D_FIM = 3.4, 48.5, 3.0          # abertura sobre o quadro de 48,5 s (igreja cheia, sem texto)
INI_FIM = DV - 1.2; DUR = INI_FIM + D_FIM

def sm(p): p = max(0.0, min(1.0, float(p))); return p * p * (3 - 2 * p)
def colar(fr, im, x, y, a):
    if a <= 0: return
    if a < 1: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    fr.alpha_composite(im, (int(x), int(y)))
def quadro(t):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", VID, "-frames:v", "1", "-vf", VF, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (W, H), b)
_ys = np.arange(H, dtype=np.float32)[:, None] / H
def veu(top, base, forca):
    a = np.maximum(np.clip((top - _ys) / top, 0, 1) ** 1.2, np.clip((_ys - (1 - base)) / base, 0, 1) ** 1.2) * forca
    return Image.fromarray(np.dstack([np.full((H, W), 3), np.full((H, W), 8), np.full((H, W), 20), (a * 255 * np.ones((1, W)))]).astype(np.uint8), "RGBA")

def titulo(escala=1.0):
    t = Image.new("RGBA", (W, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    espacado(d, W / 2, 40, "CIDADE FORTE CHURCH", IL(34), BRANCO, 13)
    d.line((W / 2 - 40, 102, W / 2 + 40, 102), fill=AZUL, width=3)
    d.text((W / 2, 225), "Culto da", font=SERIF_I(120), fill=BRANCO, anchor="mm")
    d.text((W / 2, 380), "Virada", font=SERIF_I(210), fill=AZUL, anchor="mm")
    espacado(d, W / 2, 545, "2 0 2 7", IL(64), BRANCO, 22)
    return sombra(t, r=18, op=0.85)
TIT = titulo()
LOGO = _g["logo_branca"](300); LOGO_P = _g["logo_branca"](140)
def _assin():
    t = Image.new("RGBA", (W, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    espacado(d, W / 2, 30, "CIDADE FORTE CHURCH", IL(28), (235, 238, 244), 9)
    return sombra(t, r=8, op=0.9).crop((24, 24, 24 + W, 24 + 90))
ASSIN = _assin(); VEU_B = veu(0.001, 0.16, 0.55)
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

LIMPO = quadro(T_LIMPO)
def abertura(p):
    z = 1.06 - 0.05 * p / ABER; cw, ch = W / z, H / z
    b = LIMPO.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    a = np.asarray(b).astype(np.float32) * 0.42; a[..., 2] += 8
    fr = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    colar(fr, TIT, (W - TIT.width) // 2, 560 + 30 * (1 - sm(p / 0.7)), sm(p / 0.6))
    colar(fr, LOGO_P, (W - LOGO_P.width) // 2, 1360, sm((p - 0.5) / 0.6))
    return fr

def frames():
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", VID, "-vf", VF, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = int(round(DUR * FPS)); ult = None
    for i in range(n):
        t = i / FPS
        b = p.stdout.read(W * H * 3) if t < DV else b""
        if len(b) == W * H * 3: ult = Image.frombytes("RGB", (W, H), b)
        fr = ult.convert("RGBA"); fr.alpha_composite(VEU_B); colar(fr, ASSIN, 0, 1760, 1)
        if t < ABER + 0.5:
            ab = abertura(min(t, ABER)); fr = ab if t < ABER else Image.blend(ab, fr, sm((t - ABER) / 0.5))
        if t >= INI_FIM:
            fr = Image.blend(fr, fim_card(t - INI_FIM), sm((t - INI_FIM) / 0.5))
        yield t, fr
    p.kill()

def quadro_ia(t):   # capa: super-resolução Real-ESRGAN (realesr-general-x4v3), misturada 70/30 com o original p/ não ficar "plástico"
    import torch, spandrel
    m = spandrel.ModelLoader().load_from_file(os.path.expanduser("~/.models/realesr-general-x4v3.pth")).model.eval()
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", VID, "-frames:v", "1", "-vf", "crop=690:1226:15:54", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    im = np.frombuffer(b, np.uint8).reshape(1226, 690, 3).copy()
    with torch.no_grad(): y = m(torch.from_numpy(im).permute(2, 0, 1)[None].float() / 255)
    sr = Image.fromarray((y[0].permute(1, 2, 0).clamp(0, 1).numpy() * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    return Image.blend(Image.fromarray(im).resize((W, H), Image.LANCZOS), sr, 0.7)
def capa():
    b = quadro_ia(T_LIMPO).convert("RGBA"); b.alpha_composite(veu(0.62, 0.22, 0.93))
    colar(b, TIT, (W - TIT.width) // 2, 40, 1)
    colar(b, LOGO_P, (W - LOGO_P.width) // 2, H - 300, 1)
    d = ImageDraw.Draw(b); espacado(d, W / 2, H - 110, "31 DE DEZEMBRO · 2026", IL(30), (225, 228, 236), 10)
    b.convert("RGB").save(CAPA, quality=95, subsampling=0)

if __name__ == "__main__":
    capa()
    if PREV:
        alvo = [float(x) for x in PREV.split(",")]
        for t, fr in frames():
            for x in alvo:
                if abs(t - x) < 0.5 / FPS: fr.convert("RGB").save(f"prev_{x}.jpg", quality=88)
            if t > max(alvo): break
        sys.exit()
    T = tempfile.mkdtemp()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VID, "-vn", "-af",
                    f"loudnorm=I=-14:TP=-1.5:LRA=9,afade=t=out:st={DV-1.6:.2f}:d=1.6,apad=whole_dur={DUR:.2f}", "-ar", "48000", f"{T}/a.wav"], check=True)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", f"{T}/a.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for t, fr in frames(): enc.stdin.write(fr.convert("RGB").tobytes())
    enc.stdin.close(); enc.wait(); print("dur", DUR)
