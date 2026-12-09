# Luta Pixel

Jogo de luta 2D no estilo Street Fighter, em HTML, CSS e JavaScript puro, desenhado em `<canvas>`.
Não precisa instalar nada nem rodar servidor: abra o `index.html` no navegador (duplo clique).

Tela: só deitada, nas proporções **16:9, 16:10 e 4:3** (e o que ficar entre elas). Janela mais larga
que 16:9 ganha barras pretas nas laterais; mais estreita que 4:3, barras em cima e embaixo. Com o
celular em pé aparece o aviso para girar o aparelho (e a luta pausa). A luta em si é sempre 16:9:
em 16:10 e 4:3 ela fica com faixas em cima e embaixo, e os menus ocupam a área toda.
Animações e transições ficam ligadas mesmo com o "menos movimento" do sistema; para reduzir, use
**Configurações → ANIMAÇÕES**.

**Elenco**: o jogo está no estilo de pixel art novo (lutadores maiores e mais detalhados) e por
enquanto tem só dois lutadores: o **Madara** e a **Sombra** (lutadora de teste). Os 13 lutadores
antigos foram guardados, sem nada apagado, em `dev/arquivo/lutadores/` (veja o LEIA-ME de lá).

## Modos

No menu principal (KUROZ), **LUTAR** abre um submenu com Arcade, Versus CPU e Versus 2P;
**TORNEIO** tem o Arcade (o Equipes 3x3 fica escondido enquanto o jogo tem só 2 lutadores), **TREINO** tem Treino e Fase livre, e os outros itens abrem o
modo de mesmo nome. A escolha de lutador e mapa vem depois do modo. Tema da interface (5 cores) e
cenário animado de fundo ficam em **Configurações**.

Os três modos do LUTAR usam a **seleção de personagem** nova (retratos grandes nas laterais, lutadores
animados, grade no centro, CENÁRIO e dificuldade embaixo, com o mapa escolhido no fundo). Ela vai por
etapas, um cursor de cada vez: no Versus CPU, P1 → CPU → CENÁRIO → dificuldade; no Versus 2P, P1 → P2 →
CENÁRIO, cada jogador com as próprias teclas (P1: `W A S D`, `F` confirma, `G` volta; P2: setas, `K`
confirma, `L` volta) ou o próprio controle; no Arcade, só o seu lutador e a dificuldade. `Esc` desfaz
a última confirmação. Os outros modos ainda usam a tela de seleção anterior.

- **Arcade**: 4 lutas contra a CPU, cada uma melhor de 3 rounds de 60 s: três lutas contra os
  outros lutadores (com o elenco de agora, o mesmo adversário se repete, cada vez num mapa
  diferente) e, no fim, **a Sombra do Arcade**, uma cópia sombria do seu lutador, no Telhado da
  Cidade à noite, com a CPU um nível mais difícil.
- **Versus CPU**: uma luta contra a CPU escolhendo o seu lutador, o adversário, o mapa e a dificuldade.
- **Versus 2P**: dois jogadores no mesmo teclado (ou com controles), escolhendo lutadores e mapa.
- **Sobrevivência**: lutas seguidas de 1 round contra adversários cada vez mais fortes; a vida
  só volta 30% entre as lutas. A cada 5 lutas aparece a sua Sombra. O recorde fica salvo no navegador.
- **Equipes 3x3** (escondido no menu por enquanto; o código continua e, com menos de 3
  lutadores, a equipe repete lutadores): clique em até 3 lutadores para montar a sua equipe (no teclado,
  `Enter` ou `J` em cima da carta marca e desmarca; faltando, o resto é sorteado) contra 3 da
  CPU. Cada luta vale 1 round: quem vence fica na arena com a vida que sobrou (recupera 20) e o
  próximo da equipe que perdeu entra. Os rostinhos embaixo da barra de super mostram quem está
  lutando, quem vem depois e quem já caiu. Ganha quem derrubar os 3.
