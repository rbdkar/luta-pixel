/*
 * Efeitos de impacto: faíscas no ponto do acerto, poeira no chão, lascas, anéis, clarão,
 * tremida da câmera e hit-stop (uma pausa curtinha no instante do acerto, que dá peso ao golpe).
 * Tudo é desenhado em pixels inteiros, no mesmo grid da pixel art.
 *
 * As faíscas e a poeira são tiras de quadros em assets/fx/ (geradas por dev/art/cenarios/make_fx.py)
 * e aparecem sozinhas: este arquivo escuta os eventos da luta ("hit", "block", "ko", "counterHit",
 * "land", "landSoft", "bounce", "dash"). Não existe rastro de golpe: só o estalo no ponto de contato.
 *
 *   effects.spark(x, y, tipo)        'light' | 'heavy' | 'special' | 'super' | 'block' | 'counter' | 'ko'
 *   effects.dust(x, y, tipo, lado)   'land' | 'dash' | 'fall' | 'wall'   (lado: -1 ou 1)
 *   effects.flash(tempo, cor)        clarão de tela (respeita a configuração "flashes")
 *   effects.shake(tempo, força)      tremor (respeita a configuração "screenShake")
 */
window.Game = window.Game || {};

/*
 * Tiras de quadros. image: chave em Game.assets; fw/fh: tamanho do quadro; n: quadros; fps;
 * ax/ay: ponto do quadro que fica em (x, y). Mesmas medidas de dev/art/cenarios/make_fx.py.
 */
Game.FX = {
  light: { image: 'fxSparkLight', fw: 28, fh: 28, n: 5, fps: 34, ax: 14, ay: 14 },
  heavy: { image: 'fxSparkHeavy', fw: 40, fh: 40, n: 6, fps: 32, ax: 20, ay: 20 },
  special: { image: 'fxSparkSpecial', fw: 48, fh: 48, n: 6, fps: 30, ax: 24, ay: 24 },
  super: { image: 'fxSparkSuper', fw: 64, fh: 64, n: 7, fps: 28, ax: 32, ay: 32 },
  block: { image: 'fxSparkBlock', fw: 32, fh: 32, n: 5, fps: 34, ax: 16, ay: 16 },
  counter: { image: 'fxSparkCounter', fw: 48, fh: 48, n: 6, fps: 28, ax: 24, ay: 24 },
  ko: { image: 'fxSparkKo', fw: 96, fh: 96, n: 7, fps: 20, ax: 48, ay: 48 },
  // poeira: a âncora é o meio da base (a de parede, o meio do lado encostado na parede)
  land: { image: 'fxDustLand', fw: 32, fh: 14, n: 5, fps: 20, ax: 16, ay: 14 },
  dash: { image: 'fxDustDash', fw: 24, fh: 14, n: 5, fps: 22, ax: 19, ay: 14 },
  fall: { image: 'fxDustFall', fw: 56, fh: 20, n: 6, fps: 18, ax: 28, ay: 20 },
  wall: { image: 'fxDustWall', fw: 14, fh: 32, n: 5, fps: 20, ax: 0, ay: 16 },
};

// Lascas que voam junto com a faíscas (cores e quantidade por tipo)
Game.FX_CHIPS = {
  light: { n: 3, colors: ['#ffffff', '#fff6c2', '#ffd45e'] },
  heavy: { n: 6, colors: ['#ffffff', '#fff3a8', '#ffc23c', '#f0701e'] },
  special: { n: 7, colors: ['#ffffff', '#ffe1fa', '#ff92e2', '#c653e6'] },
  super: { n: 10, colors: ['#ffffff', '#fff7b8', '#ffd23c', '#ff8a1e'] },
  block: { n: 4, colors: ['#ffffff', '#d4f3ff', '#84d0ff'] },
  counter: { n: 8, colors: ['#ffffff', '#ffe9a0', '#ff7a3c', '#e02a3a'] },
  ko: { n: 16, colors: ['#ffffff', '#fffbd6', '#ffe36a', '#ffa530'] },
};

