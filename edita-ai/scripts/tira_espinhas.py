"""Tira marcas de espinha: detecta pontinhos vermelhos/escuros só nas áreas de pele (bochechas, queixo, testa) e cura mantendo a textura."""
import sys, cv2, numpy as np
src, dst = sys.argv[1], sys.argv[2]; dbg = sys.argv[3] if len(sys.argv) > 3 else None
TA, TL = 2.5, 6
im = cv2.imread(src); h, w = im.shape[:2]; k = w / 725
lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
L, A = lab[..., 0], lab[..., 1]
dA = A - cv2.GaussianBlur(A, (0, 0), 20); dL = cv2.GaussianBlur(L, (0, 0), 20) - L
zona = np.zeros((h, w), np.uint8)
for (cx, cy, ax, ay, ang) in [(225, 640, 105, 140, 10), (300, 800, 120, 70, 20), (585, 690, 65, 75, 0), (505, 255, 100, 55, -25), (250, 470, 60, 50, 0)]:
    cv2.ellipse(zona, (int(cx * k), int(cy * k)), (int(ax * k), int(ay * k)), ang, 0, 360, 255, -1)
for (cx, cy, ax, ay, ang) in [(305, 685, 110, 62, 25), (380, 540, 75, 70, 0), (420, 580, 30, 30, 0)]:  # boca, nariz, piercing
    cv2.ellipse(zona, (int(cx * k), int(cy * k)), (int(ax * k), int(ay * k)), ang, 0, 360, 0, -1)
cand = ((dA > TA) | (dL > TL)).astype(np.uint8) * 255; cand[zona == 0] = 0
cand = cv2.morphologyEx(cand, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, _, st, cen = cv2.connectedComponentsWithStats(cand)
mask = np.zeros((h, w), np.uint8); spots = []
for i in range(1, n):
    if 10 < st[i][4] < 900:
        r = int(max(st[i][2], st[i][3]) / 2) + 6; spots.append((int(cen[i][0]), int(cen[i][1]), r)); cv2.circle(mask, spots[-1][:2], r, 255, -1)
# cura: base suave local (sem a mancha) + textura fina original
f = im.astype(np.float32); base = cv2.GaussianBlur(f, (0, 0), 3); detail = f - base
m3 = (mask > 0).astype(np.float32)
num = cv2.GaussianBlur(base * (1 - m3)[..., None], (0, 0), 18); den = cv2.GaussianBlur(1 - m3, (0, 0), 18)[..., None] + 1e-4
smooth = num / den
healed = smooth + detail * 0.8
a = cv2.GaussianBlur(mask, (0, 0), 4).astype(np.float32)[..., None] / 255
out = np.clip(healed * a + f * (1 - a), 0, 255).astype(np.uint8)
cv2.imwrite(dst, out, [cv2.IMWRITE_JPEG_QUALITY, 98]); print(len(spots), "pontinhos")
if dbg:
    vis = im.copy()
    for x, y, r in spots: cv2.circle(vis, (x, y), r + 4, (0, 255, 0), 2)
    cv2.imwrite(dbg, cv2.resize(vis, (725, 1288)))
