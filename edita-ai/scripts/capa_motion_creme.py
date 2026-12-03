"""Capa de Reels 'Feedback da aluna' (vídeo) só com texto, fundo creme, 1080x1920."""
from PIL import Image, ImageDraw, ImageFont
F = "/home/user/Edi-o-de-v-deo-/edita-ai/fontes/"; I = "/usr/share/fonts/opentype/inter/"
PF = lambda s: ImageFont.truetype(F + "pf3.ttf", s); PFI = lambda s: ImageFont.truetype(F + "pf2.ttf", s)
IN = lambda w, s: ImageFont.truetype(I + f"Inter-{w}.otf", s)
CREME, MARROM, CARAMELO, NUDE = (254, 253, 249), (59, 36, 24), (168, 116, 63), (230, 207, 191)
D = "/home/user/Edi-o-de-v-deo-/edita-ai/feedback/"
W, H = 1080, 1920
img = Image.new("RGB", (W, H), CREME); d = ImageDraw.Draw(img)
logo = Image.open(D + "capa_antiga.jpg").crop((690, 15, 1005, 112))
logo = logo.resize((int(logo.width * 1.35), int(logo.height * 1.35)), Image.LANCZOS)
img.paste(logo, ((W - logo.width) // 2, 330))
def spaced(cx, y, txt, font, fill, track=6):
    w = sum(d.textlength(c, font=font) for c in txt) + track * (len(txt) - 1); x = cx - w / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + track
f = IN("Bold", 30); txt = "PASSO A PASSO"; tw = sum(d.textlength(c, font=f) for c in txt) + 5 * (len(txt) - 1)
pw = tw + 74; d.rounded_rectangle(((W - pw) / 2, 760, (W + pw) / 2, 824), radius=32, fill=NUDE)
spaced(W / 2, 775, txt, f, MARROM, 5)
d.text((W / 2, 930), "Mapeamento", font=PF(118), fill=MARROM, anchor="mm")
d.text((W / 2, 1075), "gatinho", font=PFI(150), fill=CARAMELO, anchor="mm")
# mini olho do mapeamento (traço marrom, fios retos 8→12)
import math
cx, cy, ew = W / 2, 1300, 360
up = lambda u: (cx - ew / 2 + ew * u, cy - 62 * math.sin(math.pi * u) ** 0.85 - 14 * u ** 3)
lo = lambda u: (cx - ew / 2 + ew * u, cy + 34 * math.sin(math.pi * u) ** 1.1 - 14 * u ** 3)
for k in range(22):
    u = 0.06 + 0.9 * k / 21; x, y = up(u); L = 14 + 46 * (k / 21) ** 1.3
    d.line([(x, y), (x, y - L)], fill=CARAMELO if k > 15 else MARROM, width=4)
d.line([up(i / 60) for i in range(61)], fill=MARROM, width=5, joint="curve")
d.line([lo(i / 60) for i in range(61)], fill=MARROM, width=3, joint="curve")
d.line([up(1), (up(1)[0] + 30, up(1)[1] - 20)], fill=MARROM, width=5)
d.ellipse((cx - 32, cy - 40, cx + 32, cy + 24), fill=(92, 60, 38)); d.ellipse((cx - 14, cy - 22, cx + 14, cy + 6), fill=(28, 18, 12))
d.line([(330, 1420), (W - 330, 1420)], fill=NUDE, width=3)
d.text((W / 2, 1480), "@thaisalmeidaabeauty", font=IN("SemiBold", 36), fill=CARAMELO, anchor="mm")
img.save("/home/user/Edi-o-de-v-deo-/edita-ai/capas/capa_mapeamento_motion.jpg", quality=95); print("ok")
