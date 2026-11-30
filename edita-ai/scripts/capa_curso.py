"""Capa do Reels do anúncio do curso (1080x1920; textos dentro do recorte 4:5 do feed)."""
import sys, cv2
sys.argv = [sys.argv[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
from retoque import retoque
CARAMELO = (168, 116, 63)  # #A8743F: cor de destaque única (fundo claro e escuro)
text_runs_c = lambda p, sz: text_runs(p, sz, accent=CARAMELO)

D = "/home/user/Edi-o-de-v-deo-/edita-ai/curso/"
im = cv2.imread(D + "brutos/IMG_6051.jpg")
im = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_AREA)
im = retoque(im, forca=0.6)
img = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert("RGBA")

sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
for y in range(0, 380): d.line([(0, y), (W, y)], fill=(12, 8, 6, int(150 * (1 - y / 380) ** 1.4)))
for y in range(820, H): d.line([(0, y), (W, y)], fill=(12, 8, 6, int(242 * min(1, ((y - 820) / 700)) ** 1.05)))
img.alpha_composite(sh)

def spaced(d, cx, y, txt, font, fill, track=6):
    w = sum(d.textlength(c, font=font) for c in txt) + track * (len(txt) - 1); x = cx - w / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + track

lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
# etiqueta BH
f = IN("ExtraBold", 38); txt = "BELO HORIZONTE  •  MG"
tw = sum(d.textlength(c, font=f) for c in txt) + 4 * (len(txt) - 1)
pw, ph = int(tw + 120), 84; px = (W - pw) // 2; py = 1060
d.rounded_rectangle((px, py, px + pw, py + ph), radius=ph // 2, fill=NUDE + (255,))
# pin
cx0, cy0 = px + 52, py + 34
d.ellipse((cx0 - 16, cy0 - 16, cx0 + 16, cy0 + 16), fill=FUNDO); d.polygon([(cx0 - 14, cy0 + 6), (cx0 + 14, cy0 + 6), (cx0, cy0 + 30)], fill=FUNDO)
d.ellipse((cx0 - 6, cy0 - 6, cx0 + 6, cy0 + 6), fill=NUDE)
spaced(d, W / 2 + 26, py + 18, txt, f, FUNDO + (255,), 4)
img.alpha_composite(lay)

t1 = text_runs_c(parse("Curso de"), 96); img.alpha_composite(t1, ((W - t1.width) // 2, 1170))
t2 = text_runs_c(parse("*Extensão de Cílios*"), 112); img.alpha_composite(t2, ((W - t2.width) // 2, 1275))
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
d.line([(300, 1445), (W - 300, 1445)], fill=NUDE + (150,), width=2)
d.text((W / 2, 1500), "Teoria + prática em modelo · Certificado", font=IN("Medium", 38), fill=(238, 230, 224, 255), anchor="mm")
img.alpha_composite(lay)

img.convert("RGB").save(D + "capa_anuncio_curso.jpg", quality=95)
print("ok")
