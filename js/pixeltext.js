/*
 * Texto em pixel art de verdade: a Jersey 10 desenhada no tamanho em que 1 pixel do desenho da fonte
 * = 1 pixel do canvas (grade de 75 em 1400 unidades → 18,667 px), sem suavização (o alfa é cortado em
 * 50%), e o canvas ampliado pelo CSS com image-rendering: pixelated. Nada de borda borrada.
 * As setas (← ↑ ↓ →), que a fonte não tem, são desenhadas aqui pixel a pixel.
 *
 *   Game.PixelText.draw(canvas, 'TEXTO', '#fff', '#120a0c', 3)  // desenha (ou redesenha) no canvas
 *   Game.PixelText.set(el, 'TEXTO', { scale: 2 })               // texto de um elemento vira pixel art
 *   Game.PixelText.ready.then(...)                              // a fonte já carregou
 */
window.Game = window.Game || {};

Game.PixelText = {
  SIZE: 1400 / 75,
  ASC: 15, // linhas acima da linha de base (acentos incluídos)
  H: 20, // altura total de uma linha (com o rabo do Ç e do g)
  FONT: '"Jersey 10"',
  gen: 0, // muda quando a fonte termina de carregar (os textos já desenhados se refazem)

  // setas 7×7 (a fonte não tem): # = pixel aceso; ficam no meio da altura das maiúsculas
  GLYPHS: {
    '→': ['...#...', '....#..', '.....#.', '#######', '.....#.', '....#..', '...#...'],
    '←': ['...#...', '..#....', '.#.....', '#######', '.#.....', '..#....', '...#...'],
    '↑': ['...#...', '..###..', '.#.#.#.', '#..#..#', '...#...', '...#...', '...#...'],
    '↓': ['...#...', '...#...', '...#...', '#..#..#', '.#.#.#.', '..###..', '...#...'],
  },

  ctx() {
    const c = this.scratch || (this.scratch = document.createElement('canvas'));
    const ctx = c.getContext('2d');
    ctx.font = this.SIZE + 'px ' + this.FONT;
    return ctx;
  },

  /** Largura de uma linha em pixels do desenho (sem a sombra). */
  width(text) {
    const ctx = this.ctx();
    let w = 0;
    for (const part of this.split(text)) w += part.glyph ? 8 : ctx.measureText(part.text).width;
    return Math.ceil(w);
  },

  /** Pedaços da linha: texto da fonte e setas desenhadas à mão. */
  split(text) {
    const out = [];
    let run = '';
    for (const ch of text) {
      if (this.GLYPHS[ch]) {
        if (run) out.push({ text: run });
        run = '';
        out.push({ glyph: this.GLYPHS[ch] });
      } else run += ch;
    }
    if (run) out.push({ text: run });
    return out;
  },

  /** Quebra o texto em linhas de no máximo max pixels do desenho. */
  wrap(text, max) {
    const lines = [];
    let line = '';
    for (const word of text.split(' ')) {
      const next = line ? line + ' ' + word : word;
      if (line && this.width(next) > max) {
        lines.push(line);
        line = word;
      } else line = next;
    }
    if (line) lines.push(line);
    return lines.join('\n');
  },

  /**
   * Desenha o texto no canvas (que passa a ter o tamanho do texto + 1 px de sombra embaixo).
   * scale: unidades de CSS por pixel do desenho (o canvas ganha width/height de estilo).
   * outline: só o contorno das letras (letra vazada).
   */
  draw(canvas, text, color, shadow, scale, outline, align = 'center', tight = false, edge = null) {
    const lines = String(text || '').split('\n');
    const widths = lines.map((l) => this.width(l));
    const w = Math.max(1, Math.max(...widths) + 2);
    const h = this.H * lines.length + 2;
    canvas.width = w;
    canvas.height = h;
    if (scale) {
      canvas.style.width = w * scale + 'px';
      canvas.style.height = h * scale + 'px';
    }
    if (!text) return canvas;
    // desenha num canvas solto: um canvas dentro de um elemento com letter-spacing herda o espaçamento
    // no fillText (o texto saía mais largo e cortado)
    const work = this.work || (this.work = document.createElement('canvas'));
    work.width = w;
    work.height = h;
    const ctx = work.getContext('2d');
    ctx.clearRect(0, 0, w, h);
    ctx.font = this.SIZE + 'px ' + this.FONT;
    ctx.textBaseline = 'alphabetic';
    ctx.fillStyle = '#fff';
    lines.forEach((line, i) => {
      let x = 1 + (align === 'center' ? Math.floor((w - 2 - widths[i]) / 2) : 0);
      const base = this.ASC + i * this.H;
      for (const part of this.split(line)) {
        if (part.glyph) {
          part.glyph.forEach((row, gy) => {
            for (let gx = 0; gx < row.length; gx++) if (row[gx] === '#') ctx.fillRect(x + gx, base - 9 + gy, 1, 1);
          });
          x += 8;
        } else {
          ctx.fillText(part.text, x, base);
          x += ctx.measureText(part.text).width;
        }
      }
    });
    // corta o alfa em 50% (bitmap puro) e pinta: sombra 1 px abaixo, texto por cima
    const img = ctx.getImageData(0, 0, w, h);
    const d = img.data;
    let on = new Uint8Array(w * h);
    for (let i = 0; i < w * h; i++) on[i] = d[i * 4 + 3] >= 128 ? 1 : 0;
    if (outline) {
      const ring = new Uint8Array(w * h);
      for (let y = 0; y < h; y++) {
        for (let x = 0; x < w; x++) {
          const i = y * w + x;
          if (!on[i]) continue;
          const edge = x === 0 || y === 0 || x === w - 1 || y === h - 1 || !on[i - 1] || !on[i + 1] || !on[i - w] || !on[i + w];
          if (edge) ring[i] = 1;
        }
      }
      on = ring;
    }
    const rgb = (hex) => [1, 3, 5].map((k) => parseInt(hex.slice(k, k + 2), 16));
    const fg = rgb(color);
    const sh = shadow ? rgb(shadow) : null;
    const ed = edge ? rgb(edge) : null;
    const near = (i) => {
      const x = i % w;
      const y = (i - x) / w;
      for (let dy = -1; dy <= 1; dy++) {
        for (let dx = -1; dx <= 1; dx++) {
          const xx = x + dx;
          const yy = y + dy;
          if ((dx || dy) && xx >= 0 && yy >= 0 && xx < w && yy < h && on[yy * w + xx]) return true;
        }
      }
      return false;
    };
    for (let i = 0; i < w * h; i++) {
      let c = null;
      if (on[i]) c = fg;
      else if (ed && near(i)) c = ed;
      else if (sh && i >= w && on[i - w]) c = sh;
      d[i * 4 + 3] = c ? 255 : 0;
      if (c) {
        d[i * 4] = c[0];
        d[i * 4 + 1] = c[1];
        d[i * 4 + 2] = c[2];
      }
    }
    if (tight) {
      // só as linhas com tinta (etiquetas pequenas: sem o espaço reservado a acentos e rabos)
      let y0 = h;
      let y1 = -1;
      for (let y = 0; y < h; y++) {
        for (let x = 0; x < w; x++) {
          if (d[(y * w + x) * 4 + 3]) {
            y0 = Math.min(y0, y);
            y1 = Math.max(y1, y);
          }
        }
      }
      if (y1 >= y0) {
        canvas.height = y1 - y0 + 1;
        if (scale) canvas.style.height = (y1 - y0 + 1) * scale + 'px';
        canvas.getContext('2d').putImageData(img, 0, -y0);
        return canvas;
      }
    }
    canvas.getContext('2d').putImageData(img, 0, 0);
    return canvas;
  },

  /** 'rgb(r, g, b)' → '#rrggbb' (cor do CSS do elemento). */
  hex(css) {
    const m = String(css).match(/\d+(\.\d+)?/g);
    if (!m || m.length < 3) return '#ffffff';
    return '#' + m.slice(0, 3).map((v) => Math.round(+v).toString(16).padStart(2, '0')).join('');
  },

  /**
   * O texto do elemento vira um canvas em pixel art (o texto continua no elemento, escondido, para
   * leitores de tela e para quem lê textContent). Cor: a do CSS do elemento, ou o.color.
   * o: { scale, color, shadow (null = sem), outline, wrap (largura máxima em pixels do desenho), align }
   */
  set(el, text, o = {}) {
    if (!el) return;
    let c = el.ptCanvas;
    if (!c || c.parentNode !== el) {
      el.textContent = '';
      const sr = document.createElement('span');
      sr.className = 'pt-sr';
      c = document.createElement('canvas');
      c.className = 'pt';
      el.append(sr, c);
      el.ptCanvas = c;
      el.ptSr = sr;
    }
    el.ptSr.textContent = text;
    const color = o.color || this.hex(getComputedStyle(el).color);
    const shadow = o.shadow === undefined ? '#08040a' : o.shadow;
    const key = [this.gen, text, color, shadow, o.scale, o.outline, o.wrap, o.align, o.tight, o.edge].join('|');
    if (c.ptKey === key) return;
    c.ptKey = key;
    this.draw(c, o.wrap ? this.wrap(text, o.wrap) : text, color, shadow, o.scale || 3, o.outline, o.align || 'center', o.tight, o.edge);
  },
};

/**
 * Botões "‹ Voltar" (fora dos palcos escalados): pixel da fonte = número inteiro de pixels da tela, o
 * mais perto do tamanho de letra que o CSS dá ao botão. Refeito ao redimensionar.
 */
Game.PixelText.backButtons = function backButtons() {
  const dpr = window.devicePixelRatio || 1;
  for (const b of document.querySelectorAll('.menu-back')) {
    const fs = parseFloat(getComputedStyle(b).fontSize) || 16;
    const s = Math.max(1, Math.round((fs / Game.PixelText.SIZE) * dpr)) / dpr;
    Game.PixelText.set(b, '‹ Voltar', { scale: s });
  }
};

Game.PixelText.ready = (document.fonts && document.fonts.load
  ? document.fonts.load((1400 / 75) + 'px "Jersey 10"', 'AÇÃÉ').catch(() => null)
  : Promise.resolve()).then(() => { Game.PixelText.gen += 1; });
