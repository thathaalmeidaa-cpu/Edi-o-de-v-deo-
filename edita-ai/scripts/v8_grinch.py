"""Trend Grinch: antes (gt_a) → mãos verdes → depois (gt_b), sem som, virada na batida (~14,4 s do áudio da trend)."""
import subprocess
V = "/home/user/Edi-o-de-v-deo-/edita-ai/v8/"; A, B = V + "brutos/gt_a.mov", V + "brutos/gt_b.mov"
# (arquivo, início, fim, velocidade, zoom, cx, cy, zoom_final)
SEG = [
    (A, 1.45, 13.15, 1.0, 1.00, 0.5, 0.5, 1.00),
    (A, 13.15, 13.50, 1.0, 1.00, 0.5, 0.55, 1.45),   # empurra para as mãos
    (B, 0.00, 1.30, 0.6, 1.00, 0.5, 0.5, 1.05),      # mãos verdes (câmera lenta)
    (B, 1.30, 5.20, 1.0, 1.00, 0.5, 0.5, 1.06),      # revelação
    (B, 2.60, 4.60, 0.6, 1.80, 0.5, 0.42, 1.90),     # close nos olhos
    (B, 3.40, 5.20, 0.6, 2.20, 0.34, 0.40, 2.30),    # close em um olho
    (B, 4.20, 5.20, 0.5, 1.15, 0.5, 0.45, 1.00),     # final abrindo
]
ins, fc, lab = [], [], []
for i, (f, a, b, sp, z0, cx, cy, z1) in enumerate(SEG):
    d_out = (b - a) / sp; n = max(1, int(round(d_out * 30)))
    ins += ["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", f]
    fc.append(f"[{i}:v]scale=1620:2880:flags=lanczos,setpts=(PTS-STARTPTS)/{sp},fps=30,"
              f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='max(0,min(iw-iw/zoom,iw*{cx}-iw/zoom/2))':y='max(0,min(ih-ih/zoom,ih*{cy}-ih/zoom/2))':d=1:s=1080x1920:fps=30,"
              f"setsar=1,trim=duration={d_out:.3f},setpts=PTS-STARTPTS[v{i}]")
    lab.append(f"[v{i}]")
fc.append("".join(lab) + f"concat=n={len(SEG)}:v=1:a=0,eq=contrast=1.04:saturation=1.03:gamma=1.02,format=yuv420p,"
          "scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24[v]")
open(V + "base.txt", "w").write(";\n".join(fc))
dur = sum((b - a) / sp for _, a, b, sp, *_ in SEG); print("dur", round(dur, 2), "virada", round(sum((b - a) / sp for _, a, b, sp, *_ in SEG[:3]) + 0.3, 2))
cmd = (f"ffmpeg -v error -y -threads 4 {' '.join(ins)} -filter_complex_script {V}base.txt -map '[v]' -r 30 -f rawvideo -pix_fmt bgr24 - | "
       f"RET_FORCA=0.45 RET_SIGMA=22 python3 /home/user/Edi-o-de-v-deo-/edita-ai/scripts/v2_retoque_pipe.py | ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - "
       f"-vf 'scale=out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p' -c:v libx264 -crf 16 -preset fast -color_primaries bt709 -color_trc bt709 -colorspace bt709 {V}base.mp4")
subprocess.run(cmd, shell=True, check=True)
