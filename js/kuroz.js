/*
 * KUROZ: temas da interface, cenários animados de fundo, menu principal e configurações.
 *
 *   Game.Kuroz          temas (vermelho, verde, roxo, marrom, azul), cenários e preferências
 *   Game.Scenery        fundo animado em camadas (parallax) lido dos manifestos (js/kuroz-cenarios.js)
 *   Game.TitleMenu      menu principal: LUTAR, TORNEIO, SOBREVIVÊNCIA, CAOS, DESAFIOS, TREINO, CONFIGURAÇÕES, SAIR
 *                       e o submenu LUTAR (ARCADE, VERSUS CPU, VERSUS 2P), com transição de fliperama entre os dois
 *   Game.SettingsMenu   tema, cenário, associação automática, animação, parallax, partículas, tela cheia, áudio, controles
 *
 * Os sprites vêm de assets/kuroz/menus/<tema>/ (trocar de tema = trocar a pasta). Preferências em
 * Game.Settings (localStorage).
 */
window.Game = window.Game || {};

Game.Kuroz = {
  THEMES: [
    { id: 'vermelho', name: 'Vermelho', accent: '#ff3b3b', accent2: '#ff9a8a', deep: '#7a0d14' },
    { id: 'verde', name: 'Verde', accent: '#3bd46a', accent2: '#a6f0b8', deep: '#0e5a26' },
    { id: 'roxo', name: 'Roxo', accent: '#b45cff', accent2: '#dcb4ff', deep: '#4a1678' },
    { id: 'marrom', name: 'Marrom', accent: '#c9874a', accent2: '#ecc9a2', deep: '#5a3417' },
    { id: 'azul', name: 'Azul', accent: '#3aa8ff', accent2: '#b6dcff', deep: '#0d3d78' },
  ],

  theme() {
    const t = Game.Settings.get('uiTheme');
    return Game.Kuroz.THEMES.find((x) => x.id === t) || Game.Kuroz.THEMES[0];
  },

  /** Cenário em uso: o do tema (associação automática) ou o escolhido nas configurações. */
  sceneryId() {
    const map = Game.KUROZ_MENU.associacoes;
    if (Game.Settings.get('linkScenery')) return map[Game.Kuroz.theme().id];
    const s = Game.Settings.get('scenery');
    return Game.KUROZ_SCENERIES[s] ? s : map[Game.Kuroz.theme().id];
  },

  /**
   * Animações e transições: escolha do jogador nas configurações (ligadas por padrão). Antes seguiam a
   * opção "menos movimento" do sistema, e em quem a tem ligada (comum no Linux com as animações da área
   * de trabalho desligadas) as transições simplesmente não aconteciam.
   */
  motion() {
    return Game.Settings.get('motion') !== false;
  },

  /** Fundo animado: escolha do jogador; sem escolha, segue as animações. */
  animated() {
    const v = Game.Settings.get('bgAnimated');
    if (v === true || v === false) return v;
    return Game.Kuroz.motion();
  },

  /** Classe no <html> para o CSS: html.reduce-motion corta as animações (só quando o jogador escolhe). */
  applyMotion() {
    document.documentElement.classList.toggle('reduce-motion', !Game.Kuroz.motion());
  },

  sprite(name) {
    return 'assets/kuroz/menus/' + Game.Kuroz.theme().id + '/' + name;
  },

  /** Cores do tema nas telas do jogo (destaques, seleção) e o logo da seleção de lutador. */
  applyTheme() {
    const t = Game.Kuroz.theme();
    const root = document.documentElement;
    root.dataset.theme = t.id;
    root.style.setProperty('--kz-accent', t.accent);
    root.style.setProperty('--kz-accent2', t.accent2);
    root.style.setProperty('--kz-deep', t.deep);
    // seta do item da vez (endereço completo: url() numa variável se resolve onde é usada, no css/)
    root.style.setProperty('--kz-cursor', 'url("' + new URL(Game.Kuroz.sprite('cursor_menu.png'), document.baseURI).href + '")');
    for (const img of document.querySelectorAll('img[data-kz]')) img.src = Game.Kuroz.sprite(img.dataset.kz);
  },
};

