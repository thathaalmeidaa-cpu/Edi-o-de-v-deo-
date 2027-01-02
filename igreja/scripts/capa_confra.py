"""Capa da Confra 2027 no estilo do vídeo: 3 polaroids sobre o mural de folhas + "Família · CIDADE FORTE · Como é bom estarmos juntos".
Fotos das pessoas sem filtro (só recorte); só o fundo é desfocado/escurecido. Título dentro da área 3:4 do grid (y 240-1680).
uso: python3 capa_confra.py PASTA_VIDEOS SAIDA.jpg"""
import sys, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "confra_edit.py")
SRC, OUT = sys.argv[1], sys.argv[2]
sys.argv = ["x", "A", SRC, "-", "-"]; g = {"__file__": P, "__name__": "capa"}
exec(compile(open(P).read().split("if __name__")[0], P, "exec"), g)
Image, ImageDraw, ImageFilter = g["Image"], g["ImageDraw"], g["ImageFilter"]
W, H = 1080, 1920
def quadro(arq, t): return g["quadro_de"](arq, t)
def card(arq, t, leg, cy):
    q = quadro(arq, t); h = int(W * g["PH_"] / g["PW"]); y0 = int(max(0, min(H - h, cy * H - h / 2)))
    fake = Image.new("RGB", (W, H)); fake.paste(q.crop((0, y0, W, y0 + h)), (0, int((H - h) * 0.42)))
    return g["polaroid"](fake, leg)
fundo = g["escurece"](quadro("IMG_8569.mov", 0.2).crop((200, 0, 880, 1209)).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6)), 0.55)
ys = g["np"].linspace(0, 1, H)[:, None, None]
fundo = Image.fromarray((g["np"].asarray(fundo).astype(float) * (1 - 0.55 * g["np"].clip((ys - 0.55) / 0.3, 0, 1))).astype("uint8"))
fr = fundo.convert("RGBA")
por = g["por_card"]
por(fr, card("IMG_8579.mov", 15.0, "", 0.40), 275, 580, 0.50, 8)      # laterais sem palavra (ficaria atrás da do meio)
por(fr, card("IMG_8577.mov", 16.0, "", 0.36), 805, 570, 0.50, -7)
por(fr, card("IMG_8555.mov", 13.6, "Feliz 2027!", 0.50), 540, 700, 0.60, -2)
colar, T = g["colar"], g
colar(fr, T["T_FAM"], 0, 1030)
colar(fr, T["T_CF"], 0, 1300)
d = ImageDraw.Draw(fr); d.line((W / 2 - 140, 1452, W / 2 + 140, 1452), fill=g["AZUL"] + (255,), width=3)
colar(fr, T["T_SUB"], 0, 1462)
ass = g["camada_txt"](lambda dd: g["espacado"](dd, W / 2, 20, "CIDADE FORTE CHURCH", g["IL"](30), (255, 255, 255), 12), 70)
colar(fr, ass, 0, 1618)
fr.convert("RGB").save(OUT, quality=95); print("ok", OUT)