- **Caos** (novo): luta contra a CPU em que **uma regra maluca muda a cada 12 segundos** (o nome
  e a barrinha do tempo ficam embaixo do relógio): lua (gravidade baixa), turbo, câmera lenta,
  super à vontade, dano em dobro, vampiro (quem bate recupera metade do dano), chuva de
  meteoros (saia de baixo das sombras), chão de gelo e tudo ao contrário (esquerda vira direita
  para os dois). A contagem para na pose do super, no embate de domínios e no tempo parado.
- **Desafios**: missões com cada lutador contra um boneco parado. O Madara e a Sombra têm as 4
  básicas: combo (soco, soco, chute), rasteira, chute aéreo e agarrão; lutadores com especial,
  super e domínio ganham as missões desses golpes. O painel no alto mostra a missão e as teclas;
  o progresso fica salvo no navegador e o menu mostra quantas você já fez.
- **Treino**: arena com vida infinita, barra de super sempre cheia (dá para testar o domínio
  quantas vezes quiser), dano do último combo na tela e **zonas de ataque visíveis** (tecla `N`
  ou menu de pausa). O boneco pode ficar parado, agachado, defender tudo, pular sem parar ou
  lutar de verdade (lutando, ele responde ao seu domínio com o dele: treine o embate).
- **Fase livre**: a fase de plataforma original, com caixas para quebrar e bonecos (o garoto de
  óculos) que fogem e caem com socos. `Q` troca de personagem.

## Controles

| Ação | Teclado | Toque | Controle |
|------|---------|-------|----------|
| Andar | `A` `D` ou `←` `→` | direcional (metade esquerda) | direcional / analógico |
| Defender | segure **para trás** (em pé ou agachado) | direcional para trás | para trás |
| Agachar | `S` ou `↓` | direcional para baixo | para baixo |
| Pular | `W`, `↑` ou `Espaço` | direcional para cima ou PULO | cima ou Y |
| Soco | `J` ou `X` (aperte de novo: soco, soco, **chute**) | SOCO | A ou X |
| **Rasteira** (golpe baixo) | `↓` + soco (também fecha o combo: soco, soco, `↓` + soco) | baixo + SOCO | baixo + A |
| Especial (quem tiver) | `K` ou `C` | ESP | B |
| Especial pelo comando | `↓` `↘` `→` + soco | gire o direcional + SOCO | idem |
| **Super** (meia barra) | `L` ou `V` | SUPER (acende com meia barra) | RB ou RT |
| **Expansão de Domínio** (barra toda) | `I` ou `B` | DOMÍNIO (acende com a barra cheia) | LB ou LT |
| **Agarrão** | `→` + soco colado no adversário (`←` + soco joga para trás) | direcional + SOCO | idem |
| Escapar do agarrão | soco logo que for agarrado | SOCO | A |
| Sair do gelo / embate de domínios | aperte soco sem parar | SOCO | A |
| Dash | dois toques rápidos para frente ou para trás (soco ou especial no meio do dash saem com o embalo) | dois toques no direcional | idem |
| Pausa | `Esc` ou `P` | botão ❚❚ | Start |
| Som / dicas / zonas de ataque (treino) | `M` / `H` / `N` | menu de pausa | — |

**Versus no teclado**: Jogador 1 usa `W A S D`, `F` soco, `G` especial, `H` super, `T` domínio.
Jogador 2 usa as setas, `K` soco, `L` especial, `Ç` super, `O` domínio (ou `1 2 3 0` do teclado numérico).
Com controles conectados, o primeiro é do Jogador 1 e o segundo do Jogador 2.

Nos menus: setas escolhem; `Enter`, `Espaço` ou `J` confirmam; `Esc` volta (no controle, `B`). Tudo também funciona com mouse e toque.

