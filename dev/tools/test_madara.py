"""Madara e Sombra (teste): folha e animações carregadas, todas as animações tocam, combo,
rasteira, chute aéreo e agarrão acertam, corpo maior que o padrão (e golpe alto ainda pega nos
lutadores menores), espelhado do lado direito, sem especial/super/domínio (nada quebra), contra a
CPU nos dois lados, retrato próprio na seleção, sem magenta na folha, sem erros no console."""
import asyncio, sys
from playwright.async_api import async_playwright
from PIL import Image
import numpy as np
from test_mechanics import URL

async def main():
    fails = []
    def check(name, ok, info=''):
        print(('ok   ' if ok else 'FALHA'), name, info)
        if not ok: fails.append(name)
    a = np.array(Image.open('../../assets/sprites/madara.png').convert('RGBA')).astype(int)
    c = a[a[..., 3] > 0][:, :3]
    sp = np.minimum(c[:, 0], c[:, 2]) - c[:, 1] - 0.35 * np.maximum(c[:, 0], c[:, 2])
    check('folha sem pixels com tom de magenta', int((sp > 5).sum()) == 0, int((sp > 5).sum()))
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        await pg.goto(URL); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("""() => { const d = Game.sprites.madara; const img = Game.assets.get('madara');
          const sh = new Game.SpriteSheet(d); const n = Math.floor(img.width / (d.frameWidth * d.density)) * Math.floor(img.height / (d.frameHeight * d.density));
          const bad = Object.entries(d.animations).filter(([k, a]) => a.frames.some((f) => f >= n)).map(([k]) => k);
          return { loaded: img.complete && img.naturalWidth > 0, frames: n, bad, inOrder: Game.characterOrder.includes('madara'), portrait: Game.characters.madara.portrait }; }""")
        check('folha carregada e quadros das animações dentro dela', r['loaded'] and not r['bad'] and r['inOrder'], r)
        r = await pg.evaluate("""() => { const m = Game.assets.get('madara'), s = Game.assets.get('sombra'), ch = Game.characters.sombra;
          const c = document.createElement('canvas'); c.width = s.width; c.height = s.height; const g = c.getContext('2d'); g.drawImage(s, 0, 0);
          const d = g.getImageData(0, 0, c.width, c.height).data; let magenta = 0, solid = 0;
          for (let i = 0; i < d.length; i += 4) { if (d[i + 3] < 128) continue; solid++; if (d[i] > 200 && d[i + 1] < 60 && d[i + 2] > 200) magenta++; }
          const ds = Game.sprites.sombra, dm = Game.sprites.madara;
          return { loaded: s.complete && s.naturalWidth > 0, same: [s.width, s.height].join() === [m.width, m.height].join(),
            def: ds.image === 'sombra' && ds.frameWidth === dm.frameWidth && ds.frameHeight === dm.frameHeight && ds.animations === dm.animations,
            body: JSON.stringify(ch.body) === JSON.stringify(Game.characters.madara.body), magenta, solid, test: !!ch.test,
            order: Game.characterOrder.join(), artSrc: ch.art.src }; }""")
        check('Sombra: folha própria do mesmo tamanho, mesmas animações e corpo do Madara', r['loaded'] and r['same'] and r['def'] and r['body'] and r['test'], r)
        check('Sombra: sem pixels magenta (fundo removido) e com pixels visíveis', r['magenta'] == 0 and r['solid'] > 1000, r)
        check('elenco = só Madara e Sombra', r['order'] == 'madara,sombra', r['order'])
        ok = await pg.evaluate("(src) => new Promise((d) => { const i = new Image(); i.onload = () => d(i.naturalWidth > 0); i.onerror = () => d(false); i.src = src; })", r['artSrc'])
        check('Sombra: retrato gigante carrega', ok, r['artSrc'])
        r = await pg.evaluate("""() => { const app = Game.current.app; app.title.close(); app.scenery.setActive(false);
          app.begin({ mode: 'cpu', char: 'madara', p2: 'sombra', stage: 'dojo', level: 'normal' }); if (app.screen === 'vs') app.vs.finish();
          const f = app.fight; for (let i = 0; i < 300 && f.state !== 'fight'; i++) app.frame(1/60);
          const idle = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){return false;}, update(){} };
          f.p2.controller = idle; f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(228, app.scene.floorY);
          const I = Game.current.input; const tap = (a) => { I.setVirtual(a, true); app.frame(1/60); I.setVirtual(a, false); };
          const run = (n) => { for (let i = 0; i < n; i++) app.frame(1/60); };
          const out = { body: [f.p1.w, f.p1.h], other: [f.p2.w, f.p2.h] };
          let hp = f.p2.hp; tap('punch'); run(10); tap('punch'); run(12); tap('punch'); run(60); out.combo = hp - f.p2.hp;
          for (let i = 0; i < 300 && !f.p2.canAct(); i++) app.frame(1/60);
          f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(228, app.scene.floorY); run(5);
          hp = f.p2.hp; I.setVirtual('down', true); run(4); tap('punch'); run(30); I.setVirtual('down', false); run(40); out.sweep = hp - f.p2.hp;
          for (let i = 0; i < 300 && !f.p2.canAct(); i++) app.frame(1/60);
          f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(216, app.scene.floorY);
          for (let i = 0; i < 300 && !f.p2.canBeGrabbed(); i++) app.frame(1/60); // fim da invencibilidade ao levantar
          hp = f.p2.hp; I.setVirtual('right', true); tap('punch'); I.setVirtual('right', false); run(90); out.grab = hp - f.p2.hp;
          for (let i = 0; i < 300 && !f.p2.canAct(); i++) app.frame(1/60);
          f.p1.placeAt(196, app.scene.floorY); f.p2.placeAt(232, app.scene.floorY); run(5);
          hp = f.p2.hp; tap('jump'); run(14); tap('punch'); run(60); out.air = hp - f.p2.hp;
          f.p1.meter = 999; tap('special'); run(5); out.special = !!(f.p1.attack && f.p1.attack.kind === 'chimarrao'); tap('super'); run(5); out.super = f.p1.state === 'super';
          tap('domain'); run(5); out.domain = !!app.scene.domain;
          return out; }""")
        check('Sombra com o mesmo corpo do Madara em luta', r['body'] == r['other'], r)
        check('combo acerta', r['combo'] > 10, r)
        check('rasteira acerta', r['sweep'] > 0, r)
        check('agarrão acerta', r['grab'] > 0, r)
        check('chute aéreo acerta', r['air'] > 0, r)
        check('especial é o Gole Revigorante; sem super nem domínio', r['special'] and not r['super'] and not r['domain'], r)
        r = await pg.evaluate("""() => { const app = Game.current.app;
          app.begin({ mode: 'cpu', char: 'sombra', p2: 'madara', stage: 'campo', level: 'hard' }); if (app.screen === 'vs') app.vs.finish();
          const f = app.fight; for (let i = 0; i < 300 && f.state !== 'fight'; i++) app.frame(1/60);
          f.p1.controller = { t: 0, axisX(){ return 1; }, isHeld(){ return false; }, consumePress(a){ return a === 'punch' && (this.t++ % 25 === 0); }, update(){} };
          const facing = f.p2.facing; const seen = new Set(); let hits = 0, hp1 = f.p1.hp;
          for (let i = 0; i < 2400 && app.screen === 'fight'; i++) { app.frame(1/60); seen.add(f.p2.anim.name); if (f.p1.hp < hp1) hits++; hp1 = f.p1.hp; }
          return { seen: [...seen].sort(), hits, facing }; }""")
        want = {'stance', 'walk', 'jab'}   # (a CPU também toma o Gole Revigorante: nem toda luta chega ao chute)
        check('CPU com o Madara do lado direito (espelhado) luta e acerta', r['facing'] == -1 and r['hits'] >= 2 and want <= set(r['seen']), r)
        anims = await pg.evaluate("""() => { const app = Game.current.app; const f = app.fight; const out = {};
          for (const name of Object.keys(Game.sprites.madara.animations)) { f.p2.anim.play(name, true); const seen = new Set();
            for (let i = 0; i < 90; i++) { f.p2.anim.update(1/60); seen.add(f.p2.anim.frame); } out[name] = seen.size; } return out; }""")
        single = {'fall', 'crouch', 'block', 'crouchBlock', 'hurt', 'hurtHeavy', 'lie', 'domain'}
        check('todas as animações tocam (as de vários quadros trocam de quadro)', all(v >= 2 for k, v in anims.items() if k not in single), anims)
        r = await pg.evaluate("""() => new Promise((done) => { const app = Game.current.app; app.showMenu(); app.chooseTitle('versus_cpu');
          setTimeout(() => { const c = app.charsel; c.cur.p1 = c.keys.indexOf('madara'); c.render();
            setTimeout(() => { const b = c.bustOf('madara'); done({ art: !!(b && b.isArt), name: c.plates.p1.name.textContent, open: c.isOpen }); }, 400); }, 900); })""")
        check('seleção: Madara com retrato próprio e nome na placa', r['art'] and r['name'] == 'MADARA' and r['open'], r)
        r = await pg.evaluate("""() => { const app = Game.current.app;
          app.begin({ mode: 'cpu', char: 'madara', p2: 'sombra', stage: 'dojo', level: 'normal' }); if (app.screen === 'vs') app.vs.finish();
          const f = app.fight; for (let i = 0; i < 300 && f.state !== 'fight'; i++) app.frame(1/60);
          const run = (n) => { for (let i = 0; i < n; i++) app.frame(1/60); };
          const idle = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){return false;}, update(){} };
          const hold = (dirs) => ({ axisX(){ return dirs.x || 0; }, isHeld(a){ return !!dirs[a]; }, consumePress(){ return false; }, update(){} });
          const out = {}; const seen = (fx, n, fn) => { const s = new Set(); for (let i = 0; i < n; i++) { if (fn) fn(i); app.frame(1/60); s.add(fx.anim.name); } return [...s]; };
          // defesa em pé com impacto: P2 segura para trás (direita), P1 soca
          f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(226, app.scene.floorY); run(2);
          f.p2.controller = hold({ x: 1 }); f.p1.controller = { axisX(){return 0;}, isHeld(){return false;}, consumePress(a){ return a === 'punch' && !this.d && (this.d = 1); }, update(){} };
          out.block = seen(f.p2, 40);
          // agachado segurando para trás com golpe chegando: guarda baixa; e o impacto agachado
          for (let i = 0; i < 120 && !f.p2.canAct(); i++) app.frame(1/60);
          f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(226, app.scene.floorY); run(2);
          f.p2.controller = hold({ x: 1, down: true }); f.p1.controller = { axisX(){return 0;}, isHeld(){return false;}, consumePress(a){ return a === 'punch' && !this.d && (this.d = 1); }, update(){} };
          out.crouchBlock = seen(f.p2, 40);
          // levantar do agachado
          f.p1.controller = idle; f.p2.controller = idle; run(60);
          f.p2.controller = hold({ down: true }); run(20); f.p2.controller = idle;
          out.crouchUp = seen(f.p2, 10);
          // pulo e pouso
          f.p2.controller = { axisX(){return 0;}, isHeld(){return false;}, consumePress(a){ return a === 'jump' && !this.d && (this.d = 1); }, update(){} };
          out.jump = seen(f.p2, 90);
          // agarrão: arremesso começa no quadro marcado (throwFrom)
          f.p2.controller = idle; run(30);
          f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(218, app.scene.floorY); run(2);
          for (let i = 0; i < 300 && !f.p2.canBeGrabbed(); i++) app.frame(1/60);
          f.p1.controller = { axisX(){ return 1; }, isHeld(){return false;}, consumePress(a){ return a === 'punch' && !this.d && (this.d = 1); }, update(){} };
          const idx = new Set(); for (let i = 0; i < 40; i++) { app.frame(1/60); if (f.p1.anim.name === 'grab') idx.add(f.p1.anim.index); }
          out.grab = [...idx].sort();
          return out; }""")
        check('defesa em pé: guarda e impacto (block → blockHit)', 'block' in r['block'] and 'blockHit' in r['block'], r['block'])
        check('agachado: guarda baixa e impacto (crouchBlock → crouchBlockHit)', 'crouchBlock' in r['crouchBlock'] and 'crouchBlockHit' in r['crouchBlock'], r['crouchBlock'])
        check('levantar do agachado tem quadro de transição', 'crouchUp' in r['crouchUp'], r['crouchUp'])
        check('pulo: subida, queda e pouso', {'jump', 'fall', 'land'} <= set(r['jump']), r['jump'])
        check('agarrão: segura no 3º quadro e arremessa do 4º em diante', 2 in r['grab'] and 3 in r['grab'] and 5 in r['grab'], r['grab'])
        r = await pg.evaluate("""() => { const app = Game.current.app;
          app.begin({ mode: 'cpu', char: 'madara', p2: 'sombra', stage: 'dojo', level: 'normal' }); if (app.screen === 'vs') app.vs.finish();
          const f = app.fight; for (let i = 0; i < 300 && f.state !== 'fight'; i++) app.frame(1/60);
          const run = (n) => { for (let i = 0; i < n; i++) app.frame(1/60); };
          const idle = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){return false;}, update(){} };
          const once = (act) => ({ axisX(){return 0;}, isHeld(){return false;}, consumePress(a){ return a === act && !this.d && (this.d = 1); }, update(){} });
          const out = {};
          f.p2.controller = idle; f.p1.placeAt(140, app.scene.floorY); f.p2.placeAt(300, app.scene.floorY); run(2);
          f.p1.hp = 60; f.p1.controller = once('special');
          let aura = 0; const anims = new Set();
          for (let i = 0; i < 40; i++) { app.frame(1/60); anims.add(f.p1.anim.name); if (f.p1.healAura > 0) aura++; }
          const ann = document.getElementById('announce');
          out.ann = ann && !ann.hidden ? ann.textContent : null; out.anims = [...anims]; out.aura = aura;
          run(90); out.hp = f.p1.hp; out.idle = !f.p1.attack;
          const hpA = f.p1.hp; f.p1.controller = once('special'); run(80); out.spam = f.p1.hp - hpA;
          // apanhando no meio do gole: a cura para (fica o que já curou)
          f.p1.specialCooldown = 0; f.p1.hp = 50; f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(226, app.scene.floorY); run(2);
          f.p1.controller = once('special'); run(26); const before = f.p1.hp;
          f.p2.controller = once('punch'); run(60); out.interrupted = [before, f.p1.hp, f.p1.attack ? f.p1.attack.kind : null];
          // não sai de dentro do combo (jab que acertou + K não vira o gole)
          for (let i = 0; i < 300 && !(f.p1.canAct() && f.p2.canAct()); i++) app.frame(1/60);
          f.p1.specialCooldown = 0; f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(222, app.scene.floorY); f.p2.controller = idle; run(2);
          f.p1.controller = { t: 0, axisX(){return 0;}, isHeld(){return false;}, consumePress(a){ this.t++; return (a === 'punch' && this.t === 1) || (a === 'special' && this.t > 8 && this.t < 30); }, update(){} };
          const kinds = new Set(); for (let i = 0; i < 25; i++) { app.frame(1/60); if (f.p1.attack) kinds.add(f.p1.attack.kind); }
          out.cancel = [...kinds];
          return out; }""")
        check('Gole Revigorante: anima, anuncia o nome e mostra a aura', 'chimarrao' in r['anims'] and r['ann'] == 'GOLE REVIGORANTE!' and r['aura'] > 10, r)
        check('Gole Revigorante: recupera 5% da vida (60 → 65) e volta à guarda', r['hp'] == 65 and r['idle'], r['hp'])
        check('Gole Revigorante: recarga impede repetir em seguida', r['spam'] == 0, r['spam'])
        check('Gole Revigorante: um golpe no meio interrompe (cura parcial, sem completar)', r['interrupted'][2] != 'chimarrao' and r['interrupted'][1] < 55, r['interrupted'])
        check('Gole Revigorante: não sai de dentro do combo', 'chimarrao' not in r['cancel'], r['cancel'])
        r = await pg.evaluate("""() => { const app = Game.current.app;
          app.begin({ mode: 'cpu', char: 'madara', p2: 'sombra', stage: 'dojo', level: 'normal' }); if (app.screen === 'vs') app.vs.finish();
          const f = app.fight; for (let i = 0; i < 300 && f.state !== 'fight'; i++) app.frame(1/60);
          const run = (n) => { for (let i = 0; i < n; i++) app.frame(1/60); };
          const idle = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){return false;}, update(){} };
          const whip = () => ({ axisX(){return 0;}, isHeld(a){ return a === 'down'; }, consumePress(a){ return a === 'special' && !this.d && (this.d = 1); }, update(){} });
          const settle = () => { for (let i = 0; i < 400 && !(f.p1.canAct() && f.p2.canAct()); i++) app.frame(1/60); f.p1.specialCooldown = 0; };
          const out = { gb: 0, crack: 0 }; Game.events.on('guardBreak', () => out.gb++); Game.events.on('whipCrack', () => out.crack++);
          // conta só quando a imagem do efeito chega mesmo ao canvas
          let drawn = new Set(); const orig = f.p1.drawWhip; const fxImg = Game.assets.get('chicoteFx');
          f.p1.drawWhip = function (c, x, y) { const di = c.drawImage; const fi = this.attack.def.whip[this.anim.index];
            c.drawImage = function (img, ...rest) { if (img === fxImg) drawn.add(fi); return di.call(this, img, ...rest); };
            try { return orig.call(this, c, x, y); } finally { c.drawImage = di; } };
          // a uma distância (centro a centro) d, com o P2 parado ou defendendo: quanto tirou e em que estado ficou
          const at = (d, ctrl2) => { settle(); f.p2.hp = f.p2.maxHp; f.p1.hp = f.p1.maxHp; f.p1.stun = 0; f.p2.stun = 0;
            f.p1.placeAt(120, app.scene.floorY); run(1); f.p2.placeAt(f.p1.cx + d - f.p2.w / 2, app.scene.floorY);
            f.p2.controller = ctrl2 || idle; run(2); const dist = Math.round(f.p2.cx - f.p1.cx); const hp = f.p2.hp;
            f.p1.controller = whip(); const st = new Set(); let p1free = -1, p2free = -1, broke = -1;
            for (let i = 0; i < 110; i++) { app.frame(1/60); st.add(f.p2.state);
              if (broke < 0 && hp !== f.p2.hp) broke = i;
              if (broke >= 0 && p1free < 0 && !f.p1.attack && f.p1.canAct()) p1free = i; if (broke >= 0 && p2free < 0 && f.p2.canAct()) p2free = i; }
            f.p1.controller = idle; return { dist, dmg: hp - f.p2.hp, states: [...st], adv: p2free - p1free }; };
          f.p1.controller = whip(); f.p2.controller = idle; f.p1.placeAt(120, app.scene.floorY); f.p2.placeAt(330, app.scene.floorY); run(2);
          const anims = new Set(); for (let i = 0; i < 20; i++) { app.frame(1/60); if (f.p1.attack) anims.add(f.p1.attack.kind); }
          const ann = document.getElementById('announce'); out.ann = ann && !ann.hidden ? ann.textContent : null; out.kind = [...anims];
          run(80);
          out.fx = !!(Game.assets.get('chicoteFx') && Game.assets.get('chicoteFx').naturalWidth > 0 && Game.assets.get('chicoteFxSombra').naturalWidth > 0);
          out.nfx = Game.SKILL_FX.chicote.frames.length;
          out.mid = at(55); out.tip = at(88); out.far = at(112);
          out.drawn = [...drawn].filter((v) => v >= 0).sort((a, b) => a - b);
          const back = { axisX(){ return 1; }, isHeld(){ return false; }, consumePress(){ return false; }, update(){} };
          out.guard = at(60, back); out.gbCount = out.gb;
          const backLow = { axisX(){ return 1; }, isHeld(a){ return a === 'down'; }, consumePress(){ return false; }, update(){} };
          out.guardLow = at(60, backLow);
          // sai de dentro do combo: jab que acertou + ↓ K vira o chicote
          settle(); f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(222, app.scene.floorY); f.p2.controller = idle; run(2);
          f.p1.controller = { f: 0, axisX(){return 0;}, isHeld(a){ return a === 'down' && this.f >= 4; }, consumePress(a){ return (a === 'punch' && this.f === 1 && !this.p && (this.p = 1)) || (a === 'special' && this.f === 5 && !this.s && (this.s = 1)); }, update(){ this.f++; } };
          const kinds = new Set(); for (let i = 0; i < 25; i++) { app.frame(1/60); if (f.p1.attack) kinds.add(f.p1.attack.kind); }
          out.cancel = [...kinds]; run(90);
          // espelhado: Madara do lado direito virado para a esquerda
          settle(); f.p2.hp = f.p2.maxHp; f.p2.placeAt(120, app.scene.floorY); f.p1.placeAt(190, app.scene.floorY); f.p2.controller = idle; run(3);
          const hpL = f.p2.hp; f.p1.controller = whip(); run(100); out.left = { facing: f.p1.facing, dmg: hpL - f.p2.hp };
          return out; }""")
        check('Chicote Escaldante: ↓ + K, anuncia o nome', 'chicote' in r['kind'] and r['ann'] == 'CHICOTE ESCALDANTE!', (r['kind'], r['ann']))
        check('Chicote Escaldante: efeito carregado (verde e roxo) e desenhado em todos os quadros', r['fx'] and r['drawn'] == list(range(r['nfx'])), (r['nfx'], r['drawn']))
        check('Chicote Escaldante: acerta a média distância; a ponta bate mais forte; longe não acerta',
              r['mid']['dmg'] > 0 and r['tip']['dmg'] > r['mid']['dmg'] and r['far']['dmg'] == 0, (r['mid'], r['tip'], r['far']))
        check('Chicote Escaldante: estalo toca uma vez por golpe', r['crack'] >= 4, r['crack'])
        check('Chicote Escaldante: quebra a defesa em pé (fica aberto, leva parte do dano, quem bateu age primeiro)',
              r['guard']['dmg'] > 0 and 'block' not in r['guard']['states'] and r['gbCount'] >= 1 and r['guard']['adv'] > 6 and r['mid']['adv'] > 0, (r['guard'], r['mid']['adv']))
        check('Chicote Escaldante: quebra a defesa agachada também', r['guardLow']['dmg'] > 0 and 'block' not in r['guardLow']['states'], r['guardLow'])
        check('Chicote Escaldante: sai de dentro do combo (jab → ↓ K)', 'chicote' in r['cancel'], r['cancel'])
        check('Chicote Escaldante: espelhado (virado para a esquerda) acerta', r['left']['facing'] == -1 and r['left']['dmg'] > 0, r['left'])
        check('sem erros no console', not errors, errors[:5])
        await b.close()
    print('FALHOU:', fails) if fails else print('OK')
    sys.exit(1 if fails else 0)

asyncio.run(main())
