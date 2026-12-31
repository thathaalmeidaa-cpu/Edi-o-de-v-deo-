#!/bin/bash
# uso: culto_visao_video.sh PASTA_UPLOADS PASTA_FOTOS PAL.json SAIDA.mp4
set -e; D=$(dirname "$0"); U="$1"; T=$(mktemp -d)
python3 "$D/trilha_pad.py" 58.5 $T/pad.wav
python3 "$D/culto_visao_video.py" "$1" "$2" "$3" | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - \
  -ss 13.85 -t 31.2 -i "$U/5eea41b4-IMG_7756.mp4" -i $T/pad.wav -filter_complex \
  "[1:a]highpass=f=90,afftdn=nf=-28,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=200,loudnorm=I=-15:TP=-1.5:LRA=8,afade=t=out:st=29.6:d=1.6,adelay=3200|3200,apad[v];\
   [2:a]volume='if(lt(t,3.2),0.4-0.28*clip((t-2.2)/1,0,1),0.12+0.28*clip((t-34)/1.5,0,1))':eval=frame,afade=t=in:d=1.2,afade=t=out:st=56:d=2.5[p];\
   [v][p]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.9[a]" \
  -map 0:v -map "[a]" -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -t 58.5 -movflags +faststart "$4"
rm -rf $T
