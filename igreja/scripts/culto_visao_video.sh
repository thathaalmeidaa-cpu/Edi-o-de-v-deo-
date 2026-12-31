#!/bin/bash
# uso: culto_visao_video.sh PASTA_UPLOADS PASTA_FOTOS PAL.json SAIDA.mp4 INSTRUMENTAL
# instrumental (24 s) montado em 3 partes com emenda no ponto de loop (0,65 s ~ 19,35 s) e fim em 19,95 s com fade (depois disso vem a vinheta do TikTok, NÃO usar)
# voz: 2 trechos do IMG_7756 (13,85-43,85 s em 2,6 s; 0,55-13,6 s em 33 s), limpeza + clareza; trilha suave baixa por baixo
set -e; D=$(dirname "$0"); U="$1"; T=$(mktemp -d); DUR=60.1
M="$5"
ffmpeg -v error -y -i "$M" -vn -ar 48000 -ac 2 $T/m.wav
ffmpeg -v error -y -ss 15.15 -to 19.35 -i $T/m.wav -ss 0.65 -to 19.35 -i $T/m.wav -ss 0.65 -to 19.35 -i $T/m.wav -ss 0.65 -to 19.95 -i $T/m.wav -filter_complex "[0:a][1:a]acrossfade=d=0.3[q];[q][2:a]acrossfade=d=0.3[r];[r][3:a]acrossfade=d=0.3,afade=t=out:st=58.3:d=1.7,apad=whole_dur=$DUR" $T/pad.wav
LIMPA="highpass=f=100,lowpass=f=12000,afftdn=nf=-25:nr=14:tn=1,equalizer=f=250:t=q:w=1:g=-2.5,equalizer=f=3200:t=q:w=1.2:g=3,deesser=i=0.4,acompressor=threshold=-22dB:ratio=3.5:attack=6:release=180:makeup=2"
python3 "$D/culto_visao_video.py" "$1" "$2" "$3" | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - \
  -i "$U/5eea41b4-IMG_7756.mp4" -i $T/pad.wav -filter_complex \
  "[1:a]asplit[x1][x2];\
   [x1]atrim=13.85:43.85,asetpts=PTS-STARTPTS,$LIMPA,afade=t=out:st=28.6:d=1.4,adelay=5000|5000[v1];\
   [x2]atrim=0.55:13.6,asetpts=PTS-STARTPTS,$LIMPA,afade=t=in:d=0.15,afade=t=out:st=12.6:d=0.45,adelay=35100|35100[v2];\
   [v1][v2]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7,apad[v];\
   [2:a]volume='if(lt(t,5.0),0.5-0.39*clip((t-4.4)/0.6,0,1),if(lt(t,48.3),0.11,0.11+0.42*clip((t-48.3)/1.2,0,1)))':eval=frame,afade=t=in:d=0.8[p];\
   [v][p]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.9[a]" \
  -map 0:v -map "[a]" -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -t $DUR -movflags +faststart "$4"
rm -rf $T
