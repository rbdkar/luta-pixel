/*
 * Arenas de luta: chão plano, com as bordas do mapa funcionando como parede
 * (o "canto" dos jogos de luta). Mesmo formato das fases de plataforma:
 *   #  grama/terra    R  telhado/tijolos    W  assoalho/vigas
 *   S  caminho de pedra    D  areia/arenito    O  piso de metal/concreto
 *   c  caixa de fundo    a  ar-condicionado    k  almofada    (decoração, não bloqueiam)
 * Os lutadores começam no meio; a câmera fica entre os dois.
 */
window.Game = window.Game || {};
Game.levels = Game.levels || {};

(function () {
  const sky = Array(8).fill('................................');
  const arena = (decor, floor) => sky.concat([decor[0], decor[1]], Array(4).fill(floor.repeat(32)));
  Game.levels.arena = {
    name: 'Campo Aberto',
    background: 'sky',
    fight: true,
    map: arena(['c..............................c', 'cc...........................ccc'], '#'),
  };
  Game.levels.roof = {
    name: 'Telhado da Cidade',
    background: null,
    fight: true,
    map: arena(['................................', '.a............................a.'], 'R'),
  };
  Game.levels.dojo = {
    name: 'Dojo',
    background: null,
    fight: true,
    art: 'dojo',
    map: arena(['................................', '..k..........................k..'], 'W'),
  };
  const empty = ['................................', '................................'];
  Game.levels.bamboo = { name: 'Bambuzal ao Luar', background: null, fight: true, map: arena(empty, 'S') };
  Game.levels.desert = { name: 'Ruínas do Deserto', background: null, fight: true, map: arena(empty, 'D') };
  Game.levels.observatory = { name: 'Observatório', background: null, fight: true, map: arena(empty, 'O') };
})();

/*
 * Clima de cada luta (o fundo é o mesmo, só muda a luz).
 *   sky:    cor multiplicada sobre o céu (null = como na imagem original)
 *   ground: cor multiplicada sobre o chão
 *   stars:  quantas estrelas aparecem no céu
 */
Game.stageLooks = {
  day: { name: 'Meio-dia', sky: null, ground: null, stars: 0 },
  sunset: { name: 'Entardecer', sky: '#ffb48a', ground: '#f0b69a', stars: 0 },
  night: { name: 'Noite', sky: '#3c4486', ground: '#59609a', stars: 38 },
};

/*
 * Mapas de luta. layers: imagens entre o fundo e o chão, com paralaxe
 * (factor 0 = parada na tela, 1 = anda junto com o chão). bottom: altura da base
 * da imagem acima do chão. color: cor do fundo atrás das camadas.
 */
Game.stages = {
  campo: { name: 'Campo Aberto', level: 'arena', look: 'day', theme: 'fight' },
  campoTarde: { name: 'Campo ao Entardecer', level: 'arena', look: 'sunset', theme: 'fight' },
  campoNoite: { name: 'Campo à Noite', level: 'arena', look: 'night', theme: 'boss' },
  cidade: {
    name: 'Telhado da Cidade', level: 'roof', color: '#070a1c', theme: 'city',
    layers: [{ image: 'cityFar', factor: 0.12, bottom: 0 }, { image: 'cityMid', factor: 0.45, bottom: 0 }],
  },
  dojo: { name: 'Dojo', level: 'dojo', color: '#1e1410', theme: 'dojo' },
  // novos: a casa de cada lutador novo (no arcade, a luta contra ele é aqui)
  bambuzal: {
    name: 'Bambuzal ao Luar', level: 'bamboo', color: '#050a14', theme: 'dojo',
    layers: [{ image: 'bambooFar', factor: 0.15, bottom: 0 }, { image: 'bambooMid', factor: 0.55, bottom: 0 }],
  },
  deserto: {
    name: 'Ruínas do Deserto', level: 'desert', color: '#24164a', theme: 'desert',
    layers: [{ image: 'desertFar', factor: 0.15, bottom: 0 }, { image: 'desertMid', factor: 0.55, bottom: 0 }],
  },
  observatorio: {
    name: 'Observatório', level: 'observatory', color: '#02030c', theme: 'space',
    layers: [{ image: 'observFar', factor: 0.12, bottom: 0 }, { image: 'observMid', factor: 0.5, bottom: 0 }],
  },
};

// Ordem na escolha de mapa do Versus
Game.stageOrder = ['campo', 'cidade', 'dojo', 'bambuzal', 'deserto', 'observatorio', 'campoTarde', 'campoNoite'];

/** Opções para criar a cena de luta de um mapa. */
Game.stageScene = function (key) {
  const st = Game.stages[key] || Game.stages.campo;
  return {
    level: Game.levels[st.level],
    opts: { mode: 'fight', look: st.look ? Game.stageLooks[st.look] : null, stage: st },
    stage: st,
  };
};

