/*
 * Área do jogo: só paisagem, com a proporção presa entre 4:3 e 16:9 (16:10 e 3:2 cabem inteiros).
 * Janela mais larga que 16:9 → barras pretas nas laterais; mais estreita que 4:3 → barras em cima e
 * embaixo. Com a tela em pé (altura maior que a largura) o jogo não roda: aparece o aviso de girar.
 *
 *   Game.Viewport.w / .h      tamanho da área (px de CSS), .x / .y canto dela na janela
 *   Game.Viewport.portrait    true com a tela em pé
 *
 * O #app ganha esse tamanho e um transform (vira o bloco de referência dos filhos com position: fixed),
 * então menus, seleção, cortina e luta ficam todos dentro da área. Carregado logo depois do config.js:
 * o resize dele roda antes dos outros.
 */
window.Game = window.Game || {};

Game.Viewport = {
  MIN: 4 / 3,
  MAX: 16 / 9,
  w: 0,
  h: 0,
  x: 0,
  y: 0,
  portrait: false,

  update() {
    const W = window.innerWidth;
    const H = window.innerHeight;
    const a = W / Math.max(1, H);
    let w = W;
    let h = H;
    if (a > this.MAX) w = Math.round(H * this.MAX);
    else if (a < this.MIN) h = Math.round(W / this.MIN);
    this.w = w;
    this.h = h;
    this.x = Math.floor((W - w) / 2);
    this.y = Math.floor((H - h) / 2);
    this.portrait = H > W;
    const app = document.getElementById('app');
    if (app) {
      app.style.left = this.x + 'px';
      app.style.top = this.y + 'px';
      app.style.width = w + 'px';
      app.style.height = h + 'px';
    }
    const root = document.documentElement;
    // --v: 1% da altura do maior quadro 16:9 que cabe na área (as telas antigas usam)
    root.style.setProperty('--v', Math.min(h, w * 0.5625) / 100 + 'px');
    root.classList.toggle('is-portrait', this.portrait);
  },
};

Game.Viewport.update();
window.addEventListener('resize', () => Game.Viewport.update());