/* ======================= Fundo animado ======================= */
Game.Scenery = class Scenery {
  constructor(canvas) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d');
    this.cache = {};         // id do cenário → { layers: [[Image]], fallback, ready }
    this.id = null;
    this.active = false;
    this.raf = 0;
    this.start = performance.now();
    this.mx = 0;             // ponteiro (-1..1), câmera segue com atraso
    this.my = 0;
    this.px = 0;
    this.py = 0;
    this.lastPointer = -1e9;
    const move = (e) => {
      const vp = Game.Viewport;
      this.mx = (2 * (e.clientX - vp.x)) / vp.w - 1;
      this.my = (2 * (e.clientY - vp.y)) / vp.h - 1;
      this.lastPointer = performance.now();
    };
    window.addEventListener('pointermove', move, { passive: true });
    window.addEventListener('pointerleave', () => { this.mx = 0; this.my = 0; });
    document.addEventListener('visibilitychange', () => this.sync());
    for (const k of ['bgAnimated', 'bgParallax', 'bgParticles', 'motion']) Game.Settings.on(k, () => this.invalidate());
    this.tick = (now) => this.frame(now);
  }

  /** Carrega só o cenário pedido (os outros ficam fora da memória). */
  load(id) {
    if (this.cache[id]) return this.cache[id].promise;
    const man = Game.KUROZ_SCENERIES[id];
    const entry = { man, layers: null, fallback: null, ready: false, failed: false };
    const img = (src) => new Promise((ok, fail) => {
      const im = new Image();
      im.onload = () => ok(im);
      im.onerror = () => fail(new Error(src));
      im.src = src;
    });
    entry.promise = Promise.all(man.layers.map((l) => Promise.all(l.files.map(img))))
      .then((layers) => { entry.layers = layers; entry.ready = true; })
      .catch(() => {
        // uma camada falhou: fundo estático do frame completo 01
        entry.failed = true;
        if (man.fallback) return img(man.fallback).then((im) => { entry.fallback = im; }).catch(() => {});
        return null;
      });
    this.cache[id] = entry;
    return entry.promise;
  }

  /** Troca o cenário (descarta os outros para não acumular imagens). */
  use(id) {
    if (!Game.KUROZ_SCENERIES[id]) return;
    if (this.id === id) return;
    this.id = id;
    for (const k of Object.keys(this.cache)) if (k !== id) delete this.cache[k];
    this.load(id).then(() => { if (this.id === id) this.invalidate(); });
    this.invalidate();
  }

  setActive(on) {
    this.active = on;
    this.canvas.hidden = !on;
    if (on) this.dirty = true;
    this.sync();
  }

  /** Um único laço de animação, só com o fundo à vista e a aba aberta. */
  sync() {
    const run = this.active && !document.hidden;
    if (run && !this.raf) this.raf = requestAnimationFrame(this.tick);
    if (!run && this.raf) {
      cancelAnimationFrame(this.raf);
      this.raf = 0;
    }
  }

  /** Algo mudou (configuração, cenário, tela): desenha de novo no próximo quadro. */
  invalidate() {
    this.dirty = true;
    this.sync();
  }

  frame(now) {
    this.raf = 0;
    const moving = Game.Kuroz.animated();
    const entry = this.cache[this.id];
    if (moving || this.dirty || !entry || !entry.ready) {
      this.draw(now);
      this.dirty = !(entry && (entry.ready || entry.fallback));
    }
    // parado (animação desligada / movimento reduzido): o laço dorme até algo mudar
    if (this.active && !document.hidden && (moving || this.dirty)) this.raf = requestAnimationFrame(this.tick);
  }

  draw(now) {
    const entry = this.cache[this.id];
    const ctx = this.ctx;
    ctx.imageSmoothingEnabled = false;
    if (!entry) return;
    const W = 480;
    const H = 270;
    if (!entry.ready) {
      if (entry.fallback) ctx.drawImage(entry.fallback, 0, 0, W, H);
      return;
    }
    const m = entry.man;
    const anim = Game.Kuroz.animated();
    const para = anim && Game.Settings.get('bgParallax');
    const parts = Game.Settings.get('bgParticles');
    const t = anim ? now - this.start : 0;
    const frame = Math.floor(t / m.frameDurationMs) % m.frameCount;
    // câmera: segue o ponteiro devagar; sem ponteiro recente (toque, teclado), balança bem de leve
    let tx = this.mx;
    let ty = this.my;
    if (now - this.lastPointer > 4000) {
      tx = Math.sin(now / 9000) * 0.6;
      ty = Math.sin(now / 13000) * 0.4;
    }
    this.px = para ? this.px + (tx - this.px) * 0.035 : 0;
    this.py = para ? this.py + (ty - this.py) * 0.035 : 0;
    const max = m.maxParallaxNativePx || { x: 8, y: 4 };
    const z = m.overscan || 1;
    const w = W * z;
    const h = H * z;
    ctx.clearRect(0, 0, W, H);
    m.layers.forEach((l, i) => {
      const particle = l.particleLayer || /brasas|vagalumes|folhas|poeira|vento/.test(l.id);
      if (particle && (!parts || !anim)) return;
      const drift = anim && l.driftAmplitudePx ? l.driftAmplitudePx * Math.sin((2 * Math.PI * t) / l.driftPeriodMs) : 0;
      const dx = Math.round((W - w) / 2 + this.px * max.x * l.parallax + drift);
      const dy = Math.round((H - h) / 2 + this.py * max.y * l.parallax);
      const imgs = entry.layers[i];
      const sh = l.sheet;
      if (sh) {
        // camada animada: os quadros estão numa folha em grade (build_kuroz.py)
        const fi = l.animated ? frame % sh.frames : 0;
        ctx.drawImage(imgs[0], (fi % sh.cols) * sh.w, Math.floor(fi / sh.cols) * sh.h, sh.w, sh.h, dx, dy, Math.ceil(w), Math.ceil(h));
      } else {
        ctx.drawImage(imgs[l.animated ? frame : 0], dx, dy, Math.ceil(w), Math.ceil(h));
      }
    });
  }
};