**Controles de toque** (celular e tablet, só na luta): pixel art no estilo KUROZ, gerada por
`dev/art/kuroz_toque/build_toque.py` em `assets/kuroz/toque/`.
- Os botões são gemas octogonais numa moldura de ferro com rebites e o losango vermelho em cima, com
  ícone e nome: SOCO (punho), PULO (seta dupla) e o especial com o ícone do lutador (a cuia no Gole
  Revigorante).
- SUPER e DOMÍNIO aparecem só para quem tem esses golpes e piscam quando a barra enche.
- O direcional é uma base de ferro com setas e losangos e uma bolinha de gema vermelha.
- Cada botão tem o desenho apertado (afunda 1 px, com o aro aceso). A escala é sempre inteira (2× no
  celular, 3× no tablet), para nada borrar.
O jogo pausa sozinho se você trocar de aba ou de janela no meio da luta.

## Regras da luta

- **Vida 100**. A barra fica amarela; o dano recente aparece em vermelho e some logo depois.
- **Defesa**: segurando para trás você não leva dano, só um empurrão. Especiais e supers
  defendidos tiram um pouquinho, mas nunca nocauteiam. Agachado defende golpes no chão, mas
  **golpes aéreos só se defendem em pé** e a **rasteira só se defende agachado** (o jogo de
  "alto e baixo": pulo com chute em quem agacha, rasteira em quem defende em pé).
- **Guarda de perto**: segurando para trás com um golpe, projétil ou super vindo na sua
  direção, o lutador para e já fica em guarda em vez de andar para trás.
- **Contra-golpe**: acertar o adversário no começo do golpe dele (antes do soco dele chegar)
  tira 25% a mais, deixa ele mais tempo sem reação e aparece **CONTRA!** na tela.
- **Botões com memória curta**: um aperto vale por alguns centésimos de segundo; apertando o
  próximo golpe um pouco antes do anterior terminar, ele sai assim que der (combos e especiais
  saem mais fácil), mas um aperto velho não sai do nada depois.
- **Chão que quica**: quem cai forte depois de um chute ou golpe que derruba quica uma vez no chão.
- **Combo rende menos a cada golpe**: do 3º golpe seguido em diante cada acerto tira um pouco
  menos (até a metade), para ninguém morrer num combo só. Supers e acertos garantidos não diminuem.
- **Agarrão**: não dá para defender — é a resposta para quem só fica na defesa. Apertar soco
  logo depois de ser agarrado escapa.
- **Barra de super com 2 níveis**: enche ao bater, apanhar e defender e passa de um round
  para o outro. **Meia barra** (dourada) solta o super: a tela escurece, aparece o nome do golpe
  e o relógio para por um instante. **Barra cheia** (na cor do lutador, escrito DOMÍNIO!) solta
  a Expansão de Domínio. Gastar no super ou guardar para o domínio é a sua escolha.
- **Combos**: golpes que acertam deixam o adversário sem reação por um instante; o próximo
  golpe da sequência emenda. Um golpe do combo que acertou pode ser cancelado no especial ou no super.
- **Tontura**: cada golpe recebido enche a barrinha azul embaixo da vida. Cheia, o lutador
  fica tonto, com estrelas na cabeça, por 2 s.
- **Derrubada**: golpes de finalização, agarrões e qualquer golpe no ar derrubam. Caído e
  levantando, o lutador não pode ser atingido.
- **Canto**: preso na borda, quem apanha não recua; quem bate é empurrado para trás.
- **Um projétil por vez** (fora do domínio). Dois projéteis que se encontram se anulam.
- **Poderes próprios** (gelo, fogo, cópia, câmera lenta, fios, bombas, peças de xadrez...): eram
  dos lutadores arquivados; o código continua no jogo, sem uso por enquanto, e a descrição de cada
  um está em `dev/arquivo/lutadores/README-elenco-antigo.md`.
- **Fim do round**: K.O. (câmera lenta) ou fim do tempo; no tempo vence quem tiver mais vida.

### Lutadores

