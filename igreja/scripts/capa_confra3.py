"""Capa da Confra 2027 (3ª versão): só o título "Família · CIDADE FORTE" + 3 QUADROS DOS VÍDEOS (png 4K) em polaroids ("Feliz 2027!" à mão nas duas da frente) sobre o mural de folhas.
Fotos sem filtro (só recorte); só o fundo é desfocado/escurecido. Tudo dentro da área 3:4 do grid (y 240-1680).
Quadros: ffmpeg -ss T -i IMG_x.mov -frames:v 1 q.png
uso: python3 capa_confra3.py PASTA_VIDEOS SAIDA.jpg FOTO_ESQ:x0,y0,w FOTO_MEIO:x0,y0,w FOTO_DIR:x0,y0,w   (recorte na foto, em px)"""
import sys, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "confra_edit.py")
SRC, OUT = sys.argv[1], sys.argv[2]; FOTOS = [a.rsplit(":", 1) for a in sys.argv[3:6]]
sys.argv = ["x", "A", SRC, "-", "-"]; g = {"__file__": P, "__name__": "capa"}
exec(compile(open(P).read().split("if __name__")[0], P, "exec"), g)
Image, ImageDraw, ImageFilter, ImageOps, np = g["Image"], g["ImageDraw"], g["ImageFilter"], g["ImageOps"], g["np"]
W, H = 1080, 1920; PW, PHF, BO, BA = 640, 720, 40, 150
def card(arq, rec, leg=""):
    im = ImageOps.exif_transpose(Image.open(arq)).convert("RGB"); x0, y0, w = [int(v) for v in rec.split(",")]
    h = int(w * PHF / PW); y0 = max(0, min(im.height - h, y0)); x0 = max(0, min(im.width - w, x0))
    foto = im.crop((x0, y0, x0 + w, y0 + h)).resize((PW, PHF), Image.LANCZOS)
    c = Image.new("RGBA", (PW + 2 * BO, PHF + BO + BA), (250, 248, 243, 255)); c.paste(foto, (BO, BO))
    if leg: ImageDraw.Draw(c).text((c.width / 2, BO + PHF + BA / 2 - 4), leg, font=g["MAO"](122), fill=(38, 42, 58, 255), anchor="mm")
    m = 60; sh = Image.new("RGBA", (c.width + 2 * m, c.height + 2 * m), (0, 0, 0, 0))
    a = Image.new("L", sh.size, 0); a.paste(200, (m + 8, m + 14, m + 8 + c.width, m + 14 + c.height)); a = a.filter(ImageFilter.GaussianBlur(22))
    sh.putalpha(a); sh.alpha_composite(c, (m, m)); return sh
fundo = g["escurece"](g["quadro_de"]("IMG_8569.mov", 0.2).crop((60, 0, 560, 889)).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(9)), 0.55)
ys = np.linspace(0, 1, H)[:, None, None]
fundo = Image.fromarray((np.asarray(fundo).astype(float) * (1 - 0.55 * np.clip((ys - 0.55) / 0.3, 0, 1))).astype("uint8"))
fr = fundo.convert("RGBA"); por = g["por_card"]
(fe, ye), (fm, ym), (fd, yd) = FOTOS
por(fr, card(fm, ym), 540, 550, 0.62, -2)                 # família atrás, no alto
por(fr, card(fe, ye, "Feliz 2027!"), 246, 855, 0.56, 6)                  # as outras duas na frente, mais abaixo
por(fr, card(fd, yd, "Feliz 2027!"), 834, 855, 0.56, -6)
g["colar"](fr, g["T_FAM"], -46, 1090)
g["colar"](fr, g["T_CF"], -37, 1360)
ImageDraw.Draw(fr).line((W / 2 - 140, 1512, W / 2 + 140, 1512), fill=g["AZUL"] + (255,), width=3)
ass = g["camada_txt"](lambda dd: g["espacado"](dd, W / 2, 20, "CIDADE FORTE CHURCH", g["IL"](30), (255, 255, 255), 12), 70)
g["colar"](fr, ass, 0, 1590)
fr.convert("RGB").save(OUT, quality=95); print("ok", OUT)
