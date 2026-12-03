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
img.paste(logo, ((W - logo.width) // 2, 300))
def spaced(cx, y, txt, font, fill, track=6):
    w = sum(d.textlength(c, font=font) for c in txt) + track * (len(txt) - 1); x = cx - w / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + track
f = IN("Bold", 30); txt = "PASSO A PASSO"; tw = sum(d.textlength(c, font=f) for c in txt) + 5 * (len(txt) - 1)
pw = tw + 74; d.rounded_rectangle(((W - pw) / 2, 700, (W + pw) / 2, 764), radius=32, fill=NUDE)
spaced(W / 2, 715, txt, f, MARROM, 5)
d.text((W / 2, 865), "Mapeamento", font=PF(118), fill=MARROM, anchor="mm")
d.text((W / 2, 1005), "gatinho", font=PFI(150), fill=CARAMELO, anchor="mm")
# olho do mapeamento igual ao do vídeo (fios retos, 8→12)
import sys as _s
_s.argv = [_s.argv[0], "x"]; _s.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
import v6c_motion as M
lay = Image.new("RGBA", (M.W, M.H), (0, 0, 0, 0)); M.draw_eye(lay, M.T_FIM + 1); M.draw_map(lay, M.T_FIM + 1)
eye = lay.crop((60, int(M.Y_NUM - 45), 1020, int(M.CY + 130)))
k = 0.62; eye = eye.resize((int(eye.width * k), int(eye.height * k)), Image.LANCZOS)
img.paste(eye, ((W - eye.width) // 2, 1085), eye); d = ImageDraw.Draw(img)
d.line([(330, 1540), (W - 330, 1540)], fill=NUDE, width=3)
d.text((W / 2, 1592), "@thaisalmeidaabeauty", font=IN("SemiBold", 36), fill=CARAMELO, anchor="mm")
img.save("/home/user/Edi-o-de-v-deo-/edita-ai/capas/capa_mapeamento_motion.jpg", quality=95); print("ok")
