# Reconstrução do Luta Pixel — frentes de trabalho e contratos

Seis frentes trabalham em paralelo, cada uma na sua cópia (git worktree) e no seu ramo. A
integração junta os ramos em `main`. Este arquivo é o combinado entre elas: **leia antes de começar**.

## Regras que valem para todos

- O jogo é HTML + CSS + JavaScript + Canvas, **sem dependências e sem internet**: precisa abrir com
  dois cliques no `index.html` (file://). Portanto:
  - nada de `fetch`/XHR de arquivos locais, nada de módulos ES (`type="module"`), nada de CDN;
  - nada de `getImageData` em imagens carregadas (o canvas fica "contaminado" no file:// e dá erro):
    dados derivados das imagens (caixas de corpo etc.) são gerados por script em `dev/` e salvos em `.js`;
  - fontes, imagens e sons ficam dentro do projeto (fontes com licença livre, com o arquivo da licença).
- Scripts clássicos com o namespace global `Game` (`window.Game = window.Game || {}`), carregados em
  ordem pelo `index.html`. Arquivo novo → adicionar a tag `<script>` na ordem certa.
- Todo texto que o jogador vê é em **português do Brasil**.
- Decisões de design já tomadas pelo dono do jogo (não mudar):
  - os chutes ficam no botão de ataque (J) como parte dos combos;
  - **sem rastro de cor nos golpes** (faíscas de impacto no ponto do acerto são permitidas; rastros não);
  - nenhum botão decorativo: tudo que aparece na tela funciona;
  - não remover lutadores, modos, arenas nem domínios.
- Não substituir arte boa por arte pior; não mudar caminho de arquivo sem atualizar as referências.
- Nada está pronto sem teste de verdade no navegador (Playwright + Chrome, ver `dev/tools`).

## Ambiente de cada frente

| frente | pasta (worktree) | ramo | porta |
|---|---|---|---|
| combate e arquitetura | `/home/claude/wt/combate` | `feat/combate` | 8771 |
| inteligência artificial | `/home/claude/wt/ia` | `feat/ia` | 8772 |
| áudio | `/home/claude/wt/audio` | `feat/audio` | 8773 |
| interface | `/home/claude/wt/interface` | `feat/interface` | 8774 |
| cenários e efeitos | `/home/claude/wt/cenarios` | `feat/cenarios` | 8775 |
| sprites e animações | `/home/claude/wt/sprites` | `feat/sprites` | 8776 |

Servidor da sua cópia: `cd <pasta> && python3 -m http.server <porta> --bind 127.0.0.1` (em segundo plano).
Testes: `cd <pasta>/dev/tools && LUTA_URL=http://127.0.0.1:<porta>/index.html LUTA_ROOT=<pasta>
LUTA_SHOTS=/home/claude/work/review/<frente> LUTA_LOGS=/tmp/<frente> python3 suite.py`
(crie as pastas antes). A máquina tem 2 CPUs compartilhadas entre as frentes: testes podem demorar
mais; se um teste estourar o tempo, rode de novo antes de concluir que falhou.

## Quem mexe em quê

| frente | arquivos |
|---|---|
| combate e arquitetura | `js/entities/fighter.js` (e a divisão dele em módulos), `js/scene.js`, `js/input.js`, `js/pads.js`, `js/animation.js`, `js/entities/entity.js`, `js/entities/projectile.js`, `js/entities/strike.js`, seções de luta do `js/config.js`, `js/data/` (novo), `js/debug.js` (novo), `dev/tools/build_*.py` |
| inteligência artificial | `js/ai.js` (e módulos novos em `js/ai/`), seção de CPU do `js/config.js` |
| áudio | `js/audio.js` (e módulos novos em `js/audio/`), e só os métodos `wireSounds()` e `updateMusic()` do `js/app.js` |
| interface | `index.html`, `css/`, `js/menu.js`, `js/hud.js`, `js/ui.js`, `js/touch.js`, `js/fight.js` (apresentação), `js/app.js` (telas e fluxo, menos `wireSounds`/`updateMusic`), `js/modes.js` (textos/telas), `assets/fonts/` (novo), `assets/ui/` (novo) |
| cenários e efeitos | `assets/backgrounds/`, `assets/tiles/`, `assets/fx/` (novo), `js/levels/`, `js/tilemap.js`, `js/renderer.js`, `js/camera.js`, `js/effects.js`, `js/assets.js` (só entradas de cenário/efeito) |
| sprites e animações | `assets/sprites/`, `js/sprites.js`, `js/characters.js` (só `anims` e `portrait`), `js/assets.js` (só entradas de sprite), `dev/art/` |

Precisa mudar arquivo de outra frente? Faça a menor mudança possível, isolada, e cite no relatório.
`js/domains.js`, `js/supers.js`, `js/entities/powers*.js`, `forge.js`, `forest.js`, `chess.js`: só
correções pontuais (são poderes que funcionam).

## Contratos entre as frentes

### Configurações (`js/settings.js`, já existe)
`Game.Settings.get/set/on/all/reset`. Chaves: `masterVolume`, `musicVolume`, `sfxVolume`, `uiVolume`
(0–1), `difficulty` (`'easy'|'normal'|'hard'`, a IA pode acrescentar `'master'`), `roundsToWin`,
`roundTime` (0 = sem tempo), `screenShake`, `flashes`, `hitboxes`. Cada sistema **lê e escuta** a
sua chave; a tela de Configurações só escreve. Chave nova: acrescente em `DEFAULTS` com comentário.

### Eventos da interface (a interface emite; o áudio escuta)
- `Game.events.emit('ui', { action })` — `action`: `'move' | 'confirm' | 'back' | 'pause' | 'resume' | 'start' | 'error'`.
- `Game.events.emit('screen', { name })` — `name`: `'title' | 'menu' | 'select' | 'stage' | 'versus' | 'fight' | 'result' | 'continue' | 'settings' | 'howto' | 'free'`.
- `Game.events.emit('matchEnd', { winner, loser, playerWon, mode })` — uma vez, quando a luta é decidida.
- Os eventos de luta que já existem (`round`, `fight`, `hit`, `block`, `ko`, `koBig`, `timeup`,
  `perfect`, `super`, `domainOpen` e os dos poderes) continuam com os mesmos nomes e dados.

### Impactos (combate emite; efeitos e áudio escutam)
Os eventos `hit` e `block` passam a levar também `x`, `y` (ponto de contato no mundo, onde a caixa de
golpe encontrou a de corpo) e `power`: `'light' | 'heavy' | 'special' | 'super' | 'throw'`. Quem
escuta deve funcionar sem eles (usar o centro do alvo e o campo `heavy` que já existe).

### Áudio
`Game.Sound.play(nome)`, `Game.Sound.startMusic(tema)`, `Game.Sound.stopMusic()` continuam
existindo. O áudio lê os volumes do `Game.Settings` e reage aos eventos `ui`/`screen`/`matchEnd`
sozinho — a interface não chama sons diretamente.

### Animações opcionais (combate dá suporte; sprites desenha; interface usa)
Em `Game.characters[k].anims`: `lose` (derrota: perdeu a luta por tempo ou fim da luta), `land`
(aterrissagem, 1–3 quadros, só visual: qualquer comando interrompe), `dash` (corrida curta). Se o
lutador não tiver, o jogo usa o comportamento de hoje.

### Caixas de corpo
`dev/tools/build_hurtboxes.py` lê as folhas de sprite e gera `js/data/hurtboxes.js`
(`Game.HURTBOXES[sprite][quadro] = [[x, y, w, h], ...]`, relativo à âncora). Sempre que uma folha de
sprite mudar, rode de novo. Sem dados para um quadro, vale a caixa padrão (`config.fighter.hitbox`).

### CPU
`Game.AI.LEVELS` (níveis, com nome em português) e `Game.AI.PERSONALITIES` (`agressivo`,
`defensivo`, `equilibrado`, `estrategista`) ficam expostos para a interface mostrar; a dificuldade
escolhida vem de `Game.Settings.get('difficulty')` ou do modo.

## Entrega de cada frente
1. Commits no seu ramo, com mensagens em português explicando o porquê.
2. `python3 dev/tools/suite.py` passando na sua cópia (e testes novos para o que você criou).
3. Relatório curto: o que mudou, como testou, o que ficou pendente.