| | Combo | No ar | Outros golpes |
|-|-------|-------|---------------|
| **Madara** | jab → direto → chute | chute aéreo | rasteira agachado (`↓` + soco) e agarrão (`→` + soco colado) |
| **Sombra** (teste) | igual ao Madara | chute aéreo | igual ao Madara |

Os dois têm o mesmo tamanho (o padrão do pixel art novo: corpo de 40 px de altura). Ainda não têm
super nem domínio (`L` e `I` não fazem nada com eles).

**Gole Revigorante** (especial, `K` ou `↓` `↘` `→` + soco): ele tira a cuia da cintura e toma chimarrão
pela bomba. Durante os goles, uma aura verde em pixel art envolve o corpo (contorno pulsando e
quadradinhos de luz subindo; na Sombra ela é roxa) e a vida sobe aos poucos até **+5%**. O nome aparece
na faixa de anúncio. O golpe é arriscado de propósito:
- ele fica parado e pode ser interrompido; se apanhar no meio, fica só o que já curou;
- não sai de dentro do combo;
- tem recarga de 8 s (`config.chimarrao`).

A CPU toma o gole quando está com distância e perdeu vida. Nos Desafios, a missão do especial
entra no lugar da de cancelar o combo.

**Chicote Escaldante** (2º especial, `↓` + `K` ou `↓` `↙` `←` + soco): ele põe a boca na bomba, puxa a
água fervente do chimarrão e bate com ela como um chicote grosso. A água continua presa na bomba: não é
um tiro. O chicote tem sempre o mesmo comprimento; só cresce nos dois primeiros quadros, enquanto sai da
bomba. A animação (0,89 s, 0,46 s até o estalo) segue um chicote de verdade:
- a água sai da bomba e vai para trás com a cabeça, depois sobe por trás dela;
- a cabeça vem para a frente e forma uma laçada perto da bomba;
- a laçada rola até a ponta em quatro quadros curtos;
- quando a laçada chega na ponta, o chicote fica esticado e estala, com leque de respingos, clarão e
  vapor, e a tela treme se acertar;
- uma onda volta pelo chicote, e a água se solta em contas que caem enquanto o vapor sobe.

Regras do golpe:
- acerta a média distância (até ~87 px da frente do corpo); a ponta bate mais forte (13 contra 9);
- **quebra a defesa** (em pé ou agachada): quem defendia fica aberto 0,7 s e leva metade do dano
  (`config.fight.guardBreak`), com o aviso "DEFESA QUEBRADA!";
- sai de dentro do combo (jab → `↓` `K`) e tem recarga de 2,5 s (`config.chicote`).

A água é desenhada em pixel art pelo `dev/art/chicote/efeito.py` (13 quadros: verde-mate no Madara, roxa
na Sombra). Cada quadro é descrito pelo ângulo da água ao longo do comprimento, por isso o comprimento não
muda. O vapor e as gotas continuam de um quadro para o outro. Os quadros ficam em `assets/fx/chicote.png`
e `chicote_sombra.png`; a posição de cada um em relação à célula do lutador está em `js/fx-chicote.js`
(gerado). A animação do lutador usa a mesma linha do tempo do efeito, então pose e água andam juntas. A CPU
usa o chicote quando o adversário está no alcance da ponta, e mais ainda contra quem fica só defendendo.

As animações têm quadros de transição: a defesa mostra o impacto (em pé e agachado), agachar e
levantar têm quadros próprios, o pulo tem impulso, topo e pouso, e o agarrão avança antes de segurar.
A **Sombra** é o Madara sombrio, só para teste: a mesma folha de animações recolorida em roxos
escuros com contorno violeta, e o retrato gigante da seleção com os olhos acesos. Cada um tem
frases de vitória, e a pausa mostra a lista de golpes do seu lutador.

### Expansão de Domínio

Inspirada em Jujutsu Kaisen. Com a barra toda cheia, aperte `I` (ou `B`, ou o botão DOMÍNIO):
o lutador faz o sinal de mão, a tela escurece, a faixa anuncia **EXPANSÃO DE DOMÍNIO** e um
cenário ligado ao poder dele se abre a partir do próprio corpo e engole a arena por **10 segundos**
(o tempo aparece numa faixa embaixo do relógio). A música também muda.

