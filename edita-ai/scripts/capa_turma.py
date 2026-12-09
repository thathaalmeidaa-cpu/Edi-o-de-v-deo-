import sys, cv2
sys.argv = [sys.argv[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from capas_reels import *
CARAMELO = (168, 116, 63)
text_runs_c = lambda p, sz: text_runs(p, sz, accent=CARAMELO)
src = Image.open(C + "turma_dez.jpg").convert("RGB")
# desfoca nomes das alunas nos certificados (coordenadas na foto 1126x2048 → escala real)
sx = src.width / 1126
for box in ((300, 912, 480, 956), (760, 830, 900, 872)):
    bb = tuple(int(v * sx) for v in box); reg = src.crop(bb).filter(ImageFilter.GaussianBlur(10)); src.paste(reg, bb[:2])
src = src.resize((1080, 1920), Image.LANCZOS)
im = cv2.cvtColor(np.array(src), cv2.COLOR_RGB2BGR) if False else None
import numpy as np
im = retoque(cv2.cvtColor(np.array(src), cv2.COLOR_RGB2BGR), forca=0.3, sigma=18)
img = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert("RGBA")
sombra(img, top_strength=60, top_h=200, bot_from=1020, bot_strength=242)
pill(img, "FORMANDAS", 1150)
centered(img, text_runs_c(parse("Curso de"), 92), 1240)
centered(img, text_runs_c(parse("*Extensão de Cílios*"), 100), 1340)

img.convert("RGB").filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2)).save(C + "capa_turma_dezembro.jpg", quality=98, subsampling=0); print("ok")
