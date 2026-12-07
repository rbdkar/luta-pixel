/*
 * Texto em pixel art de verdade: a Jersey 10 desenhada no tamanho em que 1 pixel do desenho da fonte
 * = 1 pixel do canvas (grade de 75 em 1400 unidades → 18,667 px), sem suavização (o alfa é cortado em
 * 50%), e o canvas ampliado pelo CSS com image-rendering: pixelated. Nada de borda borrada.
 *
 *   Game.PixelText.draw(canvas, 'TEXTO', '#fff', '#120a0c')   // desenha (ou redesenha) no canvas
 *   Game.PixelText.ready.then(...)                             // a fonte já carregou
 */
window.Game = window.Game || {};

Game.PixelText = {
  SIZE: 1400 / 75,
  ASC: 15, // linhas acima da linha de base (acentos incluídos)
  H: 20, // altura total (com o rabo do Ç e do g)
  FONT: '"Jersey 10"',

  ready: (document.fonts && document.fonts.load
    ? document.fonts.load((1400 / 75) + 'px "Jersey 10"', 'AÇÃÉ').catch(() => null)
    : Promise.resolve()),

  /** Largura do texto em pixels do desenho (sem a sombra). */
  width(text) {
    const c = Game.PixelText.scratch || (Game.PixelText.scratch = document.createElement('canvas'));
    const ctx = c.getContext('2d');
    ctx.font = this.SIZE + 'px ' + this.FONT;
    return Math.ceil(ctx.measureText(text).width);
  },

  /**
   * Desenha o texto no canvas (que passa a ter o tamanho do texto + 1 px de sombra embaixo).
   * scale: unidades de CSS por pixel do desenho (o canvas ganha width/height de estilo).
   */
  draw(canvas, text, color, shadow, scale) {
    const w = Math.max(1, this.width(text) + 2);
    const h = this.H + 1;
    canvas.width = w;
    canvas.height = h;
    if (scale) {
      canvas.style.width = w * scale + 'px';
      canvas.style.height = h * scale + 'px';
    }
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, w, h);
    if (!text) return canvas;
    ctx.font = this.SIZE + 'px ' + this.FONT;
    ctx.textBaseline = 'alphabetic';
    ctx.fillStyle = '#fff';
    ctx.fillText(text, 1, this.ASC);
    // corta o alfa em 50% (bitmap puro) e pinta: sombra 1 px abaixo, texto por cima
    const img = ctx.getImageData(0, 0, w, h);
    const d = img.data;
    const on = new Uint8Array(w * h);
    for (let i = 0; i < w * h; i++) on[i] = d[i * 4 + 3] >= 128 ? 1 : 0;
    const rgb = (hex) => [1, 3, 5].map((k) => parseInt(hex.slice(k, k + 2), 16));
    const fg = rgb(color);
    const sh = shadow ? rgb(shadow) : null;
    for (let i = 0; i < w * h; i++) {
      let c = null;
      if (on[i]) c = fg;
      else if (sh && i >= w && on[i - w]) c = sh;
      d[i * 4 + 3] = c ? 255 : 0;
      if (c) {
        d[i * 4] = c[0];
        d[i * 4 + 1] = c[1];
        d[i * 4 + 2] = c[2];
      }
    }
    ctx.putImageData(img, 0, 0);
    return canvas;
  },
};
