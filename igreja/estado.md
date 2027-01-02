# Estado · Igreja Cidade Forte (@cidadefortechurch_)
- Projeto separado do da Thaís (outro perfil, outras pessoas).
- Perfil pequeno (<1000 seguidores). Objetivo 1: ganhar seguidores (precisa de 1000 para fazer live da pregação/ministração). Além disso, entregar a palavra.
- Tom: acolhedor, simples, que conecte com várias pessoas.
- Pendente: receber o 1º vídeo (via Drive); saber conteúdo, quem fala, duração, cores/logo e referências.
- Cores da igreja: preto, azul e branco (já aparecem no vídeo).
- Vídeo 1: Drive "Vídeo igreja Bíblia eu sou" (.mov 85 MB). >10 MB → precisa link público temporário; ela vai liberar sempre nos próximos. Depois lembrar de voltar para Restrito.
## v1 · "Vídeo igreja Bíblia eu sou"
- 27,2 s, 4K gravado na vertical (rotação -90 → 2160x3840), 30 qps, SDR, com áudio. Pastor de blusa preta e jeans, segurando a Bíblia no alto, microfone; parede cinza escura com luz azul (combina com preto/azul/branco).
- Transcrição (medium): 0-3,7 fala pouco clara ("...uma só cara") · 7,1-8,9 "Depois da conversa com Deus" · 11,0-26,4 declaração: "Eu sou o que a Bíblia diz que eu sou. Eu posso o que a Bíblia diz que eu posso. E eu tenho o que a Bíblia diz que eu [tenho?]. Deus é fiel. Deus é fiel."
- Proposta enviada (aguardando aprovação).
- APROVADO pela Thaís: cortar os 11 s do começo; 3ª frase é "eu tenho o que a Bíblia diz que eu tenho".
- Pedido: edição mais firme, bastante branco, ilustrações (Bíblia quando fala "eu sou"...).
- Amostra 1 (16 s) feita: trechos do original 11.02-15.62 · 15.85-19.30 · 20.30-23.55 · 24.50-26.60 (13,4 s de fala, pausas internas mantidas porque a fala baixa ainda é voz).
  - Palavra grande "EU SOU/POSSO/TENHO" branca com faixa azul (#2563EB), soco de zoom, boom.
  - Telas brancas com ilustração desenhada (traço preto + azul) + versículo: Bíblia aberta · "Uma nova criatura" 2Co 5:17 | montanha com bandeira · "Tudo posso" Fp 4:13 | cálice transbordando · "Nada me faltará" Sl 23:1.
  - Legenda palavra por palavra (Inter ExtraBold, palavra atual em pílula azul), sombra embaixo.
  - "DEUS É FIEL" na faixa azul; final branco com cruz + sol, checklist (Eu sou/posso/tenho) e botão "SIGA @cidadefortechurch_".
  - Scripts: igreja/scripts/v1_edicao.py, sfx.py, v1_render.sh. Sem trilha (aguardando se ela quiser uma).
- Ajuste 1 (ela amou a amostra 1): telas brancas mais tempo para dar para ler (pode ficar mais longo) + legenda um pouco menor.
  - v1_base.py → base2.mov: +1 s de pausa (som ambiente do original 9,6 s) depois de cada uma das 3 frases. Tela branca entra em "Bíblia" e fica até o fim da pausa (~2,7-3,4 s cada).
  - Legenda 66 → 54 px. Vídeo 19,8 s. amostra_igreja_v2.mp4 enviada.
- Ela preferiu a amostra 1. Escolheu opção C + legenda menor: base.mov sem pausas extras; tela branca de "Bíblia" até o fim da frase (~2,0-2,4 s); legenda 54 px. 16 s. igreja_eu_sou_final.mp4 entregue.
- PADRÃO IGREJA: ritmo firme sem pausas artificiais · telas brancas com ilustração (traço preto + azul) + versículo · palavra-chave grande com faixa azul · legenda 54 px palavra por palavra · final branco com "SIGA @cidadefortechurch_".
- Lembrar: voltar o vídeo do Drive para Restrito.
## Carrossel do v1 (7 lâminas 1080x1350, scripts/v1_carrossel.py; quadros 4K f_12.6 e f_20.6 do original)
- 1 capa (foto com Bíblia no alto + "Eu sou o que a BÍBLIA diz que eu sou" + etiqueta DECLARE EM VOZ ALTA) · 2 EU SOU (2Co 5:17, Jo 1:12, Rm 8:37) · 3 EU POSSO (Fp 4:13, Hb 4:16, 1Pe 5:7) · 4 EU TENHO (Sl 23:1, Rm 5:1, 1Jo 5:13) · 5 DEUS É FIEL (Lm 3:22-23) · 6 "Declare comigo" (foto escurecida) · 7 Salve/Envie/Siga + @cidadefortechurch_.
- Aprovado. Pedido: SEM numeração (1/7...) no topo, para poder reaproveitar as lâminas. Removida. PADRÃO: carrossel sem número de página e sem "ARRASTE" (lâminas reaproveitáveis soltas).
## v2 · "Vídeo Pedro" (Drive, .mov 639 MB, link liberado) · Reels
- Pastor Pedro pregando no púlpito (camisa cinza, calça preta), flores e uvas na frente, luz azul. 3:18, 4K vertical (rotação -90), 30 qps, com áudio.
- Transcrição em igreja/v2/trans.txt. Temas: distrações como estratégia do diabo p/ esfriar o crente (0-62 s); porta estreita Mt 7:13-14 (70-110); salvação pela graça / responsabilidade (125-160); mais gente no inferno / salvação é individual (160-197).
- Ela escolheu A (distrações).
- Edição A (igreja_distracoes.mp4, 50 s; fala 46,2 s): ordem reorganizada → abre com "precisamos nos atentar não apenas com o pecado, mas também com as distrações" (49,6 s do original), depois 11-48 s, fecha com "as distrações é uma estratégia do diabo para esfriar o crente" (55-59,7 s). 5 pausas >0,22 s cortadas. Recorte 4K zoom 1,15 no topo.
  - Palavras grandes: NÃO SÓ/O PECADO · MAS TAMBÉM/DISTRAÇÕES · VAI TE/ESFRIAR · ESTRATÉGIA/DO DIABO.
  - Telas brancas ("PRESTE ATENÇÃO"): celular com notificações · termômetro baixando "O diabo vai te esfriando" · muro com rachadura "Ele acha uma brecha"; tela "SEGUNDO A BÍBLIA" Hebreus 12:1.
  - Lista "Você já não tem tempo para" ORAR / LER A PALAVRA / CONGREGAR riscados; FRIO FRIO FRIO.
  - Final: cruz + "Desligue as distrações. Ligue-se a Deus." + SIGA.
  - Scripts: v2_cortes.py, v2_base.py, v2_edicao.py, v2_render.sh. APROVADO (versão com logo).
- Logo da igreja: Drive "CIDADE_FORTE-01.png" (preta, fundo transparente) → igreja/marca/logo_preta.png. PADRÃO: cartão final com a logo no topo (scripts/marca.py). A (distrações) refeito com logo: igreja_distracoes_logo.mp4.
## v3 · Opção B "A porta estreita" (mesmo vídeo do Pastor Pedro)
- igreja_porta_estreita.mp4, 47,2 s (fala 43,6 s). Ordem: gancho "No inferno você pode dar a mão a 30 pessoas... a porta da salvação é estreita, só passa uma pessoa" (180-190) → "Aqui Jesus está dizendo..." (93-107) → "Mas Deus viu graça em você... dom gratuito" (133-144) → "salvação se recebe de graça, mas é responsabilidade sua manter ela" (145-149.5) → "salvação é individual, fala para o seu vizinho" (190-197.6). Parte "mais gente no inferno" deixada de fora (tom duro).
- Palavras grandes: DAR A MÃO A/30 PESSOAS · FOQUE NA/PORTA ESTREITA · RESPONSABILIDADE/SUA · SALVAÇÃO É/INDIVIDUAL (2x).
- Telas: porta estreita com pessoa (PRESTE ATENÇÃO) · Larga × Estreita (Mt 7:13-14) · presente (Ef 2:8). Final: logo + "A porta está aberta: JESUS É A PORTA" (Jo 10:9).
- Scripts: v3_cortes.py, v3_edicao.py, v3_render.sh (reusa v2_base.py). APROVADOS os dois (A com logo e B).
- Capa extra da porta estreita SEM foto (pedido dela): fundo branco, logo, ilustração da porta estreita + pessoa, "A PORTA DA SALVAÇÃO / É ESTREITA / só passa uma pessoa" (scripts/v3_capa_sem_foto.py).
- Capa SEM foto das distrações: logo + celular 99+ notificações + "CUIDADO COM AS / DISTRAÇÕES / elas esfriam a sua fé" (scripts/v2_capa_sem_foto.py). PREFERÊNCIA: capas sem foto, fundo branco + ilustração PEQUENA (escala 0,9, não 1,25).
- Capas (scripts/v2_capas.py, 1080x1920, textos dentro da área 3:4 do perfil, logo branca no topo): distrações = foto 52 s "NÃO É SÓ O PECADO. / DISTRAÇÕES / TAMBÉM TE ESFRIAM"; porta = foto 182 s (braço aberto) "A PORTA DA SALVAÇÃO / É ESTREITA / SÓ PASSA UMA PESSOA". Legendas dos 2 posts enviadas.
## Perfil (print 28/11): 580 seguidores, 173 posts, 46,6 mil visualizações/30 dias → conteúdo alcança, perfil não converte.
- Sugestões dadas: bio nova (3 opções), nome "Cidade Forte Church | Igreja em BH", Pix só no destaque Contribuição, fixar melhor Reels + vídeo de boas-vindas (ela vai montar o material), Collab com perfil do pastor, 3 Reels/semana.
- Capas de destaque (scripts/destaques.py, 1080x1920, fundo preto, ícone branco com detalhe azul): Quem somos (símbolo CF), Pregações, Contribuição, Eventos, Células, Localização.
## Vídeo "Quem somos" (para fixar no perfil)
- Material: Drive pasta "Igreja cidade forte" (link liberado): 4 vídeos curtos (5316 fachada com letreiro · 5330 recepção na porta · 5339 igreja em adoração · 5321 casal acenando em frente ao painel "2026 o ano da busca") + 11 fotos (oração, mãos levantadas, abraços, crianças com Bíblia).
- Música e narração: ela vai fazer DEPOIS; 1ª versão sem áudio (faixa muda).
- v1 (scripts/quem_somos.py, 30,7 s): fachada "BEM-VINDO À CIDADE FORTE" → porta "AQUI VOCÊ É BEM-RECEBIDO" → adoração → 4 fotos "UM LUGAR DE ORAÇÃO" → 3 fotos "UM LUGAR DE FAMÍLIA" → 3 fotos crianças "PARA TODAS AS IDADES" → casal "TE ESPERAMOS DE BRAÇOS ABERTOS" → final branco com logo, cultos Qui 20h / Dom 19h, endereço, SIGA. Fotos com zoom lento; flash branco leve nas trocas. Enviado; aguardando opinião.
## v4 · "FL" (Drive, pasta Igreja cidade forte, 585 MB) · cortes de 30-45 s · SEM capa por enquanto (ela vai mandar foto)
- Pregador (iniciais FL) de camisa azul-marinho e calça cinza no púlpito, telão "BUSCA", luz azul. 3:03, 4K vertical (rotação -90), 30 qps.
- Tema: introdução ao livro de Atos. Transcrição em igreja/v4_fl/trans.txt.
- Opções dadas: A milagres/3 chaves (escolhida) · B "não adianta só ler" · C "Cristo em nós". O vídeo termina antes de revelar as 3 chaves.
- Edição A (igreja_milagres_3chaves.mp4, 40 s; fala 35,7 s): 141,3-182,6 sem "três chaves em vossa" e sem "extraordinário sonho". Recorte 4K zoom 1,5 (centro x 0,57, topo 0,178) via v2_base.py (agora aceita ZOOM CX TOPO).
  - Título grande já no 1º quadro: JESUS CONTINUA/OPERANDO MILAGRES · REPITA/COMIGO · NOS DIAS/DE HOJE · CONTINUA FAZENDO O/SOBRENATURAL.
  - Telas: 3 chaves ("O LIVRO DE ATOS NOS MOSTRA") · Bíblia Tiago 1:22 "Pratique a Palavra". Lista "QUE VÃO DESTRAVAR" A NOSSA MENTE / O NOSSO ESPÍRITO / AS NOSSAS VIDAS (cadeado aberto azul).
  - Final: logo + "QUER CONHECER AS 3 CHAVES?" + "Venha ao culto · Qui 20h · Dom 19h". Legenda agrupada por largura (≤860 px).
  - Scripts: v4_cortes.py, v4_edicao.py, v4_render.sh. Enviado; aguardando ajustes. Nome do pregador ainda não informado.
## v5 · FL opção B "Não adianta só ler" (igreja_pratica_da_palavra.mp4, 33 s; fala 26,5 s)
- Ordem: 82,9-88,9 "não adianta ler, entender, conhecer e não colocar em prática" → 46,8-55,6 "o livro de Atos... riquezas que nos aproximam de Deus" → 70-82,5 "livro prático... seja abençoado no quê? Na prática da Palavra".
- 1º quadro: "NÃO ADIANTA SÓ" grande + lista LER / ENTENDER / CONHECER (check azul) → E NÃO COLOCAR EM/PRÁTICA · TODA A BÍBLIA É/PRÁTICA · SEJA ABENÇOADO/NO QUÊ? · NA PRÁTICA/DA PALAVRA.
- Telas: baú com riquezas ("O LIVRO DE ATOS NOS REVELA" / Riquezas que nos aproximam de Deus) · Bíblia Tiago 1:22 "Seja praticante da Palavra". Final: logo + "LEIA. ENTENDA. PRATIQUE." + cultos.
- Scripts: v5_cortes.py, v5_edicao.py, v5_render.sh. Enviado; sem capa (aguardando foto dela).
- Ajuste v5 (igreja_pratica_da_palavra_v2.mp4, 30,2 s): ela achou pausas longas, principalmente no final. Cortes mais secos (limiar fala-10 dB, pausas >0,15 s, bordas aparadas sem comer fim de palavra) → fala 25,9 s. Final encurtado: tela Tiago 2,3 s (era 3,1) + cartão final 2,5 s (era 3,4). Tempos dos textos agora calculados pelas palavras (função T).
- PADRÃO: final curto (tela de versículo ~2,3 s + cartão ~2,5 s); evitar silêncio longo no fim.
## v6 · FL opção C "Cristo dentro de nós" (igreja_cristo_em_nos.mp4, 32,6 s; fala 30,5 s)
- Trechos: 95,3-104,8 "a vida de Jesus em nós... Cristo dentro de nós através do Espírito Santo" → 116-125,9 "Jesus caminhou com os discípulos 3 anos e meio... ensinando, preparando, lançá-los" → 125,9-134,3 "exercer todos os ensinamentos" → 137,4-140,8 "e tudo isso continua nos dias de hoje". Cortes secos (mesmo padrão da v5).
- 1º quadro: A VIDA DE JESUS/EM NÓS · tela coração com cruz "CRISTO DENTRO DE NÓS" (O PRIMEIRO PASSO, Gálatas 2:20) · CAMINHOU COM ELES/3 ANOS E MEIO · lista "ELE CAMINHOU COM ELES" ENSINANDO/PREPARANDO/LANÇANDO · EXERCER TODOS OS/ENSINAMENTOS · TUDO ISSO CONTINUA/NOS DIAS DE HOJE. Final curto: logo + "CRISTO VIVE EM VOCÊ." + cultos.
- Scripts: v6_cortes.py, v6_edicao.py, v6_render.sh. Enviado; sem capa.
## v7 · "Felipe" (Drive, 1,1 GB, 5:43) · mesmo pregador do FL (FL = Felipe)
- Ela achou os cortes de 30 s "sem embasamento"; pediu ~1 min com começo, meio e fim. PADRÃO: estruturar problema → ilustração → base bíblica/solução.
- igreja_biblia_municao.mp4 (63,7 s; fala 59,5 s). Começo: 158-162 "pessoas parando de acreditar na Palavra" + 213-218 "deixando a Bíblia, mas o telefone não esquece". Meio: 229-267 "o inimigo grita lá fora e nós recuamos... guerra cheio de munição... a Bíblia é a nossa munição diária". Fim: 35,5-41,9 "a palavra é viva, eficaz, poderosa" + 276-287 "tira todo o medo dos nossos corações". Recorte zoom 1,3 (cx 0,5, topo 0,15) porque ele anda.
- Telas: Bíblia de lado + celular 99+ ("UMA VERDADE QUE DÓI" / A Bíblia fica, o celular não) · escudo com Bíblia (Efésios 6:17, munição diária) · Hebreus 4:12 (viva e eficaz). Lista "A PALAVRA DO SENHOR É" VIVA/EFICAZ/PODEROSA. Grandes: PARANDO DE ACREDITAR/NA PALAVRA · O INIMIGO ESTÁ/GRITANDO LÁ FORA · E NÓS ESTAMOS/RECUANDO · CHEIO DE/MUNIÇÃO · COM MEDO DE/ATIRAR · TIRA TODO O MEDO/DO SEU CORAÇÃO. Final: logo + "NÃO DEIXE SUA BÍBLIA PARA TRÁS."
- Scripts: v7_cortes.py, v7_edicao.py, v7_render.sh. Enviado.
## Versões de ~1 min dos 3 cortes do Felipe (pedido dela: "pode fazer" no formato começo/meio/fim)
- Ferramentas novas: scripts/multi.py (cortes + base a partir de vários vídeos: FL e Felipe são a mesma pregação), scripts/longo_edicao.py + longo_render.sh (edição guiada por roteiro em igreja/roteiros/*.py: SEG, FIX ("palavra@segundo" vale só ali; ("+", nova) junta com a próxima), eventos(T, FIM) → BIG/INS/LISTAS/FIM), scripts/ilustracoes.py (todas as ilustrações num lugar + igreja com fogo, broto, olho).
- longo1 "Jesus continua operando milagres" (69 s): gancho FL 141 → contexto Atos (FL 105-112, 134-140) → Atos 4:31 lido (Felipe 68-84, tela igreja tremendo + chama) → "Senhor, cumpra em nós" / cheios do poder / nos enche de PODER e AUTORIDADE (Felipe 86-116) → FL 148-157 sobrenatural, falando à igreja → Hebreus 13:8 → final "JESUS CONTINUA AGINDO HOJE."
- longo2 "Não adianta só ler" (69 s): gancho lista LER/ENTENDER/CONHECER (FL 83-89) → "será que não estão crendo mais?" (Felipe 170-176) → livro prático / seja abençoado na prática da Palavra (FL 70-82) → história da senhora: lista VOCÊ PRECISA orar diferente / com intensidade / declarar as promessas + tela broto Romanos 4:17 (Felipe 134-157) → não troque suas palavras proféticas / viva aquilo que você fala (Felipe 42-63,7) → Tiago 1:22 → "LEIA. ENTENDA. PRATIQUE."
- longo3 "Cristo dentro de nós" (72 s): gancho A VIDA DE JESUS EM NÓS + tela coração Gálatas 2:20 → 3 anos e meio / lista ensinando-preparando-lançando / exercer os ensinamentos (FL 116-134) → Atos, início da nossa história, mesmo pecando e errando, anunciando todos os dias (Felipe 297-318) → Jeremias 1:12 tela olho (Felipe 6-12) → a promessa se cumpre na sua vida (Felipe 16-32) → "DEUS CUMPRE O QUE PROMETE."
- Enviados; aguardando opinião. Capas ainda não (ela vai mandar foto).
- ESCOLHIDO: "Cristo dentro de nós" (C). Ajuste v2 (igreja_cristo_em_nos_1min_v2.mp4): ela achou palavras picadas → cortes suaves (CORTE no roteiro: limiar 13 dB, pausa >0,30 s, folgas 0,12/0,10, bordas 0,15/0,22, fade 30 ms) → só 3 pausas cortadas, fala 71 s. Telas brancas encurtadas para 2,6 s (coração e olho); no lugar entram palavras grandes ATRAVÉS DO/ESPÍRITO SANTO e EU ESTOU VELANDO PELA/MINHA PALAVRA.
- PADRÃO NOVO: cortes suaves (não picar palavras) e telas brancas ~2,5 s.
- Ajuste v3 (igreja_cristo_em_nos_1min_v3.mp4, 73,7 s): ela sentiu "atrasos nas falas" = DESCOMPASSO voz × boca. Causa: cada pedaço saía com imagem um pouco mais longa que o som (arredondamento de quadros) e no concat o som ia se adiantando (0,36 s no fim). CORRIGIDO em multi.py e v2_base.py: cada pedaço com nº exato de quadros (-frames:v) e áudio cortado/completado no mesmo tamanho (apad+atrim). Base agora 71,10 s imagem = 71,10 s som.
- ATENÇÃO: todos os vídeos anteriores da igreja (v2-v7 e longos 1-2) foram feitos com o problema; refazer se ela quiser.
## TESTE estilo CINEMATOGRÁFICO · "Cristo dentro de nós" (pedido dela; sem faixas pretas; usar fotos da pasta; mais de 20 s → fiz o vídeo inteiro, 75,5 s)
- Base em alta (1620x2880, roteiros/cine_cristo.py via multi.py SAIDA) para aproximar sem perder nitidez; rosto rastreado (OpenCV, rosto.json) → planos aberto/médio/fechado acompanhando o pregador com aproximação lenta.
- Imagens de apoio (pasta "Igreja cidade forte"): moça orando (Cristo dentro de nós), mãos levantadas + Gálatas 2:20, menina lendo a Bíblia (ensinando), igreja em adoração em câmera lenta + fachada (início da nossa história), homem orando, meninas com Bíblia + oração em roda (anunciando todos os dias), abraços (a promessa se cumpre), homens orando (o que Ele prometeu). Jeremias 1:12 sobre o pregador desfocado/escurecido.
- Textos: versalete fino espaçado (Inter Light) + frase em serifa itálica (Playfair); legenda discreta Inter Medium 42 sem destaque; escurecido embaixo; fusões 0,45 s; abre/fecha no preto; cartão final preto com logo branca "DEUS CUMPRE o que promete." + @ + cultos.
- Cor: curves (pretos profundos), sombras frias, saturação 0,86, vinheta, granulado. Sem efeitos sonoros.
- 2 arquivos: sem trilha e com trilha de TESTE sintetizada (pad Ré-Sim-Sol-Lá, scripts/trilha_pad.py) — ideal é ela mandar uma instrumental de verdade.
- Scripts: cine_edicao.py (passadas imagem/texto), cine_render.sh, trilha_pad.py. Enviado; aguardando opinião.
- Retorno: ainda NÃO é o novo padrão (ela está comparando as duas opções). Não gostou da FACHADA (IMG_5316) no cinematográfico → trocar por uma das fotos novas que ela vai mandar.
- Fotos novas (mandadas no chat): grupo orando (moça/senhora/rapaz, mãos abertas) · moça chorando recebendo oração da diaconia · senhor de camisa clara orando. Salvas em scratchpad/quem/fotos/nova_*.jpg.
- Cinematográfico v2: fachada SAIU → grupo orando em "o início da nossa história" (recorte mais baixo, sem o ar-condicionado; FOCO por foto); senhor orando em "assumiram a posição diante do Senhor" (no lugar de IMG_5402); moça sendo ministrada em "a promessa se cumpre na sua vida" (no lugar de IMG_5400). Enviado.
- Cinematográfico v3 (ela gostou da v2): TIRADOS o vídeo da igreja batendo palma (IMG_5339, em "E no livro de Atos") → no lugar, pregador em plano médio; e a foto do diaconato orando em roda (IMG_5324, em "todos os dias") → a foto das meninas com a Bíblia ficou o trecho todo. Enviado.
- Cinematográfico v4: OPÇÃO B do azul (escolhida por ela) — frase principal em serifa itálica azul claro (120,165,255) + tracinho azul; legenda discreta com a palavra falada no momento em azul claro. Liga com os outros posts sem quebrar o clima. Enviado.
## "Momento culto" (Drive, pasta Igreja cidade forte; já editado no CapCut, 58,7 s, 1080x1920 HEVC, música)
- Ela vai escolher entre as versões cinematográficas v4 (com/sem trilha) do "Cristo dentro de nós"; gostou da "pegada".
- Pedido: início estava escuro (vinha do preto por ~2 s) + título "Momentos do culto" em azul para capa + ajustes.
- Feito (scripts/momentos_culto.py, momentos_do_culto.mp4 60,3 s): 1º quadro já claro (quadro das flores em 1,9 s congelado com aproximação lenta emendando no vídeo); título "CIDADE FORTE / Momentos / do culto" (serifa itálica azul claro + tracinho) com véu escuro suave 0-3,4 s — vale como capa (capa_momentos_do_culto.jpg); final: escurece sobre o último abraço e entra cartão logo branca + "Venha viver isso com a gente." azul + @ + cultos, música com fade-out. Resto do vídeo intacto. Enviado.
- v2: título fica de 0 até 7,83 s (fim da cena do diaconato de mãos dadas), mais alto (25% da altura) para não cobrir as pessoas; capa agora é o diaconato de mãos dadas (6,2 s) com o título — ela acha melhor para a estética do perfil. Enviado.
- Ela pediu de novo a opção B do Pr. Felipe ("Não adianta só ler", 1 min) porque não conseguia salvar. Refeito com correções novas: voz sincronizada (multi.py corrigido), cortes suaves (CORTE no roteiro), tela branca do broto 2,6 s, arquivo mais leve (CRF 22, 25 MB, 70,9 s): Nao_adianta_so_ler_PrFelipe.mp4. longo_render.sh aceita CRF=.. no ambiente.
- ESCOLHIDA para postar: versão CINEMATOGRÁFICA v4 (detalhes em azul) SEM trilha. Original tinha 112 MB (por isso ela não conseguia salvar) → reenviada mais leve: Cristo_dentro_de_nos_cinematografico.mp4 (CRF 21, 42 MB). PADRÃO: entregar vídeos com no máximo ~40 MB, como anexo para baixar.
- Nome do pregador: PR. FELIPE LOPES (FL).
- Capas do cinematográfico "Cristo dentro de nós" (foto dela do pastor no púlpito; scripts/capa_cine.py): opção 1 plano médio centralizado, logo no alto, "CRISTO / dentro de nós" azul + nome embaixo; opção 2 mais próxima, pastor à direita, sombra à esquerda, texto alinhado à esquerda. Cor de cinema + sombreado suave + granulado; TV com versículo escondida no topo. ESCOLHIDA: OPÇÃO 2 (enviada como Capa_Cristo_dentro_de_nos_PrFelipeLopes.jpg). PADRÃO de capa cinematográfica: pregador à direita, sombra à esquerda, texto alinhado à esquerda.
## "New life" (Drive, pasta Igreja cidade forte; formatura New Life 2026, editado no CapCut, 2:52, 1440x2560 60 qps HDR HLG, 544 MB)
- Pedido: capa no estilo novo + ajustes leves ("pegada mais simples", sem mexer muito).
- Feito (scripts/newlife.py): HDR → SDR BT.709 (tonemap hable; no Instagram o HDR fica lavado), 1080x1920 30 qps, contraste/saturação leves, som -14 LUFS (estava -17); título do CapCut "Formandos do New Life" (0-2,9 s, Arial azul) coberto (borrado+escurecido) e trocado por "CIDADE FORTE / Formandos / New Life / 2026" serifa azul claro; cartão final logo + "Parabéns, formandos!" + @ + cultos. Edição/cortes do CapCut intactos.
- Entrega: Formandos_NewLife.mp4 (174,8 s, 41 MB, 2 passadas 1650k) + Capa_Formandos_NewLife.jpg (turma reunida com certificados, quadro 171,5 s, título no alto, logo embaixo).
- Foto da turma New Life (mandada no chat): post SEPARADO, depois do vídeo (o vídeo ela já programou). Montada em 4:5 1080x1350 (scripts/foto_turma_45.py): fundo = foto desfocada/escurecida, foto inteira no meio com leve ajuste de luz/cor/nitidez, "CIDADE FORTE / Formandos New Life / 2026" azul em cima, logo embaixo → ajuste a pedido dela (estava escura; título embaixo): clareada (gama 0,82, fundo menos escuro), logo em cima, "Formandos New Life / 2026" embaixo → Foto_Formandos_NewLife.jpg. Versão 4:5 do vídeo foi CANCELADA (não vai ser carrossel). newlife.py ganhou FORMATO=45 (título mais alto) caso precise.
## v8 · "Pr Pedro 2" (Drive, 197 MB, 61 s) · "Deus é o justo juiz" · cinematográfico + ilustrações
- Pedido: mesmo estilo (cinematográfico com azul) porém com ilustrações como antes → ilustrações em traço BRANCO/AZUL sobre FUNDO ESCURO (cartões ~2,6-3 s), não telas brancas.
- Trecho inteiro até "Deus é o nosso juiz" (corta "abra em Salmos 7 e 8"); cortes suaves; base alta (roteiros/cine_pedro2.py) + rosto rastreado. Fala 53,2 s, vídeo 57,4 s.
- Cartões: balança torta ("a justiça perdeu o seu peso") · tribunal com colunas e luz ("um tribunal celestial") · balança que se endireita + Salmos 7:11 "Deus é um juiz justo". Frases: o seu valor · zombado · exaltado · inocentes condenados · culpados absolvidos · não funciona · acima do tribunal humano · perfeito · reto juiz; lista em serifa "ele não se vende / não é corrupto / não falha". Final "DEUS É o justo juiz." Sem trilha.
- Scripts: cine_pedro2.py (CINE=cine_pedro2.py cine_render.sh), ilustracoes.py (il_balanca, il_tribunal). Entrega Deus_e_o_justo_juiz_PrPedro.mp4 (~38 MB, 2 passadas 5 Mb/s).
- Capa v8 (Drive "Foto pr Pedro", HEIC): modelo padrão opção 2 via scripts/capa_modelo2.py (FOTO SAIDA CIMA L1 L2 NOME ZOOM CX CY) → "DEUS É / o justo / juiz" + "PR. PEDRO HENRIQUE". Capa_Deus_e_o_justo_juiz_PrPedroHenrique.jpg. Nome: PR. PEDRO HENRIQUE.
## "Momento honra" (Drive; story; 77,6 s; 576x1024 25 qps, baixa qualidade/amarelado) · Pr. CLAUDINEI ANTUNES (aniversário dele no telão)
- Pedido: simples, para stories; escrever só "Momento de Honra" + nome do pastor; melhorar imagem; 2 opções de texto: horizontal e em pé (vertical).
- Imagem: redução de ruído (hqdn3d), aproximação 1,1 nos dois homens, ampliação para 1080x1920 com nitidez, cor menos amarelada (mais fria), mais contraste/saturação; som -14 LUFS.
- Textos (scripts/honra_texto.py): horizontal no alto ("MOMENTO DE / Honra" azul + PR. CLAUDINEI ANTUNES, degradê escuro em cima); vertical na lateral esquerda lendo de baixo p/ cima ("Momento de Honra" serifa + nome), enquadramento puxado para a direita para não cobrir ninguém. Fade-in no começo.
- Entregas: Momento_de_Honra_texto_horizontal.mp4 e _vertical.mp4 (~34 MB cada).
- Ela escolheu o texto EM PÉ (vertical) e pediu corte para 60 s (1 story): Momento_de_Honra_60s.mp4 = primeiros 60 s com fade-out de 1 s.
- Ajuste: a parte mais importante é o FINAL (oração de aniversário termina com 'amém' ~71,6 s) → Momento_de_Honra_60s_final.mp4 = 12,4 s a 72,4 s do original (começa em 'nós declaramos ao Pai sobre essa nova temporada'), entrada suave do preto, fade-out no fim; texto em pé.
- NOVA capa das distrações no MODELO NOVO (opção 2; pedido dela): quadro 52 s do vídeo original (f_52), capa_modelo2.py com L2 vazio (título de 1 linha): "CUIDADO COM AS / distrações" + PR. PEDRO HENRIQUE → Capa_Cuidado_com_as_distracoes_PrPedroHenrique.jpg. (O pastor do 'Vídeo Pedro' é o Pr. Pedro Henrique.)
- Ela mandou print da capa antiga (branca, celular) dizendo 'nesse estilo' → capa com ILUSTRAÇÃO e sem foto, mas no visual novo: fundo escuro azulado + brilho azul, celular em traço branco/azul, 'CUIDADO COM AS / distrações / ELAS ESFRIAM A SUA FÉ' (scripts/capa_ilus_escura.py SAIDA ILUS CIMA TITULO BAIXO) → Capa_Distracoes_ilustracao_novo_estilo.jpg. Também existe a versão com foto (modelo 2).
## Carrossel "Cuidado com as distrações" (visual novo; scripts/carrossel_distracoes.py; 9 lâminas 1080x1350, sem número/arraste)
- 1 capa com foto do Pr. Pedro Henrique (quadro 52 s) à direita + "CUIDADO COM AS / distrações / Não é só o pecado que te afasta de Deus." · 2 "precisamos nos atentar não apenas com o pecado, mas também com as distrações" · 3 celular "não é pecado. é permitido." · 4 termômetro "é uma estratégia para esfriar o crente" · 5 "já não tem tempo para" orar / ler a Palavra / congregar · 6 muro "até que ele acha uma brecha" · 7 Hebreus 12:1 (ARC) · 8 "Desligue as distrações. Ligue-se a Deus." + 4 dicas práticas (nossas, não do sermão) · 9 "Essa palavra falou com você?" Salve/Envie/Siga + ministração + cultos.
## Carrossel "A história de Abraão" (ela mandou 6 rascunhos claros/amarelos; recriado no visual novo; scripts/carrossel_abraao.py + carrossel_base.py; ilustrações novas il_estrelas, il_caminho, il_tendas, il_placa)
- 7 lâminas: 1 capa estrelas "A HISTÓRIA DE / Abraão" + Gn 12:2 · 2 estrada "veio uma ordem clara" Gn 12:1 · 3 tendas "Abraão obedeceu… mas não completamente" Gn 12:4 · 4 placa ABRÃO/LÓ "conflitos e separação" Gn 13:7-8 · 5 (NOVA) montanha "Deus falou de novo" Gn 13:14-15 · 6 "a bênção" + lista (relacionamento, hábito, medo, mágoa, pecado, dependência) + "A promessa continua de pé" · 7 "O que você precisa deixar para trás hoje?" + Salve/Envie/Siga.
- Correções na história: Ló foi com ele = Gn 12:4 (não 13:5); contenda = Gn 13:7-8 (não 13:8-9); "bênção" com acento; os slides 4 e 5 dela eram repetidos (viraram um só); citações NVI; "Abrão" nas citações (nome antes de Gn 17:5).
- Ela pediu que tudo esteja no contexto bíblico → lâmina 3 trocada de 'mas não completamente' (interpretação; a Bíblia não chama de desobediência) para 'mas levou Ló com ele' + texto ancorado em Gn 12:1 vs 12:4. Demais lâminas conferidas com o texto (Gn 12:1-2, 12:4, 13:7-8, 13:14-15). PADRÃO: só afirmar o que o texto bíblico diz; aplicações marcadas como aplicação.
- v2 do carrossel Abraão (ela achou textos pouco visíveis e coisas muito grandes): títulos menores (serifa 80; capa 150), ilustrações menores (0,56-0,6), textos de apoio maiores e mais claros (Inter 36, cor 228,231,239), lista em Inter 38, conteúdo centralizado na altura. PADRÃO carrossel: título ~80, apoio 36 claro, ilustração ~0,55.
- Lâmina 3 voltou para 'Abraão obedeceu… mas não completamente.' + texto original dos 'Lós' (escolha dela), nos tamanhos novos.
- Capa do carrossel Abraão trocada (gancho opção 1 escolhida): placa ABRÃO/LÓ pequena + 'NEM TUDO O QUE VOCÊ AMA / pode ir com você / para o futuro.' + 'O QUE A HISTÓRIA DE ABRAÃO NOS ENSINA · GÊNESIS 12–13'. PADRÃO: capa de carrossel começa com frase-gancho que fala com a vida da pessoa, não com o tema.
- Capa alternativa opção 2 SEM desenho (pedido dela): 'VOCÊ QUER A BÊNÇÃO… / mas ainda carrega o que Deus mandou deixar?' + 'ABRAÃO TAMBÉM PASSOU POR ISSO · GÊNESIS 12–13' → carrossel_01_opcao2.jpg.
- Capa opção 1 SEM desenho (pedido dela) → carrossel_01_opcao1_sem_desenho.jpg. PREFERÊNCIA: capas de carrossel sem ilustração, só frase-gancho.
- POST FINAL Abraão (pasta carr_abraao_final): capa = opção 1 sem desenho e SEM 'o que a história de Abraão nos ensina' (só 'GÊNESIS 12–13'); lâminas 2-7 como v2 (lâmina 3 'mas não completamente').
- Capa estrelas 'Abraão' SEM 'A HISTÓRIA DE' (pedido dela, a partir do print da capa antiga) → carrossel_01_Abraao_estrelas.jpg (scripts/capa_abraao_estrelas.py).
- Capa estrelas SEM 'Abraão' de título; destaque 'Deus escolheu Abraão (branco) / e lhe fez uma grande promessa: (azul)' + 'Farei de você uma grande nação.' (pedido dela; = ARA/NAA) Gn 12:2 → carrossel_01_promessa.jpg.
- Lâmina 7 (CTA) sem o 'Salve': só 'Envie para quem precisa ouvir' + 'Siga @cidadefortechurch_' (pedido dela).
## Story "Culto 06/12" (louvor; Drive; 4K 61 s, câmera na mão)
- Louvor_Culto_0612_story.mp4 (60 s cravados p/ 1 story, 39 MB): estabilização (vidstab, suavização 25) + aproximação 1,12, nitidez leve, cor um pouco mais contrastada e fria; entrada/saída suaves; texto no alto "MOMENTO DE / Louvor / CULTO · 06.12" (scripts/story_texto.py, mesmo estilo dos stories) com degradê escuro em cima. Som original (já em -14 LUFS).
- Ajuste (pedido dela): sem a data e texto EMBAIXO ('MOMENTO DE / Louvor', centro y 1530, degradê escuro embaixo) → Louvor_story.mp4 (60 s, 34 MB). PADRÃO stories: texto embaixo, sem data.
## v9 · Ministra JESSICA RIBEIRO (Drive "Jessica Ribeiro" x2: A 49 s Romanos 8:14; B 3:09 Éden → cruz → Espírito Santo)
- Opções dadas: A "Deus não desistiu de você" (recomendada) · B "Os filhos de Deus são guiados pelo Espírito". Ela pediu o estilo cinematográfico "com objetos aparecendo na tela, riscando nomes que precisam ser riscados" → fiz a A.
- Deus_nao_desistiu_de_voce_JessicaRibeiro.mp4 (76,9 s, 40 MB): gancho "ELE PODERIA TER DITO / não para a cruz" (não riscado) + "mas decidiu se entregar por você" → jardim (do Éden) → Deus buscava relacionamento / tudo ao contrário → João 3:16 sobre ela desfocada → cruz "ELE ASSUMIU a minha e a sua culpa" (culpa riscada) → Isaías 53:5 desfocado → o Senhor não desiste de nós → pomba "Ele enviou o Espírito Santo" → Ele deixou o Consolador → "EU NÃO VOU DEIXAR VOCÊS órfãos" (riscado) João 14:18 → final "DEUS NÃO DESISTIU de você." + MINISTRA JESSICA RIBEIRO.
- Scripts: roteiros/cine_jessica_A.py, scripts/cine_jessica.py (RISCOS = palavras riscadas; BLURS = vários trechos desfocados), ilustracoes.il_jardim / il_pomba. Opção B ainda não feita.
- Ela respondeu "As duas" → fiz também a opção B "Guiados pelo Espírito" (roteiros/cine_jessica_B.py: A.mov Romanos 8:14 + B.mov hábito de ouvir a voz + Espírito Santo convence/Consolador; scripts/cine_jessica_b.py). Riscados: "é ~~difícil~~ → é simples", "QUEM TE CONVENCE? ~~eu~~ → o Espírito Santo", "desfazer toda ~~obra do mal~~". Cartões: caminho, pomba, bíblia. Final "GUIADOS PELO Espírito."
- Capas modelo 2 a partir de quadros do vídeo (B.mov 147 s e 118 s; zoom 2.1, cx 0.37/0.26): "DEUS NÃO desistiu de você." e "GUIADOS PELO Espírito".
- Ajuste B v2 (pedido: "áudio estourado", pode ir até 1:30, final melhor, cortar erros, riscar só se ficar bom): o som de origem é baixo (-24 LUFS); o loudnorm -14 com limitador subia ~10 dB e esmagava → agora AF= (passa-alta, -3 dB em 220 Hz, compressão leve, +8,6 dB, limitador suave) → -16 LUFS. cine_render.sh aceita AF=... no ambiente.
  Novo corte (81,5 s): + "o Senhor não desiste de nós… buscando seus filhos… enviou o Espírito Santo" (pomba), cruz em "Jesus morreu e ressuscitou", "Ele deixou o Consolador", "Eu não vou deixar vocês órfãos" (João 14:18, sem risco), final "Ele não nos deixou.". Tirado o "ouvir" repetido e o "E a outra é que". Só UM risco: "é ~~difícil~~ → é simples". Fundo mais escuro atrás dos textos (calça clara).
- Vídeo novo do Drive "Jessica Ribeiro" (3º arquivo, id 17M5W…, 2:15): som bem melhor (-17 LUFS, mais perto) e câmera mais aberta. Conteúdo: discernir a voz de Deus × a do inimigo + testemunho do puerpério ("pula daí de cima… você não consegue nem amamentar") + "Sabe o que Deus vai falar pra você? Tem vida aí…".
  Feito A_voz_de_Deus_traz_vida_JessicaRibeiro.mp4 (~64 s): roteiros/cine_jessica_C.py + scripts/cine_jessica_c.py. João 10:10 sobre ela desfocada; riscos: "A VOZ QUE ELA OUVIA ~~você não consegue~~ → não era a voz de Deus" e final "A VOZ DE DEUS NÃO TRAZ ~~morte,~~ traz vida."; lista "SABE O QUE DEUS VAI FALAR?" (tem vida aí / saúde / finança / a porta que Eu abro…); broto no "tem vida aí". Cartão final com "PRECISA CONVERSAR? CVV · 188" (fala de suicídio). Áudio AF suave → -15,5 LUFS.
- Ela ainda achou o áudio do vídeo C estourado. Análise: quase não há corte digital; a distorção já vem gravada (som da caixa/microfone da igreja captado pelo celular, pior nos trechos em que ela fala mais forte). Versão _audio2 (só troca o som, imagem igual): adeclip, passa-baixa 7 kHz, -3,5 dB em 3 kHz, deesser, compressão 3:1 mais rápida nos gritos, -17 LUFS, pico -3,4 dB (o limitador não atua). Pode-se aplicar o mesmo nos vídeos A e B.
- Capa "COMO SER guiado pelo Espírito" com a foto que ela mandou (IMG_6821): capa_modelo2.py zoom 1.8 cx 0.32 cy 0.36 com MAXW=640 (novo: largura máx. do título por variável de ambiente).

## v10 · MOCIDADE FORTE CONECT (confraternização dos jovens) — pasta do Drive "Mocidade forte " (id 1EKTLTL4nnz69qtWSvZMCDlxzdsCUoV1q, fora da pasta da igreja)
- 20 vídeos curtos (iPhone 4K, sem HDR; o .MOV tem 2 trilhas de som → usar a:0) + 21 fotos (heic → pillow-heif). Dia: café da manhã, piscina, quiz bíblico (7135), brincadeira (7132), oração antes do almoço (7141), almoço (7139/7142/7140), bingo com prêmios (7158/7162 "Número 5", foto 7160), açaí (ad4f, sem som), todos dormindo no fim (7164/7163). Foto 7159 = cartão do evento "Mocidade Forte Conect" + Provérbios 16:3.
- scripts/mocidade_recap.py PASTA SAIDA: cortes rápidos (~2 s), fotos com zoom lento, rótulos "PRIMEIRO, café da manhã" / "DEPOIS, piscina" / "TEVE QUIZ bíblico"… no estilo da igreja, título "CONFRATERNIZAÇÃO Mocidade Forte CONECT", cartão final com Provérbios 16:3. Som ambiente baixo + falas em destaque; SEM música (ela coloca no Instagram). Mocidade_Forte_Conect.mp4 59 s, 36 MB.
- Evitei closes de roupa de banho (7143 fora).
- v2 (pedido dela): rótulos só com o nome do momento (café da manhã, piscina, quiz bíblico, brincadeira, oração, almoço, dinâmica, açaí, cansados e felizes), sem "PRIMEIRO,/DEPOIS,". NÃO foi bingo, foi uma DINÂMICA (7158/7162). Tirado o rótulo "com prêmios".
- v3: + torta na cara (7135: 4.6 pega a fruta, 7.6 "errou", 0.0 rosto com creme, correria 12.6/17.4/33.0 com o prato) e + dinâmica = brincadeira de roubar presente (7162: 172.8 "Ela roubou meu! Não acredito!", 207 "Acabou!"). ATENÇÃO: 7162 tem palavrão em ~40 s e ~203 s — não usar. Saiu 7122 e foto 7126. 77,7 s, 39,6 MB (2 passadas 3900k).

## v11 — Mocidade Forte Conect v4
- 5 vídeos novos de torta na cara no Drive (renomeados localmente torta1..5.mp4, 478x850 com áudio).
- Usados: torta1 17.0s (contagem "5,4,3… Belém") e 28.0s (limpando o creme), torta3 4.6s (acerto + cara de creme), torta2 15.6s ("só colocar e esfregar"), intercalados com IMG_7135.
- Evitar: torta3 0–2.5s (palavrão), torta3 ~8.0s e torta1 24–28s (biquíni de perto), torta4 inteiro (filmado por trás), torta2 0–13s (conversa pessoal).
- Saída 87.4s, 2-pass 3400k → 39.2 MB.

## v12 — Mocidade v5
- Removida a parte "cansados e felizes" (IMG_7164 + IMG_7163, jovens deitados) a pedido: estranho para o perfil da igreja. Termina no açaí → cartão final. 82.2s, 36.9 MB.

## v13 — Mocidade v6
- Torta na cara sem repetição: um trecho por vídeo, focado no momento da tortada (torta3 5.8, torta1 25.9, torta4 12.4, torta2 15.9). Quiz bíblico = só IMG_7135 4.6 (3s). 68.3s.

## v14 — Capa Culto de Santa Ceia
- Vídeo já editado pela Thaís (Drive "Santa ceia", 24s, CapCut). Capa a partir do quadro 6.1s (mesa com pão/uvas, sem título nem transição), recorte zoom 1.14 cy .53 para tirar a marca CapCut.
- Novo script igreja/scripts/capa_titulo_centro.py: "CULTO DE" Inter Light espaçado + "Santa Ceia" Playfair itálico azul + linha + CIDADE FORTE, centralizado dentro da grade.
- v14b: a Thaís queria o VÍDEO, não só a capa: título branco do CapCut ("Culto de SANTA CEIA" + "em memória de mim.") repintado em AZUL_LUZ com igreja/scripts/recolorir_titulo.py (máscara estática do texto, 0–5.6s, faixa y 650–1300, fade até 0.9s). Resto da edição intacto. Saída 12 Mbps, 37 MB.
- v14c: só "SANTA CEIA" em azul (faixa y 930–1064); "Culto de" e "em memória de mim." ficam brancos. Entrada com fade: limiar relativo mais baixo (0.15/0.2 do pico) para o azul ficar uniforme.
- v14d: capa cinematográfica (igreja/scripts/capa_cinema_centro.py): exposição 0.70, teal nas sombras/âmbar nas altas, bloom, desfoque em cima/embaixo (foco y .30), vinheta 1.25. Texto igual ao vídeo: "Culto de" branco, "Santa Ceia" azul, "EM MEMÓRIA DE MIM." branco.

## v15 — Capa Mocidade (cinema)
- capa_cinema_centro.py com IMG_7145 (mesa comprida sob o telhado, vista verde): "Mocidade Forte" branco + "Conect" azul + CONFRATERNIZAÇÃO. Legenda escolhida: opção 3 ("Não é só sobre estar junto. É sobre caminhar junto." + Sl 133:1).
- v15b: capa com a foto do livreto IMG_7159 (capa_livreto_frase.py): sem repetir o título; frase da legenda embaixo ("Não é só sobre estar junto." branco / "É sobre caminhar junto." azul).
- v15c: a Thaís pediu sem frase: só "Confraternização" (Playfair itálico azul) embaixo, dentro da grade.

## v16 — Denis Aguilar (série "Não tenha medo do diabo")
- Drive "Denis Aguiar" (464x832, 4:36). Fala limpa só em 0–13s e 262.9–276s; o meio (~13s–262s) está abafado (só graves, espectro corta ~3 kHz), o Whisper não entende nada → inaproveitável.
- igreja/scripts/denis_curto.py: 3 trechos (0–7.05 autoridade no nome de Jesus / Jo 14:12; 10.5–12.95 veio cumprir um propósito; 262.95–276.1 tome a sua cruz… crucificar a vontade da carne), planos 1.35/1.6/1.45 com faixa da série no topo, crossfade 0.25, cor de cinema, legenda discreta com palavra atual azul, "DENIS AGUIAR" no começo, cartão final Lucas 9:23 + logo. 26.8s, 27 MB.
- Nome correto: DENIS AGUILAR (não "Aguiar").

## v17 — Louvor (edição multicâmera de 1 plano 4K)
- Drive "Louvor" (34.5s, 2160x3840 em pé, câmera na mão passando por ministra → teclado/vozes → violão/baixo/bateria → ministra).
- igreja/scripts/louvor_multicam.py: cortes na batida (~72 BPM, fase 0.21s), 17 planos com zoom lento; closes de teclado, violão, baixo e prato/bateria com rastreio por template (cv2) para acompanhar o músico apesar do movimento da câmera; áudio original contínuo; título "CIDADE FORTE / Louvor" no começo; cartão final com logo nos últimos 2.3s.
- v17b: "perdeu qualidade" → zoom máximo 2.35x (recorte ≥ ~920 px do 4K, quase sem ampliação), sem granulado, nitidez mais leve, master CRF 16 (80 MB) + entrega 2-pass 9000k (39.9 MB). Comparado no close do baixo: botões e cordas visíveis (antes borrado).
- v2 NARRADO (scripts/quem_somos_narrado.py + .sh, 68,4 s, 38 MB): narração do Drive "Áudio boas vindas cidade forte" (64,5 s; o 1º arquivo com esse nome era só um recado de voz). Planos refeitos no tempo da fala (Palavra → criança com Bíblia, Amor → oração/abraço, Espírito Santo → adoração, etc.). Textos no ESTILO ATUAL (Inter Light espaçado branco + Playfair itálico AZUL_LUZ, degradê escuro embaixo), cartão final escuro com logo branca, cultos, endereço, @. Áudio: limpeza leve de ruído (ventilador) + loudnorm -15 LUFS.
- v3 (22/12): material novo no Drive (6 vídeos IMG_6807/6826/7655/7656/7687/7708 + fotos 7679, 7712, cdc4 louvor, FullSizeRender mão levantada, 2138 mesa da ceia). NENHUMA imagem repetida. Palavra → pregadora erguendo a Bíblia (6826); Espírito Santo → mãos levantadas (6807) + louvor (5339, 7687); Testemunho → oração + crianças de joelhos (7708, 7712); Servimos → teclado (7656); Adoramos → líder com violão (cdc4); Juntos → igreja cheia (7655, horizontal recortado CX .42); Somos a Cidade Forte → banda (7687). Não usados: selfie IMG_6890, mesa da ceia 2138, crianças em roda 37c4. video_frames agora recorta p/ 9:16. Entrega 2 passagens 4300k (38,7 MB).
## PADRÃO DE NOME (31/12)
- A partir de agora usar SEMPRE "Cidade Forte Church" (e "CIDADE FORTE CHURCH" em caixa alta) em todas as postagens, capas, cartões finais e legendas — não só "Cidade Forte".
## Culto Visão (pedido 31/12)
- Culto que honra os departamentos (Diaconato, Mídia, Cidade de Café, Música...). Ela vai mandar fotos: colocar o nome do departamento em cada foto com fundo na identidade visual (escuro cinematográfico, Playfair itálico azul + Inter Light espaçado, CIDADE FORTE CHURCH).
- AJUSTE: ela achou que a foto perdeu qualidade → agora a FOTO FICA ORIGINAL (sem cor_cinema/granulado/nitidez, resolução nativa; arte com a largura da foto, ex. 2576x3220). Só o fundo é tratado. PADRÃO para fotos de pessoas em posts.
- Feito (scripts/culto_visao.py FOTO SAIDA "Departamento"): post feed 1080x1350, fundo = foto desfocada bem escura puxada p/ azul, foto horizontal no meio com bordas esfumadas, "CULTO VISÃO" Inter Light espaçado + traço azul, nome em Playfair itálico AZUL_LUZ grande, frase "Obrigado por servir com excelência.", logo branca + CIDADE FORTE CHURCH. Enviados: Cidade Café, Música, Células, Kids (Y0 .215), Líderes e Ministros (Y0 .235), Diaconato (.255), Mídia (.24). Fotos 4:3 são recortadas só na altura p/ 16:9 (tira parede/telão de cima), sem redimensionar.
- Culto Visão = culto em que a igreja entrega a visão do próximo ano: 2027 = ANO DA FRUTIFICAÇÃO; e honra os departamentos/quem serviu o ano todo com excelência.
- Capa do carrossel: foto dos líderes e ministros com "MOMENTO DE HONRA" / "Culto Visão" (azul) / "2027 · O ano da frutificação" (culto_visao.py aceita LINHA_CIMA e FRASE). Ordem sugerida: capa → Líderes e Ministros → Diaconato → Música → Mídia → Células → Kids → Cidade Café. Legenda com João 15:5 (ARA).
- Capa opção 2 (scripts/culto_visao_capa_tipo.py): tipográfica, fundo = foto dos líderes desfocada/escura, MOMENTO DE HONRA / Culto Visão / 2027 / O ANO DA FRUTIFICAÇÃO.
- VÍDEO Culto Visão (scripts/culto_visao_video.py + .sh, 58,5 s, 31 MB): fio condutor = fala de honra do IMG_7756 (13,85–45 s: "Deus sabe de tudo que a gente passou... Jesus foi fiel... chegamos e não tinha nada... terra prometida... vamos crescer... palavra de Deus" + aplausos/abraço), legenda palavra a palavra (atual em azul). Imagens: IMG_7363 (sem áudio, 720p), fotos casal (balões, cesta), IMG_7726 em câmera lenta 0,5x, IMG_7738. Depois montagem dos 7 departamentos (CULTO VISÃO + nome azul), arte oficial "2027 o ano da frutificação" + João 15:8 (ARA), cartão final. Trilha: trilha_pad.py (sintetizada, baixa sob a fala) — ela não mandou música.
- Vídeo v2 (53,8 s): SEM "Momento de Honra" (ela já postou esse; este é vídeo de apoio). Abre com "Culto Visão" + arte 2027 e fecha com arte 2027 + João 15:8 (arte aparece 2x). 2º trecho da fala (7756 0,55–13,6 "Que o amor pelas pessoas cresça... continue fazendo tudo com amor") cobre os departamentos (2,0 s cada). Voz com limpeza mais forte. Trilha = instrumental que ela mandou (24 s, emendado no ponto de loop 0,65~19,35 com final natural), 0,11 sob a fala e sobe no fim. CIDADE FORTE CHURCH discreto embaixo em todas as imagens.
- Vídeo v3 FINAL (54,7 s): brindes do começo do IMG_7363 (canecas 0,6 s + caixas 3,4 s, 1,8 s cada) logo após a abertura; fala entra em 6,2 s. Departamentos 1,5 s cada (carrossel já foi postado). Nomes CENTRALIZADOS (antes deslocados pelo padding da sombra). Versículo final entra depois que a fala termina. Música: o instrumental tem VINHETA DO TIKTOK depois de ~20,1 s — usar só até 19,95 s com fade.
- Vídeo v4 (55,4 s): transição "zoom blur" (sai acelerando p/ dentro + desfoque leve + flash 10%, entra assentando; 0,2 s, 0,12 nos flashes). Baixista trocado pelo DIACONATO ORANDO (7363 51,2 s); "tínhamos uma palavra" = pastor na palavra (7363 56,1). Brindes 1,2 s cada. Departamentos viraram flashes de 0,9 s. Momentos novos sob a 2ª fala: irmãs orando abraçadas (7363 95,2), igreja adorando (98,4), banda se abraçando (89,6). Versículo final entra só depois da legenda acabar.
- Mapa útil do IMG_7363 (sem áudio): 0-3 canecas · 3-6 caixas · 6-9 chocolates/canecas · 10 baixista · 12-13 entrada · 14-17 arco de balões · 18-28 louvor (pastor de azul dançando) · 36-43 igreja adorando · 44-50 recepção · 51-55 diaconato orando · 56-58 pastor na palavra · 60-61 casal ministrando · 62-66 fila com caixas + telão Honra · 77-88 fala/abraço/cesta · 89-93 banda se abraçando · 95-96 irmãs orando abraçadas · 97-104 igreja de mãos levantadas.
- FINAL (Culto_Visao_final.mp4, 60,1 s, 35 MB): sem a banda se abraçando; + recepção na entrada (7363 48,5), arco de balões (14,0), fila dos líderes com caixas diante do telão (62,2, antes da arte final). Departamentos 1,2 s cada. Música em 4 partes (15,15–19,35 / 0,65–19,35 ×2 / 0,65–19,95) sem a vinheta do TikTok. Ela disse que fecha assim.
- CORREÇÃO do vídeo final (Culto_Visao_final2.mp4): na versão anterior a música começava em 15,15 s do instrumental e voltava ao início aos ~4 s (soava estranho). Agora: 0–19,35 / 0,65–19,35 ×2 / 0,65–6,0, fade no fim. Nunca passar de 19,95 s (vinheta TikTok).
- Capa 2027 com o casal (capa_2027_casal.py, 1080x1920): recorte com rembg birefnet-portrait (pip install rembg; modelo de 928 MB baixado do GitHub), casal em escala 1:1 sem filtro, cortado no quadril (a grade cobre as pernas dela). Título e selo extraídos do flyer bd2e1336 (luminância -> alfa). Modelo 1: título no alto, casal embaixo, selo + "Plantados em Deus" no rodapé. Modelo 2: casal no alto, título sobre o quadril, selo centralizado.

## Vídeo "Por que você é grato?" (31/12)
- gratidao_video.py (tudo em um: áudio + frames + ffmpeg). 5 depoimentos (IMG_7777 vida/salvação, 7781 família/casamento, 7785 provisões, 7779 pela vida do Pedro/colhendo frutos, 7772 crescimento da igreja), cortados nas pausas (sem a pergunta de quem filmava em 7779/7772). Abertura "Por que você é grato?", 1 Ts 5:18 ARA, cartão final. Legenda palavra a palavra, zoom blur entre depoimentos, aproximação lenta em cada plano, instrumental baixinho (0,10) sem a vinheta TikTok. 62 s.
- Transcrição em scratchpad grat/pal.json (faster-whisper medium).
- v2 do Gratidão: 1º depoimento (7777) começa em 1,60 s, sem o "posso falar?" (o whisper tinha grudado essa pergunta no "Eu"; tempos do "Eu sou" corrigidos no script). A frase inteira continua, até "vida eterna plena nele".
- Story "Já vamos começar" (ja_vamos_comecar.py): foto original sem filtro, véu escuro só embaixo, frase em Playfair, arte 2027 extraída do flyer, CIDADE FORTE CHURCH.
- Fundo azul em foto (fundo_azul.py): rembg birefnet-general (mantém as cadeiras em que a pessoa se apoia; o portrait corta), só o maior bloco do recorte, caixas extras apagam restos de gente do fundo. Fundo marinho + luz azul do alto + sombra no chão. Pessoa sem filtro. Ex.: homem orando ajoelhado (apagar 1490,1150,1648,1303 1648,1150,1688,1262 1688,1150,1716,1212).

## Culto da Virada 2027 (01/01)
- Vídeo dela já editado no CapCut (720x1280, 49 s, música "tempo de festa"). virada.py: tira a marca CapCut (crop 690:1226:15:54 -> 1080x1920), abertura "Culto da Virada · 2027" sobre quadro limpo de 48,5 s (cobre o "Momentos do Culto" gravado), CIDADE FORTE CHURCH, cartão final, loudnorm -14, crf 23 (efeitos de luz pesam). Capa 9:16 do quadro de 48,5 s com "31 de dezembro · 2026".
- Virada v2 (reclamou da qualidade): origem 720p muito comprimida. Vídeo: hqdn3d leve + unsharp, UMA compressão crf 19 (60 MB). Capa: Real-ESRGAN realesr-general-x4v3 (~/.models, via spandrel + torch do PyPI; download.pytorch.org é bloqueado) misturado 70/30 com o original. ~5,7 s/quadro na CPU -> inviável no vídeo inteiro. Solução real: ela reexportar do CapCut em 1080p e mandar pelo Drive.

## Cortes Pr. Pedro Henrique — Culto da Virada (01/01)
- 2 vídeos no Drive "Pr Pedro Henrique" (4K vertical, 2:15 e 4:24). pregacao.py: tira pausas >0,75 s, cada trecho vira um plano enquadrado no pastor (rastreio da camisa branca, track.json), alterna 2x (pixel nativo) / 2,6x, 1,6x na abertura (título acima da cabeça), 1,0x quando a câmera já estava fechada, 1,5x quando ele anda. Título-gancho 4 s, legenda palavra a palavra, CIDADE FORTE CHURCH, cartão final, só a voz (limpeza + loudnorm -14).
- 3 vídeos: 1) p1 0–135 "Um novo ano pede um novo posicionamento" (2:07); 2) p2 2,3–142 "Ano novo não significa uma vida nova" (2:15, 2 Co 5:17); 3) p2 142–264 "Leve Jesus para 2027" (1:47, Rm 6:4).
- p2: transcrever SEM vad (o VAD pulou a leitura de Romanos 6:4). Correções: Thalles, "2ª aos Coríntios 5:17", "no centro da sua história" (whisper: "cem/Céu"), "pra perto de novo" (incerto; whisper ouviu "pra pé").

## Culto da Virada 2027 — edição "top" (virada_edit.py)
- Material: pasta do Drive "Culto da virada " (IMG_83xx 4K + IMG_32xx/33xx 1080p + fotos HEIC).
- 82 s, sem som (ela coloca a música depois). Roteiro: abertura animada "Culto da Virada 2027" → CHEGADA → ADORAÇÃO
  (cortes no ritmo, zoom-punch, whip, RGB split) → ORAÇÃO → FAMÍLIAS (destaque, câmera lenta interpolada + fusões + light leak)
  → contagem 3-2-1 → "Feliz 2027" com brilhos dourados → João 15:8 → cartão final. CIDADE FORTE CHURCH em todos os quadros.
- Render crf 21 → recomprimido crf 23 = 39 MB. O script ainda tem sintetiza() (whoosh/impacto) caso queira efeitos sonoros.
- v3 (entregue): música "Bondade de Deus" enviada por ela (upload 228201d5-...mp4, vinheta TikTok após 59,3 s).
  BT = meia batida 0,44125 (68 bpm); trechos 7,39-40,925 | 12,685-58,20 | 29,96+ (fade). Feliz 2027 em 69,72 s = "Eu cantarei".
  2027 com textura dourada (textura_ouro.png). Sem legendas óbvias: só ADORAÇÃO e ORAÇÃO (ela não quer "CHEGADA"/"FAMÍLIAS").
  Chegada acelerada 2x. 83 s, 40 MB.
- v4 (entregue, "mais impactante/compartilhável"): kit de transições em transicao() — zoom, spin, slide (borrão de movimento),
  glitch, flash (sobre-exposição), leak (luz dourada), burn (queimado de filme), iris. Pulso de zoom em cada batida (partes animadas).
  Intro com cortes rápidos por batida atrás do título. Versículos palavra por palavra: Sl 16:11 (adoração), Js 24:15 (famílias).
  Tela dividida em 3 (8396/8398/8386). Faixas de cinema na oração+famílias. Onda de choque + tremor no Feliz 2027.
  CTA no cartão final: "Envie para quem entrou 2027 com você." 83 s, crf 24 = 38,6 MB.
- FINAL entregue (v6): 5 telas divididas (chegada, oração, 3 nas famílias), cada faixa troca de família no meio (~30 momentos
  novos). Faixas posicionadas por rostos (OpenCV Haar, opencv-python-headless<5) + ajuste manual. 83 s, 38 MB.
  Ela aceitou a faixa 8393 como está (y0 220).
- Capa do vídeo: capa_virada.py com IMG_8409 (ela não gostou da IMG_3326). Título dentro do recorte 3:4 do grid.
- Capa final pedida com a foto da igreja cheia (upload IMG_8340): capa_virada.py FOTO SAIDA 0 baixo (ela pediu o título embaixo, sobre o piso).
- Capa final: foto da família (upload FullSizeRender) com fundo desfocado (rembg birefnet-portrait + desfoque normalizado R=22; rapaz de boné atrás apagado da máscara à mão). Modo baixo.

## Confraternização Ano Novo 2027 (Drive: "Confraternização Ano Novo", 2 levas de vídeos)
- Nome escolhido: "Família Cidade Forte" + subtítulo "Como é bom estarmos juntos"; fim com Salmos 133:1 (ARA) + "Marque quem estava com você".
- scripts/confra_edit.py A|B PASTA TRILHA SAIDA — A = polaroid (clique congela -> polaroid com palavra à mão em Caveat; mural no fim),
- Ela escolheu a versão A (polaroid). Ordem cronológica (balões+título, chegada, entrada, comida, salão, brincadeiras no fim). Polaroids com versículos ARA: Feliz 2027! | Is 43:19 | Sl 65:11 | Nm 6:24 | Sl 118:24 | 3Jo 1:2 | 2Co 5:17.
- v3: trilha 128 bpm mais animada (trilha_festa.py SAIDA DUR 128), transições com sobreposição (zoom-blur, slide vertical, spin, light leak), leilão sem o nome da pessoa (voz 6,15-10,7 s: termina em "vendido!"). Regra: não usar falas com nome de pessoa.
- v4: música dela "Deus forte" (TikTok; vinheta a partir de 45,0 s — nunca usar). 124 bpm, batida 0,4839 s, tempo forte em 0,494. Montagem: 0,494-44,98 + volta 16 compassos para 14,04. Rodar com BPM=124.
- Capa: scripts/capa_confra.py PASTA SAIDA.jpg (3 polaroids 8579/8555/8577 no mural, título embaixo dentro do grid). Legenda entregue (Sl 133:1).
- Capa 2 (escolhida): scripts/capa_confra2.py — só "Família · CIDADE FORTE" + assinatura; fotos dela (IMG_8526 meninas, IMG_8429 família, IMG_8514 senhora; 1450x2576) em polaroids sem escrita; família atrás no alto, as outras duas na frente. Recorte x0,y0,w em px da foto ORIGINAL.
  B = recap (cortes a 120 bpm, punch/whip/flash). Falas originais: "Abre! Abre!" (8560), "Aeee" (8569), leilão "350, dou-lhe uma... vendido" (8588), "abriu abriu" (8555).
- scripts/trilha_festa.py: trilha provisória sintetizada 120 bpm (trocar quando ela mandar a música).
- fontes_extra/Caveat.ttf (Google Fonts, OFL).
- Capas dos 3 cortes (Culto da Virada) no modelo 2 (capa_modelo2.py; novo: env CIMA_SZ p/ linha de cima menor, MAXW 560):
  1) p1 8 s "UM NOVO ANO PEDE UM / novo / posicionamento" (1.5 0.29 0.42); 2) p2 213,5 s "ANO NOVO NÃO SIGNIFICA / uma vida / nova" (MAXW 500 CIMA_SZ 30; 1.35 0.37 0.40);
  3) p2 215 s "LEVE / Jesus / para 2027" (CIMA_SZ 36; 1.55 0.385 0.39). Nome PR. PEDRO HENRIQUE.
- v2 dos 3 cortes: tirado "CULTO DA VIRADA" da linha acima do título (agora só "PR. PEDRO HENRIQUE"). Mesmos comandos, saída em scratchpad pedro/v2/.
