"""Capas de Reels no padrão da marca (texto dentro do recorte do feed)."""
import sys, cv2
sys.argv = [sys.argv[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from v1_overlay import *
from retoque import retoque
CARAMELO = (168, 116, 63)  # #A8743F: cor de destaque única (fundo claro e escuro)
text_runs_c = lambda p, sz: text_runs(p, sz, accent=CARAMELO)
from v2_overlay import ROXO, ROXO_LUZ
# LED roxo (ela voltou atrás: roxo ficou melhor)
C = "/home/user/Edi-o-de-v-deo-/edita-ai/capas/"

def spaced(d, cx, y, txt, font, fill, track=6):
    w = sum(d.textlength(c, font=font) for c in txt) + track * (len(txt) - 1); x = cx - w / 2
    for c in txt: d.text((x, y), c, font=font, fill=fill); x += d.textlength(c, font=font) + track

def bg(path, scale=1.0, cx=None, top=0, ret=True):
    im = cv2.imread(path); h, w = im.shape[:2]
    if scale != 1.0:
        im = cv2.resize(im, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_LANCZOS4)
        x0 = int((cx or im.shape[1] / 2) - 540); x0 = max(0, min(im.shape[1] - 1080, x0))
        im = im[top:top + 1920, x0:x0 + 1080]
    if ret: im = retoque(im, forca=0.7)
    return Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert("RGBA")

def sombra(img, top_strength=0, top_h=0, bot_from=820, bot_strength=242):
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    for y in range(0, top_h): d.line([(0, y), (W, y)], fill=(12, 8, 6, int(top_strength * (1 - y / top_h) ** 1.2)))
    for y in range(bot_from, H): d.line([(0, y), (W, y)], fill=(12, 8, 6, int(bot_strength * min(1, (y - bot_from) / 700) ** 1.05)))
    img.alpha_composite(sh)

def pill(img, txt, y):
    d = ImageDraw.Draw(img); f = IN("ExtraBold", 38)
    tw = sum(d.textlength(c, font=f) for c in txt) + 4 * (len(txt) - 1)
    pw, ph = int(tw + 80), 84; px = (W - pw) // 2
    d.rounded_rectangle((px, y, px + pw, y + ph), radius=ph // 2, fill=NUDE + (255,))
    spaced(d, W / 2, y + 18, txt, f, FUNDO + (255,), 4)

def led_word(img, cy, size=230):
    glow = Image.new("RGBA", (W, size * 2 + 100), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.text((W / 2, glow.height / 2), "LED", font=PFI(size), fill=ROXO_LUZ + (255,), anchor="mm", stroke_width=8, stroke_fill=ROXO_LUZ + (255,))
    lay = Image.new("RGBA", glow.size, (0, 0, 0, 0))
    for r in (46, 24, 11): lay.alpha_composite(glow.filter(ImageFilter.GaussianBlur(r)))
    ld = ImageDraw.Draw(lay)
    ld.text((W / 2, glow.height / 2), "LED", font=PFI(size), fill=ROXO, anchor="mm")
    img.alpha_composite(lay, (0, int(cy - glow.height / 2)))

def sub(img, txt, y):
    d = ImageDraw.Draw(img)
    d.line([(300, y - 50), (W - 300, y - 50)], fill=NUDE + (150,), width=2)
    d.text((W / 2, y), txt, font=IN("Medium", 40), fill=(238, 230, 224, 255), anchor="mm")

def centered(img, im, y): img.alpha_composite(im, ((W - im.width) // 2, int(y)))

if __name__ == "__main__":
    # ---------- 1) Lançamento · Cílios de LED ----------
    img = bg(C + "led_24.8.png")
    sombra(img, top_strength=235, top_h=980, bot_from=1500, bot_strength=120)
    pill(img, "NOVIDADE", 300)
    centered(img, text_runs_c(parse("Cílios de"), 110), 410)
    led_word(img, 680)
    sub(img, "Durabilidade de 30 a 40 dias", 900)
    img.convert("RGB").save(C + "capa_lancamento_led.jpg", quality=95)

    # ---------- 2) Teste de força ----------
    img = bg(C + "forca_73.5.png", scale=1.25, cx=560, top=440, ret=False)
    sombra(img, top_strength=150, top_h=380, bot_from=880, bot_strength=245)
    pill(img, "TESTE DE FORÇA", 1090)
    centered(img, text_runs_c(parse("Será que"), 104), 1190)
    centered(img, text_runs_c(parse("*aguenta?*"), 128), 1290)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    f1 = IN("Medium", 40); a = "Cílios de "; b = "LED"
    w = gd.textlength(a, font=f1) + gd.textlength(b, font=IN("Bold", 40)); x = (W - w) / 2
    gd.line([(300, 1475), (W - 300, 1475)], fill=NUDE + (150,), width=2)
    gd.text((x, 1505), a, font=f1, fill=(238, 230, 224)); x += gd.textlength(a, font=f1)
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(gl).text((x, 1505), b, font=IN("Bold", 40), fill=ROXO_LUZ, stroke_width=3, stroke_fill=ROXO_LUZ)
    img.alpha_composite(gl.filter(ImageFilter.GaussianBlur(9))); img.alpha_composite(g)
    ImageDraw.Draw(img).text((x, 1505), b, font=IN("Bold", 40), fill=ROXO)
    img.convert("RGB").save(C + "capa_teste_forca.jpg", quality=95)
    print("ok")
