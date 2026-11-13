import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = '/home/claude/work/shots/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        await pg.goto(URL)
        await pg.wait_for_timeout(800)
        await pg.evaluate("""() => { const app = Game.current.app; app.menu.close();
          app.selection = {char: 'hood', mode: 'arcade', level: 'normal'};
          app.ladder = app.buildLadder(app.selection); app.stageIndex = 3; app.startStage(true);
          app.ui.setHint(null); }""")
        await pg.wait_for_timeout(2600)
        await pg.evaluate("""() => { const f = Game.current.app.fight; f.p1.placeAt(200, Game.current.app.scene.floorY); f.p2.placeAt(290, Game.current.app.scene.floorY);
          f.p2.controller = { axisX: () => 0, isHeld: () => false, consumePress: () => false };
          f.p1.meter = 100; f.p2.meter = 70; Game.current.input.setVirtual('super', true); }""")
        await pg.wait_for_timeout(50)
        await pg.evaluate("() => Game.current.input.setVirtual('super', false)")
        for i, t in enumerate([250, 700]):
            await pg.wait_for_timeout(t if i == 0 else t - 250)
            await pg.screenshot(path=OUT + f'preview_{i}.png')
        await b.close()
asyncio.run(main())
