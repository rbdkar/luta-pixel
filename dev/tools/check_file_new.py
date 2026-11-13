import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file:///tmp/luta-pixel/index.html')
        await pg.wait_for_timeout(1200)
        out = []
        for c1, c2, st in (('corvo', 'ampulheta', 'bambuzal'), ('orbita', 'corvo', 'observatorio'), ('ampulheta', 'orbita', 'deserto')):
            r = await pg.evaluate("""(a) => { const app = Game.current.app; app.menu.close();
              app.selection = {char: a[0], mode: 'arcade', level: 'normal'};
              app.ladder = [{p2: a[1], level: 'hard', stage: a[2]}]; app.stageIndex = 0; app.startStage(true);
              const f = app.fight; f.p1.controller = new Game.CpuController('hard');
              for (let i = 0; i < 60 * 40 && app.screen !== 'result'; i++) app.frame(1/60);
              return [a.join('/'), f.p1.hp, f.p2.hp, f.round, app.screen]; }""", [c1, c2, st])
            out.append(r)
        print(out, errs)
        await b.close()
asyncio.run(main())