Dentro do domínio, quem expandiu:

- bate **25% mais forte**, anda mais rápido e deixa o adversário mais lento;
- tem os especiais turbinados e cada golpe que acerta puxa um **eco** do cenário (um segundo golpe);
- ganha o **acerto garantido**: de tempos em tempos uma mira fecha em volta do adversário e o
  cenário ataca sozinho — **não dá para defender**, só esperar ou tentar não estar de pé;
- não enche a barra enquanto o domínio durar.

Nenhum dos lutadores de agora tem domínio ainda. Os 13 domínios dos lutadores arquivados
(cenários em `assets/domains/` e regras em `js/domains.js`) continuam no jogo, descritos em
`dev/arquivo/lutadores/README-elenco-antigo.md`.

**Embate de domínios**: se o adversário também estiver com a barra cheia, ele pode expandir o
domínio dele por cima do seu. Tudo para, a tela se divide entre os dois cenários e começa um
cabo de guerra: **quem apertar soco mais rápido** empurra a divisa. Quem vencer fica com o
domínio (10 segundos de novo) e o outro fica atordoado; empate quebra os dois. A CPU sabe
expandir, guardar barra para isso e responder com o próprio domínio.

### Mapas

- **Campo Aberto** (o cenário original), também ao entardecer e à noite.
- **Telhado da Cidade**: prédios com janelas acesas, lua e letreiro neon, em duas camadas
  que se movem em velocidades diferentes com a câmera (paralaxe).
- **Dojo**: painéis de papel, pergaminho com um círculo de tinta, pilares e lanternas, também em paralaxe.
- **Bambuzal ao Luar**: bambuzal à noite com névoa, lua cheia, portal vermelho,
  lanternas de pedra acesas e caminho de pedra com musgo.
- **Ruínas do Deserto**: pôr do sol enorme, dunas, pirâmide, obelisco e
  muros de arenito com relevos (sol, olho e ampulheta), chão de areia.
- **Observatório**: topo de montanha à noite com a Via Láctea, picos nevados,
  a cúpula aberta com o telescópio, antena parabólica, pinheiros e piso de metal.

A Cidade, o Dojo, o Deserto e o Observatório têm música chiptune própria (o Bambuzal usa a do
Dojo), e a luta contra a Sombra tem um tema mais sombrio.

### A CPU

`js/ai.js`. Ela usa exatamente os mesmos comandos que você (é um "controle" que aperta
botões), então segue as mesmas regras. Escolhe planos (chegar perto, pressionar, defender,
recuar, pular para atacar, agarrar quem só defende) e reage a projéteis, pulos (antiaéreo),
golpes que erraram, agarrões (às vezes escapa) e aos próprios acertos (continua o combo,
cancela no especial ou no super). Usa a rasteira em quem defende em pé, agacha para defender
rasteiras (nem sempre a tempo) e corre para estilhaçar quem ficou congelado. O código também
sabe usar os especiais dos lutadores arquivados (veja `dev/arquivo/lutadores/README-elenco-antigo.md`). Guarda barra para a Expansão de Domínio em boa
parte dos rounds, quebra o gelo apertando botões e disputa o embate de domínios. A dificuldade
muda defesa, agressividade, reação, combos e a velocidade com que ela aperta no embate.

## Estrutura

