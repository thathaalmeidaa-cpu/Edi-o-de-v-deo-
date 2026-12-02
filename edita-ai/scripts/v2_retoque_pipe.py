import sys, numpy as np
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from retoque import retoque
import os
KW = {k: float(os.environ[e]) for k, e in (("forca", "RET_FORCA"), ("sigma", "RET_SIGMA")) if e in os.environ}
W, H = 1080, 1920; n = W * H * 3
inp, out = sys.stdin.buffer, sys.stdout.buffer
while True:
    b = inp.read(n)
    if len(b) < n: break
    out.write(retoque(np.frombuffer(b, np.uint8).reshape(H, W, 3), **KW).tobytes())
