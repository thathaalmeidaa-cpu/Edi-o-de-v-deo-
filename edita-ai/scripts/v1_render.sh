#!/bin/bash
# uso: v1_render.sh DURACAO SAIDA
set -e
D=$1; OUT=$2; V=/home/user/Edi-o-de-v-deo-/edita-ai/v1; S=/home/user/Edi-o-de-v-deo-/edita-ai/sons
SFX=( "whoosh:0:0.55" "pop:6500:0.45" "pop:8100:0.45" "pop:9100:0.45" "tique:12350:0.5" "pop:13150:0.45" "whoosh:15000:0.5" "pop:15600:0.45" "ding:19750:0.4" )
ins=""; fc=""; n=0; labels=""
for s in "${SFX[@]}"; do IFS=: read f ms vol <<< "$s"; ms_s=$(python3 -c "print($ms/1000)")
  if python3 -c "import sys; sys.exit(0 if $ms_s < $D else 1)"; then
    ins="$ins -i $S/$f.wav"; i=$((n+2)); fc="$fc[$i:a]volume=$vol,adelay=$ms|$ms[s$n];"; labels="$labels[s$n]"; n=$((n+1)); fi
done
python3 /home/user/Edi-o-de-v-deo-/edita-ai/scripts/v1_overlay.py $D | ffmpeg -v error -y -t $D -i $V/base.mp4 \
  -f rawvideo -pix_fmt rgba -s 1080x1920 -r 30 -i - $ins \
  -filter_complex "[0:v][1:v]overlay=0:0:eof_action=pass,format=yuv420p[v];${fc}${labels}amix=inputs=$n:normalize=0,apad,atrim=0:$D[a]" \
  -map "[v]" -map "[a]" -t $D -r 30 -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -movflags +faststart $OUT
