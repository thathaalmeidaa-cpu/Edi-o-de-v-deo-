# ~1 min · "Jesus continua operando milagres" (FL + Felipe)
FONTES = {"FL": ("/tmp/claude-0/-home-user-Edi-o-de-v-deo-/ff366f17-1aa0-5ac5-89ba-780f3cefcb10/scratchpad/fl/v.mov", "/tmp/claude-0/-home-user-Edi-o-de-v-deo-/ff366f17-1aa0-5ac5-89ba-780f3cefcb10/scratchpad/fl/a.wav", 1.35, 0.55, 0.16),
          "FE": ("/tmp/claude-0/-home-user-Edi-o-de-v-deo-/ff366f17-1aa0-5ac5-89ba-780f3cefcb10/scratchpad/felipe/v.mov", "/tmp/claude-0/-home-user-Edi-o-de-v-deo-/ff366f17-1aa0-5ac5-89ba-780f3cefcb10/scratchpad/felipe/a.wav", 1.3, 0.5, 0.15)}
SEG = [
    ("FL", 141.28, 144.35),  # Jesus continua operando milagres nos dias de hoje (gancho)
    ("FL", 105.05, 112.20),  # no livro de Atos encontramos o início da igreja sendo preparada e lançada ao ministério
    ("FL", 134.55, 140.60),  # o livro de Atos conta essa história. E tudo isso continua nos dias de hoje
    ("FE", 68.20, 84.60),    # Atos 4:31: tendo eles orado, tremeu o lugar... anunciavam a palavra de Deus
    ("FE", 85.80, 92.60),    # eles estavam orando: Senhor, cumpra em nós aquilo que prometeu
    ("FE", 98.45, 116.40),   # declarando a palavra... cheios do poder do Espírito Santo... nos enche de poder, de autoridade
    ("FL", 148.70, 157.35),  # Jesus continua operando milagres... o sobrenatural... falando à sua igreja
]

FIX = {"nós.": None, "luzente": "nos enche", "É": "ela", "sobra": ("+", "sobrenatural."), "tremiam": "tremeu",
       "entrepidência,": "intrepidez,", "\"...e": "E", "milagre": "milagres"}

def eventos(T, FIM):
    import math
    return dict(
        BIG=[(0.0, T("no") - 0.05, "JESUS CONTINUA", "OPERANDO MILAGRES"),
             (T("início"), T("então") - 0.05, "O INÍCIO DA", "IGREJA"),
             (T("tudo"), T("e", 2) - 0.05, "TUDO ISSO CONTINUA", "NOS DIAS DE HOJE"),
             (T("cumpra"), T("e", 4) - 0.05, "SENHOR, CUMPRA", "EM NÓS"),
             (T("cheios", 1), T("porque") - 0.05, "CHEIOS DO PODER DO", "ESPÍRITO SANTO"),
             (T("anunciavam"), T("eles", 1) - 0.05, "ANUNCIAVAM A", "PALAVRA DE DEUS"),
             (T("jesus", 1), T("continua", 3) - 0.05, "JESUS CONTINUA", "OPERANDO MILAGRES"),
             (T("fazendo"), T("continua", 4) - 0.05, "CONTINUA FAZENDO O", "SOBRENATURAL"),
             (T("continua", 4), FIM + 0.15, "CONTINUA FALANDO", "À SUA IGREJA")],
        INS=[(T("e", 3), T("com") - 0.05, "fogo", "TREMEU O LUGAR\n*ONDE ESTAVAM*", "“...e todos ficaram cheios do Espírito Santo.”", "ATOS 4:31", ""),
             (FIM + 0.15, FIM + 2.45, "biblia", "ONTEM, HOJE E\n*ETERNAMENTE*", "“Jesus Cristo é o mesmo ontem, hoje e eternamente.”", "HEBREUS 13:8", "")],
        LISTAS=[(T("ela", 2), T("jesus", 1) - 0.05, "A PALAVRA NOS ENCHE DE", [(T("poder", 1), "PODER"), (T("autoridade"), "AUTORIDADE")])],
        FIM_A=FIM + 2.45, FIM=("JESUS CONTINUA", "AGINDO HOJE."),
        ILUS={"fogo": lambda k: __import__("ilustracoes").il_igreja_fogo(p=k / 1.0),
              "biblia": lambda k: __import__("ilustracoes").il_biblia(rot=math.sin(k * 2) * 3)})
