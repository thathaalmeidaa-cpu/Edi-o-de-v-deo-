"""Pinta de azul (AZUL_LUZ) um título branco que já vem gravado num vídeo editado (ex.: CapCut), mantendo toda a edição.
Acha a máscara do texto pelos pixels que ficam brancos parados durante o trecho em que o título está na tela.
uso: python3 recolorir_titulo.py ENTRADA SAIDA T_INI T_FIM Y0 Y1 [T_FADE] [KBPS]
  T_INI..T_FIM: quando o título está na tela; Y0..Y1: faixa vertical onde ele fica; até T_FADE o fundo é escuro (entrada com fade)."""
import sys, subprocess, json
import numpy as np
from PIL import Image, ImageFilter
IN, OUT = sys.argv[1:3]; T0, T1 = float(sys.argv[3]), float(sys.argv[4]); Y0, Y1 = int(sys.argv[5]), int(sys.argv[6])
TF = float(sys.argv[7]) if len(sys.argv) > 7 else T0; KB = sys.argv[8] if len(sys.argv) > 8 else "12000k"
AZ = np.array([120, 165, 255], np.float32)
info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", IN], capture_output=True, text=True).stdout)["streams"][0]
W, H = info["width"], info["height"]; n, d = map(int, info["r_frame_rate"].split("/")); FPS = n / d
def ler(args):
    p = subprocess.Popen(["ffmpeg", "-v", "error"] + args + ["-i", IN, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
# máscara estática: branco em >=90% dos quadros do miolo do trecho
mins = [f[Y0:Y1].min(2) for f in ler(["-ss", str(TF + 0.6), "-t", str(T1 - TF - 0.9)])]
st = (np.array(mins) > 212).mean(0) > 0.85
m = Image.fromarray((st * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
soft = np.zeros((H, W), np.float32); soft[Y0:Y1] = np.asarray(m, np.float32) / 255
print("máscara px", int(st.sum()))
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", info["r_frame_rate"], "-i", "-",
    "-i", IN, "-map", "0:v", "-map", "1:a:0?", "-c:v", "libx264", "-preset", "slow", "-b:v", KB, "-maxrate", KB, "-bufsize", "20M",
    "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i, f in enumerate(ler([])):
    t = i / FPS
    if T0 <= t < T1:
        a = f.astype(np.float32); lum = a.max(2, keepdims=True) / 255
        mn = a.min(2)
        if t < TF:   # entrada escura com fade: limiar relativo ao brilho do próprio texto
            pk = max(np.percentile(mn[soft > 0.9], 98), 8.0); w = soft * np.clip((mn - 0.45 * pk) / (0.35 * pk), 0, 1)
        else: w = soft * np.clip((mn - 165) / 55, 0, 1)
        w = w[..., None]; f = np.clip(a * (1 - w) + lum * AZ * w, 0, 255).astype(np.uint8)
    enc.stdin.write(f.tobytes())
enc.stdin.close(); enc.wait(); print("ok", OUT)
