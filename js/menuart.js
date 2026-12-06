/*
 * Arte da interface desenhada em código, em pixel art de verdade (canvas pequeno, ampliado sem suavizar):
 *   Game.MenuArt.background(canvas)  céu noturno, lua e ruínas ao longe, pouco detalhe (tela de seleção)
 *   Game.MenuArt.platform(t)         palco de pedra com duas velas (t = tempo, para a chama tremer)
 *   Game.MenuArt.icon(name)          medalhão de losango com o símbolo do golpe (combo, special...)
 * Enquanto as peças em PNG não chegam, é isto que veste a tela; a paleta é a mesma das peças.
 */
window.Game = window.Game || {};

/*
 * Escala das peças em PNG (assets/ui, pixels de arte 1:1): cada peça usa um número INTEIRO de pixels
 * físicos por pixel de arte (nítido em qualquer tela), o mais perto do tamanho que ela tem no layout.
 * Fica em variáveis CSS (--s-frame, --s-plate...) que o css/screens.css multiplica pelo tamanho da peça.
 */
Game.UIScale = {
  update() {
    const dpr = window.devicePixelRatio || 1;
    const W = window.innerWidth;
    const H = window.innerHeight;
    const v = (H > W ? Math.min(W * 1.06, H * 0.62) : Math.min(H, W * 0.5625)) / 100;
    const u = Math.min(H, W * 0.5625) / 100;
    // design: tamanho que a peça ocupa no layout (px de CSS); art: tamanho dela em pixels de arte
    const fit = (design, art, floor) => {
      const x = (design * dpr) / art;
      return Math.max(1, floor ? Math.floor(x) : Math.round(x)) / dpr;
    };
    const root = document.documentElement.style;
    const set = (k, val) => root.setProperty(k, val + 'px');
    set('--s-frame', fit(3.2 * v, 24));        // moldura ornamentada (barra de 24)
    set('--s-thin', fit(1.6 * v, 11));         // moldura fina (barra de 11)
    set('--s-plate', fit(4.4 * v, 30));        // placa de título
    set('--s-btn', fit(10 * v, 72, true));     // botão LUTAR! (nunca maior que o espaço)
    set('--s-arrow', fit(4.4 * v, 33));        // setas
    set('--s-icon', fit(4.4 * v, 32));         // ícones
    set('--s-crest', fit(46 * v, 325, true));  // brasão atrás do nome do jogo
    set('--s-face', fit(17 * v, 117));         // retrato do lutador (moldura pela metade)
    set('--s-vs', fit(34 * v, 234));           // retratos da tela VS
    set('--s-hud', fit(4.4 * u, 23));          // HUD da luta
    // KUROZ: o palco do menu tem o tamanho da referência (1448×1086); em pé, cabe pela largura do conteúdo
    root.setProperty('--kz', String(Math.min(H / 1086, W / (H > W ? 960 : 1448))));
    // seleção de personagem: palco 16:9 da referência (1648×928) no mesmo lugar da área do jogo
    root.setProperty('--cs', String(Math.min(H / 928, W / 1648)));
    root.setProperty('--cs-tall', String(Math.min(H / 1648, W / 928))); // em pé: 928×1648
    // fundo da seleção (384×256): cobre a tela toda com pixels inteiros
    set('--s-bg', Math.ceil(Math.max(W / 384, H / 256) * dpr) / dpr);
  },
};
Game.UIScale.update();
window.addEventListener('resize', () => Game.UIScale.update());

/** Ordem dos ícones em assets/ui/icones.png (fileira de células de 32×32). */
Game.UI_ICONS = ['combo', 'special', 'special2', 'super', 'domain', 'arcade', 'versus', 'survival', 'team', 'chaos', 'trials', 'training', 'free', 'config', 'map'];

Game.UI_PAL = {
  edge: '#050308', night: '#0c0814', plum0: '#1a1022', plum1: '#2b1a34', violet: '#3d2848',
  mauve0: '#5b4463', mauve1: '#8a7290', mauve2: '#b9a3bd', bone: '#efe2ee',
  mag0: '#8e1a5e', mag1: '#e0409a', mag2: '#ff8fd0', candle: '#ffcf6b',
};

