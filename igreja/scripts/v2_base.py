"""Gera base.mov (1080x1920) com os trechos de cortes.json, um pedaço por vez (pouca memória).
Recorte leve (zoom 1,15, topo) direto do 4K para aproximar o pastor sem perder nitidez.
uso: python3 v2_base.py ORIGINAL.mov cortes.json SAIDA.mov [ZOOM CENTRO_X(0-1) TOPO_Y(0-1)]"""
import sys, subprocess, json, tempfile
src, cj, out = sys.argv[1:4]
KEEP = json.load(open(cj))["KEEP"]
tmp = tempfile.mkdtemp(); lst = []
if len(sys.argv) > 4:
    z, cx, ty = map(float, sys.argv[4:7])
    VF = f"crop=iw/{z}:ih/{z}:min(max(iw*{cx}-iw/{z}/2\\,0)\\,iw-iw/{z}):ih*{ty},scale=1080:1920:flags=lanczos,fps=30"
else:
    VF = "crop=iw/1.15:ih/1.15:(iw-iw/1.15)/2:0,scale=1080:1920:flags=lanczos,fps=30"
for i, (a, b) in enumerate(KEEP):
    nf = max(1, round((b - a) * 30)); d = nf / 30; p = f"{tmp}/p{i:02d}.mov"  # imagem e som com o MESMO tamanho
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", src, "-vf", VF,
                    "-af", f"afade=t=in:d=0.015,afade=t=out:st={d - 0.025:.3f}:d=0.025,apad,atrim=0:{d:.6f}", "-frames:v", str(nf),
                    "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", "-r", "30",
                    "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", p], check=True)
    lst.append(p)
open(f"{tmp}/l.txt", "w").write("".join(f"file '{p}'\n" for p in lst))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-c", "copy", out], check=True)
