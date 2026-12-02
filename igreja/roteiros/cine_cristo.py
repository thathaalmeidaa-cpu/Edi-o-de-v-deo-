# Versão CINEMATOGRÁFICA de "Cristo dentro de nós": mesma base, em resolução maior (para aproximações)
# ~1 min · "Cristo dentro de nós" (FL + Felipe)
FONTES = {"FL": ("/tmp/claude-0/-home-user-Edi-o-de-v-deo-/ff366f17-1aa0-5ac5-89ba-780f3cefcb10/scratchpad/fl/v.mov", "/tmp/claude-0/-home-user-Edi-o-de-v-deo-/ff366f17-1aa0-5ac5-89ba-780f3cefcb10/scratchpad/fl/a.wav", 1.35, 0.55, 0.16),
          "FE": ("/tmp/claude-0/-home-user-Edi-o-de-v-deo-/ff366f17-1aa0-5ac5-89ba-780f3cefcb10/scratchpad/felipe/v.mov", "/tmp/claude-0/-home-user-Edi-o-de-v-deo-/ff366f17-1aa0-5ac5-89ba-780f3cefcb10/scratchpad/felipe/a.wav", 1.3, 0.5, 0.15)}
# cortes mais suaves (ela achou palavras picadas na 1ª versão)
CORTE = dict(limiar=13, pausa=0.30, folga_in=0.12, folga_out=0.10, borda=14, borda_pre=0.15, borda_pos=0.22, fade=0.03)
SEG = [
    ("FL", 95.30, 104.75),   # a vida de Jesus em nós... Cristo dentro de nós através do Espírito Santo (gancho)
    ("FL", 116.05, 125.95),  # Jesus caminhou com os discípulos três anos e meio... preparando para lançá-los
    ("FL", 125.90, 134.25),  # eles precisavam exercer todos os ensinamentos que receberam de Jesus
    ("FE", 296.55, 318.40),  # livro de Atos, início da nossa história... mesmo pecando, errando... anunciando a palavra todos os dias
    ("FE", 6.15, 12.30),     # Deus estava dizendo a Jeremias: eu estou velando pela minha palavra para que se cumpra
    ("FE", 16.25, 32.30),    # Deus está velando para que a promessa se cumpra na sua vida... o que ele prometeu nas nossas vidas
]

SAIDA = (1620, 2880)
