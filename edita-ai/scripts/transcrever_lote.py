import json, sys, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
res = {}
for f in sys.argv[1:]:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(a, language="pt", word_timestamps=True, condition_on_previous_text=False, vad_filter=False)
    ws = [{"w": w.word.strip(), "a": round(w.start, 2), "b": round(w.end, 2)} for s in segs for w in s.words]
    res[f.split("/")[-1]] = ws
    print(f"\n## {f.split('/')[-1]}\n" + " ".join(f"{w['w']}[{w['a']}]" for w in ws), flush=True)
json.dump(res, open("transcricoes.json", "w"), ensure_ascii=False)