Game.Effects = class Effects {
  constructor() {
    this.particles = [];
    this.sparks = [];
    this.puffs = [];
    this.rings = [];
    this.shakeLeft = 0;
    this.shakeTime = 0;
    this.shakePower = 0;
    this.freezeLeft = 0;
    this.flashLeft = 0;
    this.flashTime = 0;
    this.flashColor = '255, 252, 236';
    this.offset = { x: 0, y: 0 };
    this.tick = 0;          // passos dados: junta os avisos do mesmo instante numa faísca só
    this.tracked = [];      // quem acabou de apanhar (para a poeira ao bater na parede)
    this.pendingKo = null;
    this.counterOn = null;
    // largura da arena: a cena cria o mapa logo antes dos efeitos
    this.worldW = Game.TileMap && Game.TileMap.latest ? Game.TileMap.latest.pixelWidth : 0;
    Game.Effects.live = this;
  }

  /**
   * Espalha lascas/poeira/faíscas a partir de (x, y). dirX empurra para um lado (-1, 0 ou 1);
   * gravity negativa faz as partículas subirem (energia, fumaça).
   */
  burst(x, y, colors, count, { dirX = 0, speed = 90, lift = 140, gravity = 700 } = {}) {
    for (let i = 0; i < count; i++) {
      this.particles.push({
        x, y,
        vx: (Math.random() - 0.5) * speed + dirX * speed * 0.6,
        vy: -(lift * (0.4 + Math.random() * 0.6)),
        g: gravity,
        life: 0.35 + Math.random() * 0.35,
        t: 0,
        size: Math.random() < 0.4 ? 2 : 1,
        color: colors[(Math.random() * colors.length) | 0],
      });
    }
  }

  /** Anel de pixels que se expande (troca de personagem, explosão de energia). */
  ring(x, y, color, maxRadius = 14) {
    this.rings.push({ x: Math.round(x), y: Math.round(y), color, t: 0, life: 0.25, max: maxRadius });
  }

  /**
   * Faísca de impacto em (x, y). Tipos em Game.FX ('hit' é o nome antigo de 'light').
   * Chamada logo depois de um aviso "hit"/"block" sem ponto de contato, só leva a faísca que o
   * aviso criou (no centro do alvo) para o ponto certo, em vez de criar outra.
   */
  spark(x, y, kind = 'light') {
    if (kind === 'hit') kind = 'light';
    if (!Game.FX[kind] || !Game.FX_CHIPS[kind]) kind = 'light';
    let moved = false;
    for (const s of this.sparks) {
      if (!s.loose || s.tick !== this.tick) continue;
      const t = s.target;
      s.x = Math.round(Math.max(t.x - 2, Math.min(t.x + t.w + 2, x)));
      s.y = Math.round(Math.max(t.y + 3, Math.min(t.y + t.h - 6, y)));
      s.loose = false;
      moved = true;
    }
    if (moved) return null;
    const def = Game.FX[kind];
    const s = { x: Math.round(x), y: Math.round(y), t: 0, life: def.n / def.fps, kind, def, tick: this.tick, loose: false, target: null };
    this.sparks.push(s);
    return s;
  }

  /** Poeira no chão (ou na parede). side: para onde o lutador vai (dash) ou o lado da parede. */
  dust(x, y, kind = 'land', side = 1) {
    const def = Game.FX[kind];
    if (!def) return;
    this.puffs.push({ x: Math.round(x), y: Math.round(y), t: 0, life: def.n / def.fps, def, flip: side < 0 });
  }

  /** Clarão de tela inteira (K.O.). Não acontece com os clarões desligados nas configurações. */
  flash(time = 0.2, color = '255, 252, 236') {
    if (Game.Settings && !Game.Settings.get('flashes')) return;
    this.flashLeft = Math.max(this.flashLeft, time);
    this.flashTime = Math.max(time, 0.001);
    this.flashColor = color;
  }

  /** Limpa tudo (troca de round). */
  clear() {
    this.particles = [];
    this.sparks = [];
    this.puffs = [];
    this.rings = [];
    this.tracked = [];
    this.pendingKo = null;
    this.counterOn = null;
    this.shakeLeft = 0;
    this.freezeLeft = 0;
    this.flashLeft = 0;
    this.offset.x = 0;
    this.offset.y = 0;
  }

  /** Tremor de tela: não acontece com o tremor desligado nas configurações. */
  shake(time, power) {
    if (Game.Settings && !Game.Settings.get('screenShake')) return;
    if (time >= this.shakeLeft || power > this.shakePower) this.shakePower = power;
    this.shakeLeft = Math.max(this.shakeLeft, time);
    this.shakeTime = Math.max(this.shakeLeft, 0.001);
  }

  freeze(time) {
    this.freezeLeft = Math.max(this.freezeLeft, time);
  }

  // ------------------------------------------------------------ avisos da luta

  /** "hit" / "block": faísca no ponto de contato (ou no centro do alvo, se o aviso não trouxer). */
  onImpact(d, blocked) {
    const t = d.target;
    if (!t || typeof t.x !== 'number' || typeof t.w !== 'number') return;
    let kind = 'light';
    if (blocked) kind = 'block';
    else if (this.pendingKo === t || t.ko) kind = 'ko';
    else if (this.counterOn === t) kind = 'counter';
    else if (d.power === 'super' || (!d.power && d.super)) kind = 'super';
    else if (d.power === 'special' || (!d.power && d.special)) kind = 'special';
    else if (d.power === 'heavy' || d.power === 'throw' || (!d.power && d.heavy)) kind = 'heavy';
    if (this.pendingKo === t) this.pendingKo = null;
    if (this.counterOn === t) this.counterOn = null;
    // golpes de muitos acertos (supers, raios): faísca grande só de vez em quando
    const now = this.tick;
    if ((kind === 'super' || kind === 'special' || kind === 'ko') && t.__fxBig && t.__fxBig[kind] !== undefined && now - t.__fxBig[kind] < 22) {
      kind = d.heavy ? 'heavy' : 'light';
    } else if (kind === 'super' || kind === 'special' || kind === 'ko') {
      t.__fxBig = t.__fxBig || {};
      t.__fxBig[kind] = now;
    }
    const exact = typeof d.x === 'number' && typeof d.y === 'number';
    const x = exact ? d.x : t.x + t.w / 2;
    const y = exact ? d.y : t.y + t.h * 0.4;
    // o golpe já pôs a faísca dele neste instante (agarrão): não repete
    let s = null;
    for (const o of this.sparks) {
      if (o.tick === now && !o.loose && Math.abs(o.x - x) < 26 && Math.abs(o.y - y) < 30 && o.t === 0) s = o;
    }
    if (s) {
      if (Game.FX[kind].fw > s.def.fw) {
        s.kind = kind;
        s.def = Game.FX[kind];
        s.life = s.def.n / s.def.fps;
      }
    } else {
      s = this.spark(x, y, kind) || this.sparks[this.sparks.length - 1];
      if (s && !exact) {
        s.loose = true;
        s.target = t;
      }
    }
    const from = d.attacker;
    const dir = from && typeof from.facing === 'number' ? from.facing : 0;
    const chips = Game.FX_CHIPS[kind];
    this.burst(x, y, chips.colors, chips.n, { dirX: blocked ? -dir : dir * 0.6, speed: kind === 'ko' ? 190 : 120, lift: 90, gravity: 420 });
    if (!blocked) this.track(t);
    if (kind === 'ko') this.koBlast();
  }

  koBlast() {
    this.flash(0.22);
    this.shake(0.32, 3);
  }

  /** Acompanha quem apanhou por um instante: se bater na parede com força, sobe poeira. */
  track(t) {
    if (!this.worldW) return;
    let rec = this.tracked.find((r) => r.e === t);
    if (!rec) {
      rec = { e: t, left: 0, vx: 0, done: false };
      this.tracked.push(rec);
    }
    rec.left = 1.2;
    rec.done = false;
    rec.vx = t.vx || 0;
  }

  onDust(e, kind) {
    if (!e || typeof e.x !== 'number') return;
    const feet = e.y + e.h;
    if (kind === 'dash') {
      if (!e.onGround) return;
      const dir = e.dashDir || e.facing || 1;
      this.dust(e.x + e.w / 2 - dir * 5, feet, 'dash', dir);
    } else {
      this.dust(e.x + e.w / 2, feet, kind);
    }
  }

  update(dt) {
    Game.Effects.live = this;
    this.tick++;
    // K.O. sem golpe (queda, tempo parado): a faísca sai no corpo de quem caiu
    if (this.pendingKo) {
      const t = this.pendingKo;
      this.pendingKo = null;
      if (typeof t.x === 'number') {
        this.spark(t.x + t.w / 2, t.y + t.h * 0.4, 'ko');
        this.koBlast();
      }
    }
    this.counterOn = null;
    for (const p of this.particles) {
      p.t += dt;
      p.vy += p.g * dt;
      p.x += p.vx * dt;
      p.y += p.vy * dt;
    }
    if (this.particles.length) this.particles = this.particles.filter((p) => p.t < p.life);
    if (this.sparks.length) {
      for (const s of this.sparks) s.t += dt;
      this.sparks = this.sparks.filter((s) => s.t < s.life);
    }
    if (this.puffs.length) {
      for (const s of this.puffs) s.t += dt;
      this.puffs = this.puffs.filter((s) => s.t < s.life);
    }
    if (this.rings.length) {
      for (const r of this.rings) r.t += dt;
      this.rings = this.rings.filter((r) => r.t < r.life);
    }
    if (this.flashLeft > 0) this.flashLeft = Math.max(0, this.flashLeft - dt);

    // parede: quem foi arremessado e chegou na borda da arena ainda com velocidade
    if (this.tracked.length && this.freezeLeft <= 0) {
      for (const r of this.tracked) {
        const e = r.e;
        r.left -= dt;
        if (!r.done && Math.abs(r.vx) > 110) {
          const left = e.x <= 0.5 && r.vx < 0;
          const right = e.x + e.w >= this.worldW - 0.5 && r.vx > 0;
          if (left || right) {
            r.done = true;
            this.dust(left ? 0 : this.worldW, e.y + e.h * 0.5, 'wall', left ? 1 : -1);
            this.burst(left ? 1 : this.worldW - 1, e.y + e.h * 0.5, ['#f2ecdc', '#cfc5ae', '#9c917c'], 5, { dirX: left ? 1 : -1, speed: 70, lift: 80 });
            this.shake(0.1, 2);
            Game.events.emit('wallHit', { target: e, side: left ? -1 : 1 });
          }
        }
        r.vx = e.vx || 0;
      }
      this.tracked = this.tracked.filter((r) => r.left > 0);
    }

    if (this.shakeLeft > 0) {
      this.shakeLeft -= dt;
      // perde força até parar (não corta de uma vez)
      const p = Math.max(1, Math.round(this.shakePower * Math.min(1, this.shakeLeft / this.shakeTime + 0.35)));
      this.offset.x = Math.round((Math.random() * 2 - 1) * p);
      this.offset.y = Math.round((Math.random() * 2 - 1) * p);
      if (this.shakeLeft <= 0) this.shakePower = 0;
    } else {
      this.offset.x = 0;
      this.offset.y = 0;
    }
  }

  /** Desenha uma tira de quadros; devolve false se a imagem não existir. */
  drawStrip(ctx, s) {
    const def = s.def;
    let img = def._img;
    if (img === undefined) {
      try {
        img = Game.assets.get(def.image);
      } catch (err) {
        img = null;
      }
      def._img = img;
    }
    if (!img) return false;
    const f = Math.min(def.n - 1, Math.floor(s.t * def.fps));
    if (s.flip) {
      ctx.save();
      ctx.translate(s.x, 0);
      ctx.scale(-1, 1);
      ctx.drawImage(img, f * def.fw, 0, def.fw, def.fh, -def.ax, s.y - def.ay, def.fw, def.fh);
      ctx.restore();
    } else {
      ctx.drawImage(img, f * def.fw, 0, def.fw, def.fh, s.x - def.ax, s.y - def.ay, def.fw, def.fh);
    }
    return true;
  }

  draw(ctx) {
    for (const s of this.puffs) this.drawStrip(ctx, s);
    for (const r of this.rings) {
      const radius = 2 + (r.max - 2) * (r.t / r.life);
      ctx.fillStyle = r.color;
      const steps = Math.max(12, Math.round(radius * 6));
      for (let i = 0; i < steps; i++) {
        const a = (i / steps) * Math.PI * 2;
        ctx.fillRect(Math.round(r.x + Math.cos(a) * radius), Math.round(r.y + Math.sin(a) * radius), 1, 1);
      }
    }
    for (const p of this.particles) {
      ctx.fillStyle = p.color;
      ctx.fillRect(Math.round(p.x), Math.round(p.y), p.size, p.size);
    }
    for (const s of this.sparks) {
      if (this.drawStrip(ctx, s)) continue;
      // sem a imagem (não deveria acontecer): cruz simples
      ctx.fillStyle = s.kind === 'block' ? '#8fd3ff' : '#fff3b0';
      ctx.fillRect(s.x - 3, s.y, 7, 1);
      ctx.fillRect(s.x, s.y - 3, 1, 7);
    }
    if (this.flashLeft > 0) {
      // clarão: cobre a tela inteira, qualquer que seja a câmera
      const k = Math.min(1, this.flashLeft / this.flashTime);
      ctx.save();
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.fillStyle = 'rgba(' + this.flashColor + ', ' + (0.55 * k * k).toFixed(3) + ')';
      ctx.fillRect(0, 0, ctx.canvas.width, ctx.canvas.height);
      ctx.restore();
    }
  }
};

// Os avisos da luta chegam aqui uma vez só e vão para os efeitos da cena em andamento.
(function () {
  const live = () => Game.Effects.live;
  const on = (name, fn) => Game.events.on(name, (d) => { const fx = live(); if (fx) fn(fx, d || {}); });
  on('hit', (fx, d) => fx.onImpact(d, false));
  on('block', (fx, d) => fx.onImpact(d, true));
  on('counterHit', (fx, d) => { fx.counterOn = d.target || null; });
  on('ko', (fx, d) => { fx.pendingKo = d.loser || null; });
  on('landSoft', (fx, d) => fx.onDust(d.target, 'land'));
  on('land', (fx, d) => fx.onDust(d.target, 'fall'));
  on('bounce', (fx, d) => fx.onDust(d.target, 'fall'));
  on('dash', (fx, d) => fx.onDust(d.fighter, 'dash'));
})();