/* ======================= Telas com os sprites do tema ======================= */
/** Base das duas telas: escala do palco 1448×1086 (o tamanho da referência) e navegação. */
Game.KzScreen = class KzScreen {
  constructor(root, input) {
    this.root = root;
    this.input = input;
    this.index = 0;
    this.buttons = [];
    this.list = root.querySelector('.kz-list');
  }

  get isOpen() {
    return !this.root.hidden;
  }

  open(index = this.index) {
    this.root.hidden = false;
    this.index = index;
    this.input.clearPresses();
    this.render();
  }

  close() {
    this.root.hidden = true;
    if (this.root.contains(document.activeElement)) document.activeElement.blur();
  }

  /** Botão com as duas imagens do tema (normal e selecionado) empilhadas. */
  makeButton(normal, selected, label, onClick) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'kz-btn';
    b.setAttribute('role', 'menuitem');
    b.setAttribute('aria-label', label);
    for (const [cls, file] of [['kz-n', normal], ['kz-s', selected]]) {
      const im = document.createElement('img');
      im.className = cls;
      im.alt = '';
      im.draggable = false;
      im.dataset.kz = file;
      im.src = Game.Kuroz.sprite(file);
      b.appendChild(im);
    }
    b.addEventListener('focus', () => {
      if (this.busy) return;
      const i = this.buttons.indexOf(b);
      if (i >= 0 && i !== this.index) {
        this.index = i;
        this.render();
      }
    });
    b.addEventListener('pointermove', () => {
      if (this.busy) return;
      const i = this.buttons.indexOf(b);
      if (i >= 0 && i !== this.index) {
        this.index = i;
        Game.Sound.play('select');
        this.render();
        // foco de teclado (Tab) em outro botão acompanha o destaque: Enter aperta o que está aceso
        const f = document.activeElement;
        if (f && f !== b && this.root.contains(f) && f.classList.contains('kz-btn')) b.focus({ preventScroll: true });
      }
    });
    b.addEventListener('click', (e) => {
      if (this.busy || this.buttons.indexOf(b) < 0) return;
      this.index = this.buttons.indexOf(b);
      this.render();
      onClick(e);
      if (e.detail > 0) b.blur();
    });
    this.list.appendChild(b);
    this.buttons.push(b);
    return b;
  }

  render() {
    this.buttons.forEach((b, i) => b.classList.toggle('is-selected', i === this.index));
  }

  /** Setas mudam a seleção; Enter confirma; Esc volta. ← → ficam para quem quiser (configurações). */
  frame() {
    if (!this.isOpen) return;
    const inp = this.input;
    const n = this.buttons.length;
    const dy = (inp.consumePress('down') ? 1 : 0) - (inp.consumePress('up') ? 1 : 0);
    if (dy) {
      this.index = (this.index + dy + n) % n;
      Game.Sound.play('select');
      this.render();
      // com o foco num botão (Tab), o foco acompanha a seta
      if (this.root.contains(document.activeElement) && document.activeElement.classList.contains('kz-btn')) {
        this.buttons[this.index].focus({ preventScroll: true });
      }
    }
    const dx = (inp.consumePress('right') ? 1 : 0) - (inp.consumePress('left') ? 1 : 0);
    if (dx) this.side(dx);
    inp.consumePress('jump');
    // o Start do controle manda "pausa" e "confirmar" juntos: confirmar ganha; Esc sozinho volta
    const ok = inp.consumePress('confirm');
    const back = inp.consumePress('pause') | inp.consumePress('back'); // Esc ou B do controle
    if (ok) this.activate();
    else if (back) this.back();
  }

  activate() {
    this.buttons[this.index].click();
  }

  side() {}

  back() {}
};

