import os
"""Desafios: roda a lista de missões de cada um dos lutadores e confere que todas completam."""
import asyncio, json, sys
ONLY = sys.argv[1:]
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')

SIG = {
    'marionete': "T.tap('special'); T.run(40); T.tap('special'); T.run(120);",
    'pavio': "T.inp('down', true); T.run(1); T.tap('special'); T.inp('down', false); T.run(330);",
    'gelida': "T.tap('special'); T.run(120);",
    'orbita': "T.inp('down', true); T.run(1); T.tap('special'); T.inp('down', false); T.run(120);",
    'ampulheta': "f.p2.placeAt(260, app.scene.floorY); T.run(1); T.tap('special'); T.run(150);",
    'hood': "T.inp('special', true); T.run(80); T.inp('special', false); T.run(120);",
    'welder': "T.inp('down', true); T.run(1); T.tap('special'); T.inp('down', false); T.run(150);",
    'ademoir': "T.tap('special'); T.run(120);",
    'dama': "T.tap('special'); T.run(150);",
    'pierre': "T.inp('down', true); T.run(1); T.tap('special'); T.inp('down', false); T.run(40); T.tap('punch'); T.run(60);",
}
def step_for(key, text):
    if text.startswith('Combo'): return "T.tap('punch'); T.run(13); T.tap('punch'); T.run(14); T.tap('punch'); T.run(90);"
    if text.startswith('Rasteira'): return "T.inp('down', true); T.run(2); T.tap('punch'); T.run(20); T.inp('down', false); T.run(80);"
    if text.startswith('Especial'): return "T.tap('special'); T.run(100);"
    if text.startswith('Segundo'): return "T.inp('down', true); T.run(1); T.tap('special'); T.inp('down', false); T.run(90);"
    if text.startswith('Agarr'): return "T.inp('right', true); T.run(1); T.tap('punch'); T.inp('right', false); T.run(120);"
    if text.startswith('Cancele'): return "T.tap('punch'); T.run(13); T.tap('punch'); T.run(9); T.tap('special'); T.run(90);"
    if text.startswith('Super') and key == 'ampulheta': return "T.tap('super'); T.run(50); T.tap('punch'); T.run(13); T.tap('punch'); T.run(14); T.tap('punch'); T.run(400);"
    if text.startswith('Super') and key == 'pierre': return "T.tap('super'); T.run(100); T.tap('punch'); T.run(60);"
    if text.startswith('Super'): return "T.tap('super'); T.run(320);"
    if text.startswith('Dom'): return "T.tap('domain'); T.run(560);"
    return SIG[key]

READY = """() => { const app = Game.current.app; const f = app.fight;
  for (let i = 0; i < 900 && (!f.p2.canAct() || f.p2.invulnerable() || !f.p1.canAct() || f.p1.attack || f.p1.charging || f.p1.armor || app.scene.domain
    || app.trials.doneT > 0 || f.p1.specialCooldown > 0 || app.scene.entities.some((e) => (e instanceof Game.TimeBomb || e instanceof Game.TimeBubble || e instanceof Game.PuppetString || e instanceof Game.CutRoot || e instanceof Game.Pawn) && !e.dead)); i++) app.frame(1/60);
  f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(222, app.scene.floorY); f.p1.facing = 1; T.run(2); }"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(800)
        await pg.evaluate("() => { localStorage.removeItem('lutaPixel.trials'); }")
        order = await pg.evaluate("() => Game.characterOrder")
        fails = []
        for idx, key in enumerate(order):
            if ONLY and key not in ONLY: continue
            await pg.evaluate("() => Game.current.app.showMenu()")
            await pg.wait_for_timeout(150)
            await pg.click('#row-mode [data-value=trials]')
            cards = await pg.query_selector_all('#roster .card')
            await cards[idx].click()
            await pg.click('#start-btn')
            await pg.wait_for_timeout(200)
            texts = await pg.evaluate("""() => { const app = Game.current.app; window.T = {
              run: (n) => { for (let i = 0; i < n; i++) app.frame(1/60); },
              inp: (a, on) => Game.current.input.setVirtual(a, on),
              tap: (a) => { Game.current.input.setVirtual(a, true); T.run(1); Game.current.input.setVirtual(a, false); },
            }; const f = app.fight; for (let i = 0; i < 300 && f.state !== 'fight'; i++) app.frame(1/60);
            return [f.p1.charKey, app.trials.list.map((m) => m.text)]; }""")
            assert texts[0] == key, texts
            res = []
            for i, text in enumerate(texts[1]):
                await pg.evaluate(READY)
                js = step_for(key, text)
                r = await pg.evaluate("() => { const app = Game.current.app; const f = app.fight; " + js + " T.run(60); return Game.current.app.trials.index; }")
                ok = r > i
                res.append('ok' if ok else 'FALHOU')
                if not ok:
                    fails.append((key, text))
                    # pula a missão para testar as próximas
                    await pg.evaluate("() => { const t = Game.current.app.trials; t.index += 1; t.render(); }")
            print(f'{key:10s}', ' '.join(res))
        print('falhas:', fails)
        print('salvo:', await pg.evaluate("() => localStorage.getItem('lutaPixel.trials')"))
        await pg.evaluate("() => Game.current.app.showMenu()")
        await pg.wait_for_timeout(150)
        print('nota:', await pg.evaluate("() => document.getElementById('menu-note').textContent"))
        print('errors:', errors[:6])
        await b.close()

asyncio.run(main())
