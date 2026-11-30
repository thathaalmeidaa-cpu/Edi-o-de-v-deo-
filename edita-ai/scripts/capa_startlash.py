import sys, cv2
sys.argv = [sys.argv[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from capas_reels import *
CARAMELO = (168, 116, 63)
text_runs_c = lambda p, sz: text_runs(p, sz, accent=CARAMELO)
src = Image.open(C + "startlash.png").convert("RGB")
# desfoca nomes das alunas nos certificados (coordenadas na foto 1152x2048)
for box in ((205, 1010, 410, 1045), (880, 1020, 1100, 1062)):
    reg = src.crop(box).filter(ImageFilter.GaussianBlur(9)); src.paste(reg, box[:2])
src = src.crop((0, 0, 1152, 2048)).resize((1080, 1920), Image.LANCZOS)
im = cv2.cvtColor(np.array(src), cv2.COLOR_RGB2BGR) if False else None
import numpy as np
im = retoque(cv2.cvtColor(np.array(src), cv2.COLOR_RGB2BGR), forca=0.6)
img = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert("RGBA")
sombra(img, top_strength=100, top_h=300, bot_from=900, bot_strength=242)
pill(img, "FORMANDAS", 1010)
centered(img, text_runs_c(parse("Curso"), 96), 1100)
centered(img, text_runs_c(parse("*Start Lash*"), 124), 1200)
sub(img, "Extensão de cílios · Certificado", 1420)
img.convert("RGB").save(C + "capa_start_lash.jpg", quality=95); print("ok")
