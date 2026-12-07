/*
 * Telas em HTML por cima do jogo:
 *   Game.Menu         escolha de lutador (ou de 3, no modo Equipes), modo e dificuldade
 *   Game.VsScreen     apresentação "A VS B" antes de cada luta do arcade
 *   Game.PanelScreen  painéis com botões (fim de luta, pausa)
 * Tudo funciona com mouse, toque e teclado (setas + Enter/J). Os botões usam as
 * ações de Game.Input, então valem as mesmas teclas do jogo.
 */
window.Game = window.Game || {};

/** Navegação por teclado numa lista de botões (setas mudam o foco; Enter/J aperta). */
Game.navButtons = function (input, buttons, state) {
  if (!buttons.length) return;
  let i = buttons.indexOf(document.activeElement);
  if (i < 0) i = state.index || 0;
  const prev = input.consumePress('up') | input.consumePress('left');
  const next = input.consumePress('down') | input.consumePress('right');
  if (prev || next) {
    i = (i + (next ? 1 : -1) + buttons.length) % buttons.length;
    buttons[i].focus();
    Game.Sound.play('select');
  }
  state.index = i;
  if (input.consumePress('confirm')) buttons[i].click();
};

Game.Menu = class Menu {
  constructor(root, input, opts = {}) {
    this.root = root;
    this.input = input;
    this.opts = opts;
    this.sel = { char: Game.characterOrder[0], mode: 'arcade', level: 'normal', p2: Game.characterOrder[1], stage: 'campo' };
    Object.assign(this.sel, opts.selection || {});
    if (!Game.characters[this.sel.char]) this.sel.char = Game.characterOrder[0];
    if (!Game.characters[this.sel.p2]) this.sel.p2 = Game.characterOrder[1];
    if (!Game.stages[this.sel.stage]) this.sel.stage = 'campo';
    if (!Game.Menu.MODES.includes(this.sel.mode)) this.sel.mode = 'arcade';
    this.sel.team = (Array.isArray(this.sel.team) ? this.sel.team : []).filter((k, i, a) => Game.characters[k] && a.indexOf(k) === i).slice(0, 3);
    this.row = 0;
    this.time = 0;
    const $ = (id) => root.querySelector('#' + id);
    this.el = {
      roster: $('roster'), info: $('card-info'), infoFace: $('info-face'), infoName: $('info-name'), infoSpecial: $('info-special'),
      skills: $('skills'), rowMode: $('row-mode'), modeName: $('mode-name'), note: $('menu-note'), rowStage: $('row-stage'),
      mapImg: $('map-img'), mapName: $('map-name'), mapAuto: $('map-auto'), rowLevel: $('row-level'), levelName: $('level-name'),
      rowP2: $('row-p2'), p2Label: $('p2-label'), p2Face: $('p2-face'), p2Name: $('p2-name'), cfgEmpty: $('cfg-empty'),
      start: $('start-btn'), startLabel: $('start-label'), keys: $('menu-keys'), teamStrip: $('team-strip'), show: $('show-canvas'), showBox: $('showcase'),
      bg: $('menu-bg'), modeIcon: $('mode-icon'), pnRoster: $('pn-roster'), pnMode: $('pn-mode'), pnMap: $('pn-map'), pnConfig: $('pn-config'),
    };
    // nomes antigos (app.js e testes usam)
    this.roster = this.el.roster;
    this.startBtn = this.el.start;
    this.rowMode = this.el.rowMode;
    this.cards = Game.characterOrder.map((key) => this.makeCard(key));
    this.sheets = {};
    this.anims = {};

    // pontinhos do mapa (um por mapa; o do modo já vem no HTML)
    for (const key of Game.stageOrder) {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'chip dot';
      b.setAttribute('role', 'radio');
      b.dataset.value = key;
      b.title = Game.stages[key].name;
      b.setAttribute('aria-label', Game.stages[key].name);
      this.el.rowStage.appendChild(b);
    }
    const pick = (row, rowNum, apply) => {
      for (const b of row.querySelectorAll('.chip')) {
        b.addEventListener('click', (e) => {
          apply(b.dataset.value);
          this.row = rowNum;
          Game.Sound.play('select');
          this.render();
          if (e.detail > 0) b.blur();
        });
      }
    };
    pick(this.el.rowMode, 1, (v) => { this.sel.mode = v; });
    pick(this.el.rowStage, 4, (v) => { this.sel.stage = v; });
    // setas ◀ ▶ dos seletores
    for (const b of root.querySelectorAll('.arrow')) {
      b.addEventListener('click', (e) => {
        this.shift(Number(b.dataset.row), Number(b.dataset.dir));
        if (e.detail > 0) b.blur();
      });
    }
    this.el.start.addEventListener('click', () => this.start());
    this.allowed = Game.Menu.MODES.slice();
    const back = root.querySelector('#menu-back');
    if (back) back.addEventListener('click', () => this.back());
    window.addEventListener('resize', () => this.sizeShow());
    this.sizeShow();
    this.render();
  }

  /** Uma linha da lista de lutadores: rosto, nome e o número na equipe (modo Equipes). */
  makeCard(key) {
    const ch = Game.characters[key];
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'card';
    btn.setAttribute('role', 'radio');
    btn.style.setProperty('--accent', ch.color);
    const face = document.createElement('canvas');
    face.className = 'card-face';
    Game.FightHud.drawFace(face, new Game.SpriteSheet(Game.sprites[ch.sprite]), ch.portrait, false);
    const name = document.createElement('span');
    name.className = 'card-name';
    name.textContent = ch.name;
    const badge = document.createElement('span');
    badge.className = 'card-badge';
    badge.hidden = true;
    btn.append(face, name, badge);
    btn.addEventListener('click', (e) => {
      if (this.sel.mode === 'team') {
        // Equipes: tocar num lutador põe (ou tira) da equipe
        this.sel.char = key;
        this.toggleTeam(key);
        if (e.detail > 0) btn.blur();
        return;
      }
      if (this.sel.char === key && this.row === 0) {
        this.start(); // tocar de novo no escolhido começa
        return;
      }
      this.sel.char = key;
      this.row = 0;
      Game.Sound.play('select');
      this.render();
      if (e.detail > 0) btn.blur();
    });
    this.el.roster.appendChild(btn);
    return { key, btn, badge };
  }

  /** Equipes 3x3: põe ou tira um lutador da equipe; com 3, o foco vai para o botão de começar. */
  toggleTeam(key) {
    const t = this.sel.team;
    const i = t.indexOf(key);
    if (i >= 0) t.splice(i, 1);
    else if (t.length < 3) t.push(key);
    else t[2] = key; // equipe cheia: troca o último
    Game.Sound.play('select');
    this.row = t.length >= 3 ? 5 : 0;
    this.render();
  }

  /** O canvas da vitrine tem os pixels físicos da tela (desenho nítido em escala inteira). */
  sizeShow() {
    const c = this.el.show;
    const dpr = window.devicePixelRatio || 1;
    const w = Math.max(1, Math.round(c.clientWidth * dpr));
    const h = Math.max(1, Math.round(c.clientHeight * dpr));
    if (c.width !== w || c.height !== h) {
      c.width = w;
      c.height = h;
    }
  }

  /** group: os modos que o item do menu abriu (VERSUS CPU = só cpu; TORNEIO = Arcade e Equipes...). */
  open(group) {
    if (group && group.length) this.allowed = group.slice();
    if (!this.allowed.includes(this.sel.mode)) this.sel.mode = this.allowed[0];
    this.root.hidden = false;
    this.row = 0;
    this.input.clearPresses();
    this.render();
    this.sizeShow();
  }

  close() {
    this.root.hidden = true;
    if (this.root.contains(document.activeElement)) document.activeElement.blur();
  }

  get isOpen() {
    return !this.root.hidden;
  }

  back() {
    Game.Sound.play('select');
    if (this.opts.onBack) this.opts.onBack();
  }

  /** Linhas do menu em cada modo: 0 lutador, 1 modo, 2 CPU, 3 segundo lutador, 4 mapa, 5 começar. */
  rows() {
    const r = this.rowsOf();
    return this.allowed.length > 1 ? r : r.filter((x) => x !== 1); // modo único: sem linha de modo
  }

  rowsOf() {
    return {
      arcade: [0, 1, 2, 5], cpu: [0, 1, 2, 3, 4, 5], versus: [0, 1, 3, 4, 5], survival: [0, 1, 5], training: [0, 1, 3, 4, 5], free: [0, 1, 5],
      team: [0, 1, 2, 5], chaos: [0, 1, 2, 3, 4, 5], trials: [0, 1, 5],
    }[this.sel.mode];
  }

  /** ◀ ▶ (setas na tela ou do teclado) numa linha. */
  shift(row, dx) {
    if (!this.rows().includes(row)) return;
    const cycle = (list, value) => list[(list.indexOf(value) + dx + list.length) % list.length];
    if (row === 0) this.sel.char = cycle(Game.characterOrder, this.sel.char);
    if (row === 1) this.sel.mode = cycle(this.allowed, this.sel.mode);
    if (row === 2) this.sel.level = cycle(['easy', 'normal', 'hard'], this.sel.level);
    if (row === 3) this.sel.p2 = cycle(Game.characterOrder, this.sel.p2);
    if (row === 4) this.sel.stage = cycle(Game.stageOrder, this.sel.stage);
    this.row = row;
    Game.Sound.play('select');
    this.render();
  }

  start() {
    Game.Sound.unlock();
    Game.Sound.play('confirm');
    // Equipes com menos de 3: completa com lutadores sorteados
    if (this.sel.mode === 'team' && this.sel.team.length < 3) {
      this.sel.team = Game.Team.fill(this.sel.team);
      this.render();
    }
    if (this.opts.onStart) this.opts.onStart(Object.assign({}, this.sel));
  }

  /** "FORMA ARACNÍDEA" → "Forma Aracnídea" (de/da/do/e ficam minúsculos). */
  static title(text) {
    return String(text || '').toLowerCase().replace(/(^|\s)(\S)/g, (m, sp, c) => sp + c.toUpperCase())
      .replace(/ (De|Da|Do|Das|Dos|E) /g, (m) => m.toLowerCase());
  }

  render() {
    const ch = Game.characters[this.sel.char];
    const team = this.sel.mode === 'team';
    const rows = this.rows();
    const el = this.el;
    for (const c of this.cards) {
      const on = c.key === this.sel.char;
      const slot = team ? this.sel.team.indexOf(c.key) : -1;
      c.btn.classList.toggle('is-selected', team ? slot >= 0 || on : on);
      c.btn.classList.toggle('is-picked', slot >= 0);
      c.btn.setAttribute('aria-checked', (team ? slot >= 0 : on) ? 'true' : 'false');
      c.btn.classList.toggle('is-current', on);
      c.badge.hidden = slot < 0;
      c.badge.textContent = slot >= 0 ? String(slot + 1) : '';
    }
    // painel do lutador
    if (el.infoName.dataset.key !== this.sel.char) {
      el.infoName.dataset.key = this.sel.char;
      el.infoName.textContent = ch.name;
      el.infoSpecial.textContent = ch.specialName || (ch.test ? 'Só golpes básicos (teste)' : 'Só golpes básicos');
      el.info.textContent = ch.blurb;
      el.info.title = ch.blurb;
      this.root.style.setProperty('--fighter', ch.color);
      Game.FightHud.drawFace(el.infoFace, this.sheetOf(this.sel.char), ch.portrait, false);
      this.renderSkills(ch);
      // ao trocar de lutador, ele entra fazendo a pose de apresentação
      const a = this.animOf(this.sel.char);
      a.play(ch.intro && Game.sprites[ch.sprite].animations[ch.intro] ? ch.intro : ch.anims.guard || 'idle', true);
    }
    this.root.classList.toggle('is-team', team);
    this.renderTeam(team);
    // modo
    const m = this.sel.mode;
    el.modeName.textContent = Game.Menu.MODE_NAMES[m];
    if (el.modeIcon) {
      const ic = Game.MenuArt.icon(m === 'cpu' ? 'versus' : m); // Versus CPU usa o medalhão das espadas
      el.modeIcon.width = ic.width;
      el.modeIcon.height = ic.height;
      el.modeIcon.getContext('2d').drawImage(ic, 0, 0);
    }
    const best = Game.records ? Game.records.get('survivalBest', 0) : 0;
    const trialsDone = Game.Trials ? Game.Trials.progress(this.sel.char) : 0;
    const trialsTotal = Game.Trials ? Game.Trials.missions(this.sel.char, Game.Trials.KEYS).length : 0;
    el.note.textContent = {
      arcade: '4 lutas: três adversários e, no fim, a sua Sombra.',
      cpu: 'Uma luta contra a CPU: escolha o adversário, o mapa e a dificuldade.',
      versus: 'Dois jogadores: W A S D + F G H T e setas + K L Ç O (ou controles).',
      survival: 'Lutas seguidas de 1 round, cada vez mais difíceis. Recorde: ' + best + '.',
      team: 'Monte uma equipe de 3 (toque ou J põe e tira). Quem vence fica com a vida.',
      chaos: 'Contra a CPU, com uma regra nova a cada 12 segundos.',
      trials: 'Missões com ' + ch.name + ' contra um boneco: ' + trialsDone + ' de ' + trialsTotal + '.',
      training: 'Vida infinita e barra cheia; o boneco muda na pausa.',
      free: 'Fase de plataforma: caixas, bonecos que fogem e Q troca o lutador.',
    }[m];
    const mark = (row, value) => {
      for (const b of row.querySelectorAll('.chip')) {
        const on = b.dataset.value === value;
        b.classList.toggle('is-selected', on);
        b.setAttribute('aria-checked', on ? 'true' : 'false');
      }
    };
    mark(el.rowMode, m);
    for (const b of el.rowMode.querySelectorAll('.chip')) b.hidden = !this.allowed.includes(b.dataset.value);
    for (const b of el.pnMode.querySelectorAll('.arrow')) b.disabled = this.allowed.length < 2;
    mark(el.rowStage, this.sel.stage);
    // mapa (só nos modos em que dá para escolher)
    const mapOn = rows.includes(4);
    el.pnMap.classList.toggle('is-off', !mapOn);
    el.mapAuto.hidden = mapOn;
    el.mapAuto.textContent = m === 'free' ? 'Fase de plataforma' : m === 'arcade' ? 'Escolhidos pelo arcade' : 'Sorteado';
    el.mapImg.src = 'assets/ui/mapas/' + this.sel.stage + '.png';
    el.mapName.textContent = mapOn ? Game.stages[this.sel.stage].name : 'Automático';
    for (const b of el.pnMap.querySelectorAll('.arrow, .chip')) b.disabled = !mapOn;
    // ajustes
    el.rowLevel.hidden = !rows.includes(2);
    el.rowP2.hidden = !rows.includes(3);
    el.cfgEmpty.hidden = rows.includes(2) || rows.includes(3);
    el.levelName.textContent = { easy: 'Fácil', normal: 'Normal', hard: 'Difícil' }[this.sel.level];
    el.p2Label.textContent = m === 'training' ? 'Boneco' : m === 'chaos' ? 'Adversário' : m === 'cpu' ? 'CPU' : 'Jogador 2';
    if (el.p2Name.dataset.key !== this.sel.p2) {
      el.p2Name.dataset.key = this.sel.p2;
      el.p2Name.textContent = Game.characters[this.sel.p2].name;
      Game.FightHud.drawFace(el.p2Face, this.sheetOf(this.sel.p2), Game.characters[this.sel.p2].portrait, true);
    }
    el.startLabel.textContent = {
      arcade: 'LUTAR!', cpu: 'LUTAR!', versus: 'LUTAR!', survival: 'COMEÇAR!', training: 'TREINAR!', free: 'JOGAR!', team: 'LUTAR!', chaos: 'CAOS!', trials: 'DESAFIAR!',
    }[m];
    // linha atual do teclado/controle
    el.pnRoster.classList.toggle('is-current', this.row === 0);
    el.pnMode.classList.toggle('is-current', this.row === 1);
    el.rowLevel.classList.toggle('is-current', this.row === 2);
    el.rowP2.classList.toggle('is-current', this.row === 3);
    el.pnMap.classList.toggle('is-current', this.row === 4);
    el.start.classList.toggle('is-current', this.row === 5);
    const cur = this.cards.find((c) => c.key === this.sel.char);
    if (cur && this.row === 0) this.scrollIntoList(cur.btn);
  }

  /** Na lista com rolagem (celular), mantém o escolhido à vista. */
  scrollIntoList(btn) {
    const list = this.el.roster;
    if (list.scrollHeight <= list.clientHeight + 2) return;
    const top = btn.offsetTop - list.offsetTop;
    if (top < list.scrollTop) list.scrollTop = top;
    else if (top + btn.offsetHeight > list.scrollTop + list.clientHeight) list.scrollTop = top + btn.offsetHeight - list.clientHeight;
  }

  /** Habilidades: combo, especial, segundo especial, super e domínio, com ícone e uma linha cada. */
  renderSkills(ch) {
    const sk = (Game.SKILLS && Game.SKILLS[this.sel.char]) || {};
    const rows = [
      ['combo', 'Combo', 'J', sk.combo],
      ch.special ? ['special', ch.specialName, 'K', sk.special] : null,
      ch.special2 ? ['special2', ch.special2Name, '↓ K', sk.special2] : null,
      ch.superName ? ['super', Game.Menu.title(ch.superName), 'L', sk.super || 'Super: meia barra'] : null,
      ch.domain ? ['domain', Game.Menu.title(ch.domain), 'I', sk.domain || 'Expansão de domínio: barra cheia'] : null,
    ].filter(Boolean);
    const ul = this.el.skills;
    ul.innerHTML = '';
    for (const [icon, name, key, desc] of rows) {
      const li = document.createElement('li');
      li.className = 'skill skill-' + icon;
      const ic = document.createElement('canvas');
      ic.className = 'skill-icon';
      const src = Game.MenuArt.icon(icon);
      ic.width = src.width;
      ic.height = src.height;
      ic.getContext('2d').drawImage(src, 0, 0);
      const text = document.createElement('div');
      text.className = 'skill-text';
      const b = document.createElement('b');
      b.textContent = name;
      const k = document.createElement('kbd');
      k.textContent = key;
      b.appendChild(k);
      const p = document.createElement('span');
      p.textContent = desc || '';
      text.append(b, p);
      li.append(ic, text);
      ul.appendChild(li);
    }
  }

  /** Faixa com os 3 escolhidos (só no modo Equipes). */
  renderTeam(on) {
    const strip = this.el.teamStrip;
    strip.hidden = !on;
    if (!on) return;
    const key = this.sel.team.join(',');
    if (strip.dataset.team === key) return;
    strip.dataset.team = key;
    strip.innerHTML = '';
    for (let i = 0; i < 3; i++) {
      const k = this.sel.team[i];
      const slot = document.createElement('span');
      slot.className = 'team-slot' + (k ? '' : ' is-empty');
      const n = document.createElement('b');
      n.textContent = i + 1;
      slot.appendChild(n);
      if (k) {
        const c = document.createElement('canvas');
        Game.FightHud.drawFace(c, this.sheetOf(k), Game.characters[k].portrait, false);
        slot.appendChild(c);
      }
      slot.title = k ? Game.characters[k].name : 'vazio';
      strip.appendChild(slot);
    }
  }

  sheetOf(key) {
    if (!this.sheets[key]) this.sheets[key] = new Game.SpriteSheet(Game.sprites[Game.characters[key].sprite]);
    return this.sheets[key];
  }

  /** slot: 'p1' ou 'p2' (o mesmo lutador dos dois lados anima separado). */
  animOf(key, slot = 'p1') {
    const id = slot + ':' + key;
    if (!this.anims[id]) this.anims[id] = new Game.Animator(Game.sprites[Game.characters[key].sprite]);
    return this.anims[id];
  }

  frame(dt) {
    if (!this.isOpen) return;
    this.time += dt;
    const inp = this.input;
    const rows = this.rows();
    if (!rows.includes(this.row)) this.row = 0;
    let changed = false;
    const ri = rows.indexOf(this.row);
    if (inp.consumePress('up')) {
      this.row = rows[Math.max(0, ri - 1)];
      changed = true;
    }
    if (inp.consumePress('down')) {
      this.row = rows[Math.min(rows.length - 1, ri + 1)];
      changed = true;
    }
    const dx = (inp.consumePress('right') ? 1 : 0) - (inp.consumePress('left') ? 1 : 0);
    if (dx && this.row !== 5) this.shift(this.row, dx);
    else if (changed) {
      Game.Sound.play('select');
      this.render();
    }
    inp.consumePress('jump'); // Espaço confirma (pela ação confirm); o pulo é descartado
    // o Start do controle manda "pausa" e "confirmar" juntos: confirmar ganha; Esc sozinho volta
    const ok = inp.consumePress('confirm');
    const back = inp.consumePress('pause') | inp.consumePress('back'); // Esc ou B do controle
    if (ok) {
      if (this.sel.mode === 'team' && this.row === 0) this.toggleTeam(this.sel.char); // Equipes: J/Enter põe ou tira
      else this.start();
    } else if (back) {
      this.back();
      return;
    }
    this.drawShowcase(dt);
  }

  /** Vitrine: o escolhido em pé no palco de pedra (e o segundo lutador, quando o modo tem um). */
  drawShowcase(dt) {
    const c = this.el.show;
    if (c.clientWidth && (Math.abs(c.width - c.clientWidth * (window.devicePixelRatio || 1)) > 1)) this.sizeShow();
    const ctx = c.getContext('2d');
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, c.width, c.height);
    ctx.imageSmoothingEnabled = false;
    // escala inteira do lutador (pixels do jogo); o palco em PNG tem pixels mais finos e escala própria
    const k = Math.max(1, Math.floor(Math.min((c.width * 0.98) / 96, (c.height * 0.94) / 80)));
    const art = Game.assets.get('uiPlataforma');
    const usePng = art && art.width;
    const plat = usePng ? art : Game.MenuArt.platform(this.time);
    const ps = usePng ? Math.max(1, Math.round((k * 96) / art.width)) : k;
    const px = Math.round((c.width - plat.width * ps) / 2);
    const py = Math.round(c.height - plat.height * ps - c.height * 0.03);
    // luz no chão com a cor do lutador (anéis chapados, sem degradê)
    const color = Game.characters[this.sel.char].color;
    const gx = c.width / 2;
    const gy = py + (usePng ? 34 : 13) * ps;
    ctx.save();
    for (const [rx, a] of [[30, 0.07], [23, 0.09], [16, 0.12]]) {
      ctx.globalAlpha = a;
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.ellipse(gx, gy - 24 * k, rx * k, (rx + 10) * k, 0, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
    ctx.drawImage(plat, px, py, plat.width * ps, plat.height * ps);
    const feetY = py + (usePng ? 34 : 13) * ps;     // centro do círculo rúnico do tampo
    const duo = this.rows().includes(3);
    const drawFighter = (key, x, flip, slot) => {
      const ch = Game.characters[key];
      const sheet = this.sheetOf(key);
      const a = this.animOf(key, slot);
      if (!a.name || (a.finished && a.name !== (ch.anims.guard || 'idle'))) a.play(ch.anims.guard || 'idle');
      a.update(dt);
      const def = sheet.def;
      ctx.setTransform(k, 0, 0, k, Math.round(x - def.anchor.x * k), Math.round(feetY - def.anchor.y * k));
      sheet.draw(ctx, a.frame, 0, 0, flip);
      ctx.setTransform(1, 0, 0, 1, 0, 0);
    };
    if (duo) {
      drawFighter(this.sel.char, px + plat.width * ps * 0.3, false, 'p1');
      drawFighter(this.sel.p2, px + plat.width * ps * 0.7, true, 'p2');
    } else {
      drawFighter(this.sel.char, px + (plat.width * ps) / 2, false, 'p1');
    }
  }
};

Game.Menu.MODE_NAMES = {
  arcade: 'Arcade', cpu: 'Versus CPU', versus: 'Versus 2P', survival: 'Sobrevivência', team: 'Equipes 3x3', chaos: 'Caos', trials: 'Desafios', training: 'Treino', free: 'Fase livre',
};

Game.Menu.MODES = ['arcade', 'cpu', 'versus', 'survival', 'team', 'chaos', 'trials', 'training', 'free'];

Game.VsScreen = class VsScreen {
  constructor(root, input) {
    this.root = root;
    this.input = input;
    this.faces = [...root.querySelectorAll('.vs-face')];
    this.names = [...root.querySelectorAll('.vs-name')];
    this.stage = root.querySelector('#vs-stage');
    this.timer = 0;
    this.onDone = null;
    root.addEventListener('pointerdown', () => this.finish());
  }

  /** a, b: lutadores (Game.Fighter); info: texto de cima. */
  show(a, b, info, onDone) {
    [a, b].forEach((f, i) => {
      Game.FightHud.drawFace(this.faces[i], f.sheet, f.char.portrait, i === 1);
      // nome com maiúsculas e minúsculas (a fonte gótica em caixa-alta fica ilegível)
      this.names[i].textContent = f.shadow ? 'Sombra' : f.char.name;
      this.names[i].style.color = f.shadow ? '#d6a8ff' : f.char.color;
    });
    this.stage.textContent = info;
    this.root.hidden = false;
    this.root.classList.remove('vs-in');
    void this.root.offsetWidth;
    this.root.classList.add('vs-in');
    this.timer = 1.9;
    this.onDone = onDone;
    this.input.clearPresses();
  }

  finish() {
    if (this.root.hidden) return;
    this.root.hidden = true;
    const done = this.onDone;
    this.onDone = null;
    if (done) done();
  }

  frame(dt) {
    if (this.root.hidden) return;
    this.timer -= dt;
    if (this.input.consumePress('confirm') || this.timer <= 0) this.finish();
  }
};

/** Painel com título, texto e botões (fim de luta, pausa). */
Game.PanelScreen = class PanelScreen {
  constructor(root, input) {
    this.root = root;
    this.input = input;
    this.nav = { index: 0 };
  }

  get isOpen() {
    return !this.root.hidden;
  }

  buttons() {
    return [...this.root.querySelectorAll('button:not([disabled])')];
  }

  open() {
    this.root.hidden = false;
    this.nav.index = 0;
    this.input.clearPresses();
    const first = this.buttons()[0];
    if (first) first.focus({ preventScroll: true });
  }

  close() {
    this.root.hidden = true;
    if (this.root.contains(document.activeElement)) document.activeElement.blur();
  }

  frame() {
    if (!this.isOpen) return;
    this.input.consumePress('jump');
    Game.navButtons(this.input, this.buttons(), this.nav);
  }
};
