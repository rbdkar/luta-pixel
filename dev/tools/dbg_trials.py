import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(800)
        await pg.evaluate("() => localStorage.removeItem('lutaPixel.trials')")
        await pg.click('#row-mode [data-value=trials]')
        cards = await pg.query_selector_all('#roster .card')
        await cards[11].click()
        await pg.click('#start-btn'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("""() => { const app = Game.current.app; window.T = {
          run: (n) => { for (let i = 0; i < n; i++) app.frame(1/60); },
          inp: (a, on) => Game.current.input.setVirtual(a, on),
          tap: (a) => { Game.current.input.setVirtual(a, true); T.run(1); Game.current.input.setVirtual(a, false); },
        }; const f = app.fight; for (let i = 0; i < 300 && f.state !== 'fight'; i++) app.frame(1/60);
        window.LOG = []; Game.events.on('hit', (d) => LOG.push(['hit', d.src, d.target === f.p2, d.owner === f.p1]));
        const t = app.trials;
        f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(222, app.scene.floorY); T.run(2);
        T.tap('punch'); T.run(13); T.tap('punch'); T.run(14); T.tap('punch'); T.run(90);
        const pre = [t.index, f.p1.state, f.p2.state, f.p1.attack && f.p1.attack.kind];
        let n = 0; for (; n < 600 && (!f.p2.canAct() || !f.p1.canAct() || f.p1.attack || app.scene.domain); n++) app.frame(1/60);
        window.PRE = [pre, n, f.p1.state, f.p2.state, t.index, t.doneT];
        f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(222, app.scene.floorY); T.run(2);
        const tr = [];
        T.inp('down', true); T.run(2); T.tap('punch');
        for (let i = 0; i < 20; i++) { T.run(1); tr.push([f.p1.state, f.p1.attack && f.p1.attack.kind, f.p2.state]); }
        T.inp('down', false); T.run(80);
        return { pre: PRE, log: LOG, tr: tr.filter((x, i) => i % 3 === 0), idx: t.index, ctrl: f.p2.controller && f.p2.controller.constructor.name, p1x: f.p1.x, p2x: f.p2.x }; }""")
        print(r)
        print(errors)
        await b.close()
asyncio.run(main())