```
index.html              palco 16:9, HUD, telas (menu, VS, resultado, pausa) e controles de toque
css/style.css           pixels nítidos, HUD, menus e controles de toque (tudo escala com o palco)
js/config.js            tela, física, luta (vida, tempo, super, agarrão, gelo), domínio, CPU, teclas
js/events.js            mensageiro de acontecimentos (som, HUD e luta escutam)
js/audio.js             efeitos 8-bit e 7 músicas chiptune sintetizados (uma só do domínio)
js/assets.js            lista de imagens
js/sprites.js           quadros, animações e áreas de golpe de cada sprite sheet
js/characters.js        lutadores: animações, golpes, especial, super, retrato e frases
js/tiles.js             tipos de tile (grama, telhado, assoalho, caixas, decoração) e legenda do mapa
js/levels/level1.js     fase de plataforma (fase livre)
js/levels/arena.js      arenas, climas e mapas de luta (com camadas de paralaxe)
js/input.js             teclado e toque viram "ações" (uma instância por jogador no versus)
js/pads.js              controles de videogame (Gamepad API)
js/animation.js         SpriteSheet, Animator e a versão "Sombra" das folhas
js/tilemap.js           mapa, variação dos tiles, colisão, blocos quebráveis e cache de desenho
js/camera.js            câmera da fase livre (segue) e da luta (entre os dois lutadores)
js/renderer.js          canvas em escala inteira, fundo em camada separada e interpolação da câmera
js/effects.js           lascas, faíscas, tremida e hit-stop
js/entities/entity.js   corpo com física, colisão e interpolação de posição
js/entities/fighter.js  o lutador: movimento, combos, especiais, super, domínio, agarrão, defesa,
                        reações, gelo, queimadura, mergulho e teleporte
js/entities/npc.js      boneco da fase livre: passeia, se assusta, foge e cai com socos
js/entities/projectile.js  bola de energia, livro e livros do super
js/supers.js            os supers de cada lutador e o raio do Encapuzado
js/entities/strike.js   golpes que caem num ponto: pico de gelo, raios, ecos e acertos garantidos;
                        rastro do teleporte e a onda da Nevasca
js/entities/forge.js    golpes do Soldador: chama do maçarico, portão de ferro (barreira) e a jaula
js/entities/powers.js   poderes dos lutadores novos: kunai, corvos da Revoada, bolha do tempo,
                        rastro do Rebobinar, tempo parado, buraco negro, estrela e Supernova,
                        e os golpes dos domínios novos (corvo, ponteiro, meteoro)
js/entities/powers2.js  Marionete e Pavio: fio, Puxão, Espetáculo, bomba, explosão, bomba-relógio,
                        Barril de Pólvora e os golpes dos domínios deles (cruz, fio, mina, estouro)
js/entities/forest.js   Ademoir: Raiz de Corte (duas curvas), lascas da armadura, Fúria do Carvalho
                        e os golpes da Nova Floresta (raiz gigante e espinho)
js/entities/chess.js    Dama: peças de xadrez desenhadas pixel a pixel, Peão em Marcha (captura e
                        promoção), a casa do Salto do Cavalo, a torre do Roque, XEQUE-MATE e os
                        golpes do Tabuleiro Infinito (peça gigante e peãozinho)
js/domains.js           Expansão de Domínio: cenários, bônus, ecos, acerto garantido e embate
js/modes.js             regras dos modos Equipes 3x3, Caos e Desafios
js/ai.js                CPU e boneco do treino
js/scene.js             fase, entidades, câmera, paralaxe, pose do super, zonas de ataque, golpes,
                        câmera lenta de cada entidade e o tempo parado
js/fight.js             rounds, relógio, K.O., tempo, câmera lenta, vitórias, treino
js/hud.js               vida, tontura, barra de 2 níveis, retratos, vitórias, relógio, combos,
                        faixa do super/domínio, tempo do domínio, barra do embate, rostinhos da
                        equipe e a regra do Caos
js/touch.js             direcional analógico e botões de toque (pixel art, escala inteira, botões conforme
                        o lutador, com vibração)
js/ui.js                avisos, dicas, selo e combo da fase livre, info do treino, aviso de foco
js/menu.js              seleção de lutador e mapa, tela VS e painéis (resultado, pausa)
js/kuroz.js             menu principal KUROZ, submenu LUTAR (com a transição), configurações e o
                        fundo animado em camadas; js/kuroz-cenarios.js é gerado pelo build_kuroz.py
js/charsel.js           seleção de personagem do LUTAR (etapas, retratos, stage no fundo) e a cortina
                        de faixas/blocos entre telas; js/kuroz-selecao.js é gerado pelo build_selecao.py
js/app.js               telas, modos, recordes e laço principal
js/main.js              carrega as imagens e inicia
assets/sprites/         madara.png (Madara), sombra.png (Sombra, gerada pelo dev/art/madara/build.py),
                        npc.png e npc_r125.png (bonecos da Fase livre); as folhas dos lutadores
                        antigos estão em dev/arquivo/lutadores/sprites/
assets/retratos/        retratos gigantes da seleção (madara.png e sombra.png)
assets/tiles/           grama, terra, telhado, tijolos, assoalho, vigas, pedra, areia, metal,
                        caixas e decoração (16×16)
assets/backgrounds/     sky.png (original), city, dojo, bamboo, desert e observ (_far e _mid)
assets/domains/         os 14 cenários de domínio, em 3 camadas cada (fundo, meio e chão; a Nova
                        Floresta tem três camadas do meio, uma para cada estágio da floresta)
```

