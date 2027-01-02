"""Capa cinematográfica para foto que já tem título (ex.: livreto Mocidade Forte Conect): foco no centro, bordas desfocadas, vinheta forte e frase em 2 linhas embaixo (branco + azul) sobre faixa escura.
uso: python3 capa_livreto_frase.py FOTO SAIDA ZOOM CX CY  (versão atual: só "Confraternização" em azul)"""
import sys, os
_m2 = "/home/user/Edi-o-de-v-deo-/igreja/scripts/capa_modelo2.py"; src = open(_m2).read()
exec(src[:src.index("FOTO, OUT, CIMA")].replace("__file__", repr(_m2)))
FOTO, OUT = sys.argv[1:3]; Z, CX, CY = map(float, sys.argv[3:6])
base = recorte(ImageOps.exif_transpose(Image.open(FOTO)).convert("RGB"), Z, CX, CY)
blur = base.filter(ImageFilter.GaussianBlur(14))
ys = np.arange(H, dtype=np.float32)[:, None] / H; xs = np.arange(W, dtype=np.float32)[None, :] / W
r = np.sqrt(((xs - 0.58) / 0.6) ** 2 + ((ys - 0.45) / 0.55) ** 2)
k = np.clip((r - 0.55) / 0.45, 0, 1)[..., None]
a = (np.asarray(base, np.float32) * (1 - k) + np.asarray(blur, np.float32) * k) / 255
a = a * 0.80; a = np.clip(a, 0, 1); a = a * a * (3 - 2 * a) * 0.6 + a * 0.4
lum = a.mean(2, keepdims=True); a = lum + (a - lum) * 0.85
sh = np.clip(1 - lum * 1.8, 0, 1); hi = np.clip(lum * 1.6 - 0.6, 0, 1)
a += sh * np.array([-0.05, 0.015, 0.08]) + hi * np.array([0.04, 0.02, -0.02])
hl = np.clip(a - 0.7, 0, 1); bl = np.asarray(Image.fromarray((hl * 510).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(30)), np.float32) / 255
a = 1 - (1 - a) * (1 - bl * 0.3)
a += np.random.default_rng(7).normal(0, 0.016, a.shape[:2])[..., None]
fr = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
sombreado(fr, topo=0.16, base=0.34, vinheta=1.3)
yy = np.arange(H, dtype=np.float32)[:, None]; band = np.exp(-((yy - 1630) / 150) ** 2) * np.ones((1, W)) * 0.62
bm = Image.new("RGBA", (W, H), (6, 10, 22, 255)); bm.putalpha(Image.fromarray((band * 255).astype(np.uint8))); fr.alpha_composite(bm)
t = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
sz = 120; f = SERIF_I(sz)
while d.textlength("Confraternização", font=f) > 900: sz -= 4; f = SERIF_I(sz)
d.text((W / 2, 1560), "Confraternização", font=f, fill=AZUL_LUZ, anchor="ma")
fr.alpha_composite(sombra(t, r=20, op=0.85), (-60, -60))
fr.convert("RGB").save(OUT, quality=94); print("ok")
