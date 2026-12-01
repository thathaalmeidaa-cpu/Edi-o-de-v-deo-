"""Conta núcleos silábicos (picos de energia da voz) por bloco de fala."""
import subprocess, numpy as np, sys
from scipy.signal import butter, sosfiltfilt, find_peaks
def analisa(path):
    raw = subprocess.run(["ffmpeg","-v","error","-i",path,"-f","s16le","-ac","1","-ar","16000","-"],capture_output=True).stdout
    x = np.frombuffer(raw,np.int16).astype(float)/32768
    x = sosfiltfilt(butter(4,[300,2500],btype="band",fs=16000,output="sos"), x)
    hop = 160; env = np.array([np.sqrt(np.mean(x[i:i+hop]**2)+1e-12) for i in range(0,len(x)-hop,hop)])  # 100 fps
    env = np.convolve(env, np.hanning(7)/np.hanning(7).sum(), mode="same")
    db = 20*np.log10(env+1e-9); thr = np.percentile(db,90)-22
    sp = db > thr; blocks=[]; s=None
    for i,v in enumerate(sp):
        if v and s is None: s=i
        if not v and s is not None: blocks.append([s,i]); s=None
    if s is not None: blocks.append([s,len(sp)])
    m=[]
    for a,b in blocks:
        if m and a-m[-1][1] < 18: m[-1][1]=b
        else: m.append([a,b])
    m=[x for x in m if x[1]-x[0]>8]
    pk,_ = find_peaks(db, prominence=4, distance=9, height=thr+6)
    out=[]
    for a,b in m:
        n = int(np.sum((pk>=a)&(pk<b)))
        out.append((a/100,b/100,n))
    return out
if __name__=="__main__":
    for p in sys.argv[1:]:
        r=analisa(p); print(p, "total", sum(n for *_,n in r))
        for a,b,n in r: print(f"  {a:6.2f}-{b:6.2f}  {b-a:4.2f}s  {n:2d} síl  {n/(b-a):.1f}/s")
