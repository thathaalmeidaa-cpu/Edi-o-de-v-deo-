# ~1 min · "Cristo dentro de nós" (FL + Felipe)
FONTES = {"FL": ("/tmp/claude-0/-home-user-Edi-o-de-v-deo-/ff366f17-1aa0-5ac5-89ba-780f3cefcb10/scratchpad/fl/v.mov", "/tmp/claude-0/-home-user-Edi-o-de-v-deo-/ff366f17-1aa0-5ac5-89ba-780f3cefcb10/scratchpad/fl/a.wav", 1.35, 0.55, 0.16),
          "FE": ("/tmp/claude-0/-home-user-Edi-o-de-v-deo-/ff366f17-1aa0-5ac5-89ba-780f3cefcb10/scratchpad/felipe/v.mov", "/tmp/claude-0/-home-user-Edi-o-de-v-deo-/ff366f17-1aa0-5ac5-89ba-780f3cefcb10/scratchpad/felipe/a.wav", 1.3, 0.5, 0.15)}
SEG = [
    ("FL", 95.30, 104.75),   # a vida de Jesus em nós... Cristo dentro de nós através do Espírito Santo (gancho)
    ("FL", 116.05, 125.95),  # Jesus caminhou com os discípulos três anos e meio... preparando para lançá-los
    ("FL", 125.90, 134.25),  # eles precisavam exercer todos os ensinamentos que receberam de Jesus
    ("FE", 296.55, 318.40),  # livro de Atos, início da nossa história... mesmo pecando, errando... anunciando a palavra todos os dias
    ("FE", 6.15, 12.30),     # Deus estava dizendo a Jeremias: eu estou velando pela minha palavra para que se cumpra
    ("FE", 16.25, 31.75),    # Deus está velando para que a promessa se cumpra na sua vida... o que ele prometeu nas nossas vidas
]

FIX = {"é@0": None, "e@1": "em", "Deus.@25": "Jesus.", "lançar": ("+", "lançá-los"), "cumpre.": "cumpra.",
       "de@41": "diante", "entre@42": None, "o@42": "do", "Ministério.": "ministério."}

def eventos(T, FIM):
    IL = __import__("ilustracoes")
    return dict(
        BIG=[(0.0, T("os") - 0.05, "A VIDA DE JESUS", "EM NÓS"),
             (T("três"), T("ele") - 0.05, "CAMINHOU COM ELES", "3 ANOS E MEIO"),
             (T("exercer"), T("e", 1) - 0.05, "EXERCER TODOS OS", "ENSINAMENTOS"),
             (T("início"), T("ele", 1) - 0.05, "O INÍCIO DA", "NOSSA HISTÓRIA"),
             (T("mesmo"), T("assumiram") - 0.05, "MESMO PECANDO,", "ERRANDO"),
             (T("anunciando"), T("deus", 1) - 0.05, "ANUNCIANDO A PALAVRA", "TODOS OS DIAS"),
             (T("promessa"), T("deus", 4) - 0.05, "A PROMESSA SE CUMPRE", "NA SUA VIDA"),
             (T("que", 6), FIM + 0.15, "SE CUMPRA O QUE", "ELE PROMETEU")],
        INS=[(T("cristo"), T("jesus", 1) - 0.05, "coracao", "CRISTO\n*DENTRO DE NÓS*", "“Já não sou eu quem vive, mas Cristo vive em mim.”", "GÁLATAS 2:20", "O PRIMEIRO PASSO"),
             (T("deus", 1), T("então", 1) - 0.05, "olho", "DEUS VELA PELA\n*SUA PALAVRA*", "“...eu velo sobre a minha palavra para cumpri-la.”", "JEREMIAS 1:12", "")],
        LISTAS=[(T("ele"), T("então") - 0.05, "ELE CAMINHOU COM ELES", [(T("ensinando"), "ENSINANDO"), (T("preparando"), "PREPARANDO"), (T("lançá-los"), "LANÇANDO")])],
        FIM_A=FIM + 0.3, FIM=("DEUS CUMPRE", "O QUE PROMETE."),
        ILUS={"coracao": lambda k: IL.il_coracao(p=k / 1.0), "olho": lambda k: IL.il_olho(p=k / 1.0)})
