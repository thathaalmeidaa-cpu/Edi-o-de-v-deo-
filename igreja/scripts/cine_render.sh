#!/bin/bash
# uso: cine_render.sh BASE_HI.mov PALAVRAS.json ROSTO.json PASTA_MIDIA SAIDA_SEM_TRILHA.mp4 [SAIDA_COM_TRILHA.mp4]
set -e
B=$1; P=$2; R=$3; M=$4; OUT=$5; OUT2=$6; SC=$(dirname "$0"); TMP=$(mktemp -d)
D=$(python3 $SC/${CINE:-cine_edicao.py} $B $P $R $M dur)
# 1) imagem + cor de cinema (contraste suave, pretos profundos, sombras frias, vinheta, granulado)
python3 $SC/${CINE:-cine_edicao.py} $B $P $R $M imagem | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - \
  -vf "curves=master='0/0.03 0.3/0.25 0.7/0.76 1/0.96',colorbalance=bs=0.05:bm=0.02:rh=0.03:bh=-0.02,eq=saturation=0.86:contrast=1.04,vignette=angle=PI/4.5,noise=alls=6:allf=t+u" \
  -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p $TMP/img.mp4
# 2) textos por cima + voz
python3 $SC/${CINE:-cine_edicao.py} $B $P $R $M texto | ffmpeg -v error -y -i $TMP/img.mp4 -f rawvideo -pix_fmt rgba -s 1080x1920 -r 30 -i - -i $B \
  -filter_complex "[0:v][1:v]overlay=0:0,format=yuv420p[v];[2:a]${AF:-loudnorm=I=-14:TP=-1.5:LRA=9},apad,atrim=0:$D,afade=t=out:st=$(python3 -c "print($D-1.2)"):d=1.2[a]" \
  -map "[v]" -map "[a]" -t $D -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart $OUT
# 3) versão com trilha de teste (piano/pad suave gerado aqui, bem baixo)
if [ -n "$OUT2" ]; then
  python3 $SC/trilha_pad.py $D $TMP/pad.wav
  ffmpeg -v error -y -i $OUT -i $TMP/pad.wav -filter_complex "[1:a]aecho=0.8:0.7:120|260:0.35|0.25,volume=0.22[p];[0:a][p]amix=inputs=2:normalize=0:duration=first[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k $OUT2
fi
rm -rf $TMP