/*
 * Cenário desenhado de cada arena (no lugar dos blocos do mapa, que continuam valendo para a colisão).
 * A arte é gerada por dev/art/cenarios/ (um script por arena) e fica em assets/backgrounds/.
 *
 *   back     cor atrás de tudo
 *   lip      quantos pixels do chão aparecem ACIMA da linha em que os lutadores pisam
 *   horizon  distância (px) da linha dos pés até o ponto de fuga do chão
 *   layers   do fundo para a frente: { image, factor, base, drift, anims, fx }
 *              factor  paralaxe: 0 = parada na tela, 1 = anda junto com os lutadores
 *              base    altura da base da imagem acima da linha dos pés (padrão: lip)
 *              drift   px/s para a camada correr sozinha, dando a volta (nuvens)
 *              anims   tiras de quadros coladas na camada: { image, n, fps, at: [[x, y, atraso]] }
 *              fx      efeitos desenhados por código, presos à camada (ver Game.StageArt.FX)
 *   floor    { image, top }: chão em perspectiva; cada linha da imagem anda numa velocidade
 *            (longe mais devagar, perto mais depressa), como nos jogos de luta clássicos.
 *            top = linhas da imagem acima da linha dos pés (igual a lip).
 *   fx       efeitos soltos na tela (folhas caindo, poeira, vaga-lumes)
 */
Game.stageArt = {
  // Dojo no fim da tarde: jardim pelas portas, lanternas acesas, alunos assistindo ajoelhados
  dojo: {
    back: '#1e1410', under: '#3a281e', lip: 12, horizon: 40,
    layers: [
      { image: 'dojoFar', factor: 0.3 },
      {
        image: 'dojoMid', factor: 0.7,
        anims: [
          { image: 'dojoLantern', n: 4, fps: 7, seq: [0, 1, 0, 2, 3, 1, 2, 0, 3], at: [[98, 82, 0], [194, 82, 0.4], [290, 82, 0.9], [386, 82, 0.2]] },
          { image: 'dojoStudent1', n: 2, fps: 0.9, at: [[40, 171, 0], [138, 171, 0.5], [404, 171, 0.3]] },
          { image: 'dojoStudent2', n: 2, fps: 0.7, at: [[62, 171, 0.6], [362, 171, 0.2], [474, 171, 0.9]] },
          { image: 'dojoStudent3', n: 2, fps: 0.8, at: [[84, 171, 0.3], [118, 171, 1.1], [382, 171, 0.7]] },
        ],
      },
    ],
    floor: { image: 'dojoFloor' },
    // poeira dourada boiando na luz das portas
    fx: [{ type: 'drift', n: 14, colors: ['#e8d8a8', '#d8c090'], top: 0.25, bottom: 0.8, duty: 0.6 }],
  },
};

Game.StageArt = class StageArt {
  constructor(def, map) {
    this.def = def;
    this.mapW = map.pixelWidth;
    this.floorY = map.surfaceRow(Math.floor(map.width / 2)) * map.tileSize;
    this.time = 0;
    this.lip = def.lip === undefined ? 12 : def.lip;
    this.horizon = def.horizon || 40;
    const img = (k) => Game.assets.get(k);
    this.layers = (def.layers || []).map((l) => ({
      img: img(l.image), factor: l.factor, base: l.base === undefined ? this.lip : l.base, drift: l.drift || 0,
      anims: (l.anims || []).map((a) => {
        const im = img(a.image);
        return { img: im, n: a.n, fps: a.fps || 8, fw: im.width / a.n, fh: im.height, at: a.at, seq: a.seq || null };
      }),
      fx: l.fx || [],
    }));
    this.floor = def.floor ? { img: img(def.floor.image), top: def.floor.top === undefined ? this.lip : def.floor.top } : null;
    this.fx = def.fx || [];
  }

  update(dt) {
    this.time += dt;
  }

  /** rect: área visível em pixels do mundo. */
  draw(ctx, rect) {
    const mapW = this.mapW;
    const shift = rect.x - (mapW - rect.w) / 2; // 0 com a câmera no meio da arena
    const t = this.time;
    for (const l of this.layers) {
      const im = l.img;
      let x = Math.round((mapW - im.width) / 2 + shift * (1 - l.factor));
      const y = this.floorY - l.base - im.height;
      if (l.drift) {
        // corre sozinha e dá a volta: duas cópias lado a lado
        const off = Math.round(((t * l.drift) % im.width + im.width) % im.width);
        x += off;
        ctx.drawImage(im, x - im.width, y);
      }
      ctx.drawImage(im, x, y);
      for (const a of l.anims) {
        for (const p of a.at) {
          let f = Math.floor((t + (p[2] || 0)) * a.fps);
          f = a.seq ? a.seq[f % a.seq.length] : f % a.n;
          ctx.drawImage(a.img, f * a.fw, 0, a.fw, a.fh, x + p[0], y + p[1], a.fw, a.fh);
        }
      }
      for (const f of l.fx) Game.StageArt.FX[f.type](ctx, f, t, x, y, rect);
    }
    const fl = this.floor;
    if (fl) {
      // chão: linha por linha, cada uma com a sua velocidade (a dos pés anda junto com os lutadores)
      const im = fl.img;
      const y0 = this.floorY - fl.top;
      const hz = this.horizon;
      const x0 = (mapW - im.width) / 2;
      const last = Math.min(im.height, Math.ceil(rect.y + rect.h - y0));
      for (let i = 0; i < last; i++) {
        const s = (hz - fl.top + i + 0.5) / hz;
        ctx.drawImage(im, 0, i, im.width, 1, Math.round(x0 + shift * (1 - s)), y0 + i, im.width, 1);
      }
      if (y0 + im.height < rect.y + rect.h) {
        ctx.fillStyle = this.def.under || this.def.back || '#000';
        ctx.fillRect(rect.x - 2, y0 + im.height, rect.w + 4, rect.y + rect.h - y0 - im.height + 2);
      }
    }
    for (const f of this.fx) Game.StageArt.FX[f.type](ctx, f, t, rect.x, rect.y, rect);
  }
};

