import sys, cv2
sys.argv = [sys.argv[0]]
sys.path.insert(0, "/home/user/Edi-o-de-v-deo-/edita-ai/scripts")
from capas_reels import *   # gera também as outras capas (rápido) e traz as funções
CARAMELO = (168, 116, 63)  # #A8743F: cor de destaque única (fundo claro e escuro)
text_runs_c = lambda p, sz: text_runs(p, sz, accent=CARAMELO)
im = cv2.imread(C + "sobrancelha.jpg"); im = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_AREA)
im = retoque(im, forca=0.6)
img = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert("RGBA")
sombra(img, top_strength=110, top_h=300, bot_from=760, bot_strength=242)
pill(img, "FORMANDAS", 960)
centered(img, text_runs_c(parse("Curso de"), 92), 1055)
centered(img, text_runs_c(parse("*Design de Sobrancelhas*"), 86), 1155)
sub(img, "Teoria + prática · Certificado", 1350)
img.convert("RGB").save(C + "capa_curso_sobrancelhas.jpg", quality=95)
