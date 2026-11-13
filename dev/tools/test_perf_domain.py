import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1600, 'height': 900})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        r = await pg.evaluate("""() => {
          const app = Game.current.app;
          const out = {};
          const measure = (n) => { const t0 = performance.now(); for (let i = 0; i < n; i++) app.frame(1/60); return (performance.now() - t0) / n; };
          for (const c of ['hood','kid','glasses','brasa','gelida','trovao']) {
            app.menu.close(); app.selection = {char: c, mode: 'arcade', level: 'normal'};
            app.ladder = [{p2: 'kid', level: 'normal', stage: 'cidade'}]; app.stageIndex = 0; app.startStage(true);
            for (let i = 0; i < 130; i++) app.frame(1/60);
            const base = measure(120);
            app.fight.p1.meter = 200; app.fight.p1.controller = { axisX(){return 0;}, isHeld(){return false;}, consumePress(a){ return a === 'domain'; }, update(){} };
            for (let i = 0; i < 150; i++) app.frame(1/60);
            app.fight.p1.controller = new Game.CpuController('normal');
            const dom = measure(240);
            out[c] = [base.toFixed(2), dom.toFixed(2), app.scene.domain && app.scene.domain.phase, app.scene.domain && app.scene.domain.parts.length];
          }
          return out;
        }""")
        print(r, errors)
        await b.close()
asyncio.run(main())
