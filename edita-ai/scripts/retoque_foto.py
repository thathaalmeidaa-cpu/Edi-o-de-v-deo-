"""Retoque de foto de cliente: tira manchinhas pontuais (inpaint) + pele leve, protegendo olhos/cílios/sobrancelhas."""
import sys, cv2, numpy as np
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from retoque import retoque
src, dst = sys.argv[1], sys.argv[2]
im = cv2.imread(src); h, w = im.shape[:2]; S = w / 1126
OX, OY = int(250 * S), int(900 * S)
# (x, y, raio) em px reais; pontos do recorte do queixo/lábio
# (x, y, raio, dx, dy): carimbo — copia pele limpa de (x+dx, y+dy) com clonagem suave
SPOTS = [(OX + 298, OY + 160, 24, -80, -38), (OX + 340, OY + 236, 11, -60, -8), (OX + 158, OY + 383, 20, 70, -10),
         (OX + 180, OY + 500, 26, 75, -30), (OX + 105, OY + 322, 36, 40, 110), (647, 1320, 8, -30, -14), (650, 1385, 8, -30, -14)]
for x, y, r, dx, dy in SPOTS:
    R = int(r * 1.8); patch = im[y + dy - R:y + dy + R, x + dx - R:x + dx + R].copy()
    mk = np.zeros(patch.shape[:2], np.uint8); cv2.circle(mk, (R, R), int(r * 1.3), 255, -1)
    im = cv2.seamlessClone(patch, im, mk, (x, y), cv2.NORMAL_CLONE)
ret = retoque(im, forca=0.45, sigma=20)
# olhos protegidos (coordenadas na foto 1126 de largura)
prot = np.zeros((h, w), np.uint8)
for (x, y) in [(510, 590), (900, 790)]:
    cv2.ellipse(prot, (int(x * S), int((y - 30) * S)), (int(230 * S), int(150 * S)), -20, 0, 360, 255, -1)
prot = cv2.GaussianBlur(prot, (0, 0), 30).astype(np.float32)[..., None] / 255
out = (ret * (1 - prot) + im * prot)
out = cv2.convertScaleAbs(out, alpha=1.03, beta=3)
from PIL import Image, ImageFilter
Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)).filter(ImageFilter.UnsharpMask(radius=1.3, percent=60, threshold=2)).save(dst, quality=98, subsampling=0)
print("ok")
