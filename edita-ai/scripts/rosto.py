import cv2, json, subprocess, sys
src=sys.argv[1]
cap=cv2.VideoCapture(src)
cas=cv2.CascadeClassifier(cv2.data.haarcascades+"haarcascade_frontalface_default.xml")
fps=cap.get(cv2.CAP_PROP_FPS); out=[]; i=0
while True:
    ok,f=cap.read()
    if not ok: break
    if i%15==0:
        h,w=f.shape[:2]
        g=cv2.cvtColor(cv2.resize(f,(w//2,h//2)),cv2.COLOR_BGR2GRAY)
        fs=cas.detectMultiScale(g,1.1,5,minSize=(80,80))
        box=[int(v*2) for v in max(fs,key=lambda r:r[2]*r[3])] if len(fs) else None
        out.append({"t":round(i/fps,2),"w":w,"h":h,"box":box})
    i+=1
json.dump(out,open("rosto.json","w"))
for o in out[::4]: print(o)
