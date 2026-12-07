/*
 * KUROZ: seleção de personagem dos modos do submenu LUTAR (ARCADE, VERSUS CPU, VERSUS 2P).
 *
 *   Game.Wipe        transição em faixas horizontais ou blocos de pixels (canvas pequeno ampliado sem suavizar)
 *   Game.CharSelect  a tela: retratos gigantes nas laterais, lutadores animados na frente, grade no centro,
 *                    STAGE e DIFICULDADE embaixo, placas P1/P2/CPU e barra com as teclas reais
 *
 * Seleção em etapas (máquina de estados, um cursor por vez):
 *   VERSUS CPU  P1 → CPU → STAGE → DIFICULDADE → luta
 *   VERSUS 2P   P1 → P2 → STAGE → luta           (cada jogador com as próprias teclas/controle)
 *   ARCADE      P1 → DIFICULDADE → luta          (adversários e mapas ficam com o arcade)
 * Enter (ou A) confirma a etapa; Esc (ou B) desfaz a última confirmação; na primeira etapa, volta ao LUTAR.
 * Uma confirmação só avança uma etapa: depois dela as entradas ficam paradas ~0,22 s.
 *
 * O fundo é o mapa de combate escolhido em STAGE (desenhado pelo próprio jogo atrás da tela), nunca os
 * fundos animados dos menus. Peças da interface: atlas do tema (js/kuroz-selecao.js, build_selecao.py).
 * Retratos: busto do quadro de guarda real do lutador, ampliado sem suavização; arte própria pode entrar
 * em Game.KZ_RETRATOS[chave].src (imagem) sem mexer no resto.
 */
window.Game = window.Game || {};

/* ======================= Transição em faixas / blocos ======================= */
Game.Wipe = class Wipe {
  constructor(canvas, cols = 64, rows = 36) {
    this.canvas = canvas;
    canvas.width = cols;
    canvas.height = rows;
    this.ctx = canvas.getContext('2d');
    this.cols = cols;
    this.rows = rows;
    this.job = null;
    this.amount = 0;
  }

  get busy() {
    return !!this.job;
  }

  /** dir: 'cover' (a tela some) ou 'uncover'; style: 'bands' (faixas) ou 'blocks' (blocos). */
  run(dir, style, ms, done, delay = 0) {
    // colunas pela proporção da tela: os blocos ficam quadrados também em pé (celular)
    const aspect = (this.canvas.clientWidth || window.innerWidth) / (this.canvas.clientHeight || window.innerHeight) || 16 / 9;
    const cols = Math.max(8, Math.round(this.rows * aspect));
    if (cols !== this.cols) {
      this.cols = cols;
      this.canvas.width = cols;
    }
    if (!Game.Kuroz.motion()) {
      style = 'blocks';
      ms *= 0.6;
    }
    this.job = { dir, style, ms: Math.max(1, ms), done, t0: performance.now() + delay };
    this.canvas.hidden = false;
    this.canvas.classList.add('is-on');
    this.draw(dir === 'cover' ? 0 : 1, style);
  }

  /** Para tudo (tela fechada no meio): nada coberto. */
  stop() {
    this.job = null;
    this.amount = 0;
    this.canvas.classList.remove('is-on');
    this.canvas.hidden = true;
  }

  frame(now) {
    const j = this.job;
    if (!j) return;
    const p = Math.max(0, Math.min(1, (now - j.t0) / j.ms));
    this.draw(j.dir === 'cover' ? p : 1 - p, j.style);
    if (p >= 1) {
      this.job = null;
      if (j.dir === 'uncover') this.stop();
      if (j.done) j.done();
    }
  }

  draw(c, style) {
    this.amount = c;
    const ctx = this.ctx;
    const W = this.cols;
    const H = this.rows;
    const t = Game.Kuroz.theme();
    ctx.clearRect(0, 0, W, H);
    if (c <= 0) return;
    if (style === 'blocks') {
      // blocos em ordem de Bayer, com um leve avanço de cima para baixo
      const B = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
      ctx.fillStyle = '#07040a';
      for (let y = 0; y < H; y++) {
        for (let x = 0; x < W; x++) {
          const th = (B[(y % 4) * 4 + (x % 4)] / 16 + (0.6 * y) / H) / 1.6;
          if (th < c) ctx.fillRect(x, y, 1, 1);
        }
      }
      return;
    }
    // faixas: 12 faixas de 3 linhas, alternando o lado, com a borda da frente na cor do tema
    const band = 3;
    const n = Math.ceil(H / band);
    for (let i = 0; i < n; i++) {
      const pi = Math.max(0, Math.min(1, c * 1.35 - i * 0.03));
      const w = Math.round(pi * W);
      if (w <= 0) continue;
      const fromLeft = i % 2 === 0;
      const x = fromLeft ? 0 : W - w;
      ctx.fillStyle = '#07040a';
      ctx.fillRect(x, i * band, w, band);
      if (w < W) {
        const ex = fromLeft ? w - 1 : x;
        ctx.fillStyle = t.accent;
        ctx.fillRect(ex, i * band, 1, band);
        ctx.fillStyle = t.deep;
        ctx.fillRect(fromLeft ? ex - 1 : ex + 1, i * band, 1, band);
      }
    }
  }
};

