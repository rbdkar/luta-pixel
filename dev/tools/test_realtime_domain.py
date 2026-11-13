import os
import asyncio, sys
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
C1 = sys.argv[1] if len(sys.argv) > 1 else 'hood'
C2 = sys.argv[2] if len(sys.argv) > 2 else 'kid'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        await pg.evaluate("""(a) => { const app = Game.current.app; app.menu.close(); app.selection = {char: a[0], mode: 'arcade', level: 'normal'};
          app.ladder = [{p2: a[1], level: 'normal', stage: 'dojo'}]; app.stageIndex = 0; app.startStage(true);
          app.fight.p2.controller = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){return false;}, update(){} }; }""", [C1, C2])
        await pg.wait_for_timeout(2300)
        await pg.evaluate("() => { const f = Game.current.app.fight; f.p1.meter = 200; f.p1.placeAt(200, Game.current.app.scene.floorY); f.p2.placeAt(250, Game.current.app.scene.floorY); }")
        await pg.keyboard.down('KeyI'); await pg.wait_for_timeout(60); await pg.keyboard.up('KeyI')
        for t, name in ((350, 'a'), (700, 'b'), (550, 'c'), (300, 'd'), (900, 'e')):
            await pg.wait_for_timeout(t)
            await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/rt_%s_%s.png' % (C1, name))
        print('errors', errors)
        await b.close()
asyncio.run(main())
