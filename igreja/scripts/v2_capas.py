"""Capas dos Reels do Pastor Pedro (1080x1920; textos dentro da área que aparece no perfil 3:4).
uso: python3 v2_capas.py PASTA_QUADROS PASTA_SAIDA   (quadros 4K f_52.jpg e f_182.jpg)"""
import sys, os
_a = sys.argv[1:]; sys.argv = sys.argv[:1]
from v1_edicao import IN, BRANCO, AZUL, soft_shadow
from PIL import Image, ImageDraw, ImageEnhance, ImageOps
import numpy as np
QD, OUT = _a; os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920

def logo_branca(w):
    im = Image.open(os.path.join(os.path.dirname(__file__), "..", "marca", "logo_preta.png")).convert("RGBA")
    a = im.split()[3]; wh = Image.new("RGBA", im.size, (255, 255, 255, 255)); wh.putalpha(a)
    return wh.resize((w, int(im.height * w / im.width)), Image.LANCZOS)

def foto(nome, zoom, cx, y0):
    im = Image.open(os.path.join(QD, nome)).convert("RGB")
    im = ImageEnhance.Contrast(im).enhance(1.06); im = ImageEnhance.Color(im).enhance(0.95)
    cw, ch = im.width / zoom, im.height / zoom
    x0 = min(max(cx * im.width - cw / 2, 0), im.width - cw)
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS).convert("RGBA")

def sombra(y0, amax, top=False):
    ys = np.arange(H)
    g = (np.clip((y0 - ys) / y0, 0, 1) ** 1.5 if top else np.clip((ys - y0) / (H - y0), 0, 1) ** 1.2) * amax
    s = Image.new("RGBA", (W, H), (0, 0, 0, 255)); s.putalpha(Image.fromarray(np.repeat(g[:, None], W, 1).astype(np.uint8), "L")); return s

def capa(nome, zoom, cx, y0, l1, pill, l3):
    fr = foto(nome, zoom, cx, y0)
    fr.alpha_composite(sombra(820, 250)); fr.alpha_composite(sombra(520, 150, top=True))
    lg = logo_branca(170); fr.alpha_composite(lg, ((W - lg.width) // 2, 290))
    t = Image.new("RGBA", (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    def fit(txt, size, maxw=980):
        while d.textlength(txt, font=IN("Black", size)) > maxw: size -= 4
        return IN("Black", size)
    d.text((W / 2, 60), l1, font=fit(l1, 76), fill=BRANCO, anchor="mm")
    f = fit(pill, 130, 900); bw = d.textlength(pill, font=f) + 70; hh = int(f.size * 1.3)
    d.rounded_rectangle(((W - bw) / 2, 120, (W + bw) / 2, 120 + hh), 26, fill=AZUL)
    d.text((W / 2, 120 + hh / 2 + 4), pill, font=f, fill=BRANCO, anchor="mm")
    d.text((W / 2, 120 + hh + 70), l3, font=fit(l3, 76), fill=BRANCO, anchor="mm")
    t = soft_shadow(t, r=20, op=0.6); fr.alpha_composite(t, ((W - t.width) // 2, 1030 - (t.height - 520) // 2))
    return fr.convert("RGB")

capa("f_52.jpg", 1.45, 0.60, 330, "NÃO É SÓ O PECADO.", "DISTRAÇÕES", "TAMBÉM TE ESFRIAM").save(os.path.join(OUT, "capa_distracoes.jpg"), quality=95)
capa("f_182.jpg", 1.30, 0.55, 300, "A PORTA DA SALVAÇÃO", "É ESTREITA", "SÓ PASSA UMA PESSOA").save(os.path.join(OUT, "capa_porta_estreita.jpg"), quality=95)
print("ok")
