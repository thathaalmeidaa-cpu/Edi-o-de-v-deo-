#!/bin/bash
# uso: v2_render.sh BASE.mov PALAVRAS.json SAIDA.mp4
set -e
B=$1; W=$2; OUT=$3; D=33.0; SC=$(dirname "$0"); SND=$(mktemp -d)
python3 $SC/sfx.py $SND
VOL=( [0]=0 ); declare -A V=( [boom]=0.35 [whoosh]=0.22 [ding]=0.18 [pop]=0.25 )
ins=""; fc=""; n=0; labels=""
for s in $(python3 $SC/v5_edicao.py $B $W sfx); do IFS=: read f ms <<< "$s"
  ins="$ins -i $SND/$f.wav"; i=$((n+2)); fc="$fc[$i:a]volume=${V[$f]},adelay=$ms,aformat=channel_layouts=stereo[s$n];"; labels="$labels[s$n]"; n=$((n+1)); done
python3 $SC/v5_edicao.py $B $W | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i $B $ins \
  -filter_complex "[1:a]loudnorm=I=-11.5:TP=-1.5:LRA=9,aformat=channel_layouts=stereo,apad[voz];${fc}[voz]${labels}amix=inputs=$((n+1)):normalize=0:duration=first,atrim=0:$D,afade=t=out:st=$(python3 -c "print($D-0.6)"):d=0.6[a]" \
  -map 0:v -map "[a]" -t $D -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -movflags +faststart $OUT
rm -rf $SND
