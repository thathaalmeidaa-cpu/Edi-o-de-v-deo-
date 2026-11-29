"""Anúncio do curso: monta base (cortes + retoque), áudio e escreve tempos das palavras."""
import json, subprocess, os
B = "/home/user/Edi-o-de-v-deo-/edita-ai/curso/"
R = B + "brutos/"
Z = "scale=1166:2074:flags=lanczos,crop=1080:1920:43:80"
FIT = "scale=1080:1920:flags=lanczos,setsar=1"
# (novo_ini, novo_fim, fonte, ini_original, zoom)
VAR = os.environ.get("VAR", "a")
SEG_A = [
    (0.00, 2.60, "IMG_6002.mov", 0.40, False), (2.60, 4.60, "IMG_6016.mov", 4.00, False),
    (4.60, 6.35, "IMG_6019.mov", 3.00, True), (6.35, 10.90, "IMG_6029.mov", 0.60, False),
    (10.90, 13.60, "IMG_6022.mov", 0.60, True), (13.60, 15.85, "IMG_6031.mov", 0.70, False),
    (15.85, 18.50, "IMG_6037.mov", 3.00, True), (18.50, 21.40, "IMG_6051.jpg", 0, False),
    (21.40, 22.85, "IMG_6031.mov", 8.50, True), (22.85, 24.60, "IMG_6075.jpg", 0, False)]
SEG_B = [  # opção 2: começa pelo resultado (formandas), outra ordem de imagens
    (0.00, 2.60, "IMG_6051.jpg", 0, False), (2.60, 4.60, "IMG_6002.mov", 3.80, True),
    (4.60, 6.35, "IMG_6016.mov", 4.00, False), (6.35, 10.90, "IMG_6029.mov", 0.60, False),
    (10.90, 13.60, "IMG_6020.mov", 0.50, True), (13.60, 15.85, "IMG_6031.mov", 0.70, False),
    (15.85, 18.50, "IMG_6037.mov", 3.00, True), (18.50, 21.40, "IMG_6022.mov", 4.00, True),
    (21.40, 22.85, "IMG_6031.mov", 8.50, True), (22.85, 24.60, "IMG_6075.jpg", 0, False)]
SEG = SEG_B if VAR == "b" else SEG_A
SUF = "_b" if VAR == "b" else ""
DUR = SEG[-1][1]
ins, fc, labels = [], [], []
for i, (a, b, src, o, z) in enumerate(SEG):
    d = b - a
    if src.endswith(".jpg"):
        ins += ["-loop", "1", "-framerate", "30", "-t", f"{d:.3f}", "-i", R + src]
        n = int(round(d * 30))
        f = f"[{i}:v]scale=2160:3840:flags=lanczos,zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,setsar=1"
    else:
        ins += ["-ss", f"{o:.3f}", "-t", f"{d:.3f}", "-i", R + src]
        f = f"[{i}:v]{FIT},fps=30" + ("," + Z if z else "")
        if src == "IMG_6037.mov":
            f += f"[c{i}];[c{i}]split[c{i}a][c{i}b];[c{i}b]crop=780:180:200:510,boxblur=28:2[c{i}bl];[c{i}a][c{i}bl]overlay=200:510"
    f += f",setsar=1,trim=duration={d:.3f},setpts=PTS-STARTPTS[v{i}]"
    fc.append(f); labels.append(f"[v{i}]")
fc.append("".join(labels) + f"concat=n={len(SEG)}:v=1:a=0,format=yuv420p,scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=bgr24[v]")
open(B + f"base{SUF}.txt", "w").write(";\n".join(fc))
cmd = f"ffmpeg -v error -y {' '.join(ins)} -filter_complex_script {B}base{SUF}.txt -map '[v]' -r 30 -f rawvideo -pix_fmt bgr24 - | python3 /home/user/Edi-o-de-v-deo-/edita-ai/scripts/v2_retoque_pipe.py | ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -vf 'scale=out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p' -c:v libx264 -crf 15 -preset fast -color_primaries bt709 -color_trc bt709 -colorspace bt709 {B}base_ret{SUF}.mp4"
open(B + f"base_cmd{SUF}.sh", "w").write(cmd + "\n")

# ---------- áudio: narração + falas dos vídeos ----------
AUD = [  # (arquivo, ini_orig, fim_orig, novo_ini)
    ("narracao.m4a", 0.70, 8.60, 0.00),
    ("IMG_6029.mov", 2.25, 7.85, 8.00),
    ("IMG_6031.mov", 0.80, 9.75, 13.70),
]
ai, af, al = [], [], []
for i, (f, a, b, t) in enumerate(AUD):
    ai += ["-i", R + f]
    ms = int(t * 1000)
    af.append(f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
              f"highpass=f=80,loudnorm=I=-16:TP=-2:LRA=7,afade=t=in:d=0.02,afade=t=out:st={b-a-0.04:.2f}:d=0.04,adelay={ms}|{ms}[a{i}]")
    al.append(f"[a{i}]")
af.append("".join(al) + f"amix=inputs={len(AUD)}:normalize=0,apad,atrim=0:{DUR}[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ai, "-filter_complex", ";".join(af), "-map", "[a]", "-ar", "48000", B + "voz.wav"], check=True)

# ---------- palavras no tempo novo ----------
T = json.load(open(B + "transcricoes.json"))
FIX = {"ascensão": "extensão", "chamam": "chamo", "Thais": "Thaís", "leste": "lash"}
words = []
for f, a, b, t in AUD:
    key = "narracao" if f.startswith("narr") else f
    for w in T[key]:
        if a - 0.05 <= w["a"] <= b:
            txt = FIX.get(w["w"].rstrip(".,?!"), None)
            txt = (txt + w["w"][len(w["w"].rstrip(".,?!")):]) if txt else w["w"]
            words.append((txt, round(w["a"] - a + t, 2), round(w["b"] - a + t, 2)))
# "E" do começo do 6031 veio com tempo errado (0.0): encosta no "se"
words = [(w, max(a, words[i + 1][1] - 0.12) if w == "E" else a, b) for i, (w, a, b) in enumerate(words)]
json.dump({"DUR": DUR, "WORDS": words}, open(B + "tempos.json", "w"), ensure_ascii=False)
print("duração", DUR); print(" ".join(f"{w}[{a}]" for w, a, b in words))
