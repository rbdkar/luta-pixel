import os
import asyncio, sys
from playwright.async_api import async_playwright

URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = '/home/claude/work/shots/'
CHAR = sys.argv[1] if len(sys.argv) > 1 else 'hood'
STAGE = int(sys.argv[2]) if len(sys.argv) > 2 else 2
W = int(sys.argv[3]) if len(sys.argv) > 3 else 1280
H = int(sys.argv[4]) if len(sys.argv) > 4 else 720

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': W, 'height': H})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' and 'Failed to load' not in m.text else None)
        await pg.goto(URL)
        await pg.wait_for_timeout(800)
        await pg.evaluate("""([c, s]) => {
          const app = Game.current.app;
          app.menu.close();
          app.selection = {char: c, mode: 'arcade', level: 'normal'};
          app.ladder = app.buildLadder(app.selection);
          app.stageIndex = s;
          app.startStage(false);
        }""", [CHAR, STAGE])
        await pg.wait_for_timeout(600)
        await pg.screenshot(path=OUT + f'vis_vs_{STAGE}.png')
        await pg.evaluate("() => { const app = Game.current.app; app.vs.finish(); app.fight.p1.controller = new Game.CpuController('hard'); app.ui.setHint(null); }")
        for i in range(10):
            await pg.wait_for_timeout(1300)
            await pg.screenshot(path=OUT + f'vis_{STAGE}_{i}.png')
        st = await pg.evaluate("() => { const f = Game.current.app.fight; return [f.state, f.round, f.p1.hp, f.p2.hp, f.wins]; }")
        print(st, errors[:5])
        await b.close()

asyncio.run(main())
