"""Post de gratidão dezembro (sugestão do Muse): foto da turma + 1 Samuel 7:12."""
import sys, cv2, numpy as np
sys.argv = [sys.argv[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from capas_reels import *
CARAMELO = (168, 116, 63); W1, H1 = 1080, 1350
src = Image.open(C + "turma_dez.jpg").convert("RGB")
sx = src.width / 1126
for box in ((300, 912, 480, 956), (760, 830, 900, 872)):
    bb = tuple(int(v * sx) for v in box); src.paste(src.crop(bb).filter(ImageFilter.GaussianBlur(10)), bb[:2])
src = src.resize((1080, int(src.height * 1080 / src.width)), Image.LANCZOS).crop((0, 140, 1080, 140 + H1))
im = retoque(cv2.cvtColor(np.array(src), cv2.COLOR_RGB2BGR), forca=0.3, sigma=18)
img = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert("RGBA")
g = Image.new("RGBA", (W1, H1), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
for y in range(760, H1):
    t = (y - 760) / (H1 - 760); gd.line([(0, y), (W1, y)], fill=(20, 12, 8, int(245 * min(1, t * 1.35) ** 1.2)))
img.alpha_composite(g); d = ImageDraw.Draw(img)
tr = lambda s, sz: text_runs(parse(s), sz, accent=CARAMELO)
centered(img, tr("“Até aqui o *Senhor*", 80), 975)
centered(img, tr("nos ajudou.”", 80), 1062)
d.text((W1 / 2, 1218), "1 SAMUEL 7:12", font=IN("Bold", 26), fill=NUDE, anchor="mm")
d.line([(440, 1250), (640, 1250)], fill=CARAMELO, width=2)
d.text((W1 / 2, 1290), "Não pare! Até se orgulhar de você.", font=PFI(38), fill=(254, 253, 249), anchor="mm")
img.convert("RGB").filter(ImageFilter.UnsharpMask(radius=1.3, percent=60, threshold=2)).save(C + "post_gratidao_dezembro.jpg", quality=97, subsampling=0)
print("ok")
