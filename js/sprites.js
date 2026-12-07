/*
 * Definição dos sprite sheets: tamanho dos quadros, ponto de apoio e animações.
 * Os quadros ficam lado a lado no PNG; o índice conta da esquerda para a direita
 * a partir de 0. Cada animação usa "fps" (mesmo tempo para todos os quadros) ou
 * "durations" (segundos por quadro). loop: false para no último quadro.
 *
 * Golpes têm "hit": em qual quadro acerta e a área (x, y, w, h em pixels relativos
 * aos pés, olhando para a direita; é espelhada para a esquerda).
 *   damage    pontos de vida tirados no modo luta (vida cheia = 100)
 *   knockback empurrão em quem apanha (px/s)
 *   heavy     usa a reação forte          launch  derruba
 *   special   tira um pouco mesmo defendido ("chip")
 *   sweep     fica ativo do quadro "frame" até "lastFrame" (investida, golpes aéreos)
 *   breakPower  dano em caixas (padrão 1)
 * lunge: avanço ao começar o golpe (px/s). grab: animação do agarrão.
 * Os supers ficam em js/supers.js (são programados, não só animações).
 */
window.Game = window.Game || {};


// Os 13 lutadores antigos foram guardados em dev/arquivo/lutadores (o jogo agora tem Madara e Sombra).
// Fica só o NPC da Fase livre (folha do antigo Óculos).
Game.sprites = {
  // ---------------- NPC da Fase livre ----------------
  npc: {
    image: 'npc',
    frameWidth: 50,
    frameHeight: 43,
    anchor: { x: 25, y: 43 },
    // 0–43 folhas enviadas (andar, apanhar, nocaute) · 44 defesa · 45 guarda
    // 46 soco curto · 47 soco esticado (braço desenhado sobre o 46) · 48 guarda respirando
    // 49 chute (preparação) · 50 chute esticado · 51 rasteira · 52 chute aéreo (pernas redesenhadas)
    animations: {
      idle: { frames: [0, 1], fps: 1.5 },
      stance: { frames: [45, 48], fps: 2 },
      walk: { frames: [2, 3, 4, 5, 6, 7, 8, 9, 10, 11], fps: 10 },
      jump: { frames: [12], fps: 1 },
      fall: { frames: [5], fps: 1 },
      alert: { frames: [12], fps: 1 },
      block: { frames: [44], fps: 1 },
      crouch: { frames: [41], fps: 1 },
      hurtLight: { frames: [13, 14], durations: [0.12, 0.22], loop: false },
      hurt: { frames: [13, 14], durations: [0.12, 0.22], loop: false },
      hurtHeavy: {
        frames: [15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25],
        durations: [0.14, 0.1, 0.12, 0.14, 0.16, 0.16, 0.12, 0.12, 0.12, 0.12, 0.14],
        loop: false,
      },
      hurtHeavyShort: { frames: [15, 16, 17], durations: [0.14, 0.12, 0.2], loop: false },
      knock: { frames: [26], fps: 1 },
      fly: { frames: [27, 28, 29, 30, 31, 32, 33], fps: 16, loop: false },
      knockFly: { frames: [26, 27, 28, 29, 30, 31, 32, 33], durations: [0.08, 0.06, 0.06, 0.06, 0.06, 0.06, 0.06, 0.06], loop: false },
      land: { frames: [34, 35], durations: [0.1, 0.12], loop: false },
      lie: { frames: [34, 35, 36, 37, 38, 39], durations: [0.1, 0.12, 0.25, 0.25, 0.3, 0.4], loop: false },
      getup: { frames: [40, 41, 42, 43], durations: [0.14, 0.14, 0.14, 0.18], loop: false },
      dizzy: { frames: [18, 19, 20, 19], fps: 4 },
      win: { frames: [47, 46], durations: [0.5, 0.35] },
      jab: {
        frames: [45, 46, 45], durations: [0.05, 0.09, 0.1], loop: false,
        hit: { frame: 1, x: 3, y: -22, w: 17, h: 13, damage: 5, knockback: 70 },
      },
      cross: {
        frames: [44, 47, 46], durations: [0.06, 0.11, 0.12], loop: false, lunge: 50,
        hit: { frame: 1, x: 3, y: -23, w: 22, h: 13, damage: 8, knockback: 120, heavy: true },
      },
      airJab: {
        frames: [47, 46], durations: [0.14, 0.2], loop: false,
        hit: { frame: 0, lastFrame: 1, sweep: true, x: 1, y: -24, w: 20, h: 24, damage: 6, knockback: 90 },
      },
      kick: {
        frames: [49, 50, 50, 49], durations: [0.06, 0.08, 0.11, 0.12], loop: false, lunge: 90,
        hit: { frame: 1, x: 2, y: -17, w: 22, h: 12, damage: 10, knockback: 160, heavy: true, launch: true },
      },
      airKick: {
        frames: [49, 52], durations: [0.1, 0.24], loop: false,
        hit: { frame: 0, lastFrame: 1, sweep: true, x: 0, y: -20, w: 21, h: 20, damage: 7, knockback: 110, heavy: true },
      },
      sweep: {
        frames: [41, 51, 51, 41], durations: [0.07, 0.07, 0.1, 0.16], loop: false,
        hit: { frame: 1, x: 0, y: -9, w: 24, h: 9, damage: 8, knockback: 110, heavy: true, launch: true, trip: true, low: true },
      },
      throw: { frames: [45, 47, 46], durations: [0.12, 0.16, 0.14], loop: false, release: 1, muzzle: { x: 18, y: -18 } },
      toss: { frames: [47, 46], durations: [0.07, 0.07], loop: false },
      grab: { frames: [44, 47], durations: [0.08, 0.3], loop: false },
      superPose: { frames: [45], fps: 1 },
      domain: { frames: [45], fps: 1 },
    },
  },
};