Game.TitleMenu = class TitleMenu extends Game.KzScreen {
  constructor(root, input, opts) {
    super(root, input);
    this.opts = opts;
    this.busy = false;
    this.tr = null;
    const lists = root.querySelectorAll('.kz-list');
    this.pages = { main: { list: lists[0], buttons: [] }, lutar: { list: lists[1], buttons: [] } };
    this.placas = { main: root.querySelector('.kz-placa.is-main'), lutar: root.querySelector('.kz-placa.is-lutar') };
    this.filetes = [...root.querySelectorAll('.kz-filete')];
    this.backBtn = root.querySelector('.kz-back');
    this.backBtn.addEventListener('click', (e) => {
      if (this.busy || this.page !== 'lutar') return;
      this.back();
      if (e.detail > 0) this.backBtn.blur();
    });
    this.build('main', Game.KUROZ_MENU.ordem, (item) => {
      Game.Sound.unlock();
      Game.Sound.play('confirm');
      if (item.id === 'lutar') this.toLutar();
      else opts.onChoose(item.id);
    });
    this.build('lutar', Game.KUROZ_LUTAR, (item) => {
      Game.Sound.unlock();
      Game.Sound.play('confirm');
      this.start('confirm', () => opts.onChoose(item.id)); // pisca e abre a seleção (sem confirmar duas vezes)
    });
    this.showPage('main');
    // os sprites do submenu ficam escondidos até a transição: decodifica antes para não engasgar ao aparecer
    Game.Settings.on('uiTheme', () => setTimeout(() => this.warm(), 0));
  }

  warm() {
    for (const im of this.root.querySelectorAll('.kz-sub img, .kz-placa.is-lutar')) {
      if (im.decode && im.getAttribute('src')) im.decode().catch(() => {});
    }
  }

  build(page, items, onPick) {
    const pg = this.pages[page];
    this.list = pg.list;
    this.buttons = pg.buttons;
    for (const item of items) this.makeButton(item.normal, item.selecionado, item.texto, () => onPick(item));
  }

  /** Abre direto numa página (sem animação): ao voltar da seleção cai no LUTAR com o modo escolhido. */
  open(index = 0, page = 'main') {
    this.stop();
    this.showPage(page);
    super.open(index);
    this.warm();
  }

  close() {
    this.stop();
    super.close();
  }

  /** Mostra uma página e limpa tudo o que a transição mexeu. */
  showPage(page) {
    this.page = page;
    const lutar = page === 'lutar';
    this.pages.main.list.hidden = lutar;
    this.pages.lutar.list.hidden = !lutar;
    this.placas.main.hidden = lutar;
    this.placas.lutar.hidden = !lutar;
    for (const f of this.filetes) f.hidden = lutar; // a referência do LUTAR não tem os filetes
    this.backBtn.hidden = !lutar;
    for (const pg of Object.values(this.pages)) pg.list.style.clipPath = '';
    for (const el of [...this.pages.main.buttons, ...this.pages.lutar.buttons, this.placas.main, this.placas.lutar, ...this.filetes]) {
      el.style.transform = '';
      el.style.clipPath = '';
      el.style.opacity = '';
      el.classList.remove('is-blink');
    }
    this.list = this.pages[page].list;
    this.buttons = this.pages[page].buttons;
    this.root.setAttribute('aria-label', lutar ? 'Lutar' : 'Menu principal');
  }

  back() {
    if (this.page === 'lutar') {
      Game.Sound.play('select');
      this.start('back');
      return;
    }
    this.index = this.buttons.length - 1; // Esc no menu principal leva até "Sair"
    this.render();
  }

  toLutar() {
    this.start('fwd');
  }

  /**
   * kind: 'fwd' (menu → LUTAR), 'back' (LUTAR → menu), 'confirm' (só o piscar, depois then()),
   * 'subOut' (botões do LUTAR saem pela esquerda, indo para a seleção de personagem) e
   * 'subIn' (voltando da seleção: os botões do LUTAR entram pela direita).
   */
  start(kind, then) {
    if (this.busy) return;
    const reduce = !Game.Kuroz.motion();
    const kz = parseFloat(document.documentElement.style.getPropertyValue('--kz')) || 0.66;
    const px = kz * (window.devicePixelRatio || 1); // pixels da tela por pixel do palco
    const T = Game.TitleMenu[{ back: 'BACK', subOut: 'SUBOUT', subIn: 'SUBIN' }[kind] || 'FWD'];
    this.tr = {
      kind, then, reduce, T, t0: performance.now(), px,
      dist: Game.Viewport.w / kz / 2 + 657 / 2 + 60, // até sair da tela (em pixels do palco)
      from: { fwd: this.pages.main, confirm: this.pages.main, back: this.pages.lutar, subOut: this.pages.lutar, subIn: null }[kind],
      to: { fwd: this.pages.lutar, confirm: this.pages.lutar, back: this.pages.main, subOut: null, subIn: this.pages.lutar }[kind],
      plates: kind === 'fwd' || kind === 'back',
      outSide: kind === 'back' ? 1 : -1,   // por onde saem
      inSide: kind === 'back' ? -1 : 1,    // por onde entram
      sel: this.buttons[this.index],
      selIndex: this.index,
      // só o foco de teclado (Tab) passa para a página nova; clique de mouse não deixa foco
      hadFocus: this.root.contains(document.activeElement) && document.activeElement.matches(':focus-visible'),
    };
    this.busy = true;
    this.root.classList.add('is-busy');
    if (kind !== 'confirm' && !reduce) {
      // os botões somem na linha de dentro da moldura (24 px da fatia de 72, na escala da tela)
      const fr = this.root.querySelector('.kz-frame').getBoundingClientRect();
      const edge = 24 * kz;
      for (const pg of Object.values(this.pages)) {
        const was = pg.list.hidden;
        pg.list.hidden = false;
        const r = pg.list.getBoundingClientRect();
        pg.list.hidden = was;
        const l = (r.left - fr.left - edge) / kz;
        const rr = (fr.right - edge - r.right) / kz;
        pg.list.style.clipPath = 'inset(-40px ' + -rr + 'px -40px ' + -l + 'px)';
      }
      this.backBtn.hidden = true;
      // quem entra começa fora da tela, do lado oposto ao da saída
      if (this.tr.to) {
        const toIndex = kind === 'subIn' ? this.index : this.landingIndex(kind === 'fwd' ? 'lutar' : 'main');
        this.tr.to.buttons.forEach((b, i) => {
          b.style.transform = 'translate(' + this.snap(this.tr.inSide * this.tr.dist) + 'px,0)';
          b.classList.toggle('is-selected', i === toIndex); // já entra com o destaque no lugar certo
        });
        this.tr.to.list.hidden = false;
      }
      if (this.tr.plates) {
        const inPlaca = kind === 'fwd' ? this.placas.lutar : this.placas.main;
        inPlaca.style.clipPath = 'inset(0 50% 0 50%)';
        inPlaca.hidden = false;
        if (kind === 'back') for (const f of this.filetes) { f.style.opacity = '0'; f.hidden = false; }
      }
    }
    this.step(this.tr.t0);
  }

  /** Para a transição na hora (tela fechada no meio, por exemplo). */
  stop() {
    if (!this.tr) return;
    this.tr = null;
    this.busy = false;
    this.root.classList.remove('is-busy');
  }

  snap(x) {
    const k = this.tr ? this.tr.px : 1;
    return Math.round(x * k) / k;
  }

  /** Um quadro da transição (chamado pelo laço do jogo; nada de laço próprio). */
  step(now) {
    const tr = this.tr;
    const T = tr.T;
    const t = now - tr.t0;
    const clamp = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);
    // piscar de confirmação (sprite normal ↔ selecionado, sem filtros) e o botão afunda 3 px
    if (tr.sel && (tr.kind === 'fwd' || tr.kind === 'confirm')) {
      tr.sel.classList.toggle('is-blink', (t >= 40 && t < 80));
      tr.pressY = t < 70 ? 3 : 0;
    } else {
      tr.pressY = 0;
    }
    const end = tr.kind === 'confirm' || tr.reduce ? 120 : T.end;
    if (tr.kind === 'confirm' || tr.reduce) {
      if (tr.sel) tr.sel.style.transform = tr.pressY ? 'translate(0,' + tr.pressY + 'px)' : '';
      if (t >= end) this.finish();
      return;
    }
    const out = tr.outSide; // ida: saem pela esquerda; volta: pela direita
    const D = tr.dist;
    // saída: ordem a partir do botão escolhido; recuo de 8 px e depois acelera para fora
    if (tr.from) tr.from.buttons.forEach((b, i) => {
      const order = tr.kind === 'fwd' ? Math.abs(i - tr.selIndex) : i;
      const p = clamp((t - (T.outStart + order * T.outStagger)) / T.outDur);
      let d = 0;
      if (p > 0 && p < 0.25) d = -8 * (p / 0.25);
      else if (p >= 0.25) d = -8 + (D + 8) * ((p - 0.25) / 0.75) ** 2;
      const y = b === tr.sel ? tr.pressY : 0;
      b.style.transform = 'translate(' + this.snap(out * d) + 'px,' + y + 'px)';
    });
    if (tr.to) tr.to.buttons.forEach((b, i) => this.slideIn(b, i, t, T, D, tr.inSide));
    if (!tr.plates) {
      if (t >= T.end) this.finish();
      return;
    }
    // placa: a antiga fecha para o centro, a nova abre do centro (em passos, sem esticar o sprite)
    const oldP = tr.kind === 'fwd' ? this.placas.main : this.placas.lutar;
    const newP = tr.kind === 'fwd' ? this.placas.lutar : this.placas.main;
    const q1 = Math.ceil(clamp((t - T.plateOut) / 80) * 4) / 4;
    oldP.style.clipPath = 'inset(0 ' + q1 * 50 + '% 0 ' + q1 * 50 + '%)';
    const p2 = clamp((t - T.plateIn) / 90);
    const q2 = Math.ceil(p2 * 5) / 5;
    newP.style.clipPath = 'inset(0 ' + (1 - q2) * 50 + '% 0 ' + (1 - q2) * 50 + '%)';
    const settle = t - (T.plateIn + 90);
    newP.style.transform = p2 < 1 ? 'translate(0,-3px)' : settle < 40 ? 'translate(0,2px)' : '';
    // filetes: na ida recolhem para fora e somem com a placa antiga; na volta reaparecem com a nova
    const fq = tr.kind === 'fwd' ? q1 : 1 - q2;
    this.filetes.forEach((f, i) => {
      const dx = this.snap((i === 0 ? -1 : 1) * 20 * fq);
      f.style.transform = 'translate(' + dx + 'px,0)' + (i === 1 ? ' scaleX(-1)' : '');
      f.style.opacity = String(1 - fq);
    });
    if (t >= end) this.finish();
  }

  /** Entrada pelo lado oposto, um de cada vez: passa 10 px do lugar e assenta. */
  slideIn(b, i, t, T, D, side) {
    const p = Math.max(0, Math.min(1, (t - (T.inStart + i * T.inStagger)) / T.inDur));
    let rem;
    if (p < 0.7) rem = D * (1 - p / 0.7) ** 3;
    else if (p < 0.85) rem = -10 * ((p - 0.7) / 0.15);
    else rem = -10 * (1 - (p - 0.85) / 0.15);
    b.style.transform = 'translate(' + this.snap(side * rem) + 'px,0)';
  }

  finish() {
    const tr = this.tr;
    this.stop();
    if (tr.sel) tr.sel.classList.remove('is-blink');
    this.input.clearPresses(); // o que foi apertado durante a transição não vale
    if (tr.kind === 'confirm' || tr.kind === 'subOut') {
      if (tr.sel) tr.sel.style.transform = '';
      if (this.isOpen && tr.then) tr.then();
      return;
    }
    const page = tr.kind === 'back' ? 'main' : 'lutar';
    this.showPage(page);
    if (tr.kind !== 'subIn') this.index = this.landingIndex(page);
    this.render();
    if (tr.hadFocus) this.buttons[this.index].focus({ preventScroll: true });
  }

  /** Onde a seleção cai ao chegar: ARCADE no submenu; LUTAR ao voltar para o menu principal. */
  landingIndex(page) {
    return page === 'lutar' ? 0 : Math.max(0, Game.KUROZ_MENU.ordem.findIndex((i) => i.id === 'lutar'));
  }

  frame() {
    if (!this.isOpen) return;
    if (this.tr) {
      this.input.clearPresses(); // nada de confirmações duplicadas durante a transição
      this.step(performance.now());
      return;
    }
    super.frame();
  }
};

