import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        await pg.evaluate("""() => { const app = Game.current.app; app.menu.sel.char = 'gelida'; app.menu.sel.mode = 'versus'; app.menu.sel.p2 = 'trovao'; app.menu.sel.stage = 'dojo'; app.menu.start(); }""")
        await pg.wait_for_timeout(1000)
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/vs_new.png')
        await b.close()
asyncio.run(main())
