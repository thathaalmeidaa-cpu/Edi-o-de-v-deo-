#!/bin/bash
# uso: quem_somos_narrado.sh PASTA NARRACAO.m4a SAIDA.mp4
set -e; D=$(dirname "$0")
python3 "$D/quem_somos_narrado.py" "$1" | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i "$2" \
  -filter_complex "[1:a]highpass=f=85,afftdn=nf=-30:tn=1,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=2.5,deesser,acompressor=threshold=-20dB:ratio=3:attack=6:release=150,loudnorm=I=-15:TP=-1.5:LRA=7,adelay=150|150,apad[a]" \
  -map 0:v -map "[a]" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$3"
