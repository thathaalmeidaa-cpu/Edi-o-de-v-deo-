"""Gera base2.mov: trechos do original + pausa (HOLD s, som ambiente da igreja) depois das 3 primeiras frases.
Cada pedaço é gerado separado (pouca memória) e depois emendado.
uso: python3 v1_base.py ORIGINAL.mov SAIDA.mov"""
import sys, subprocess, os, tempfile
SEG = [(11.02, 15.62), (15.85, 19.30), (20.30, 23.55), (24.50, 26.60)]
HOLD = 1.0; AMB = 9.6  # som ambiente (igreja em silêncio) a partir de 9,6 s
src, out = sys.argv[1], sys.argv[2]
tmp = tempfile.mkdtemp(); lst = []
ENC = ["-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]
def run(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
for i, (s, e) in enumerate(SEG):
    d = e - s; p = f"{tmp}/p{i}.mov"
    run("-ss", str(s), "-t", f"{d:.3f}", "-i", src, "-vf", "scale=1080:1920,fps=30",
        "-af", f"afade=t=in:d=0.02,afade=t=out:st={d-0.03:.3f}:d=0.03", *ENC, p); lst.append(p)
    if i < 3:
        h = f"{tmp}/h{i}.mov"
        run("-ss", f"{e-0.1:.3f}", "-i", src, "-ss", str(AMB), "-t", str(HOLD), "-i", src, "-map", "0:v", "-map", "1:a",
            "-vf", f"scale=1080:1920,fps=30,trim=end_frame=1,tpad=stop_mode=clone:stop_duration={HOLD}",
            "-af", f"afade=t=in:d=0.05,afade=t=out:st={HOLD-0.05}:d=0.05", "-t", str(HOLD), *ENC, h); lst.append(h)
open(f"{tmp}/l.txt", "w").write("".join(f"file '{p}'\n" for p in lst))
run("-f", "concat", "-safe", "0", "-i", f"{tmp}/l.txt", "-c", "copy", out)