/* ======================= Seleção de personagem ======================= */
Game.CharSelect = class CharSelect {
  /**
   * inputs: { main, p1, p2 } (Game.Input: o geral e os dois do versus)
   * opts: onStart(sel), onBack(), onStage(chave do mapa)
   */
  constructor(root, inputs, opts) {
    this.root = root;
    this.inputs = inputs;
    this.opts = opts;
    this.data = Game.KZ_SELECAO;
    this.L = this.data.layout;
    this.stageEl = root.querySelector('.cs-stage');
    this.keys = Game.characterOrder.slice();
    this.stages = Game.stageOrder.slice(); // só os mapas de combate do jogo
    this.mode = 'cpu';
    this.steps = [];
    this.step = 0;
    this.cur = { p1: 0, p2: 1 };
    this.lock = { p1: false, p2: false, stage: false };
    this.stageIdx = 0;
    this.level = 'normal';
    this.busyUntil = 0;
    this.phase = 'closed';      // closed, enter, idle, leave, go
    this.phaseT = 0;
    this.time = 0;
    this.side = { p1: this.sideState(), p2: this.sideState() };
    this.sheets = {};
    this.busts = {};
    this.bgWipe = new Game.Wipe(root.querySelector('.cs-bgwipe'), 64, 36);
    this.bg = root.querySelector('.cs-bg');
    this.build();
    this.pixelTexts();
    Game.PixelText.ready.then(() => {
      this.pixelTexts();
      this.barSig = null;
      if (this.isOpen) this.render();
    });
    root.querySelector('.cs-back').addEventListener('click', (e) => {
      if (this.isBusy()) return;
      this.back();
      if (e.detail > 0) e.currentTarget.blur();
    });
  }

  sideState() {
    return { key: null, anim: null, slide: 0, slideT: 1, from: 0, win: 0, show: false, pop: 0 };
  }

  get isOpen() {
    return !this.root.hidden;
  }

  /* ---------------------------------------------------------------- montagem */
  /** Peça do atlas do tema (div com o recorte de fundo). */
  piece(name, cls = '', tag = 'div') {
    const el = document.createElement(tag);
    el.className = 'cs-piece ' + cls;
    this.setPiece(el, name);
    return el;
  }

  setPiece(el, name) {
    const r = this.data.atlas[name];
    el.dataset.piece = name;
    el.style.width = r[2] + 'px';
    el.style.height = r[3] + 'px';
    el.style.setProperty('--bp', -r[0] + 'px ' + -r[1] + 'px'); // fundo e máscara do escurecido usam a mesma posição
  }

  at(el, x, y) {
    el.style.left = x + 'px';
    el.style.top = y + 'px';
    return el;
  }

  build() {
    const S = this.stageEl;
    const L = this.L;
    document.documentElement.style.setProperty('--cs-atlas-size', this.data.atlasSize[0] + 'px ' + this.data.atlasSize[1] + 'px');
    // retratos e lutadores (um canvas só, atrás dos painéis). Cobre a tela inteira, não só o palco 16:9:
    // assim o retrato gigante encosta na parede de verdade em qualquer proporção de tela.
    this.art = document.createElement('canvas');
    this.art.className = 'cs-art';
    this.artCtx = this.art.getContext('2d');
    S.parentNode.insertBefore(this.art, S);
    // lado ainda sem escolha (CPU/P2 antes da vez) e o quadro do arcade
    this.pending = document.createElement('div');
    this.pending.className = 'cs-pending';
    this.pending.innerHTML = '<b></b><span></span>';
    S.appendChild(this.pending);
    this.arcadeInfo = document.createElement('div');
    this.arcadeInfo.className = 'cs-arcade';
    this.arcadeInfo.innerHTML = '<b></b><span></span><span></span>';
    S.appendChild(this.arcadeInfo);
    this.pixelTexts();
    // título
    this.title = this.at(this.piece('titulo_selecao_personagem', 'cs-title'), L.title[0], L.title[1]);
    this.title.setAttribute('role', 'heading');
    this.title.setAttribute('aria-level', '1');
    this.title.setAttribute('aria-label', 'Seleção de personagem');
    S.appendChild(this.title);
    // grade
    this.gridPanel = document.createElement('div');
    this.gridPanel.className = 'cs-gridpanel';
    this.grid = document.createElement('div');
    this.grid.className = 'cs-grid';
    this.grid.setAttribute('role', 'listbox');
    this.grid.setAttribute('aria-label', 'Lutadores');
    this.gridPanel.appendChild(this.grid);
    S.appendChild(this.gridPanel);
    this.cells = this.keys.map((key, i) => this.makeCell(key, i));
    this.layoutGrid();
    this.cursor = this.piece('cursor_p1', 'cs-cursor');
    this.marks = { p1: this.makeMark(), p2: this.makeMark() };
    // STAGE
    this.stagePanel = document.createElement('div');
    this.stagePanel.className = 'cs-stagepanel';
    const sx = L.stage_panel[0];
    const sy = L.stage_panel[1];
    this.stagePanel.appendChild(this.piece('painel_stage', 'cs-fill'));
    this.thumbBox = this.at(this.piece('moldura_previa_stage', 'cs-thumb'), L.stage_thumbnail[0] - sx, L.stage_thumbnail[1] - sy);
    this.thumb = document.createElement('canvas');
    this.thumb.className = 'cs-thumbc';
    this.thumb.width = 418;
    this.thumb.height = 108;
    this.thumbBox.appendChild(this.thumb);
    this.thumbBox.addEventListener('click', () => { if (this.current() === 'stage' && !this.isBusy()) this.confirm(); });
    this.stagePanel.appendChild(this.thumbBox);
    this.stagePanel.appendChild(this.at(this.piece('placa_stage', 'cs-plaque'), L.stage_title[0] - sx, L.stage_title[1] - sy - 10));
    this.stageName = this.at(this.piece('placa_nome_stage', 'cs-stagename'), 685 - sx, 626 - sy);
    this.stageName.appendChild(document.createElement('span'));
    this.stagePanel.appendChild(this.stageName);
    this.arrows = [-1, 1].map((d) => {
      const b = this.at(this.piece(d < 0 ? 'seta_esquerda' : 'seta_direita', 'cs-arrow', 'button'), d < 0 ? 572 - sx : 1060 - sx, 553 - sy);
      b.type = 'button';
      b.setAttribute('aria-label', d < 0 ? 'Stage anterior' : 'Próximo stage');
      b.addEventListener('click', (e) => {
        if (this.current() === 'stage' && !this.isBusy()) this.shiftStage(d);
        if (e.detail > 0) b.blur();
      });
      this.stagePanel.appendChild(b);
      return b;
    });
    S.appendChild(this.stagePanel);
    // DIFICULDADE
    this.diffPanel = document.createElement('div');
    this.diffPanel.className = 'cs-diffpanel';
    const dx0 = L.difficulty_panel[0];
    const dy0 = L.difficulty_panel[1];
    this.diffPanel.appendChild(this.piece('painel_dificuldade', 'cs-fill'));
    this.diffPanel.appendChild(this.at(this.piece('placa_dificuldade', 'cs-plaque'), L.difficulty_title[0] - dx0, L.difficulty_title[1] - dy0));
    const db = L.difficulty_buttons;
    this.levelBtns = ['easy', 'normal', 'hard'].map((lv, i) => {
      const name = { easy: 'facil', normal: 'normal', hard: 'dificil' }[lv];
      const b = this.at(this.piece('botao_' + name + '_normal', 'cs-level', 'button'), db.x + i * (db.width + db.gap) - dx0, db.y - dy0);
      b.type = 'button';
      b.dataset.level = lv;
      b.dataset.name = name;
      b.setAttribute('aria-label', { easy: 'Fácil', normal: 'Normal', hard: 'Difícil' }[lv]);
      b.addEventListener('click', (e) => {
        if (this.current() !== 'level' || this.isBusy()) return;
        if (this.level === lv) this.confirm();
        else this.setLevel(lv);
        if (e.detail > 0) b.blur();
      });
      this.diffPanel.appendChild(b);
      return b;
    });
    // setas ◀ ▶ nas pontas, como na referência (as peças de seta do próprio tema)
    this.levelArrows = [-1, 1].map((d) => {
      const b = this.at(this.piece(d < 0 ? 'seta_esquerda' : 'seta_direita', 'cs-arrow', 'button'), d < 0 ? 16 : 528, 40);
      b.type = 'button';
      b.setAttribute('aria-label', d < 0 ? 'Dificuldade menor' : 'Dificuldade maior');
      b.addEventListener('click', (e) => {
        if (this.current() === 'level' && !this.isBusy()) this.stepLevel(d);
        if (e.detail > 0) b.blur();
      });
      this.diffPanel.appendChild(b);
      return b;
    });
    S.appendChild(this.diffPanel);
    // placas dos jogadores
    this.plates = {};
    for (const slot of ['p1', 'p2']) {
      const box = L[slot + '_nameplate'];
      const p = this.at(document.createElement('div'), box[0], box[1]);
      p.className = 'cs-plate is-' + slot;
      p.appendChild(this.piece('placa_nome_' + slot, 'cs-fill'));
      const badge = this.piece(slot === 'p1' ? 'badge_p1' : 'badge_cpu', 'cs-badge');
      badge.style.top = '3px';
      badge.style.left = slot === 'p1' ? '-2px' : box[2] - 148 + 'px';
      p.appendChild(badge);
      const name = document.createElement('span');
      name.className = 'cs-name';
      p.appendChild(name);
      const ok = document.createElement('i');
      ok.className = 'cs-ok';
      p.appendChild(ok);
      S.appendChild(p);
      this.plates[slot] = { el: p, badge, name, ok };
    }
    // barra de comandos (teclas reais do jogo)
    this.bar = this.at(this.piece('barra_comandos_sem_texto', 'cs-bar'), L.commands[0], L.commands[1]);
    this.barIn = document.createElement('div');
    this.barIn.className = 'cs-bar-in';
    this.bar.appendChild(this.barIn);
    S.appendChild(this.bar);
    // em pé (celular) a barra não cabe: a etapa aparece numa linha acima da grade
    this.stepLine = document.createElement('div');
    this.stepLine.className = 'cs-stepline';
    this.stepLine.hidden = true;
    S.appendChild(this.stepLine);
  }

  /** Textos fixos da tela em pixel art (js/pixeltext.js); refeitos quando a fonte termina de carregar. */
  pixelTexts() {
    Game.PixelText.set(this.pending.querySelector('span'), 'AGUARDANDO', { scale: 2 });
    const [b, s1, s2] = this.arcadeInfo.children;
    Game.PixelText.set(b, 'ARCADE', { scale: 4 });
    Game.PixelText.set(s1, '3 adversários e, no fim, a sua Sombra.', { scale: 2, wrap: 190 });
    Game.PixelText.set(s2, 'Adversários e stages definidos pelo arcade.', { scale: 2, wrap: 190 });
    if (this.plates) for (const s of ['p1', 'p2']) Game.PixelText.set(this.plates[s].ok, 'PRONTO', { scale: 2, shadow: null, tight: true });
  }

  makeCell(key, i) {
    const ch = Game.characters[key];
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'cs-cell';
    b.setAttribute('role', 'option');
    b.setAttribute('aria-label', ch.name);
    b.appendChild(this.piece('celula_personagem', 'cs-fill'));
    const c = document.createElement('canvas');
    c.className = 'cs-face';
    const r = this.retrato(key);
    c.width = r.face[2];
    c.height = r.face[3];
    const ctx = c.getContext('2d');
    ctx.imageSmoothingEnabled = false;
    const img = this.sheetOf(key).image;
    ctx.drawImage(img, r.face[0], r.face[1], r.face[2], r.face[3], 0, 0, r.face[2], r.face[3]);
    b.appendChild(c);
    b.addEventListener('pointermove', (e) => {
      if (e.pointerType && e.pointerType !== 'mouse') return; // no toque: 1º toque destaca, 2º confirma
      const slot = this.slotOf(this.current());
      if (!slot || this.isBusy() || this.cur[slot] === i) return;
      this.moveTo(slot, i);
    });
    b.addEventListener('click', (e) => {
      const slot = this.slotOf(this.current());
      if (!slot || this.isBusy()) return;
      if (this.cur[slot] === i) this.confirm(); // tocar de novo no destacado confirma
      else this.moveTo(slot, i);
      if (e.detail > 0) b.blur();
    });
    this.grid.appendChild(b);
    return { key, el: b };
  }

  makeMark() {
    const m = this.piece('cursor_confirmado', 'cs-mark');
    const tag = document.createElement('b');
    m.appendChild(tag);
    return { el: m, tag };
  }

  /** Recortes do retrato: os do build (KZ_RETRATOS) ou, para um lutador novo, a partir do rosto do HUD. */
  retrato(key) {
    const r = Game.KZ_RETRATOS && Game.KZ_RETRATOS[key];
    if (r) return r;
    const ch = Game.characters[key];
    const d = Game.sprites[ch.sprite];
    const dens = d.density || 1;
    const sheet = this.sheetOf(key);
    const { sx, sy } = sheet.src(ch.portrait.frame || 0);
    const s = ch.portrait.size * dens;
    const x = sx + ch.portrait.x * dens;
    const y = sy + ch.portrait.y * dens;
    const yy = Math.round(y);
    return { bust: [Math.max(sx, Math.round(x - s * 0.4)), yy, Math.round(s * 1.8), Math.round(s * 1.6)], face: [Math.round(x - s * 0.2), yy, Math.round(s * 1.4), Math.round(s * 1.23)] };
  }

  sheetOf(key) {
    if (!this.sheets[key]) this.sheets[key] = new Game.SpriteSheet(Game.sprites[Game.characters[key].sprite]);
    return this.sheets[key];
  }

  /**
   * Grade que se adapta ao elenco: escolhe colunas e escala da célula (até o tamanho real) para caber
   * no painel; com muitos lutadores, a grade rola (a fileira do cursor fica sempre à vista).
   */
  layoutGrid() {
    const n = this.keys.length;
    const maxW = this.tall ? 860 : 640;
    const maxH = 372;
    const pad = { x: 8, y: 14 };
    const gap = 4;
    let best = null;
    for (let cols = 3; cols <= Math.max(3, n); cols++) {
      const rows = Math.ceil(n / cols);
      const s = Math.min(1, (maxW - 2 * pad.x - (cols - 1) * gap) / (cols * 128), (maxH - 2 * pad.y - (rows - 1) * gap) / (rows * 112));
      if (!best || s > best.s + 1e-6) best = { cols, rows, s };
    }
    let { cols, rows, s } = best;
    let visible = rows;
    if (s < 0.62) {
      s = 0.62;
      cols = Math.floor((maxW - 2 * pad.x + gap) / (128 * s + gap));
      rows = Math.ceil(n / cols);
      visible = Math.floor((maxH - 2 * pad.y + gap) / (112 * s + gap));
    }
    const cw = 128 * s;
    const chh = 112 * s;
    const w = Math.round(2 * pad.x + cols * cw + (cols - 1) * gap);
    const h = Math.round(2 * pad.y + Math.min(rows, visible) * chh + (Math.min(rows, visible) - 1) * gap);
    this.gridInfo = { cols, rows, s, visible, cw, chh, gap, pad, w, h, scroll: 0 };
    this.grid.style.transform = '';
    this.cells.forEach((c, i) => {
      const row = Math.floor(i / cols);
      const inRow = row === rows - 1 ? n - row * cols : cols;
      const off = ((cols - inRow) * (cw + gap)) / 2; // última fileira centralizada
      c.row = row;
      c.x = pad.x + off + (i % cols) * (cw + gap);
      c.y = pad.y + row * (chh + gap);
      c.el.style.left = c.x + 'px';
      c.el.style.top = c.y + 'px';
      c.el.style.transform = 'scale(' + s + ')';
    });
    this.gridPanel.style.width = w + 'px';
    this.gridPanel.style.height = h + 'px';
    const G = this.geo();
    this.gridPanel.style.left = Math.round(G.cx - w / 2) + 'px';
    this.gridPanel.style.top = G.grid + 'px';
  }

  /**
   * Arranjo do palco: deitado (1648×928, o da referência) ou em pé (928×1648, celular): as mesmas peças,
   * empilhadas — retratos e lutadores em cima, grade, STAGE e DIFICULDADE embaixo.
   */
  geo() {
    const L = this.L;
    const m = this.mode;
    if (!this.tall) {
      return {
        W: 1648, H: 928, cx: 824, grid: L.roster_panel[1], title: L.title,
        stage: [L.stage_panel[0], m === 'versus' ? 566 : L.stage_panel[1]],
        diff: [L.difficulty_panel[0], m === 'arcade' ? 580 : L.difficulty_panel[1]],
        plates: { p1: L.p1_nameplate, p2: L.p2_nameplate }, bar: L.commands,
        bust: { p1: 270, p2: 1648 - 270, top: 40, h: 600 },
        // retrato gigante (como a referência): rosto virado para o centro, cortado pela borda da tela;
        // front = onde fica a frente do retrato do P1 (o do P2 é o espelho), atrás da grade
        por: { artH: 940, artTop: -6, bustH: 760, bustTop: 40, bustFront: 590 },
        // pés do lutador = centro do topo da base; a base fica inteira acima da placa de nome
        feet: { p1: [372, 684], p2: [1648 - 372, 684] },
        ks: 10, ped: 3.5, side: [1150, 250],
      };
    }
    return {
      W: 928, H: 1648, cx: 464, grid: 830, title: [188, 34, 552, 72],
      stage: [189, m === 'versus' ? 1300 : 1222], diff: [174, m === 'arcade' ? 1270 : 1420],
      plates: { p1: [16, 700, 376, 88], p2: [536, 700, 376, 88] }, bar: null,
      bust: { p1: 220, p2: 928 - 220, top: 130, h: 430 },
      por: { artH: 580, artTop: 130, bustH: 470, bustTop: 120, bustFront: 480 },
      feet: { p1: [244, 650], p2: [928 - 244, 650] }, ks: 8, ped: 3.2, side: [500, 320],
    };
  }

  /** Posiciona tudo conforme o modo e a orientação (chamado ao abrir e quando a tela gira). */
  applyLayout() {
    const G = this.geo();
    this.root.classList.toggle('is-tall', this.tall);
    this.at(this.title, G.title[0], G.title[1]);
    this.layoutGrid();
    this.at(this.stagePanel, G.stage[0], G.stage[1]);
    this.at(this.diffPanel, G.diff[0], G.diff[1]);
    for (const slot of ['p1', 'p2']) this.at(this.plates[slot].el, G.plates[slot][0], G.plates[slot][1]);
    this.bar.hidden = !G.bar;
    if (G.bar) this.at(this.bar, G.bar[0], G.bar[1]);
    this.at(this.pending, G.side[0], G.side[1]);
    this.at(this.arcadeInfo, G.side[0], G.side[1]);
    this.stepLine.hidden = !this.tall;
  }

  /* ---------------------------------------------------------------- etapas */
  static STEPS = { cpu: ['p1', 'p2', 'stage', 'level'], versus: ['p1', 'p2', 'stage'], arcade: ['p1', 'level'] };

  current() {
    return this.steps[this.step];
  }

  slotOf(step) {
    return step === 'p1' || step === 'p2' ? step : null;
  }

  label(slot) {
    if (slot === 'p1') return 'P1';
    return this.mode === 'versus' ? 'P2' : 'CPU';
  }

  isBusy() {
    return this.phase !== 'idle' || performance.now() < this.busyUntil || this.bgWipe.busy;
  }

  /** Abre já montada (atrás da transição); sel: escolha anterior (lutadores, mapa, dificuldade). */
  open(mode, sel = {}) {
    this.mode = Game.CharSelect.STEPS[mode] ? mode : 'cpu';
    this.steps = Game.CharSelect.STEPS[this.mode];
    this.step = 0;
    this.lock = { p1: false, p2: false, stage: false };
    const idx = (k, d) => Math.max(0, this.keys.indexOf(Game.characters[k] ? k : d));
    this.cur.p1 = idx(sel.char, this.keys[0]);
    this.cur.p2 = idx(sel.p2, this.keys[1]);
    this.stageIdx = Math.max(0, this.stages.indexOf(Game.stages[sel.stage] ? sel.stage : 'campo'));
    this.level = ['easy', 'normal', 'hard'].includes(sel.level) ? sel.level : 'normal';
    this.side = { p1: this.sideState(), p2: this.sideState() };
    this.root.dataset.mode = this.mode;
    this.tall = window.innerHeight > window.innerWidth * 1.1;
    this.root.classList.remove('is-go', 'is-enter', 'is-leave');
    this.phase = 'idle';
    this.root.hidden = false;
    this.bgWipe.stop();
    for (const inp of Object.values(this.inputs)) inp.clearPresses();
    this.opts.onStage(this.stages[this.stageIdx]);
    this.layoutMode();
    this.render();
    this.sizeArt();
  }

  close() {
    this.root.hidden = true;
    this.phase = 'closed';
    this.root.classList.remove('is-enter', 'is-leave', 'is-go');
    this.bgWipe.stop();
    if (this.root.contains(document.activeElement)) document.activeElement.blur();
  }

  /** Entrada (com a transição revelando): título e grade, retratos pelas laterais, placas e painéis. */
  enter() {
    this.phase = 'enter';
    this.phaseT = 0;
    this.root.classList.remove('is-leave');
    this.root.classList.add('is-enter');
  }

  leave() {
    this.phase = 'leave';
    this.phaseT = 0;
    this.root.classList.remove('is-enter');
    this.root.classList.add('is-leave');
  }

  /** Posições que mudam por modo: sem dificuldade no 2P, sem stage no arcade (o resto se reequilibra). */
  layoutMode() {
    const L = this.L;
    const m = this.mode;
    this.stagePanel.hidden = m === 'arcade';
    this.diffPanel.hidden = m === 'versus';
    this.applyLayout();
    this.plates.p2.el.hidden = m === 'arcade';
    this.arcadeInfo.hidden = m !== 'arcade';
    this.setPiece(this.plates.p2.badge, m === 'versus' ? 'badge_p2' : 'badge_cpu');
    this.plates.p2.badge.style.top = '3px';
    this.plates.p2.badge.style.left = L.p2_nameplate[2] - 148 + 'px';
    Game.PixelText.set(this.pending.querySelector('b'), this.label('p2'), { scale: 7, color: '#d8cfc8', outline: true });
  }

  /** Move o cursor da vez (com a animação lateral do retrato e do lutador). */
  moveTo(slot, i) {
    const n = this.keys.length;
    this.cur[slot] = ((i % n) + n) % n;
    Game.Sound.play('select');
    this.render();
    // com o foco numa célula (Tab), o foco anda junto: Enter aperta a célula destacada
    const f = document.activeElement;
    if (f && f.classList.contains('cs-cell') && this.root.contains(f)) this.cells[this.cur[slot]].el.focus({ preventScroll: true });
  }

  /** Setas na grade: ← → anda pela lista; ↑ ↓ vai à fileira de cima/baixo (célula mais próxima). */
  nav(slot, dx, dy) {
    const i = this.cur[slot];
    if (dx) return this.moveTo(slot, i + dx);
    const g = this.gridInfo;
    const me = this.cells[i];
    const row = (me.row + dy + g.rows) % g.rows;
    let best = i;
    let bd = Infinity;
    this.cells.forEach((c, j) => {
      if (c.row !== row) return;
      const d = Math.abs(c.x - me.x);
      if (d < bd) { bd = d; best = j; }
    });
    return this.moveTo(slot, best);
  }

  shiftStage(d) {
    const n = this.stages.length;
    this.stageIdx = (this.stageIdx + d + n) % n;
    const key = this.stages[this.stageIdx];
    Game.Sound.play('select');
    // troca em blocos de pixels: cobre o fundo, troca mapa e nome no meio e revela (a miniatura acompanha)
    this.bgWipe.run('cover', 'blocks', 110, () => {
      this.opts.onStage(key);
      this.renderStage();
      this.bgWipe.run('uncover', 'blocks', 130);
    });
  }

  stepLevel(d) {
    const L = ['easy', 'normal', 'hard'];
    const i = Math.max(0, Math.min(2, L.indexOf(this.level) + d));
    if (L[i] !== this.level) this.setLevel(L[i]);
  }

  setLevel(lv) {
    this.level = lv;
    Game.Sound.play('select');
    this.render();
    const b = this.levelBtns.find((x) => x.dataset.level === lv);
    if (b) Game.CharSelect.replay(b, 'is-press'); // o botão escolhido afunda 2 pixels e volta
  }

  confirm() {
    const st = this.current();
    Game.Sound.unlock();
    Game.Sound.play('confirm');
    this.busyUntil = performance.now() + 220; // a mesma confirmação não passa duas etapas
    for (const inp of Object.values(this.inputs)) inp.clearPresses();
    if (st === 'p1' || st === 'p2') {
      this.lock[st] = true;
      const s = this.side[st];
      s.pop = 0.24;
      const ch = Game.characters[this.keys[this.cur[st]]];
      // pose de vitória curta, se o lutador tiver uma, e volta para a guarda
      if (ch.anims.win && Game.sprites[ch.sprite].animations[ch.anims.win] && s.anim) {
        s.anim.play(ch.anims.win, true);
        s.win = 0.75;
      }
    } else if (st === 'stage') {
      this.lock.stage = true;
    }
    if (this.step >= this.steps.length - 1) {
      this.go();
      return;
    }
    this.step += 1;
    this.render();
  }

  /** Esc: desfaz a última confirmação (na primeira etapa, volta para o submenu LUTAR). */
  back() {
    Game.Sound.play('select');
    for (const inp of Object.values(this.inputs)) inp.clearPresses();
    if (this.step === 0) {
      this.opts.onBack();
      return;
    }
    this.step -= 1;
    const st = this.current();
    if (st === 'p1' || st === 'p2') this.lock[st] = false;
    if (st === 'stage') this.lock.stage = false;
    this.busyUntil = performance.now() + 160;
    this.render();
  }

  /** Tudo confirmado: destaque curto dos dois e a partida começa (o app faz a transição em blocos). */
  go() {
    this.phase = 'go';
    this.phaseT = 0;
    this.root.classList.add('is-go');
    for (const slot of ['p1', 'p2']) {
      const s = this.side[slot];
      const ch = s.key && Game.characters[s.key];
      if (ch && s.anim && ch.anims.win && Game.sprites[ch.sprite].animations[ch.anims.win] && s.win <= 0) {
        s.anim.play(ch.anims.win, true);
        s.win = 0.6;
      }
    }
    this.render();
  }

  selection() {
    const sel = { char: this.keys[this.cur.p1], level: this.level, stage: this.stages[this.stageIdx] };
    if (this.mode !== 'arcade') sel.p2 = this.keys[this.cur.p2];
    sel.mode = { cpu: 'cpu', versus: 'versus', arcade: 'arcade' }[this.mode];
    return sel;
  }

  /* ---------------------------------------------------------------- tela */
  render() {
    const st = this.current();
    const slot = this.slotOf(st);
    this.root.dataset.step = st;
    // cursor da vez (P1, P2 ou CPU) e as marcas dos confirmados
    const label = slot ? this.label(slot) : null;
    if (slot) {
      this.setPiece(this.cursor, label === 'P1' ? 'cursor_p1' : label === 'P2' ? 'cursor_p2' : 'cursor_cpu');
      const cell = this.cells[this.cur[slot]].el;
      if (this.cursor.parentNode !== cell) {
        cell.appendChild(this.cursor);
        // cursor chega na célula fechando em 3 passos; o rosto da célula dá um pulinho
        Game.CharSelect.replay(this.cursor, 'is-move');
        Game.CharSelect.replay(cell, 'is-hop');
      }
      this.cursor.hidden = false;
      this.cells.forEach((c, i) => c.el.setAttribute('aria-selected', String(i === this.cur[slot])));
      this.scrollTo(this.cur[slot]);
    } else {
      this.cursor.hidden = true;
    }
    for (const s of ['p1', 'p2']) {
      const m = this.marks[s];
      const on = this.lock[s];
      m.el.hidden = !on;
      Game.PixelText.set(m.tag, this.label(s), { scale: 2, shadow: null, tight: true });
      m.el.classList.toggle('is-p2', s === 'p2');
      if (on) {
        const cell = this.cells[this.cur[s]].el;
        if (m.el.parentNode !== cell) cell.appendChild(m.el);
      }
    }
    // lados: o P1 aparece desde o começo; o segundo, só quando chega a vez dele
    const p2Visible = this.mode !== 'arcade' && (this.lock.p1 || st !== 'p1');
    this.showSide('p1', this.keys[this.cur.p1], true);
    this.showSide('p2', this.keys[this.cur.p2], p2Visible);
    this.pending.hidden = this.mode === 'arcade' || p2Visible;
    for (const s of ['p1', 'p2']) {
      const p = this.plates[s];
      const key = this.keys[this.cur[s]];
      const vis = s === 'p1' || p2Visible;
      const chn = Game.characters[key];
      // nome que cabe na placa (o curto, se o completo for comprido)
      const nm = vis ? (chn.name.length > 10 && chn.short ? chn.short : chn.name).toUpperCase() : '———';
      if (p.name.ptSr && p.name.ptSr.textContent !== nm) Game.CharSelect.replay(p.name, s === 'p1' ? 'is-in-l' : 'is-in-r');
      Game.PixelText.set(p.name, nm, { scale: 3 });
      p.el.classList.toggle('is-ok', this.lock[s]);
      p.el.classList.toggle('is-turn', st === s);
    }
    // painéis: o da vez aceso, os que ainda não chegaram escurecidos
    const reached = (name) => this.steps.indexOf(name) <= this.step;
    this.gridPanel.classList.toggle('is-dim', !slot);
    this.stagePanel.classList.toggle('is-dim', !reached('stage'));
    this.stagePanel.classList.toggle('is-turn', st === 'stage');
    this.stagePanel.classList.toggle('is-ok', this.lock.stage);
    this.diffPanel.classList.toggle('is-dim', !reached('level'));
    this.diffPanel.classList.toggle('is-turn', st === 'level');
    this.levelBtns.forEach((b) => {
      const on = b.dataset.level === this.level;
      this.setPiece(b, 'botao_' + b.dataset.name + (on ? '_selecionado' : '_normal'));
      b.setAttribute('aria-pressed', String(on));
    });
    this.renderStage();
    this.renderBar();
  }

  renderStage() {
    const key = this.stages[this.stageIdx];
    Game.PixelText.set(this.stageName.firstChild, Game.stages[key].name.toUpperCase(), { scale: 2, shadow: '#000000' });
  }

  /** Lado do retrato: troca com animação lateral (retrato e lutador entram de fora para dentro). */
  showSide(slot, key, visible) {
    const s = this.side[slot];
    if (!visible) {
      s.show = false;
      s.key = null;
      return;
    }
    if (s.key === key && s.show) return;
    const ch = Game.characters[key];
    s.key = key;
    s.show = true;
    s.slideT = 0;
    s.win = 0;
    s.anim = new Game.Animator(Game.sprites[ch.sprite]);
    s.anim.play(ch.anims.idle || 'idle');
  }

  scrollTo(i) {
    const g = this.gridInfo;
    if (g.rows <= g.visible) return;
    const row = this.cells[i].row;
    if (row < g.scroll) g.scroll = row;
    if (row >= g.scroll + g.visible) g.scroll = row - g.visible + 1;
    this.grid.style.transform = 'translateY(' + -g.scroll * (g.chh + g.gap) + 'px)';
  }

  /** Barra de comandos: etapa da vez e as teclas que valem nela. */
  renderBar() {
    const st = this.current();
    const v = this.mode === 'versus';
    const touch = document.body.classList.contains('touch-mode');
    const step = {
      p1: 'P1 · ESCOLHA SEU LUTADOR',
      p2: v ? 'P2 · ESCOLHA SEU LUTADOR' : 'CPU · ESCOLHA O ADVERSÁRIO',
      stage: 'STAGE · ESCOLHA O MAPA',
      level: 'DIFICULDADE · ESCOLHA E CONFIRME',
    }[st];
    let keys;
    if (touch) {
      keys = [[null, st === 'stage' ? 'toque nas setas e na prévia' : 'toque para escolher, de novo para confirmar']];
    } else if (v && st === 'p1') {
      keys = [['W A S D', 'navegar'], ['F', 'confirmar'], ['G', 'voltar']];
    } else if (v && st === 'p2') {
      keys = [['← ↑ ↓ →', 'navegar'], ['K', 'confirmar'], ['L', 'voltar']];
    } else if (st === 'stage') {
      keys = [['← →', 'trocar stage'], ['Enter', 'confirmar'], ['Esc', 'voltar']];
    } else if (st === 'level') {
      keys = [['← →', 'dificuldade'], ['Enter', 'lutar!'], ['Esc', 'voltar']];
    } else {
      keys = [['← ↑ ↓ →', 'navegar'], ['Enter', 'confirmar'], ['Esc', 'voltar']];
    }
    Game.PixelText.set(this.stepLine, step, { scale: 2 });
    const sig = step + '|' + JSON.stringify(keys) + '|' + Game.PixelText.gen;
    if (sig === this.barSig) return;
    this.barSig = sig;
    const box = this.barIn;
    box.replaceChildren();
    const lab = document.createElement('b');
    lab.className = 'cs-step';
    box.appendChild(lab);
    Game.PixelText.set(lab, step, { scale: 2 });
    for (const [k, txt] of keys) {
      if (k) {
        const key = this.piece(k.length > 2 ? 'tecla_larga_sem_texto' : 'tecla_sem_texto', 'cs-key');
        box.appendChild(key);
        Game.PixelText.set(key, k.toUpperCase(), { scale: 2, shadow: null });
      }
      const t = document.createElement('span');
      box.appendChild(t);
      Game.PixelText.set(t, txt.toUpperCase(), { scale: 2 });
    }
  }

  /* ---------------------------------------------------------------- laço */
  /** Quais entradas a etapa ouve: no 2P, cada jogador só nas próprias teclas/controle. */
  sources() {
    const st = this.current();
    const I = this.inputs;
    if (this.mode === 'versus') {
      const p1 = { inp: I.p1, ok: ['punch', 'confirm'], back: ['special', 'back'], nav: true };
      const p2 = { inp: I.p2, ok: ['punch', 'confirm'], back: ['special', 'back'], nav: true };
      if (st === 'p1') return [p1];
      if (st === 'p2') return [p2];
      return [{ inp: I.main, ok: ['confirm'], back: ['back'], nav: true }, p1, p2];
    }
    return [{ inp: I.main, ok: ['confirm'], back: ['back'], nav: true }];
  }

  frame(dt) {
    if (!this.isOpen) return;
    this.time += dt;
    this.phaseT += dt;
    this.bgWipe.frame(performance.now());
    if (this.phase === 'enter' && this.phaseT > 0.36) {
      this.phase = 'idle';
      this.root.classList.remove('is-enter');
    }
    if (this.phase === 'go' && this.phaseT > 0.38) {
      this.phase = 'done';
      this.opts.onStart(this.selection());
    }
    this.handleInput();
    this.draw(dt);
  }

  handleInput() {
    const I = this.inputs;
    const all = [I.main, I.p1, I.p2];
    // Esc do teclado vale para os dois (é a tecla de voltar do jogo inteiro)
    const esc = I.main.consumePress('pause');
    if (this.isBusy()) {
      for (const inp of all) inp.clearPresses();
      return;
    }
    const st = this.current();
    const slot = this.slotOf(st);
    let ok = false;
    let back = esc;
    let dx = 0;
    let dy = 0;
    for (const s of this.sources()) {
      for (const a of s.ok) ok = s.inp.consumePress(a) || ok;
      for (const a of s.back) back = s.inp.consumePress(a) || back;
      if (s.nav) {
        dx += (s.inp.consumePress('right') ? 1 : 0) - (s.inp.consumePress('left') ? 1 : 0);
        dy += (s.inp.consumePress('down') ? 1 : 0) - (s.inp.consumePress('up') ? 1 : 0);
      }
    }
    for (const inp of all) inp.clearPresses(); // o que não é da etapa não fica guardado para depois
    dx = Math.sign(dx);
    dy = Math.sign(dy);
    if (ok) return this.confirm(); // Start do controle manda pausa e confirmar juntos: confirmar ganha
    if (back) return this.back();
    if (slot && (dx || dy)) return this.nav(slot, dx, dy);
    if (st === 'stage' && dx) return this.shiftStage(dx);
    if (st === 'level' && dx) this.stepLevel(dx);
    return undefined;
  }

  /** O canvas dos retratos tem os pixels da tela (desenho nítido) e cobre a tela toda; o palco fica no meio. */
  sizeArt() {
    const tall = window.innerHeight > window.innerWidth * 1.1;
    if (tall !== this.tall) {
      this.tall = tall;
      if (this.steps.length) this.applyLayout();
    }
    const G = this.geo();
    const k = parseFloat(document.documentElement.style.getPropertyValue(tall ? '--cs-tall' : '--cs')) || 0.7;
    const dpr = window.devicePixelRatio || 1;
    const w = Math.round((this.root.clientWidth || G.W * k) * dpr);
    const h = Math.round((this.root.clientHeight || G.H * k) * dpr);
    if (this.art.width !== w || this.art.height !== h) {
      this.art.width = w;
      this.art.height = h;
    }
    this.px = k * dpr; // pixels do canvas por pixel do palco
    this.ox = Math.round((w - G.W * this.px) / 2); // canto do palco dentro do canvas
    this.oy = Math.round((h - G.H * this.px) / 2);
    this.wallL = -this.ox / this.px; // paredes (bordas da tela) em pixels do palco
    this.wallR = G.W + this.ox / this.px;
  }

  /** Busto do retrato em pixels da arte, com a base sumindo em pontilhado (sem degradê nem desfoque). */
  bustOf(key) {
    const art = Game.characters[key].art;
    const ak = art && art.src && this.tall ? key + ':alto' : key; // em pé o topo da arte aparece e some em degraus
    if (this.busts[ak]) return this.busts[ak];
    if (art && art.src) {
      const im = Game.CharSelect.image(art.src);
      if (!im.complete) return null;            // ainda carregando
      if (im.naturalWidth) {
        this.busts[ak] = Game.CharSelect.artCanvas(im, art, this.tall);
        return this.busts[ak];
      }
      // arte que falhou: segue com o recorte do sprite
    }
    const r = this.retrato(key);
    let custom = r.src ? Game.CharSelect.image(r.src) : null;
    if (custom && custom.complete && !custom.naturalWidth) custom = null;   // arte própria falhou: usa o recorte do sprite
    if (custom && !custom.complete) return null;                           // ainda carregando
    const [bx, by, bw, bh] = r.bust;
    const c = document.createElement('canvas');
    c.width = custom ? custom.width || 1 : bw;
    c.height = custom ? custom.height || 1 : bh;
    const ctx = c.getContext('2d');
    ctx.imageSmoothingEnabled = false;
    if (custom) {
      ctx.drawImage(custom, 0, 0);
    } else {
      ctx.drawImage(this.sheetOf(key).image, bx, by, bw, bh, 0, 0, bw, bh);
      // base some em degraus (uma fileira de pixels da arte por degrau): nada de degradê liso
      const fade = Math.max(3, Math.round(bh * 0.28));
      ctx.globalCompositeOperation = 'destination-out';
      for (let i = 0; i < fade; i++) {
        ctx.fillStyle = 'rgba(0,0,0,' + ((i + 1) / (fade + 1)).toFixed(3) + ')';
        ctx.fillRect(0, bh - fade + i, bw, 1);
      }
      ctx.globalCompositeOperation = 'source-over';
    }
    this.busts[key] = c;
    return c;
  }

  /**
   * Arte de retrato (ch.art = { src, facing: 'left'|'right', cut: 'front'|'back' }), virada de modo que o
   * lado cortado da imagem fique à esquerda: no P1 ele encosta na parede (borda da tela) e no P2, espelhado,
   * na parede da direita. cut: de que lado a imagem foi cortada — 'front' (atravessa o rosto, como a do
   * Madara: o rosto fica colado na parede) ou 'back' (atrás da cabeça, como na referência).
   */
  static artCanvas(im, art, fadeTop = false) {
    const c = document.createElement('canvas');
    c.width = im.naturalWidth;
    c.height = im.naturalHeight;
    const ctx = c.getContext('2d');
    ctx.imageSmoothingEnabled = false;
    const cut = art.cut || 'front';
    if ((art.facing === 'left') !== (cut === 'front')) {
      ctx.translate(c.width, 0);
      ctx.scale(-1, 1);
    }
    ctx.drawImage(im, 0, 0);
    // topo da arte (cabelo cortado reto) some em 4 degraus quando aparece (celular, abaixo do título)
    if (fadeTop) {
      const band = Math.max(4, Math.round(c.height * 0.1));
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.globalCompositeOperation = 'destination-out';
      for (let i = 0; i < 4; i++) {
        ctx.fillStyle = 'rgba(0,0,0,' + (1 - i / 4) + ')';
        ctx.fillRect(0, Math.round((band * i) / 4), c.width, Math.round((band * (i + 1)) / 4) - Math.round((band * i) / 4));
      }
      ctx.globalCompositeOperation = 'source-over';
    }
    c.isArt = true;
    c.cut = cut;
    return c;
  }

  /**
   * Base do lutador na seleção (pixel art desenhada pixel a pixel): disco de pedra visto de cima, com
   * anel e faixa na cor do tema — apagados (cor escura do tema) até o jogador confirmar, acesos depois.
   * cx/cy = centro do topo, onde ficam os pés.
   */
  static pedestal(t, lit) {
    const cache = (Game.CharSelect.peds = Game.CharSelect.peds || {});
    const key = t.id + (lit ? ':aceso' : ':apagado');
    if (cache[key]) return cache[key];
    const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
    const mix = (a, b, f) => a.map((v, i) => Math.round(v + (b[i] - v) * f));
    const accent = hex(t.accent);
    const accent2 = hex(t.accent2);
    const deep = hex(t.deep);
    const black = [7, 4, 10];
    const stone = mix([58, 50, 66], deep, 0.22);
    const W = 74;
    const H = 26;
    const cx = W / 2;
    const cy = 9.5;
    const rx = 35;
    const ry = 8;
    const D = 6; // altura da lateral
    const half = (px) => {
      const u = (px - cx) / rx;
      return u * u > 1 ? -1 : Math.sqrt(1 - u * u) * ry;
    };
    const inShape = (x, y) => {
      if (x < 0 || y < 0 || x >= W || y >= H) return false;
      const e = half(x + 0.5);
      return e >= 0 && y + 0.5 >= cy - e && y + 0.5 <= cy + D + e;
    };
    const inTop = (x, y) => {
      const e = half(x + 0.5);
      return e >= 0 && Math.abs(y + 0.5 - cy) <= e;
    };
    const c = document.createElement('canvas');
    c.width = W;
    c.height = H;
    const ctx = c.getContext('2d');
    const img = ctx.createImageData(W, H);
    for (let y = 0; y < H; y++) {
      for (let x = 0; x < W; x++) {
        let col = null;
        const px = x + 0.5;
        const py = y + 0.5;
        if (inShape(x, y)) {
          const hx = (px - cx) / rx;
          if (inTop(x, y)) {
            const v = ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2;
            col = v < 0.46 ? mix(stone, black, 0.16) : stone;
            const ring = v >= 0.46 && v <= 0.6;
            if (ring) col = lit ? accent : mix(deep, stone, 0.3);
            if (ring && lit && py < cy) col = mix(accent, accent2, 0.45);
            if (!inTop(x, y - 1) && py < cy) col = mix([138, 125, 146], accent2, 0.3); // borda de cima (luz)
            else if (!inTop(x, y + 1)) col = mix([96, 84, 104], accent2, 0.12); // quina da frente
            if (hx < -0.7 && v > 0.62) col = mix(col, [255, 255, 255], 0.08);
          } else {
            const depth = py - (cy + half(px)); // 0 no alto da lateral, D embaixo
            col = mix([40, 32, 46], deep, 0.2);
            if (depth >= 2 && depth < 3.2) col = lit ? accent : deep;
            if (depth >= D - 1) col = mix(col, black, 0.45);
            if (hx < -0.55) col = mix(col, [255, 255, 255], 0.1);
            else if (hx > 0.55) col = mix(col, black, 0.25);
          }
        } else if (inShape(x - 1, y) || inShape(x + 1, y) || inShape(x, y - 1) || inShape(x, y + 1)) {
          col = black; // contorno de 1 pixel
        }
        if (!col) continue;
        const i = (y * W + x) * 4;
        img.data[i] = col[0];
        img.data[i + 1] = col[1];
        img.data[i + 2] = col[2];
        img.data[i + 3] = 255;
      }
    }
    ctx.putImageData(img, 0, 0);
    c.cx = cx;
    c.cy = cy;
    cache[key] = c;
    return c;
  }

  /** Reinicia uma animação de CSS (tira a classe, força o layout, põe de novo). */
  static replay(el, cls) {
    el.classList.remove(cls);
    void el.offsetWidth;
    el.classList.add(cls);
  }

  /** Cópia ampliada m× sem suavizar (guardada na própria arte; refeita só quando m muda). */
  static upscaled(c, m) {
    if (m <= 1) return c;
    if (c.up && c.up.m === m) return c.up.c;
    const u = document.createElement('canvas');
    u.width = c.width * m;
    u.height = c.height * m;
    const x = u.getContext('2d');
    x.imageSmoothingEnabled = false;
    x.drawImage(c, 0, 0, u.width, u.height);
    c.up = { m, c: u };
    return u;
  }

  static image(src) {
    Game.CharSelect._imgs = Game.CharSelect._imgs || {};
    if (!Game.CharSelect._imgs[src]) {
      const im = new Image();
      im.src = src;
      Game.CharSelect._imgs[src] = im;
    }
    return Game.CharSelect._imgs[src];
  }

  draw(dt) {
    this.sizeArt();
    const ctx = this.artCtx;
    const k = this.px;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, this.art.width, this.art.height);
    ctx.imageSmoothingEnabled = false;
    const G = this.geo();
    const ox = this.ox;
    const oy = this.oy;
    const snap = (v) => Math.round(v * k) / k;
    // entrada/saída da tela: os lados entram pelas bordas depois do título e da grade
    const enter = this.phase === 'enter' ? Math.min(1, Math.max(0, (this.phaseT - 0.06) / 0.18)) : this.phase === 'leave' ? Math.max(0, 1 - this.phaseT / 0.12) : 1;
    for (const slot of ['p1', 'p2']) {
      const s = this.side[slot];
      if (!s.show) continue;
      s.slideT = Math.min(1, s.slideT + dt / 0.14);
      if (s.pop > 0) s.pop = Math.max(0, s.pop - dt);
      const ch = Game.characters[s.key];
      // vitória curta ao confirmar, depois volta à guarda/idle
      if (s.win > 0) {
        s.win -= dt;
        if (s.win <= 0) s.anim.play(ch.anims.idle || 'idle', true);
      }
      s.anim.update(dt);
      const dir = slot === 'p1' ? -1 : 1;                    // de onde entra (borda de fora)
      const step = Math.ceil((1 - s.slideT) * 4) / 4;          // 4 passos, sem deslizar liso
      const out = (1 - enter) * 1;
      const off = dir * (step * 70 + Math.ceil(out * 6) / 6 * 520);
      // retrato gigante: base na linha das placas, rosto virado para o centro
      const bust = this.bustOf(s.key);
      if (bust) {
        // retrato gigante virado para o centro (P1 como está; P2 espelhado), cortado pela borda da tela
        const P = G.por;
        let bw;
        let bh;
        let x1; // posição do retrato do P1 (o do P2 é o espelho)
        let by;
        let src = bust;
        if (bust.isArt) {
          // a arte é pequena (pixels de verdade): amplia com vizinho-mais-próximo até o inteiro logo acima do
          // tamanho da tela e reduz suave o resto. Todos os pixels saem do mesmo tamanho, sem linhas puladas.
          bh = P.artH;
          bw = (bust.width * bh) / bust.height;
          src = Game.CharSelect.upscaled(bust, Math.max(1, Math.ceil((bh * k) / bust.height - 0.02)));
          // colado na parede (o lado cortado da arte é a borda da tela); art.hide = fração escondida atrás dela
          x1 = this.wallL - bw * (Game.characters[s.key].art.hide || 0);
          by = P.artTop;
        } else {
          const bk = Math.max(1, Math.round(P.bustH / bust.height));
          bw = bust.width * bk;
          bh = bust.height * bk;
          x1 = P.bustFront - bw;
          by = P.bustTop;
        }
        const bx = snap((slot === 'p1' ? x1 : G.W - x1 - bw) + off);
        by = snap(by);
        ctx.save();
        ctx.setTransform(k, 0, 0, k, ox, oy);
        if (src !== bust) {
          ctx.imageSmoothingEnabled = true;
          ctx.imageSmoothingQuality = 'high';
        }
        if (slot === 'p2') {
          ctx.translate(bx + bw, by);
          ctx.scale(-1, 1);
          ctx.drawImage(src, 0, 0, bw, bh);
        } else {
          ctx.drawImage(src, bx, by, bw, bh);
        }
        ctx.restore();
      }
      // lutador de corpo inteiro na frente (escala inteira igual para todos: proporções do jogo)
      const sheet = this.sheetOf(s.key);
      const def = sheet.def;
      const big = ch.body && ch.body.h ? ch.body.h / Game.config.player.hitbox.h : 1;
      const ks = big > 1 ? (G.ks / big) * 1.2 : G.ks;
      const fx = G.feet[slot][0] + off * 0.6;
      const fy = G.feet[slot][1];
      // base (suporte) onde o lutador fica em pé: pixel art nas cores do tema, acende ao confirmar
      const ped = Game.CharSelect.pedestal(Game.Kuroz.theme(), !!this.lock[slot]);
      const pp = G.ped;
      ctx.save();
      ctx.setTransform(k, 0, 0, k, ox, oy);
      ctx.imageSmoothingEnabled = true;
      ctx.imageSmoothingQuality = 'high';
      ctx.drawImage(Game.CharSelect.upscaled(ped, Math.max(1, Math.ceil(pp * k - 0.02))),
        snap(fx - ped.cx * pp), snap(fy - ped.cy * pp), ped.width * pp, ped.height * pp);
      ctx.restore();
      const hop = s.pop > 0.12 ? -10 : 0; // pulinho ao confirmar
      ctx.setTransform(k * ks, 0, 0, k * ks, ox + Math.round((fx - def.anchor.x * ks) * k), oy + Math.round((fy + hop - def.anchor.y * ks) * k));
      sheet.draw(ctx, s.anim.frame, 0, 0, slot === 'p2');
    }
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    this.drawBg();
    this.drawThumb();
  }

  /**
   * Fundo: o mapa que o jogo desenha (céu + cena, área 16:9) ampliado para cobrir a tela toda,
   * sem suavizar — em pé (celular) ou numa janela de outra proporção não sobra faixa preta.
   */
  drawBg() {
    const src = [document.getElementById('backdrop'), document.getElementById('screen')];
    const c = this.bg;
    const dpr = window.devicePixelRatio || 1;
    const w = Math.round(this.root.clientWidth * dpr);
    const h = Math.round(this.root.clientHeight * dpr);
    if (!w || !h) return;
    if (c.width !== w || c.height !== h) {
      c.width = w;
      c.height = h;
    }
    const ctx = c.getContext('2d');
    ctx.imageSmoothingEnabled = false;
    const sw = src[1].width;
    const sh = src[1].height;
    if (!sw || !sh) return;
    const s = Math.max(w / sw, h / sh);
    const dw = Math.round(sw * s);
    const dh = Math.round(sh * s);
    const dx = Math.round((w - dw) / 2);
    const dy = Math.round((h - dh) * 0.7); // em pé, mostra mais do chão que do céu
    for (const im of src) ctx.drawImage(im, dx, dy, dw, dh);
  }

  /** Miniatura: o mesmo mapa do fundo (céu + cena), recortado numa faixa; acompanha a transição. */
  drawThumb() {
    const src = [document.getElementById('backdrop'), document.getElementById('screen')];
    const c = this.thumb;
    const ctx = c.getContext('2d');
    ctx.imageSmoothingEnabled = false;
    const W = src[1].width;
    const H = src[1].height;
    if (!W || !H) return;
    const sh = Math.round((W * c.height) / c.width);
    const sy = Math.max(0, Math.min(H - sh, Math.round(H * 0.94 - sh))); // faixa com o chão e o horizonte
    for (const s of src) ctx.drawImage(s, 0, sy, W, sh, 0, 0, c.width, c.height);
    if (this.bgWipe.amount > 0) ctx.drawImage(this.bgWipe.canvas, 0, 0, c.width, c.height);
  }
};
