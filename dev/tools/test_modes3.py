import os
"""Modos novos: Equipes 3x3, Caos e Desafios, do menu até o resultado."""
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/'

KO_P2 = """() => { const app = Game.current.app; const f = app.fight;
  for (let i = 0; i < 300 && f.state !== 'fight'; i++) app.frame(1/60);
  f.p2.hp = 1; f.p2.controller = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){return false;}, update(){} };
  f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(220, app.scene.floorY);
  Game.current.input.setVirtual('punch', true); app.frame(1/60); Game.current.input.setVirtual('punch', false);
  for (let i = 0; i < 700 && app.screen !== 'result'; i++) app.frame(1/60);
  return [app.screen, document.getElementById('result-title').textContent, document.getElementById('result-sub').textContent,
    [...document.querySelectorAll('#result-actions button')].map((b) => b.textContent)]; }"""
KO_P1 = """() => { const app = Game.current.app; const f = app.fight;
  for (let i = 0; i < 300 && f.state !== 'fight'; i++) app.frame(1/60);
  f.p1.hp = 1; f.p2.controller = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){return false;}, update(){} };
  f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(220, app.scene.floorY);
  f.p2.controller = { t: 0, axisX(){return 0;}, isHeld(){return false;}, consumePress(a){ return a === 'punch' && (this.t++ % 20 === 0); }, update(){} };
  for (let i = 0; i < 900 && app.screen !== 'result'; i++) app.frame(1/60);
  return [app.screen, document.getElementById('result-title').textContent, document.getElementById('result-sub').textContent]; }"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(1000)

        # ---------- EQUIPES
        print('== Equipes 3x3 (escondido no menu enquanto o jogo tem 2 lutadores; aberto direto)')
        await pg.evaluate("() => { const a = Game.current.app; a.title.close(); a.menu.open(['arcade', 'team']); }")
        await pg.wait_for_timeout(200)
        await pg.click('#row-mode [data-value=team]')
        cards = await pg.query_selector_all('#roster .card')
        await cards[1].click()   # Sombra (o Madara já vem marcado)
        await pg.click('#start-btn'); await pg.wait_for_timeout(50); await pg.wait_for_function("() => !Game.current.app.transit")  # equipe incompleta: completa no sorteio e começa
        await pg.wait_for_timeout(400)
        info = await pg.evaluate("() => { const t = Game.current.app.team; return { mine: t.mine, theirs: t.theirs, screen: Game.current.app.screen, vs: document.getElementById('vs-stage').textContent }; }")
        print(' ', info)
        if len(info['mine']) != 3 or len(info['theirs']) != 3: errors.append('equipe incompleta (com 2 lutadores deve repetir)')
        await pg.evaluate("() => Game.current.app.vs.finish()")
        hud = await pg.evaluate("() => [...document.querySelectorAll('.hud-team')].map((el) => [...el.children].map((c) => c.className))")
        print('  HUD equipes:', hud)
        await pg.wait_for_timeout(200)
        await pg.screenshot(path=OUT + 'm_team_fight.png')
        # luta 1: venço; luta 2: perco; depois venço até o fim
        r = await pg.evaluate(KO_P2); print('  luta 1:', r)
        await pg.evaluate("() => [...document.querySelectorAll('#result-actions button')][0].click()")
        await pg.evaluate("() => Game.current.app.vs.finish()")
        r = await pg.evaluate("() => { const f = Game.current.app.fight; return [f.p1.charKey, f.p1.hp, f.p2.charKey, f.p2.hp]; }")
        print('  luta 2 começa com:', r)
        r = await pg.evaluate(KO_P1); print('  luta 2:', r)
        for k in range(3, 7):
            st = await pg.evaluate("() => Game.current.app.team && [Game.current.app.team.i, Game.current.app.team.j]")
            if st[1] >= 3 or st[0] >= 3:
                break
            await pg.evaluate("() => [...document.querySelectorAll('#result-actions button')][0].click()")
            await pg.evaluate("() => Game.current.app.vs.finish()")
            r = await pg.evaluate(KO_P2); print(f'  luta {k}:', r)
        await pg.screenshot(path=OUT + 'm_team_end.png')
        stats = await pg.evaluate("() => [...document.querySelectorAll('#result-stats li')].map((li) => li.textContent)")
        print('  ', stats)
        await pg.evaluate("() => Game.current.app.showMenu()")

        # ---------- CAOS
        print('== Caos')
        await pg.click('#title .kz-btn[aria-label="CAOS"]')
        await pg.wait_for_timeout(50); await pg.wait_for_function("() => !Game.current.app.transit")
        await pg.click('#start-btn'); await pg.wait_for_timeout(50); await pg.wait_for_function("() => !Game.current.app.transit")
        await pg.wait_for_timeout(300)
        await pg.evaluate("() => Game.current.app.vs.finish()")
        r = await pg.evaluate("""() => { const app = Game.current.app; const f = app.fight; for (let i = 0; i < 300 && f.state !== 'fight'; i++) app.frame(1/60);
          const rules = [f.chaos.rule.key]; const bar = !document.getElementById('chaos-bar').hidden;
          for (let i = 0; i < 60 * 25; i++) { app.frame(1/60); if (rules[rules.length - 1] !== f.chaos.rule.key) rules.push(f.chaos.rule.key); }
          return { rules, bar, name: document.querySelector('.chaos-name').textContent, chaos: !!app.scene.chaos, speed: f.speed }; }""")
        print(' ', r)
        # cada regra, uma por uma
        r = await pg.evaluate("""() => { const app = Game.current.app; const f = app.fight; const out = {};
          for (const rule of Game.CHAOS_RULES) {
            f.chaos.rule = null; f.chaos.t = 0; Game.CHAOS_RULES.forEach((x) => { x._w = x.weight; x.weight = x === rule ? 1 : 0.000001; });
            f.chaos.pick(true); Game.CHAOS_RULES.forEach((x) => { x.weight = x._w; });
            f.p1.hp = 100; f.p2.hp = 100;
            for (let i = 0; i < 90; i++) app.frame(1/60);
            out[rule.key] = { picked: f.chaos.rule.key, g: app.scene.chaos.gravity, inv: +f.p1.inverted.toFixed(2), meter: Math.round(f.p1.meter),
              meteors: app.scene.entities.filter((e) => e instanceof Game.Strike && e.kind === 'meteor').length };
          }
          return out; }""")
        for k, v in r.items():
            print('   ', k, v)
        await pg.wait_for_timeout(300)
        await pg.screenshot(path=OUT + 'm_chaos.png')
        await pg.evaluate("() => Game.current.app.showMenu()")

        # ---------- DESAFIOS
        print('== Desafios')
        await pg.evaluate("() => { localStorage.removeItem('lutaPixel.trials'); }")
        await pg.click('#title .kz-btn[aria-label="DESAFIOS"]')
        await pg.wait_for_timeout(50); await pg.wait_for_function("() => !Game.current.app.transit")
        await pg.evaluate("() => { Game.current.app.menu.row = 5; }")  # tocar no já escolhido não começa
        cards = await pg.query_selector_all('#roster .card')
        await cards[1].click()  # Sombra
        await pg.click('#start-btn'); await pg.wait_for_timeout(50); await pg.wait_for_function("() => !Game.current.app.transit")
        await pg.wait_for_timeout(300)
        steps = [
            ('J J J', "T.tap('punch'); T.run(13); T.tap('punch'); T.run(14); T.tap('punch'); T.run(90);"),
            ('rasteira', "T.inp('down', true); T.run(2); T.tap('punch'); T.run(20); T.inp('down', false); T.run(80);"),
            ('especial', "T.tap('special'); T.run(100);"),
            ('↓ K', "T.inp('down', true); T.run(2); T.tap('special'); T.inp('down', false); T.run(100);"),
            ('chute aér.', "f.p1.placeAt(190, app.scene.floorY); T.run(1); T.tap('jump'); T.run(14); T.tap('punch'); T.run(90);"),
        ]  # Sombra: combo, rasteira, Gole Revigorante, Chicote Escaldante e chute aéreo (sem super nem domínio)
        await pg.evaluate("""() => { const app = Game.current.app; window.T = {
          run: (n) => { for (let i = 0; i < n; i++) app.frame(1/60); },
          inp: (a, on) => Game.current.input.setVirtual(a, on),
          tap: (a) => { Game.current.input.setVirtual(a, true); T.run(1); Game.current.input.setVirtual(a, false); },
        }; const f = app.fight; for (let i = 0; i < 300 && f.state !== 'fight'; i++) app.frame(1/60); return f.state; }""")
        for name, js in steps:
            await pg.evaluate("() => { const app = Game.current.app; const f = app.fight; for (let i = 0; i < 600 && (!f.p2.canAct() || f.p2.invulnerable() || !f.p1.canAct() || f.p1.attack || f.p1.specialCooldown > 0 || app.scene.domain || app.trials.doneT > 0 || f.p1.specialCooldown > 0 || app.scene.entities.some((e) => e instanceof Game.TimeBomb && !e.dead)); i++) app.frame(1/60); f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(222, app.scene.floorY); T.run(2); }")
            r = await pg.evaluate("() => { const app = Game.current.app; const f = app.fight; " + js + " const t = Game.current.app.trials; return [t.index, t.finished, document.querySelector('#trials .trials-head b').textContent]; }")
            print(f'  {name:10s}', r)
        if not r[1]: errors.append('desafios da Sombra não completaram: ' + str(r))
        await pg.screenshot(path=OUT + 'm_trials.png')
        print('  salvo:', await pg.evaluate("() => localStorage.getItem('lutaPixel.trials')"))
        await pg.evaluate("() => Game.current.app.showMenu()")
        await pg.wait_for_timeout(200)
        print('  nota do menu:', await pg.evaluate("() => document.getElementById('menu-note').textContent"))
        print('errors:', errors[:6])
        await b.close()
        raise SystemExit(1 if errors else 0)

asyncio.run(main())
