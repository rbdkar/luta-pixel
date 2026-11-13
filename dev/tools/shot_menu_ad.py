import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        await pg.goto(URL); await pg.wait_for_timeout(1200)
        # escolhe o Ademoir no menu (último da lista) para ver o card
        await pg.evaluate("() => { const m = Game.current.app.menu; if (m.select) { const i = Game.characterOrder.indexOf('ademoir'); m.select(i); } }")
        await pg.wait_for_timeout(300)
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/menu_ad.png')
        await b.close()
asyncio.run(main())
