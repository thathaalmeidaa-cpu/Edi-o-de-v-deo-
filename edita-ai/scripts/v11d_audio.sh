#!/bin/bash
# Ariel v3: corta no "gostou ou não gostou?", tira ruído (RNNoise) e melhora a voz
cd /home/user/Edi-o-de-v-deo-/edita-ai/v11
F="atrim=0:29.20,afade=t=out:st=29.14:d=0.06,highpass=f=90,arnndn=m=../modelos/cb.rnnn,equalizer=f=250:t=q:w=1:g=-2.5,equalizer=f=3200:t=q:w=1.2:g=2.5,highshelf=f=9000:g=1.5,deesser=i=0.35,acompressor=threshold=-22dB:ratio=2:attack=8:release=120,agate=threshold=0.02:ratio=4:range=0.06:attack=3:release=150"
J=$(ffmpeg -i voz2_corte.wav -af "$F,loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json" -f null - 2>&1 | sed -n '/{/,/}/p')
P=$(echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);print(f\"measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}\")")
ffmpeg -v error -y -i voz2_corte.wav -af "$F,loudnorm=I=-14:TP=-1.5:LRA=9:$P:linear=true,apad" -ar 48000 -t 30.8 vozn3.wav
