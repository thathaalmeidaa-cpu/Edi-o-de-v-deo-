"""Post só de frase no modelo do Instagram dela: fundo creme, logo no topo à direita com linha, linha embaixo, serifa condensada marrom."""
import sys
sys.argv = [sys.argv[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
from PIL import ImageChops, ImageFont
import numpy as np
def PFV(size, w='Medium'):
    f = ImageFont.truetype('/home/user/Edi-o-de-v-deo-/edita-ai/fontes/pf_var.ttf', size); f.set_variation_by_name(w); return f
W1, H1 = 1080, 1350; CREME = (253, 251, 247); TXT = (74, 52, 36); LINHA = (205, 195, 185)
OUT = "/home/user/Edi-o-de-v-deo-/edita-ai/capas/"
logo = Image.open("/home/user/Edi-o-de-v-deo-/edita-ai/feedback/logo_crop.png").convert("RGB")
def linha_txt(t, size, squeeze=0.8, track=-0.03, font=None):
    f = font or PFV(size, "SemiBold" if size >= 100 else "Medium"); tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    w = int(sum(tmp.textlength(c, font=f) for c in t) * 1.1) + 40; im = Image.new("L", (w, int(size * 1.5)), 0); d = ImageDraw.Draw(im); x = 10
    for c in t: d.text((x, int(size * 1.1)), c, font=f, fill=255, anchor="ls"); x += d.textlength(c, font=f) + track * size
    im = im.crop((0, 0, int(x) + 10, im.height)); return im.resize((int(im.width * squeeze), im.height), Image.LANCZOS)
def post(blocos, nome):
    img = Image.new("RGB", (W1, H1), CREME); d = ImageDraw.Draw(img)
    lg = logo.resize((int(logo.width * 1.15), int(logo.height * 1.15)), Image.LANCZOS)
    a = np.clip((252.0 - np.array(lg.convert("L"), np.float32)) / 35.0, 0, 1)
    rgba = np.dstack([np.array(lg), (a * 255).astype(np.uint8)]); img.paste(Image.fromarray(rgba, "RGBA"), (660, 95), Image.fromarray(rgba, "RGBA"))
    d.line([(0, 147), (650, 147)], fill=LINHA, width=2); d.line([(337, 1240), (W1, 1240)], fill=LINHA, width=2)
    rend = []
    for (txt, size, gap, f) in blocos:
        rend.append((linha_txt(txt, size, font=f), gap) if txt else (None, gap))
    tot = sum((m.height * 0.78 if m else 0) + g for m, g in rend); y = 690 - tot / 2
    for m, g in rend:
        y += g
        if m: img.paste(TXT, (int((W1 - m.width) / 2), int(y - m.height * 0.12)), m); y += m.height * 0.78
    img.save(OUT + nome, quality=97, subsampling=0); print(nome)
B = 118
post([("Até aqui", B, 0, None), ("o Senhor", B, 0, None), ("nos ajudou.", B, 0, None),
      ("1 Samuel 7:12", 44, 18, PFI(44)),
      ("Não pare!", 80, 70, None), ("Até se orgulhar de você.", 80, 0, None)], "frase_gratidao_dezembro.jpg")
post([("Até aqui", 130, 0, None), ("o Senhor", 130, 0, None), ("nos ajudou.", 130, 0, None),
      ("1 Samuel 7:12", 48, 24, PFI(48))], "frase_gratidao_versiculo.jpg")