Game.MenuArt = {
  /** Gerador de números fixo (o desenho sai igual toda vez). */
  rng(seed) {
    let s = seed >>> 0;
    return () => {
      s = (s * 1664525 + 1013904223) >>> 0;
      return s / 4294967296;
    };
  },

  /** Fundo da seleção: 320×180 pixels de arte. */
  background(canvas) {
    const P = Game.UI_PAL;
    const W = 320;
    const H = 180;
    canvas.width = W;
    canvas.height = H;
    const ctx = canvas.getContext('2d');
    const rnd = Game.MenuArt.rng(7);
    // céu em faixas chapadas
    const bands = ['#120a19', '#160d1e', '#1a1022', '#1e1227', '#22152c', '#271830', '#2b1a34'];
    const bh = Math.ceil(150 / bands.length);
    bands.forEach((c, i) => {
      ctx.fillStyle = c;
      ctx.fillRect(0, i * bh, W, bh + 1);
    });
    // estrelas
    for (let i = 0; i < 70; i++) {
      const x = Math.floor(rnd() * W);
      const y = Math.floor(rnd() * 110);
      ctx.fillStyle = rnd() < 0.25 ? P.mauve2 : P.mauve0;
      ctx.fillRect(x, y, 1, 1);
    }
    // lua: disco claro com manchas e um anel de 1 pixel
    const mx = 262;
    const my = 36;
    for (let y = -17; y <= 17; y++) {
      for (let x = -17; x <= 17; x++) {
        const d = Math.sqrt(x * x + y * y);
        if (d <= 13.5) {
          ctx.fillStyle = (x - 3) * (x - 3) + (y + 2) * (y + 2) < 9 || (x + 5) * (x + 5) + (y - 5) * (y - 5) < 6 || (x - 6) * (x - 6) + (y - 7) * (y - 7) < 3 ? P.mauve2 : P.bone;
          ctx.fillRect(mx + x, my + y, 1, 1);
        } else if (d > 16 && d <= 17 && (x + y) % 2 === 0) {
          ctx.fillStyle = P.mauve0;
          ctx.fillRect(mx + x, my + y, 1, 1);
        }
      }
    }
    // ruínas ao longe: duas camadas de silhueta, sem detalhe por dentro
    const ruins = (base, color, seed, tall) => {
      const r = Game.MenuArt.rng(seed);
      ctx.fillStyle = color;
      let x = -4;
      while (x < W) {
        const kind = r();
        if (kind < 0.35) {
          // arco
          const w = 14 + Math.floor(r() * 10);
          const h = 14 + Math.floor(r() * tall);
          ctx.fillRect(x, base - h, 3, h);
          ctx.fillRect(x + w - 3, base - h, 3, h);
          for (let i = 0; i < w; i++) {
            const t = Math.abs(i - w / 2) / (w / 2);
            const top = base - h - Math.round(5 * (1 - t * t));
            ctx.fillRect(x + i, top - 2, 1, 3);
          }
          x += w + 2 + Math.floor(r() * 6);
        } else if (kind < 0.6) {
          // coluna quebrada
          const h = 8 + Math.floor(r() * tall);
          ctx.fillRect(x, base - h, 4, h);
          ctx.fillRect(x - 1, base - h, 6, 1);
          x += 6 + Math.floor(r() * 8);
        } else if (kind < 0.7) {
          // torre com janela acesa
          const h = 24 + Math.floor(r() * tall);
          ctx.fillRect(x, base - h, 8, h);
          ctx.fillRect(x + 1, base - h - 3, 6, 3);
          ctx.fillRect(x + 3, base - h - 6, 2, 3);
          ctx.fillStyle = P.mag0;
          ctx.fillRect(x + 3, base - h + 6, 2, 2);
          ctx.fillStyle = color;
          x += 12 + Math.floor(r() * 10);
        } else {
          // muro baixo
          const w = 10 + Math.floor(r() * 16);
          const h = 3 + Math.floor(r() * 6);
          ctx.fillRect(x, base - h, w, h);
          x += w;
        }
      }
      ctx.fillRect(0, base, W, H - base);
    };
    ruins(152, '#1e1328', 11, 16);
    ruins(164, '#140c1b', 23, 10);
    ctx.fillStyle = P.night;
    ctx.fillRect(0, 170, W, 10);
    // folhagem só nas beiradas, com algumas folhas magenta
    const bush = (cx, cy, rad, seed) => {
      const r = Game.MenuArt.rng(seed);
      for (let i = 0; i < 26; i++) {
        const a = r() * Math.PI * 2;
        const d = r() * rad;
        const x = Math.round(cx + Math.cos(a) * d);
        const y = Math.round(cy + Math.sin(a) * d * 0.8);
        const s = 4 + Math.floor(r() * 6);
        ctx.fillStyle = r() < 0.5 ? P.night : '#120a19';
        ctx.fillRect(x - s, y - s, s * 2, s * 2 - 1);
      }
      for (let i = 0; i < 22; i++) {
        const x = Math.round(cx + (r() - 0.5) * rad * 2);
        const y = Math.round(cy + (r() - 0.5) * rad * 1.6);
        ctx.fillStyle = r() < 0.75 ? P.mag0 : P.mag1;
        ctx.fillRect(x, y, 1 + (r() < 0.3 ? 1 : 0), 1);
      }
    };
    bush(4, 20, 26, 3);
    bush(10, 150, 22, 5);
    bush(316, 128, 24, 9);
    bush(312, 8, 18, 13);
    return canvas;
  },

  /** Palco de pedra visto de lado e um pouco de cima, com duas velas. Devolve um canvas 96×34. */
  platform(t = 0) {
    const P = Game.UI_PAL;
    const W = 96;
    const H = 34;
    const c = Game.MenuArt._plat || (Game.MenuArt._plat = document.createElement('canvas'));
    c.width = W;
    c.height = H;
    const ctx = c.getContext('2d');
    ctx.clearRect(0, 0, W, H);
    const cx = W / 2;
    // um disco de pedra: primeiro a lateral (cilindro), depois o tampo elíptico por cima
    const ell = (rx, ry, y0, depth, top, side, joint) => {
      for (let x = -rx; x <= rx; x++) {
        const yf = ry * Math.sqrt(Math.max(0, 1 - (x * x) / (rx * rx)));
        for (let y = Math.round(y0 + yf - 1); y <= Math.round(y0 + yf + depth); y++) {
          ctx.fillStyle = (x + rx) % 9 === 0 ? joint : side;
          ctx.fillRect(Math.round(cx + x), y, 1, 1);
        }
      }
      for (let y = -Math.ceil(ry); y <= Math.ceil(ry); y++) {
        for (let x = -rx; x <= rx; x++) {
          const e = (x * x) / (rx * rx) + (y * y) / (ry * ry);
          if (e > 1) continue;
          ctx.fillStyle = e > 0.8 && y < 0 ? P.mauve1 : top;
          ctx.fillRect(Math.round(cx + x), Math.round(y0 + y), 1, 1);
        }
      }
    };
    // degrau de baixo (maior e mais escuro) e o tampo
    ell(46, 10, 19, 5, P.violet, P.plum0, P.night);
    ell(40, 8.5, 13, 6, P.mauve0, P.plum1, P.plum0);
    // círculo rúnico no tampo
    for (let a = 0; a < 64; a++) {
      if (a % 4 === 3) continue;
      const ang = (a / 64) * Math.PI * 2;
      ctx.fillStyle = P.mauve2;
      ctx.fillRect(Math.round(cx + Math.cos(ang) * 25), Math.round(13 + Math.sin(ang) * 5), 1, 1);
    }
    // contorno escuro em volta de tudo
    const img = ctx.getImageData(0, 0, W, H);
    const d = img.data;
    const solid = (x, y) => x >= 0 && y >= 0 && x < W && y < H && d[(y * W + x) * 4 + 3] > 0;
    const out = [];
    for (let y = 0; y < H; y++) {
      for (let x = 0; x < W; x++) {
        if (!solid(x, y) && (solid(x - 1, y) || solid(x + 1, y) || solid(x, y - 1) || solid(x, y + 1))) out.push([x, y]);
      }
    }
    ctx.fillStyle = P.edge;
    for (const [x, y] of out) ctx.fillRect(x, y, 1, 1);
    // velas na frente, uma de cada lado, com a chama tremendo
    for (const vx of [cx - 31, cx + 29]) {
      const vy = 17;
      ctx.fillStyle = P.edge;
      ctx.fillRect(vx - 1, vy - 7, 4, 9);
      ctx.fillStyle = P.bone;
      ctx.fillRect(vx, vy - 6, 2, 7);
      ctx.fillStyle = P.mauve2;
      ctx.fillRect(vx + 1, vy - 6, 1, 7);
      ctx.fillRect(vx - 1, vy + 1, 1, 1); // pingo de cera
      const f = Math.floor(t * 9 + vx) % 3;
      ctx.fillStyle = P.candle;
      ctx.fillRect(vx, vy - 9 - (f === 1 ? 1 : 0), 2, 2 + (f === 1 ? 1 : 0));
      ctx.fillStyle = '#fff6d8';
      ctx.fillRect(vx + (f === 2 ? 1 : 0), vy - 8, 1, 1);
    }
    return c;
  },

  /** Símbolos 7×7 (# claro, m magenta) dentro do medalhão. */
  GLYPHS: {
    combo: ['.####..', '#mmmm#.', '#mmmm##', '#mmmmm#', '#####.#', '.#...#.', '..###..'],
    special: ['...#...', '..#m#..', '.#mmm#.', '#mm#mm#', '.#mmm#.', '..#m#..', '...#...'],
    special2: ['..###..', '..#m#..', '..#m#..', '#.#m#.#', '.#mmm#.', '..#m#..', '...#...'],
    super: ['...##..', '..#m#..', '.#m#...', '#mmmm#.', '...#m#.', '..#m#..', '.##....'],
    domain: ['..###..', '.#...#.', '#.###.#', '#.#m#.#', '#.###.#', '.#...#.', '..###..'],
  },

  /** Ícone 32×32 da folha assets/ui/icones.png (golpes e modos); sem a folha, o medalhão desenhado aqui. */
  icon(name) {
    Game.MenuArt._icons = Game.MenuArt._icons || {};
    if (Game.MenuArt._icons[name]) return Game.MenuArt._icons[name];
    const sheet = Game.assets && Game.assets.get('uiIcones');
    const i = Game.UI_ICONS.indexOf(name);
    if (sheet && sheet.width && i >= 0) {
      const c = document.createElement('canvas');
      c.width = 32;
      c.height = 32;
      c.getContext('2d').drawImage(sheet, i * 32, 0, 32, 32, 0, 0, 32, 32);
      Game.MenuArt._icons[name] = c;
      return c;
    }
    const P = Game.UI_PAL;
    const c = document.createElement('canvas');
    c.width = 15;
    c.height = 15;
    const ctx = c.getContext('2d');
    for (let y = 0; y < 15; y++) {
      for (let x = 0; x < 15; x++) {
        const d = Math.abs(x - 7) + Math.abs(y - 7);
        if (d > 7) continue;
        ctx.fillStyle = d === 7 ? P.edge : d === 6 ? (x + y < 14 ? P.mauve2 : P.mauve0) : d === 5 ? P.edge : y < 7 ? P.plum1 : P.plum0;
        ctx.fillRect(x, y, 1, 1);
      }
    }
    const g = Game.MenuArt.GLYPHS[name] || Game.MenuArt.GLYPHS.special;
    g.forEach((row, y) => {
      [...row].forEach((ch, x) => {
        if (ch === '.') return;
        ctx.fillStyle = ch === 'm' ? P.mag1 : P.bone;
        ctx.fillRect(x + 4, y + 4, 1, 1);
      });
    });
    Game.MenuArt._icons[name] = c;
    return c;
  },
};
