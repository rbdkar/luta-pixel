import os
import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for name, w, h, dpr in (('desk', 1280, 720, 1), ('phoneL', 844, 390, 3), ('phoneP', 390, 844, 3), ('small', 1024, 600, 1)):
            ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dpr)
            pg = await ctx.new_page()
            await pg.goto(os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html'))
            await pg.wait_for_timeout(1000)
            box = await pg.evaluate("() => { const r = document.querySelector('.menu-box').getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), innerHeight, document.querySelector('.menu-box').scrollHeight]; }")
            print(name, box)
            await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/menu_%s.png' % name)
            await ctx.close()
        await b.close()
asyncio.run(main())