/** Submenu LUTAR (sprites do pacote kuroz_lutar, na mesma pasta do tema). */
Game.KUROZ_LUTAR = [
  { id: 'arcade', texto: 'ARCADE', normal: 'botao_arcade_normal.png', selecionado: 'botao_arcade_selecionado.png' },
  { id: 'versus_cpu', texto: 'VERSUS CPU', normal: 'botao_versus_cpu_normal.png', selecionado: 'botao_versus_cpu_selecionado.png' },
  { id: 'versus_2p', texto: 'VERSUS 2P', normal: 'botao_versus_2p_normal.png', selecionado: 'botao_versus_2p_selecionado.png' },
];

/*
 * Transição de fliperama entre o menu principal e o LUTAR (ms desde a confirmação):
 *   ida   0–120 o botão pisca (sprite selecionado ↔ normal) e afunda 3 px
 *         100+  os botões do menu saem pela esquerda, um atrás do outro, com um recuo curto antes
 *         150+  a placa fecha para o centro e a do LUTAR abre (fendas em 4–5 passos, sem deformar)
 *         270+  ARCADE, VERSUS CPU e VERSUS 2P entram pela direita, 60 ms de intervalo, passam 10 px e assentam
 *   volta (Esc): o contrário, ~510 ms; os botões do menu entram pela esquerda e LUTAR fica selecionado.
 * Logo, moldura, barra de comandos e o fundo animado não mexem. Deslocamentos arredondados para pixels
 * inteiros da tela (contorno nítido). Com "reduzir movimento" do sistema só sobra o piscar.
 */
