import sys, cv2, numpy as np
sys.argv = [sys.argv[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from capas_reels import *
CARAMELO = (168, 116, 63)
V = "/home/user/Edi-o-de-v-deo-/edita-ai/v11/"
tr = lambda s, sz: text_runs(parse(s), sz, accent=CARAMELO)
src = Image.open(V + "capa_foto.jpg").convert("RGB").resize((1080, 1964), Image.LANCZOS).crop((0, 0, 1080, 1920))
im = retoque(cv2.cvtColor(np.array(src), cv2.COLOR_RGB2BGR), forca=0.3, sigma=18)
img = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert("RGBA")
sombra(img, top_strength=0, top_h=0, bot_from=1000, bot_strength=242)
pill(img, "VEM FAZER COMIGO", 1170)
centered(img, tr("Cílios Efeito *Ariel*", 100), 1250)
img.convert("RGB").filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2)).save(V + "capa_ariel.jpg", quality=98, subsampling=0); print("ok")