## Fluidez

- A física roda em passos fixos de 1/120 s e a tela mistura o passo anterior com o atual
  (interpolação): o movimento fica liso em monitores de 60, 75, 120 ou 144 Hz.
- O céu fica num canvas separado; o terreno parado é pintado uma vez numa imagem e copiado
  a cada quadro. O HUD só mexe no HTML quando algum número muda.
- O dash vira golpe ou especial direto, sem parar.
- Os golpes não deixam rastro colorido nem o dash deixa "fantasmas": o que aparece na tela é o
  próprio golpe (faíscas e tremida só no acerto).

## Como estender

**Novo lutador**: monte o sprite sheet, registre em `js/assets.js`, descreva as animações em
`js/sprites.js` (parado, andar, pulo, guarda, defesa, agachado, apanhar, voar, caído, levantar,
tonto, vitória, golpes, `grab` e `superPose`) e crie a entrada em `js/characters.js`
(`combo`, `airAttack`, `special`, `super`, `portrait`, `quotes`), acrescentando a chave em
`Game.characterOrder`. O Madara é o modelo do estilo novo (folha, retrato e definição gerados por
`dev/art/madara/build.py`) e a Sombra mostra como fazer um lutador a partir de outra folha. Os
lutadores arquivados em `dev/arquivo/lutadores/` são exemplos de golpes próprios (`dive`, `release`,
`teleport`, `special2`).
Para ele ter domínio, crie a entrada em `Game.DOMAINS` (`js/domains.js`) com as três imagens.

**Novo golpe**: animação em `js/sprites.js` com `hit` (`frame`, área `x/y/w/h` relativa aos pés,
`damage`, `knockback`, `heavy`, `launch`, `special`, `sweep` + `lastFrame`) e `lunge`.

**Novo super**: um roteiro em `Game.Supers` (`js/supers.js`) e o nome dele em `super` do lutador.

**Novo mapa**: um mapa em `js/levels/arena.js` (`Game.levels`), uma entrada em `Game.stages`
com as camadas (`layers`: imagem, `factor` de paralaxe) e a cor de fundo, e a chave em
`Game.stageOrder`. Tiles novos vão em `js/tiles.js`.

**Ajuste fino**: vida, tempo, barra (níveis e quanto enche), agarrão, gelo, tontura, pulo e dash
em `config.fight`; duração, bônus e acerto garantido do domínio em `config.domain`; pico de gelo,
teleporte e raio em `config.iceSpike`, `config.teleport` e `config.bolt`; a Raiz de Corte, a
Armadura de Carvalho (tempo, resistência, defesa e força da forma) e a Fúria do Carvalho em
`config.root`, `config.armor` e `config.oak`; a CPU por dificuldade em
`config.cpu`; teclas em `config.keys` e `config.keysVersus`.

