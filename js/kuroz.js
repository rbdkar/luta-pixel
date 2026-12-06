/*
 * KUROZ: temas da interface, cenários animados de fundo, menu principal e configurações.
 *
 *   Game.Kuroz          temas (vermelho, verde, roxo, marrom, azul), cenários e preferências
 *   Game.Scenery        fundo animado em camadas (parallax) lido dos manifestos (js/kuroz-cenarios.js)
 *   Game.TitleMenu      menu principal: LUTAR, TORNEIO, SOBREVIVÊNCIA, CAOS, DESAFIOS, TREINO, CONFIGURAÇÕES, SAIR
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

  /** Fundo animado: escolha do jogador; sem escolha, segue a preferência do sistema por menos movimento. */
  animated() {
    const v = Game.Settings.get('bgAnimated');
    if (v === true || v === false) return v;
    return !(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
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
      this.mx = (2 * e.clientX) / window.innerWidth - 1;
      this.my = (2 * e.clientY) / window.innerHeight - 1;
      this.lastPointer = performance.now();
    };
    window.addEventListener('pointermove', move, { passive: true });
    window.addEventListener('pointerleave', () => { this.mx = 0; this.my = 0; });
    document.addEventListener('visibilitychange', () => this.sync());
    for (const k of ['bgAnimated', 'bgParallax', 'bgParticles']) Game.Settings.on(k, () => this.invalidate());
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
      ctx.drawImage(imgs[l.animated ? frame : 0], dx, dy, Math.ceil(w), Math.ceil(h));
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
      const i = this.buttons.indexOf(b);
      if (i >= 0 && i !== this.index) {
        this.index = i;
        this.render();
      }
    });
    b.addEventListener('pointerenter', () => {
      const i = this.buttons.indexOf(b);
      if (i >= 0 && i !== this.index) {
        this.index = i;
        Game.Sound.play('select');
        this.render();
      }
    });
    b.addEventListener('click', (e) => {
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
    const back = inp.consumePress('pause');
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
    for (const item of Game.KUROZ_MENU.ordem) {
      this.makeButton(item.normal, item.selecionado, item.texto, () => {
        Game.Sound.unlock();
        Game.Sound.play('confirm');
        opts.onChoose(item.id);
      });
    }
  }

  back() {
    this.index = this.buttons.length - 1; // Esc no menu principal leva até "Sair"
    this.render();
  }
};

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
      const text = document.createElement('span');
      text.className = 'kz-text';
      text.innerHTML = '<b></b><i></i>';
      b.appendChild(text);
      row.el = text;
    }
    document.addEventListener('fullscreenchange', () => this.render());
    root.querySelector('.kz-controls-close').addEventListener('click', () => this.showControls(false));
  }

  render() {
    super.render();
    if (!this.rows) return;
    for (const row of this.rows) {
      const v = row.value();
      row.el.firstChild.textContent = row.label;
      row.el.lastChild.textContent = v ? '‹ ' + v + ' ›' : '';
      row.el.classList.toggle('is-center', !v);
      row.el.parentNode.setAttribute('aria-label', v ? row.label + ': ' + v : row.label);
    }
  }

  side(dx) {
    const row = this.rows[this.index];
    if (!row.value()) return; // CONTROLES e VOLTAR não têm valor
    row.change(dx);
    Game.Sound.play('select');
    this.render();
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
      if (inp.consumePress('pause') || inp.consumePress('confirm')) this.showControls(false);
      return;
    }
    super.frame();
  }

  back() {
    this.showControls(false);
    this.opts.onBack();
  }
};
