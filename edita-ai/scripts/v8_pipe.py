"""Retoque por trecho: leve no antes; no depois, pele mais lisa (marcas de expressão) e mais corada."""
import sys, os, numpy as np, cv2
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from retoque import retoque
W, H = 1080, 1920; n = W * H * 3; START = int(os.environ["DEPOIS_FRAME"])
inp, out = sys.stdin.buffer, sys.stdout.buffer; i = 0
while True:
    b = inp.read(n)
    if len(b) < n: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    if i < START:
        r = retoque(f, forca=0.45, sigma=22)
    else:
        r = retoque(retoque(f, forca=0.8, sigma=38), forca=0.6, sigma=30)  # duas passadas suaves
        ycc = cv2.cvtColor(r, cv2.COLOR_BGR2YCrCb)
        m = cv2.inRange(ycc, (0, 135, 85), (255, 180, 135)); m = cv2.GaussianBlur(m, (41, 41), 0).astype(np.float32)[..., None] / 255
        g = r.astype(np.float32)
        warm = g * np.array([0.97, 0.985, 1.06]) + np.array([0, 0, 6])   # BGR: mais vermelho = corada
        warm = 255 * (warm / 255) ** 0.96                                  # leve luz
        r = np.clip(g * (1 - m * 0.85) + warm * (m * 0.85), 0, 255).astype(np.uint8)
    out.write(r.tobytes()); i += 1
