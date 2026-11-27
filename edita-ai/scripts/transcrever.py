import json, sys
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[2] if len(sys.argv)>2 else "small", device="cpu", compute_type="int8")
import numpy as np, subprocess
raw=subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-f","s16le","-ac","1","-ar","16000","-"],capture_output=True).stdout
audio=np.frombuffer(raw,np.int16).astype(np.float32)/32768
segs, info = m.transcribe(audio, language="pt", word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
ws=[]
for s in segs:
    for w in s.words: ws.append({"w":w.word.strip(),"a":round(w.start,2),"b":round(w.end,2)})
json.dump(ws,open("palavras.json","w"),ensure_ascii=False)
print(" ".join(f"{w['w']}[{w['a']}-{w['b']}]" for w in ws))
