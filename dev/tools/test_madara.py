"""Madara (personagem de teste): folha e animações carregadas, todas as animações tocam, combo,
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
        r = await pg.evaluate("""() => { const app = Game.current.app; app.title.close(); app.scenery.setActive(false);
          app.begin({ mode: 'cpu', char: 'madara', p2: 'hood', stage: 'dojo', level: 'normal' }); if (app.screen === 'vs') app.vs.finish();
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
          f.p1.meter = 999; tap('special'); run(5); out.special = !!(f.p1.attack && f.p1.attack.kind !== 'jab'); tap('super'); run(5); out.super = f.p1.state === 'super';
          tap('domain'); run(5); out.domain = !!app.scene.domain;
          return out; }""")
        check('corpo maior que o padrão', r['body'][1] > r['other'][1] and r['body'][0] > r['other'][0], r)
        check('combo acerta um lutador menor', r['combo'] > 10, r)
        check('rasteira acerta', r['sweep'] > 0, r)
        check('agarrão acerta', r['grab'] > 0, r)
        check('chute aéreo acerta', r['air'] > 0, r)
        check('sem especial, super ou domínio (nada acontece)', not r['special'] and not r['super'] and not r['domain'], r)
        r = await pg.evaluate("""() => { const app = Game.current.app;
          app.begin({ mode: 'cpu', char: 'pierre', p2: 'madara', stage: 'campo', level: 'hard' }); if (app.screen === 'vs') app.vs.finish();
          const f = app.fight; for (let i = 0; i < 300 && f.state !== 'fight'; i++) app.frame(1/60);
          f.p1.controller = { t: 0, axisX(){ return 1; }, isHeld(){ return false; }, consumePress(a){ return a === 'punch' && (this.t++ % 25 === 0); }, update(){} };
          const facing = f.p2.facing; const seen = new Set(); let hits = 0, hp1 = f.p1.hp;
          for (let i = 0; i < 2400 && app.screen === 'fight'; i++) { app.frame(1/60); seen.add(f.p2.anim.name); if (f.p1.hp < hp1) hits++; hp1 = f.p1.hp; }
          return { seen: [...seen].sort(), hits, facing }; }""")
        want = {'stance', 'walk', 'jab', 'cross', 'kick'}
        check('CPU com o Madara do lado direito (espelhado) luta e acerta', r['facing'] == -1 and r['hits'] > 3 and want <= set(r['seen']), r)
        anims = await pg.evaluate("""() => { const app = Game.current.app; const f = app.fight; const out = {};
          for (const name of Object.keys(Game.sprites.madara.animations)) { f.p2.anim.play(name, true); const seen = new Set();
            for (let i = 0; i < 90; i++) { f.p2.anim.update(1/60); seen.add(f.p2.anim.frame); } out[name] = seen.size; } return out; }""")
        single = {'fall', 'crouch', 'block', 'crouchBlock', 'hurt', 'hurtHeavy', 'lie', 'domain'}
        check('todas as animações tocam (as de vários quadros trocam de quadro)', all(v >= 2 for k, v in anims.items() if k not in single), anims)
        r = await pg.evaluate("""() => new Promise((done) => { const app = Game.current.app; app.showMenu(); app.chooseTitle('versus_cpu');
          setTimeout(() => { const c = app.charsel; c.cur.p1 = c.keys.indexOf('madara'); c.render();
            setTimeout(() => { const b = c.bustOf('madara'); done({ art: !!(b && b.isArt), name: c.plates.p1.name.textContent, open: c.isOpen }); }, 400); }, 900); })""")
        check('seleção: Madara com retrato próprio e nome na placa', r['art'] and r['name'] == 'MADARA' and r['open'], r)
        check('sem erros no console', not errors, errors[:5])
        await b.close()
    print('FALHOU:', fails) if fails else print('OK')
    sys.exit(1 if fails else 0)

asyncio.run(main())