Game.TitleMenu.FWD = { outStart: 100, outStagger: 14, outDur: 130, plateOut: 150, plateIn: 230, inStart: 270, inStagger: 60, inDur: 200, end: 600 };
Game.TitleMenu.BACK = { outStart: 0, outStagger: 25, outDur: 130, plateOut: 60, plateIn: 140, inStart: 150, inStagger: 26, inDur: 180, end: 520 };
// LUTAR ↔ seleção de personagem (o resto da transição é a cortina de faixas do app)
Game.TitleMenu.SUBOUT = { outStart: 0, outStagger: 22, outDur: 120, end: 170 };
Game.TitleMenu.SUBIN = { inStart: 60, inStagger: 45, inDur: 180, end: 340 };
Game.SettingsMenu = class SettingsMenu extends Game.KzScreen {
  constructor(root, input, opts) {
    super(root, input);
    this.opts = opts;
    this.controls = root.querySelector('.kz-controls');
    const S = Game.Settings;
    const onOff = (key, on = 'LIGADO', off = 'DESLIGADO') => ({
      value: () => (key === 'bgAnimated' ? Game.Kuroz.animated() : S.get(key)) ? on : off,
      change: () => S.set(key, !(key === 'bgAnimated' ? Game.Kuroz.animated() : S.get(key))),
    });
    const cycle = (list, get, set) => ({
      value: () => list.find((x) => x.id === get()).name.toUpperCase(),
      change: (d = 1) => {
        const i = list.findIndex((x) => x.id === get());
        set(list[(i + d + list.length) % list.length].id);
      },
    });
    const sceneries = Object.values(Game.KUROZ_SCENERIES).map((s) => ({ id: s.folder, name: s.name }));
    const canFull = !!(document.fullscreenEnabled || document.webkitFullscreenEnabled);
    this.rows = [
      Object.assign({ label: 'TEMA' }, cycle(Game.Kuroz.THEMES, () => Game.Kuroz.theme().id, (v) => S.set('uiTheme', v))),
      Object.assign({ label: 'CENÁRIO' }, cycle(sceneries, () => Game.Kuroz.sceneryId(), (v) => {
        S.set('scenery', v);
        S.set('linkScenery', false); // escolher um cenário desliga a associação automática
      })),
      Object.assign({ label: 'ASSOCIAR AO TEMA' }, onOff('linkScenery', 'SIM', 'NÃO')),
      { label: 'ANIMAÇÕES', value: () => (Game.Kuroz.motion() ? 'COMPLETAS' : 'REDUZIDAS'), change: () => S.set('motion', !Game.Kuroz.motion()) },
      Object.assign({ label: 'FUNDO ANIMADO' }, onOff('bgAnimated')),
      Object.assign({ label: 'PARALLAX' }, onOff('bgParallax')),
      Object.assign({ label: 'PARTÍCULAS' }, onOff('bgParticles')),
      canFull ? {
        label: 'TELA CHEIA',
        value: () => (document.fullscreenElement || document.webkitFullscreenElement ? 'LIGADA' : 'DESLIGADA'),
        change: () => {
          const el = document.documentElement;
          const on = document.fullscreenElement || document.webkitFullscreenElement;
          const p = on ? (document.exitFullscreen || document.webkitExitFullscreen).call(document)
            : (el.requestFullscreen || el.webkitRequestFullscreen).call(el);
          if (p && p.then) p.then(() => this.render(), () => this.render());
        },
      } : null,
      { label: 'SOM', value: () => (Game.Sound.muted ? 'DESLIGADO' : 'LIGADO'), change: () => { Game.Sound.unlock(); Game.Sound.setMuted(!Game.Sound.muted); } },
      { label: 'MÚSICA', value: () => (Game.Sound.musicOn ? 'LIGADA' : 'DESLIGADA'), change: () => { Game.Sound.unlock(); Game.Sound.setMusic(!Game.Sound.musicOn); } },
      { label: 'CONTROLES', value: () => '', change: () => this.showControls(true) },
      { label: 'VOLTAR', value: () => '', change: () => this.back() },
    ].filter(Boolean);
    for (const row of this.rows) {
      const b = this.makeButton('botao_normal_sem_texto.png', 'botao_selecionado_sem_texto.png', row.label, (e) => {
        // clique na metade esquerda volta a opção; no resto, avança
        const r = b.getBoundingClientRect();
        row.change(e.clientX && e.clientX < r.left + r.width * 0.4 && row.value() ? -1 : 1);
        Game.Sound.play('select');
        this.render();
      });
      // texto da linha em pixel art de verdade (bitmap da Jersey 10, js/pixeltext.js)
      const text = document.createElement('span');
      text.className = 'kz-text';
      text.append(document.createElement('canvas'), document.createElement('canvas'));
      b.appendChild(text);
      row.el = text;
    }
    document.addEventListener('fullscreenchange', () => this.render());
    Game.PixelText.ready.then(() => this.render()); // redesenha quando a fonte terminar de carregar
    root.querySelector('.kz-controls-close').addEventListener('click', () => this.showControls(false));
  }

  render() {
    super.render();
    if (!this.rows) return;
    const t = Game.Kuroz.theme();
    const c = Game.SettingsMenu.textColors(t);
    this.rows.forEach((row, i) => {
      const v = row.value();
      const sel = i === this.index;
      const key = [t.id, sel, row.label, v, Game.PixelText.gen].join('|');
      if (row.drawn !== key) {
        row.drawn = key;
        Game.PixelText.draw(row.el.firstChild, row.label, sel ? c.sel : c.text, c.shadow, 3);
        Game.PixelText.draw(row.el.lastChild, v ? '‹ ' + v + ' ›' : '', sel ? c.value : c.sel, c.shadow, 3);
      }
      row.el.classList.toggle('is-center', !v);
      row.el.parentNode.setAttribute('aria-label', v ? row.label + ': ' + v : row.label);
    });
  }

  /** Cores do texto das linhas (as mesmas dos botões desenhados em dev/art/rapaginada/pixel.py). */
  static textColors(t) {
    const hex = (h) => [1, 3, 5].map((k) => parseInt(h.slice(k, k + 2), 16));
    const mix = (a, b, f) => a.map((v, i) => Math.round(v + (b[i] - v) * f));
    const out = (c) => '#' + c.map((v) => v.toString(16).padStart(2, '0')).join('');
    const A2 = hex(t.accent2);
    const ink = [14, 9, 16];
    return {
      text: out(mix(A2, [235, 228, 232], 0.55)),
      sel: out(mix([255, 255, 255], A2, 0.15)),
      value: out(A2),
      shadow: out(mix(ink, hex(t.deep), 0.1)),
    };
  }

  side(dx) {
    const row = this.rows[this.index];
    if (!row.value()) return; // CONTROLES e VOLTAR não têm valor
    row.change(dx);
    Game.Sound.play('select');
    this.render();
    // o valor novo entra deslizando do lado da seta (3 passos)
    const v = row.el.lastChild;
    v.classList.remove('is-bump-l', 'is-bump-r');
    void v.offsetWidth;
    v.classList.add(dx < 0 ? 'is-bump-l' : 'is-bump-r');
  }

  showControls(on) {
    const was = !this.controls.hidden;
    this.controls.hidden = !on;
    this.root.classList.toggle('is-controls', on); // a lista some atrás do painel
    if (on) this.controls.querySelector('.kz-controls-list').replaceChildren(Game.SettingsMenu.controlsList());
    if (was && !on) this.input.clearPresses(); // teclas apertadas com o painel aberto não valem depois
  }

  /** Teclas tiradas da configuração do jogo (Game.config.keys e keysVersus), montadas toda vez. */
  static controlsList() {
    const name = (code) => ({ ArrowLeft: '←', ArrowRight: '→', ArrowUp: '↑', ArrowDown: '↓', Space: 'Espaço', Escape: 'Esc', Enter: 'Enter',
      NumpadEnter: 'Enter (num.)', Semicolon: 'Ç', Slash: ';' })[code] || code.replace(/^Key|^Digit/, '');
    const keys = (list) => (list || []).map(name).join(' / ');
    const k = Game.config.keys;
    const rows = [
      ['Andar', keys(k.left) + '  ·  ' + keys(k.right) + ' (para trás defende)'],
      ['Pular', keys(k.jump)], ['Agachar', keys(k.down)], ['Soco (combo)', keys(k.punch)], ['Especial', keys(k.special)],
      ['Segundo especial', '↓ + ' + keys(k.special)], ['Super (meia barra)', keys(k.super)], ['Domínio (barra cheia)', keys(k.domain)],
      ['Pausa / voltar', keys(k.pause)], ['Confirmar', keys(k.confirm)], ['Som', keys(k.mute)],
    ];
    const v = Game.config.keysVersus;
    if (v && v.p1 && v.p2) {
      const pk = (p) => ['left', 'right', 'up', 'down'].map((a) => keys(p[a]).split(' / ')[0]).join(' ') + ' + ' +
        ['punch', 'special', 'super', 'domain'].map((a) => keys(p[a]).split(' / ')[0]).join(' ');
      rows.push(['Versus: jogador 1', pk(v.p1)], ['Versus: jogador 2', pk(v.p2)]);
    }
    rows.push(['Controle', 'funciona (Start pausa e confirma)'], ['Celular', 'botões na tela durante a luta']);
    const dl = document.createElement('dl');
    for (const [a, b] of rows) {
      const dt = document.createElement('dt');
      dt.textContent = a;
      const dd = document.createElement('dd');
      dd.textContent = b;
      dl.append(dt, dd);
    }
    return dl;
  }

  frame() {
    if (!this.isOpen) return;
    if (!this.controls.hidden) {
      const inp = this.input;
      const box = this.controls;
      if (inp.consumePress('down')) box.scrollTop += 40;   // as setas rolam a lista
      if (inp.consumePress('up')) box.scrollTop -= 40;
      if (inp.consumePress('pause') | inp.consumePress('back') | inp.consumePress('confirm')) this.showControls(false);
      return;
    }
    super.frame();
  }

  back() {
    this.showControls(false);
    this.opts.onBack();
  }
};