## Sobre as imagens

- **Garoto**: saiu do jogo; a arte dele está guardada em `dev/arquivo/garoto/`.
- **Madara** (`madara.png`, `assets/retratos/madara.png`): o primeiro lutador do estilo novo, com a cuia
  de chimarrão na cintura. Na vitória e na entrada ele toma um gole; a entrada usa os quadros novos, com
  o gole pela bomba, iguais aos do Gole Revigorante. São 126 quadros em 23 tiras de animação,
  gerados no ChatGPT (`dev/art/madara/src_v2/`, guardados sem mexer) e montados pelo
  `dev/art/madara/build_v2.py`. O script recorta os quadros por componente, porque as folhas não
  seguem a grade, e iguala a escala (a folha da vitória veio maior). Os retoques são feitos por regra,
  sem redesenhar:
  - mesmo tom de roupa e pele em todas as folhas;
  - cabelo preto (preto, carvão e reflexos cinza), também no retrato grande. A máscara do cabelo
    parte do tom roxo do cabelo original e inclui as mechas marrom-avermelhadas ligadas a ele e os
    reflexos laranja cercados de cabelo. O colete, de tom mais amarelado, fica de fora; na folha 01, em
    que cabelo e colete têm a mesma cor, o cabelo para na linha do ombro;
  - acabamento do cabelo na folha final (`polish_hair`): o contorno avermelhado em volta do cabelo e das
    pontas vira o tom mais escuro do cabelo, as mechas marrons que sobravam (franja sobre o rosto, atrás
    do pescoço) e os pontinhos laranja viram cabelo, e os dois tons claros têm um pouco mais de contraste;
  - bombilha prata e sem sobras do fundo magenta;
  - riscos de efeito removidos;
  - uma paleta única de 40 cores.

  As tiras corrigidas ficam em `dev/art/madara/corrigidos/` e são a fonte dos quadros aprovados: o build
  usa essas tiras pixel a pixel e só processa os quadros novos, como o Gole Revigorante (folha 08) e as
  poses do Chicote Escaldante (folha 09; nelas as mechas que voam para trás têm o mesmo marrom do colete,
  então o cabelo é achado também pela posição, numa caixa atrás da cabeça: `HAIR_EXTRA`),
  encaixados na paleta travada (`paleta_v2.json`). Para refazer uma animação, apague a tira dela. A versão antiga (sem a cuia) continua em
  `dev/art/madara/src` com o `build.py`.
- **Sombra** (`sombra.png`, `assets/retratos/sombra.png`): a folha do Madara recolorida pelo
  `dev/art/madara/build.py` — cada tom vira um degrau de uma rampa de roxos escuros e a borda
  ganha um contorno violeta. No retrato gigante os olhos acendem; no sprite não, porque o brilho
  piscava de um quadro para outro.
- **Lutadores antigos**: as notas sobre as imagens de cada um estão em
  `dev/arquivo/lutadores/README-elenco-antigo.md`, junto com as folhas.
- **Sombra do Arcade** (o chefe): o jogo escurece a folha do lutador e desenha um contorno roxo, na hora (no domínio
  da Sombra, o cenário inteiro afunda em roxo).
- **Domínios** (dos lutadores arquivados): os 13 cenários foram desenhados por código em pixel art, em três camadas com
  paralaxe; neve, aurora, chuva, relâmpagos, brasas, páginas, confete, holofotes, faíscas,
  clarões de solda, pétalas, poeira e explosões ao longe são animados pelo jogo.
- **Mapas novos** (Cidade, Dojo, Bambuzal, Deserto e Observatório) e os tiles de telhado,
  tijolo, assoalho, pedra, areia, metal e decoração foram
  desenhados pixel a pixel por código, no mesmo estilo e tamanho de pixel dos personagens.
- **Fundo do Campo**: a imagem original, parada, recortada para 16:9 sem distorcer. Ao
  entardecer e à noite o jogo só muda a cor por cima (e acende estrelas).
