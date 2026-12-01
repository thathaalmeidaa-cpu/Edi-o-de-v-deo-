# ~1 min · "Não adianta só ler: na prática da Palavra" (FL + Felipe)
FONTES = {"FL": ("/tmp/claude-0/-home-user-Edi-o-de-v-deo-/ff366f17-1aa0-5ac5-89ba-780f3cefcb10/scratchpad/fl/v.mov", "/tmp/claude-0/-home-user-Edi-o-de-v-deo-/ff366f17-1aa0-5ac5-89ba-780f3cefcb10/scratchpad/fl/a.wav", 1.35, 0.55, 0.16),
          "FE": ("/tmp/claude-0/-home-user-Edi-o-de-v-deo-/ff366f17-1aa0-5ac5-89ba-780f3cefcb10/scratchpad/felipe/v.mov", "/tmp/claude-0/-home-user-Edi-o-de-v-deo-/ff366f17-1aa0-5ac5-89ba-780f3cefcb10/scratchpad/felipe/a.wav", 1.3, 0.5, 0.15)}
SEG = [
    ("FL", 82.90, 88.90),    # não adianta ler, entender, conhecer e não colocar em prática (gancho)
    ("FE", 170.35, 176.25),  # será que não estão crendo mais na palavra de Deus?
    ("FL", 70.02, 82.45),    # o livro de Atos é um livro prático... seja abençoado no quê? Na prática da Palavra
    ("FE", 134.05, 157.40),  # a senhora cristã: orar diferente, mais intenso, verbalizar as promessas, trazer à existência
    ("FE", 41.85, 45.90),    # por isso nós, como cristãos, nos dias de hoje
    ("FE", 48.30, 63.70),    # não podemos negociar o que verbalizamos... palavras proféticas... viver daquilo que falamos
]

FIX = {"Apos": "Atos", "em@12": ("+", "prático,"), "vocês": None, "Prática,": "prática,", "que?": "quê?"}

def eventos(T, FIM):
    import math
    IL = __import__("ilustracoes")
    return dict(
        BIG=[(T("e"), T("porque") - 0.05, "E NÃO COLOCAR EM", "PRÁTICA"),
             (T("será", 1), T("porque", 1) - 0.05, "SERÁ QUE NÃO ESTÃO", "CRENDO MAIS?"),
             (T("bíblia"), T("porque", 2) - 0.05, "TODA A BÍBLIA É", "PRÁTICA"),
             (T("seja"), T("na", 1) - 0.05, "SEJA ABENÇOADO", "NO QUÊ?"),
             (T("na", 1), T("teve") - 0.05, "NA PRÁTICA", "DA PALAVRA"),
             (T("trocar"), T("por", 3) - 0.05, "NÃO TROQUE SUAS", "PALAVRAS PROFÉTICAS"),
             (T("viver"), FIM + 0.15, "VIVA AQUILO QUE", "VOCÊ FALA")],
        INS=[(T("quando"), T("então") - 0.05, "broto", "TRAGA À EXISTÊNCIA\n*O QUE VOCÊ CRÊ*", "“...e chama à existência as coisas que não existem.”", "ROMANOS 4:17", ""),
             (FIM + 0.15, FIM + 2.45, "biblia", "SEJA *PRATICANTE*\nDA PALAVRA", "“...e não apenas ouvintes.”", "TIAGO 1:22", "")],
        LISTAS=[(0.0, T("e") - 0.05, "NÃO ADIANTA SÓ", [(T("ler"), "LER"), (T("entender"), "ENTENDER"), (T("conhecer"), "CONHECER")]),
                (T("você") - 0.25, T("quando") - 0.05, "VOCÊ PRECISA", [(T("você"), "ORAR DIFERENTE"), (T("você", 1), "ORAR COM INTENSIDADE"), (T("você", 2), "DECLARAR AS PROMESSAS")])],
        FIM_A=FIM + 2.45, FIM=("LEIA. ENTENDA.", "PRATIQUE."),
        ILUS={"broto": lambda k: IL.il_broto(p=k / 1.2), "biblia": lambda k: IL.il_biblia(rot=math.sin(k * 2) * 3)})
