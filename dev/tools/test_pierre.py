"""Pierre Parrish: combo, Fio Ceifador (acerta de longe, um por vez, defendido tira um pouco), Punhos de Teia
Reforçada (mais dano, fura a defesa, acaba no tempo), FORMA ARACNÍDEA e Catedral de Seda (leque de três fios,
casulo garantido). Sai com código 1 se algo essencial falhar."""
import asyncio
import json
import sys
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        pg.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' else None)
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS)
        print('setup', await pg.evaluate("() => T.setup('pierre', 'trovao')"))
        r = await pg.evaluate("""() => { const f = Game.current.app.fight; const sc = Game.current.app.scene; const out = {};
          window.EV = []; for (const n of ['webBlade', 'webFists', 'webPunch', 'arachnid', 'arachnidForm', 'arachnidEnd', 'sureHit', 'block'])
            Game.events.on(n, (d = {}) => EV.push(n + (d.last ? ':fim' : '')));
          const blades = () => sc.entities.filter((e) => e instanceof Game.Projectile && e.kindName === 'webBlade' && !e.dead);
          const reset = () => { f.p1.hp = 100; f.p2.hp = 100; f.p1.specialCooldown = 0; f.p1.attack = null; f.p1.webFists = 0; f.p1.spider = 0; f.p1.enterIdle(); f.p2.enterIdle();
            for (const e of blades()) e.dead = true; T.ctl.held = {}; T.ctl.presses = {}; EV.length = 0; };
          const combo = () => { for (let k = 0; k < 3; k++) { T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(14); } };
          // combo J J J
          reset(); T.place(200, 222); T.run(2); let hp = f.p2.hp;
          combo(); T.run(50);
          out.combo = [hp - f.p2.hp, f.p2.state];
          T.run(150);
          // Fio Ceifador de longe
          reset(); T.place(100, 260); T.run(2); hp = f.p2.hp;
          T.inp('special', true); T.run(1); T.inp('special', false); T.run(8);
          let maxN = 0; for (let i = 0; i < 60; i++) { T.run(1); maxN = Math.max(maxN, blades().length); }
          out.fio = [hp - f.p2.hp, f.p2.state, 'fios', maxN, EV.slice()];
          T.run(120);
          // um fio por vez: apertar de novo com o fio no ar não sai outro
          reset(); T.place(40, 360); T.run(2);
          T.inp('special', true); T.run(1); T.inp('special', false); T.run(14);
          f.p1.specialCooldown = 0; T.run(12); f.p1.specialCooldown = 0;
          T.inp('special', true); T.run(1); T.inp('special', false); T.run(4);
          out.um_por_vez = [blades().length, EV.filter((e) => e === 'webBlade').length];
          T.run(120);
          // defendido: tira um pouco (desgaste de especial)
          reset(); T.place(100, 260); T.run(2); hp = f.p2.hp;
          T.ctl.held.right = true; T.inp('special', true); T.run(1); T.inp('special', false); T.run(70); T.ctl.held.right = false;
          out.fio_defendido = [hp - f.p2.hp, EV.slice()];
          T.run(120);
          // Punhos de Teia: liga, combo bate mais forte
          reset(); T.place(200, 222); T.run(2);
          T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false); T.run(40);
          const ligado = f.p1.webFists; hp = f.p2.hp;
          combo(); T.run(50);
          out.punhos = [hp - f.p2.hp, 'tempo', Math.round(ligado * 10) / 10, EV.slice()];
          T.run(150);
          // Punhos de Teia contra defesa: passa um pouco do dano
          f.p1.webFists = 6; f.p2.hp = 100; f.p1.enterIdle(); f.p2.enterIdle(); T.place(200, 222); T.run(2); hp = f.p2.hp; EV.length = 0;
          T.ctl.held.right = true; combo(); T.run(30); T.ctl.held.right = false;
          out.punhos_defendido = [hp - f.p2.hp, EV.slice()];
          // acaba no tempo
          T.run(60 * 7);
          out.punhos_acabou = Math.round(f.p1.webFists * 10) / 10;
          T.run(60);
          // FORMA ARACNÍDEA: transformação que dura um tempo (não bate sozinha)
          reset(); f.p1.meter = f.p1.maxMeter; T.place(140, 250); T.run(2); hp = f.p2.hp;
          T.inp('super', true); T.run(1); T.inp('super', false); T.run(60 * 2);
          const forma = Math.round(f.p1.spider * 10) / 10; const semDano = hp - f.p2.hp;
          const superDeNovo = f.p1.superReady;
          T.place(200, 222); T.run(2); hp = f.p2.hp; combo(); T.run(50);
          const comboForma = hp - f.p2.hp;
          T.run(60); f.p1.specialCooldown = 0; T.place(80, 330); T.run(2);
          T.inp('special', true); T.run(1); T.inp('special', false); let fiosForma = 0; for (let i = 0; i < 30; i++) { T.run(1); fiosForma = Math.max(fiosForma, blades().length); }
          const vel0 = f.p1.cx; T.inp('right', true); T.run(30); T.inp('right', false); const andou = Math.round(f.p1.cx - vel0);
          for (let i = 0; i < 60 * 14 && f.p1.spider > 0; i++) T.run(1);
          out.super = ['forma', forma, 'dano sozinha', semDano, 'super de novo?', superDeNovo, 'combo transformado', comboForma, 'fios', fiosForma, 'andou', andou, 'acabou', f.p1.spider, EV.slice()];
          T.run(60);
          // Catedral de Seda: leque de três fios e casulo garantido
          reset(); f.p1.meter = f.p1.maxMeter; T.place(110, 290); T.run(2); hp = f.p2.hp;
          T.inp('domain', true); T.run(1); T.inp('domain', false); T.run(150);
          f.p1.specialCooldown = 0; T.inp('special', true); T.run(1); T.inp('special', false);
          let fan = 0; for (let i = 0; i < 30; i++) { T.run(1); fan = Math.max(fan, blades().length); }
          T.run(60 * 6);
          out.dominio = [hp - f.p2.hp, 'fios no leque', fan, EV.filter((e) => e !== 'block'), !!sc.domain, sc.domain && sc.domain.def.name];
          return out; }""")
        for k, v in r.items():
            print(k, json.dumps(v, ensure_ascii=False))
        print('ERROS', errors[:8])
        ok = (r['combo'][0] > 0 and r['fio'][0] > 0 and r['um_por_vez'][0] == 1 and r['fio_defendido'][0] > 0
              and r['punhos'][0] > r['combo'][0] and r['punhos_defendido'][0] > 0 and r['punhos_acabou'] == 0
              and r['super'][1] >= 11 and r['super'][3] == 0 and r['super'][5] is False and r['super'][7] > r['combo'][0] and r['super'][9] == 2 and r['super'][13] == 0 and 'arachnidEnd' in r['super'][14] and r['dominio'][2] == 3 and 'sureHit' in r['dominio'][3] and not errors)
        print('OK' if ok else 'FALHOU')
        await b.close()
        sys.exit(0 if ok else 1)

asyncio.run(main())
