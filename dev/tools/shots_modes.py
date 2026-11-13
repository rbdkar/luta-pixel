import os
"""Fotos dos modos novos em uso normal (desktop e celular)."""
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/'

TO_FIGHT = """() => { const app = Game.current.app; if (app.vs && app.screen === 'vs') app.vs.finish();
  const f = app.fight; for (let i = 0; i < 400 && f.state !== 'fight'; i++) app.frame(1/60); return [app.screen, f.state]; }"""

async def run(b, w, h, tag, touch):
    ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2 if touch else 1, is_mobile=touch, has_touch=touch)
    pg = await ctx.new_page()
    errors = []
    pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
    await pg.goto(URL)
    await pg.wait_for_timeout(900)
    click = pg.tap if touch else pg.click
    # Caos
    await click('#row-mode [data-value=chaos]')
    cards = await pg.query_selector_all('#roster .card')
    await (cards[10].tap() if touch else cards[10].click())
    await click('#start-btn')
    await pg.wait_for_timeout(300)
    print(tag, 'caos', await pg.evaluate(TO_FIGHT))
    await pg.evaluate("() => { const f = Game.current.app.fight; f.chaos.t = 0; f.chaos.rule = Game.CHAOS_RULES[6]; f.chaos.pick(true); }")
    await pg.wait_for_timeout(1700)
    await pg.screenshot(path=OUT + f'm_chaos_{tag}.png')
    await pg.evaluate("() => Game.current.app.showMenu()")
    await pg.wait_for_timeout(300)
    # Desafios
    await click('#row-mode [data-value=trials]')
    cards = await pg.query_selector_all('#roster .card')
    await (cards[10].tap() if touch else cards[10].click())
    await click('#start-btn')
    await pg.wait_for_timeout(300)
    print(tag, 'desafios', await pg.evaluate(TO_FIGHT))
    vis0 = await pg.evaluate("() => document.getElementById('trials').hidden")
    await pg.evaluate("() => { const t = Game.current.app.trials; t.index = 5; t.render(); const app = Game.current.app; for (let i = 0; i < 40; i++) app.frame(1/60); }")
    await pg.wait_for_timeout(700)
    print(tag, 'painel escondido no LUTE:', vis0, 'depois:', await pg.evaluate("() => document.getElementById('trials').hidden"))
    await pg.screenshot(path=OUT + f'm_trials_{tag}.png')
    # fim: anúncio sem o painel, depois a mensagem final
    await pg.evaluate("() => { const t = Game.current.app.trials; t.index = t.list.length - 1; t.complete(); const app = Game.current.app; for (let i = 0; i < 60; i++) app.frame(1/60); }")
    print(tag, 'no anúncio final, escondido:', await pg.evaluate("() => document.getElementById('trials').hidden"))
    await pg.evaluate("() => { const app = Game.current.app; for (let i = 0; i < 130; i++) app.frame(1/60); }")
    await pg.wait_for_timeout(400)
    print(tag, 'depois do anúncio:', await pg.evaluate("() => [document.getElementById('trials').hidden, document.querySelector('#trials .trials-head b').textContent]"))
    await pg.screenshot(path=OUT + f'm_trials_end_{tag}.png')
    print(tag, 'errors', errors[:4])
    await ctx.close()

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        await run(b, 1280, 720, 'desk', False)
        await run(b, 844, 390, 'land', True)
        await b.close()

asyncio.run(main())
