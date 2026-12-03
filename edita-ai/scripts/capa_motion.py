import sys
sys.argv = [sys.argv[0], "x"]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
import v6c_motion as M
from PIL import Image, ImageDraw
t = M.T_FIM + 0.5
img = M.BG.copy()
lay = Image.new("RGBA", (M.W, M.H), (0, 0, 0, 0)); M.draw_eye(lay, t); M.draw_map(lay, t)
img.alpha_composite(lay, (0, 40))
pill = M.pill_img("MAPEAMENTO GATINHO", 32); M.place(img, pill, M.W / 2, 1170, 1.0)
t1 = M.titulo([("Passo a ", 0), ("passo", 1)], 118); M.place(img, t1, M.W / 2, 1245, 1.0)
d = ImageDraw.Draw(img)
d.text((M.W / 2, 1470), "@thaisalmeidaabeauty", font=M.IN("SemiBold", 34), fill=M.CARAMELO, anchor="mm")
img.convert("RGB").save("/home/user/Edi-o-de-v-deo-/edita-ai/capas/capa_mapeamento_motion.jpg", quality=95)
