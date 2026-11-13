import os
import asyncio
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        await pg.goto(URL); await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS)
        # segura o laço de verdade para a foto sair no quadro certo
        await pg.evaluate("""() => { const app = Game.current.app; window.__orig = app.frame.bind(app); app.frame = (dt) => { if (!window.__hold) window.__orig(dt); }; }""")
        await pg.evaluate("() => T.setup('pavio', 'kid')")
        await pg.evaluate("""() => { window.__hold = false; T.place(200, 222); T.run(2);
          T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false); T.run(26); window.__hold = true;
          Game.current.app.render && Game.current.app.render(1); }""")
        await pg.wait_for_timeout(120)
        await pg.screenshot(path=OUT + 'g_tape.png', clip={'x': 300, 'y': 330, 'width': 560, 'height': 320})
        # bomba mirada a meia distância
        await pg.evaluate("""() => { window.__hold = false; const f = Game.current.app.fight; T.run(400); T.place(160, 250); T.run(30);
          T.inp('special', true); T.run(1); T.inp('special', false); T.run(30); window.__hold = true; }""")
        await pg.wait_for_timeout(120)
        await pg.screenshot(path=OUT + 'g_aim.png', clip={'x': 200, 'y': 250, 'width': 720, 'height': 420})
        await b.close()
asyncio.run(main())
