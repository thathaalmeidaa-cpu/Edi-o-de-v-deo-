#!/bin/bash
# Ariel v3: corta no "gostou ou não gostou?", tira ruído (RNNoise) e melhora a voz
cd /home/user/Edi-o-de-v-deo-/edita-ai/v11
F="atrim=0:29.20,afade=t=out:st=29.14:d=0.06,highpass=f=80,afftdn=nr=10:nf=-42,equalizer=f=3000:t=q:w=1.5:g=1.5,acompressor=threshold=-20dB:ratio=2:attack=10:release=150"
J=$(ffmpeg -i voz2_corte.wav -af "$F,loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json" -f null - 2>&1 | sed -n '/{/,/}/p')
P=$(echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);print(f\"measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}\")")
ffmpeg -v error -y -i voz2_corte.wav -af "$F,loudnorm=I=-14:TP=-1.5:LRA=9:$P:linear=true,apad" -ar 48000 -t 30.8 vozn4.wav
