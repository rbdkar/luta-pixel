import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = '/home/claude/work/shots/'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(800)
        await pg.evaluate("""() => {
          const app = Game.current.app;
          app.menu.close();
          app.selection = {char: 'glasses', mode: 'arcade', level: 'normal'};
          app.ladder = app.buildLadder(app.selection); app.stageIndex = 1; app.startStage(true);
          app.fight.p1.controller = new Game.CpuController('hard');
          app.ui.setHint(null);
        }""")
        await pg.wait_for_timeout(1800)
        await pg.evaluate("() => { const f = Game.current.app.fight; f.p2.hp = 4; f.p1.hp = 37; f.p2.stun = 90; }")
        for i in range(40):
            await pg.wait_for_timeout(100)
            s = await pg.evaluate("() => Game.current.app.fight.state")
            if s == 'ko':
                break
        await pg.wait_for_timeout(250)
        await pg.screenshot(path=OUT + 'ko.png')
        await pg.wait_for_timeout(3000)
        await pg.screenshot(path=OUT + 'ko_pose.png')
        print(await pg.evaluate("() => { const f = Game.current.app.fight; return [f.state, f.wins, f.p1.state, f.p2.state, f.round]; }"), errors)
        await b.close()
asyncio.run(main())
