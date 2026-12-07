"""Ademoir: combo, Raiz de Corte (duas curvas, baixo e alto), Armadura de Carvalho, super e Nova Floresta."""
import asyncio
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        pg.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' else None)
        await pg.goto(URL); await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS)
        print('setup', await pg.evaluate("() => T.setup('ademoir', 'trovao')"))
        r = await pg.evaluate("""() => { const f = Game.current.app.fight; const sc = Game.current.app.scene; const out = {};
          window.EV = []; for (const n of ['rootBurst', 'rootCurve', 'rootWhip', 'armorUp', 'armorHit', 'armorBreak', 'armorFade', 'oakPlant', 'forestGrow', 'sureHit'])
            Game.events.on(n, (d = {}) => EV.push(n + (d.curve ? d.curve : '') + (d.stage ? d.stage : '') + (d.result ? ':' + d.result : '') + (d.left !== undefined ? ':' + Math.round(d.left * 100) / 100 : '')));
          // combo J J J
          T.place(200, 226); T.run(2); let hp = f.p2.hp;
          T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(14); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(14);
          T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(60);
          out.combo = [hp - f.p2.hp, f.p2.state];
          T.run(150);
          // Raiz de Corte de meia distância: corre até ele e faz as duas curvas
          f.p2.hp = 100; T.place(150, 260); T.run(2); EV.length = 0; hp = f.p2.hp;
          T.inp('special', true); T.run(1); T.inp('special', false);
          let travel = 0; for (let i = 0; i < 90; i++) { T.run(1); if (sc.entities.some((e) => e instanceof Game.CutRoot && e.phase === 'travel')) travel++; }
          out.raiz = [hp - f.p2.hp, f.p2.state, 'quadros andando', travel, EV.slice()];
          T.run(150);
          // defesa: agachado pega a 1ª, em pé a 2ª (segurando para trás o tempo todo)
          f.p2.hp = 100; f.p1.specialCooldown = 0; T.place(150, 260); T.run(2); EV.length = 0; hp = f.p2.hp;
          T.ctl.held.right = true; T.ctl.held.down = true;
          T.inp('special', true); T.run(1); T.inp('special', false);
          for (let i = 0; i < 120; i++) { T.run(1); if (EV.some((e) => e.startsWith('rootCurve1'))) { T.ctl.held.down = false; } }
          T.ctl.held.right = false; T.ctl.held.down = false;
          out.defendendo = [hp - f.p2.hp, EV.slice()];
          T.run(120);
          // só agachado: a 2ª curva (de cima) entra
          f.p2.hp = 100; f.p1.specialCooldown = 0; T.place(150, 260); T.run(2); EV.length = 0; hp = f.p2.hp;
          T.ctl.held.right = true; T.ctl.held.down = true;
          T.inp('special', true); T.run(1); T.inp('special', false); T.run(120);
          T.ctl.held.right = false; T.ctl.held.down = false;
          out.so_agachado = [hp - f.p2.hp, EV.slice()];
          T.run(150);
          // Armadura: vira a forma (sem cajado); o Trovão bate: recua normal, mas toma 25% a menos e a casca racha
          f.p1.hp = 100; f.p2.hp = 100; f.p1.specialCooldown = 0; T.place(200, 222); T.run(2); EV.length = 0;
          T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false); T.run(30);
          out.armadura = [!!f.p1.armor, f.p1.armor && f.p1.armor.hp, f.p1.armor && Math.round(f.p1.armor.t * 10) / 10];
          const states = [];
          for (let k = 0; k < 3; k++) { f.p2.placeAt(f.p1.cx + 14 - f.p2.w / 2 + 8, sc.floorY); const h0 = f.p1.hp; T.ctl.presses.punch = true; T.run(4);
            for (let i = 0; i < 20; i++) { T.run(1); }
            states.push([f.p1.state, h0 - f.p1.hp, f.p1.armor ? Math.round(f.p1.armor.hp) : 'quebrou']); T.run(30); }
          out.golpes_na_armadura = states;
          // golpe dele na forma: o jab (5) sai com 6, e com alcance de manopla
          f.p2.hp = 100; T.place(200, 220); T.run(2); hp = f.p2.hp;
          const hasArmor = !!f.p1.armor;
          T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(30);
          out.jab_na_forma = [hasArmor, hp - f.p2.hp];
          // quebra: muito dano de uma vez
          if (f.p1.armor) { f.p1.armor.hp = 3; f.p2.placeAt(f.p1.cx + 14 - f.p2.w / 2 + 8, sc.floorY); T.ctl.presses.punch = true; T.run(30); }
          out.quebra = [!!f.p1.armor, f.p1.armorCd > 0];
          out.armaduraEv = EV.slice();
          T.run(200);
          // sem armadura, o mesmo golpe do Trovão tira mais
          f.p1.armor = null; f.p1.hp = 100; f.p2.placeAt(f.p1.cx + 14 - f.p2.w / 2 + 8, sc.floorY); T.run(2); hp = f.p1.hp;
          T.ctl.presses.punch = true; T.run(30);
          out.sem_armadura = hp - f.p1.hp;
          T.run(200);
          // super: investida + 3 golpes + carvalho
          f.p1.hp = 100; f.p2.hp = 100; f.p1.meter = f.p1.maxMeter; T.place(200, 250); T.run(2); EV.length = 0; hp = f.p2.hp;
          T.inp('super', true); T.run(1); T.inp('super', false); T.run(200);
          out.super = [hp - f.p2.hp, f.p2.state, EV.slice()];
          T.run(200);
          // Nova Floresta: a floresta cresce por tempo (3 estágios), a armadura brota na hora e não acaba
          f.p1.hp = 100; f.p2.hp = 100; f.p1.meter = f.p1.maxMeter; f.p1.armorCd = 0; f.p1.armor = null; T.place(200, 260); T.run(2); EV.length = 0; hp = f.p2.hp;
          T.inp('domain', true); T.run(1); T.inp('domain', false);
          const stages = []; let armorT = [];
          for (let i = 0; i < 60 * 12; i++) { T.run(1); const d = sc.domain; if (d && d.stage && stages[stages.length - 1] !== d.stage) { stages.push(d.stage); armorT.push(f.p1.armor ? Math.round(f.p1.armor.t * 10) / 10 : null); } }
          out.dominio = [hp - f.p2.hp, stages, armorT, EV.filter((e) => e.startsWith('forestGrow') || e.startsWith('sureHit') || e.startsWith('armorUp')), !!sc.domain,
            'armadura depois', f.p1.armor ? Math.round(f.p1.armor.t * 10) / 10 : null];
          return out; }""")
        for k, v in r.items():
            print(k, v)
        print('errors', errors[:8])
        await b.close()

asyncio.run(main())
