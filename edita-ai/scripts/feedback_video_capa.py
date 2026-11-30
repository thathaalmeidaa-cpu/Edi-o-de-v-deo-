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
f = IN("Bold", 30); txt = "DEPOIMENTO EM VÍDEO"; tw = sum(d.textlength(c, font=f) for c in txt) + 5 * (len(txt) - 1)
pw = tw + 74; d.rounded_rectangle(((W - pw) / 2, 760, (W + pw) / 2, 824), radius=32, fill=NUDE)
spaced(W / 2, 775, txt, f, MARROM, 5)
d.text((W / 2, 930), "Feedback da", font=PF(118), fill=MARROM, anchor="mm")
d.text((W / 2, 1075), "aluna", font=PFI(150), fill=CARAMELO, anchor="mm")
# botão play
cx, cy, r = W / 2, 1290, 62
d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=CARAMELO, width=4)
d.polygon([(cx - 18, cy - 28), (cx - 18, cy + 28), (cx + 30, cy)], fill=CARAMELO)
d.line([(330, 1420), (W - 330, 1420)], fill=NUDE, width=3)
d.text((W / 2, 1480), "@thaisalmeidaabeauty", font=IN("SemiBold", 36), fill=CARAMELO, anchor="mm")
img.save(D + "capa_feedback_video.jpg", quality=95); print("ok")
