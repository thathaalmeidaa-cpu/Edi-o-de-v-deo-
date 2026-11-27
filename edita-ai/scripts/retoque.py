"""Retoque leve de pele: suaviza só áreas de pele (máscara YCrCb), preserva textura e bordas."""
import cv2, numpy as np, sys
def retoque(img, forca=0.92, sigma=44):
    ycc = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
    mask = cv2.inRange(ycc, (0, 135, 85), (255, 180, 135))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    mask = cv2.GaussianBlur(mask, (31, 31), 0).astype(np.float32) / 255 * forca
    # suavização que preserva bordas (olhos, cílios, boca ficam nítidos)
    small = cv2.resize(img, None, fx=0.5, fy=0.5)
    sm = cv2.bilateralFilter(small, 11, sigma, 11)
    sm = cv2.resize(sm, (img.shape[1], img.shape[0]))
    # devolve um pouco do grão fino para não ficar "plástico"
    detalhe = img.astype(np.float32) - cv2.GaussianBlur(img, (0, 0), 1.0).astype(np.float32)
    out = sm.astype(np.float32) + 0.22 * detalhe
    m3 = mask[..., None]
    return np.clip(img * (1 - m3) + out * m3, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    im = cv2.imread(sys.argv[1]); cv2.imwrite(sys.argv[2], retoque(im))