/*
 * Efeitos de cenário desenhados por código. Cada um é uma função leve, sem estado: a posição de
 * cada ponto sai do tempo e do número dele, então não há listas para atualizar a cada quadro.
 * (ox, oy) é o canto da camada (ou da tela, nos efeitos soltos).
 */
Game.StageArt.FX = {
  /** Pontos que piscam (estrelas, janelas, luzes): { at: [[x, y]], colors, period, size, duty } */
  twinkle(ctx, f, t, ox, oy) {
    const size = f.size || 1;
    const period = f.period || 2.4;
    const duty = f.duty === undefined ? 0.5 : f.duty;
    for (let i = 0; i < f.at.length; i++) {
      const h = Game.hash2(i, 31 + (f.seed || 0));
      const ph = ((t / (period * (0.6 + (h % 100) / 125))) + (h >>> 8) % 1000 / 1000) % 1;
      if (ph > duty) continue;
      ctx.fillStyle = f.colors[(h >>> 4) % f.colors.length];
      const p = f.at[i];
      ctx.fillRect(ox + p[0], oy + p[1], p[2] || size, p[3] || p[2] || size);
    }
  },

  /**
   * Coisas caindo ou voando pela tela (folhas, pétalas, areia, neve):
   * { n, colors, vx, vy, sway, top, bottom, size } — top/bottom em fração da altura da tela.
   */
  fall(ctx, f, t, ox, oy, rect) {
    const w = rect.w + 16;
    const top = rect.h * (f.top || 0);
    const span = rect.h * ((f.bottom === undefined ? 0.86 : f.bottom) - (f.top || 0));
    for (let i = 0; i < f.n; i++) {
      const h = Game.hash2(i, 91 + (f.seed || 0));
      const k = 0.6 + (h % 100) / 125;
      const vx = f.vx * k;
      const vy = f.vy * (0.7 + ((h >>> 7) % 100) / 160);
      const life = span / Math.max(4, Math.abs(vy) || 4);
      const cyc = (t + ((h >>> 12) % 1000) / 1000 * life) / life;
      const turn = Math.floor(cyc);
      const u = cyc - turn;
      const h2 = Game.hash2(i + turn * 131, 7);
      // a posição acompanha um pouco a câmera (as folhas ficam "no ar" do cenário)
      let x = (h2 % 1000) / 1000 * w + vx * u * life + Math.sin((t + i) * (f.swaySpeed || 2.2)) * (f.sway || 0) - rect.x * (f.follow || 0.5);
      x = ((x % w) + w) % w - 8;
      const y = vy >= 0 ? top + u * span : top + span - u * span;
      ctx.fillStyle = f.colors[(h >>> 3) % f.colors.length];
      const s = f.size || 1;
      const wide = f.wide && ((h >>> 5) + Math.floor(t * 4 + i)) % 2 === 0 ? s + 1 : s;
      ctx.fillRect(Math.round(rect.x + x), Math.round(rect.y + y), wide, s);
    }
  },

  /** Vaga-lumes / brasas: pontos que passeiam devagar e acendem e apagam. { n, colors, top, bottom } */
  drift(ctx, f, t, ox, oy, rect) {
    const w = rect.w + 16;
    for (let i = 0; i < f.n; i++) {
      const h = Game.hash2(i, 53 + (f.seed || 0));
      const on = (t * 0.5 + (h % 97) / 97) % 1;
      if (on > (f.duty || 0.55)) continue;
      const bx = (h % 1000) / 1000 * w - rect.x * (f.follow || 0.6);
      const by = rect.h * ((f.top || 0.3) + ((h >>> 10) % 1000) / 1000 * ((f.bottom || 0.8) - (f.top || 0.3)));
      const x = ((bx + Math.sin(t * 0.7 + i * 1.7) * 9) % w + w) % w - 8;
      const y = by + Math.cos(t * 0.9 + i * 2.3) * 5;
      ctx.fillStyle = f.colors[(h >>> 3) % f.colors.length];
      ctx.fillRect(Math.round(rect.x + x), Math.round(rect.y + y), 1, 1);
    }
  },
};
