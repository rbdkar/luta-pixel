import os
import asyncio
from playwright.async_api import async_playwright
from shots_new3 import SETUP, PLACE, key
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html'))
        await pg.wait_for_timeout(1000)
        await pg.evaluate(SETUP, ['corvo', 'gelida', 'campo'])
        await pg.wait_for_timeout(2600)
        await pg.evaluate(PLACE, [200, 262, 200])
        await key(pg, 'KeyI')
        for i in range(120):
            ph = await pg.evaluate("() => { const s = Game.current.app.scene.entities.find(e => e instanceof Game.Strike && e.sure); return s ? s.phase + ':' + s.t.toFixed(3) : ''; }")
            if ph.startswith('strike'):
                break
            await pg.wait_for_timeout(25)
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/n_crow_sure.png', clip={'x': 320, 'y': 160, 'width': 640, 'height': 480})
        print(ph, errors)
        await b.close()
asyncio.run(main())
