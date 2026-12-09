/*
 * Lutadores. Cada um aponta para um sprite sheet (sprites.js) e diz quais
 * animações usar em cada situação e quais golpes tem.
 *
 * combo:     golpes em sequência ao apertar o botão de ataque repetidamente (J/X): socos e chutes
 *            (↓ + ataque no chão é a rasteira, golpe baixo que só se defende agachado)
 * airAttack: golpe ao atacar no ar
 * special:   'energyBall' (segure para carregar), 'dash' (investida), 'book' (arremesso),
 *            'rise' (gancho ascendente), 'iceSpike', 'torch', 'teleport', 'copy' (Corvo: usa o
 *            último especial que viu o adversário usar), 'bubble' (Bolha do Tempo) ou
 *            'blackhole' (Buraco Negro), 'thread' (Fio da Marionete: com o fio preso, K de novo
 *            puxa), 'bomb' (bomba em arco do Pavio), 'root' (Raiz de Corte do Ademoir) ou 'pawn'
 *            (Peão em Marcha da Dama)
 *            Sai com K/C ou com o comando ↓ ↘ → + soco
 * special2:  segundo especial (↓ + K ou ↓ ↙ ← + soco), se o lutador tiver
 * super:     golpe da barra de super (js/supers.js); sai com L/V com 1 barra cheia
 * domain:    nome da Expansão de Domínio (js/domains.js); sai com I/B com as 2 barras cheias
 * anims:     nome da animação para cada estado (as que faltarem usam a de parado)
 * portrait:  recorte do rosto (quadro, x, y, tamanho) usado no HUD da luta
 * castle:    o agarrão vira o Roque (troca de lugar com o adversário e a torre cai nele)
 * quotes:    frases de vitória
 */
window.Game = window.Game || {};

Game.characters = {
  madara: {
    name: 'Madara',
    short: 'MADARA',
    tip: 'Combo de socos e chute, chute aéreo, rasteira, agarrão, o Gole Revigorante e o Chicote Escaldante (super e domínio ainda por vir)',
    blurb: 'Lutador de rua de cicatriz no rosto e cuia de chimarrão na cintura. Calmo até no meio da briga.',
    sprite: 'madara',
    color: '#b0574a',
    // 1º especial: toma chimarrão pela bomba, uma aura verde envolve o corpo e recupera 5% da vida.
    // Não sai de dentro do combo (specialCancel: false) e pode ser interrompido por um golpe.
    special: 'chimarrao',
    specialName: 'Gole Revigorante',
    specialCancel: false,
    // 2º especial (↓ + K): puxa a água fervente pela bomba e bate com ela como um chicote (fica presa na bomba,
    // não é tiro). Alcance de média distância, a ponta bate mais forte e defendido quebra a defesa.
    special2: 'chicote',
    special2Name: 'Chicote Escaldante',
    healColors: ['#1e7f3c', '#45d35e', '#c2ffb8'],
    anims: {
      idle: 'idle', walk: 'walk', jump: 'jump', fall: 'fall', guard: 'stance', block: 'block', crouch: 'crouch',
      hurt: 'hurt', hurtHeavy: 'hurtHeavy', knockFly: 'knockFly', lie: 'lie', getup: 'getup', dizzy: 'dizzy', win: 'win',
      walkBack: 'walkBack', land: 'land', crouchUp: 'crouchUp', crouchBlock: 'crouchBlock', blockHit: 'blockHit',
      crouchBlockHit: 'crouchBlockHit',
    },
    combo: ['jab', 'cross', 'kick'],
    comboName: 'Combo: jab, direto e chute alto',
    airAttack: 'airKick',
    airAttackName: 'Chute aéreo',
    intro: 'intro',
    guardTime: 1.2,
    // desenhado maior (escala do KUROZ): corpo maior também, para apanhar e bater na altura certa
    body: { w: 18, h: 40, crouch: 22 },
    portrait: { frame: 6, x: 43.7, y: 10.5, size: 27.4 }, // recalculado em js/sprites-madara.js
    // retrato grande da seleção: arte própria (virada para a esquerda; o lado cortado fica atrás da grade)
    art: { src: 'assets/retratos/madara.png', facing: 'left', hide: 0.055 }, // corte no meio do rosto (pela linha do nariz)
    quotes: ['Essa cicatriz tem história. Você não.', 'Levanta. Ainda não terminei.', 'Rua é rua.'],
  },
  // Sombra: personagem de teste — o Madara sombrio (folha gerada a partir da dele em
  // dev/art/madara/build.py: corpo escuro, contorno roxo). Mesmo tamanho e mesmos golpes.
  sombra: {
    name: 'Sombra',
    short: 'SOMBRA',
    test: true,
    tip: 'Personagem de teste: o Madara sombrio, com os mesmos golpes, o Gole Revigorante (aura roxa) e o Chicote Escaldante',
    blurb: 'A sombra que aprendeu cada golpe do Madara. Personagem de teste.',
    sprite: 'sombra',
    color: '#b47cff',
    special: 'chimarrao',
    specialName: 'Gole Revigorante',
    specialCancel: false,
    special2: 'chicote',
    special2Name: 'Chicote Escaldante',
    anims: {
      idle: 'idle', walk: 'walk', jump: 'jump', fall: 'fall', guard: 'stance', block: 'block', crouch: 'crouch',
      hurt: 'hurt', hurtHeavy: 'hurtHeavy', knockFly: 'knockFly', lie: 'lie', getup: 'getup', dizzy: 'dizzy', win: 'win',
      walkBack: 'walkBack', land: 'land', crouchUp: 'crouchUp', crouchBlock: 'crouchBlock', blockHit: 'blockHit',
      crouchBlockHit: 'crouchBlockHit',
    },
    combo: ['jab', 'cross', 'kick'],
    comboName: 'Combo: jab, direto e chute alto',
    airAttack: 'airKick',
    airAttackName: 'Chute aéreo',
    intro: 'intro',
    guardTime: 1.2,
    body: { w: 18, h: 40, crouch: 22 },
    portrait: { frame: 6, x: 43.7, y: 10.5, size: 27.4 }, // recalculado em js/sprites-madara.js
    art: { src: 'assets/retratos/sombra.png', facing: 'left', hide: 0.055 },
    quotes: ['Eu sou o que você esconde.', 'Cada golpe seu, eu já conhecia.', 'Ninguém foge da própria sombra.'],
  },
};

// Ordem na tela de seleção e na troca (Q, só na fase livre). Os lutadores antigos estão guardados
// em dev/arquivo/lutadores.
Game.characterOrder = ['madara', 'sombra'];

// A versão sombria (chefe do arcade) tem frases próprias
Game.shadowQuotes = ['Eu sou o que você esconde.', 'Cada golpe seu, eu já conhecia.', 'Ninguém foge da própria sombra.'];

// Uma linha por golpe para o painel "Habilidades" da tela de seleção (js/menu.js).
Game.SKILLS = {
  madara: { combo: 'Jab, direto e chute alto', special: 'Toma chimarrão: aura verde e +5% de vida',
    special2: 'Chicote de água fervente: média distância, quebra a defesa' },
  sombra: { combo: 'Jab, direto e chute alto', special: 'Toma chimarrão: aura roxa e +5% de vida',
    special2: 'Chicote de água fervente: média distância, quebra a defesa' },
};
