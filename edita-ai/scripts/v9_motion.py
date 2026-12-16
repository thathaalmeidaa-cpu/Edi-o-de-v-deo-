"""Trecho motion (11 s) do mapeamento Fox: 7·8·9 | 10·11·12, linhas retas, fios a 90°."""
import sys, os, math
os.environ["TEMA"] = "claro"
_ARGS = sys.argv[1:]; sys.argv = [sys.argv[0], "x"]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
import v6c_motion as M
from PIL import Image, ImageDraw
W, H, FPS, DUR = M.W, M.H, 30, 11.0
ease, upper, vline = M.ease, M.upper, M.vline
U_INI, U_FIN, U_IRIS = M.U_INI, M.U_FIN, M.U_IRIS
P1, P2 = U_IRIS - 0.05, U_IRIS + 0.07   # 9 no meio; 10-11-12 começam um pouco depois da íris
_a = (P1 - U_INI) / 3; _b = (U_FIN - P2) / 3
ZONES = {6: (U_INI, U_INI + _a), 7: (U_INI + _a, U_INI + 2 * _a), 8: (U_INI + 2 * _a, P1), 9: (P1, P2),
         10: (P2, P2 + _b), 11: (P2 + _b, P2 + 2 * _b), 12: (P2 + 2 * _b, U_FIN)}
T_INI, T_FIN, T_IRIS, T_DIV1, T_DIV2 = 1.2, 1.8, 2.6, 3.5, 4.3
T_NUM = {n: 5.1 + 0.42 * k for k, n in enumerate((6, 7, 8, 9, 10, 11, 12))}
T_BR = 8.2
PILL = M.pill_img("MAPEAMENTO FOX", 30)
TIT = M.titulo([("Mapeamento ", 0), ("Fox", 1)], 92)
def lashes(d, n, p):
    a, b = ZONES[n]; L = (50 + 30 * (n - 6)) * p
    k = 4 if n < 9 else 3
    for j in range(k):
        u = a + (b - a) * (j + 0.5) / k; x, y = upper(u)
        extra = (y - min(upper(i / 100)[1] for i in range(101))) * p * ((n - 6) / 6)
        d.line([(x, y), (x, y - L - extra)], fill=M.C_LASH, width=5)
def frame_at(t):
    fr = M.BG.copy(); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    M.draw_eye(lay, t + 0.25); d = ImageDraw.Draw(lay)
    for u, lab, tt in ((U_INI, "INÍCIO", T_INI), (U_FIN, "FINAL", T_FIN)):
        if t >= tt: M.marker(d, u, lab, ease((t - tt) / 0.4), 1 - max(0, min(1, (t - T_NUM[6] + 0.3) / 0.3)))
    if t >= T_IRIS:
        p = ease((t - T_IRIS) / 0.4); vline(d, U_IRIS, p, M.CARAMELO, 5)
        if t < T_NUM[6]: d.text((upper(U_IRIS)[0], M.Y_TOP - 30), "FIM DA ÍRIS", font=M.IN("Bold", 26), fill=M.CARAMELO + (int(255 * p),), anchor="mm")
    for tt, us in ((T_DIV1, [U_INI + _a, U_INI + 2 * _a, P1]), (T_DIV2, [P2, P2 + _b, P2 + 2 * _b])):
        if t >= tt:
            p = ease((t - tt) / 0.35)
            for u in us: vline(d, u, p, M.C_GUIDE, 4)
    for n, tn in T_NUM.items():
        if t >= tn:
            p = ease((t - tn) / 0.3); lashes(d, n, p)
            a, b = ZONES[n]; x = (upper(a)[0] + upper(b)[0]) / 2
            pop = 1 + 0.25 * math.sin(math.pi * min(1, (t - tn) / 0.3)) if t < tn + 0.3 else 1
            d.text((x, M.Y_NUM), str(n), font=M.PF(int((58 if n == 12 else 50) * pop)), fill=(M.CARAMELO if n >= 10 else M.C_TEXT) + (int(255 * p),), anchor="mm")
    if t >= T_BR:
        p = ease((t - T_BR) / 0.4); yb = M.CY + 170
        for (u0, u1, lab, col) in ((U_INI, P1, "MENORES", M.C_TEXT), (P2, U_FIN, "MAIORES", M.CARAMELO)):
            x0, x1 = upper(u0)[0] + 6, upper(u1)[0] - 6; xm = (x0 + x1) / 2; hw = (x1 - x0) / 2 * p
            d.line([(xm - hw, yb), (xm + hw, yb)], fill=col + (255,), width=4)
            for xx in (xm - hw, xm + hw): d.line([(xx, yb - 14), (xx, yb)], fill=col + (255,), width=4)
            d.text((xm, yb + 40), lab, font=M.IN("Bold", 30), fill=col + (int(255 * p),), anchor="mm")
    K = 1.2; big = lay.resize((int(W * K), int(H * K)), Image.LANCZOS)
    ox, oy = int((big.width - W) / 2), int(M.CY * K - M.CY) - 170
    fr.alpha_composite(big.crop((ox, oy, ox + W, oy + H)))
    a = min(1, ease(t / 0.4)); M.place(fr, PILL, W / 2, 230, a); M.place(fr, TIT, W / 2, 300, a)
    return fr
if __name__ == "__main__":
    if _ARGS:
        for ts in _ARGS[0].split(","): frame_at(float(ts)).convert("RGB").save(f"/home/user/Edi-o-de-v-deo-/edita-ai/v9/m_{ts}.png")
        sys.exit()
    out = sys.stdout.buffer
    for i in range(int(DUR * FPS)): out.write(frame_at(i / FPS).convert("RGB").tobytes())
