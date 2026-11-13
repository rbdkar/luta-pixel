import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for name, vp, touch in [('desk', {'width': 1280, 'height': 720}, False), ('phoneL', {'width': 844, 'height': 390}, True), ('phoneP', {'width': 390, 'height': 844}, True), ('small', {'width': 1024, 'height': 600}, False)]:
            ctx = await b.new_context(viewport=vp, has_touch=touch, is_mobile=touch, device_scale_factor=2 if touch else 1)
            pg = await ctx.new_page()
            errors = []
            pg.on('pageerror', lambda e: errors.append(str(e)))
            await pg.goto(URL)
            await pg.wait_for_timeout(900)
            await pg.evaluate("() => { const m = Game.current.app.menu; m.sel.char = 'welder'; m.render(); }")
            await pg.wait_for_timeout(200)
            await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/menu_%s.png' % name)
            # mede se algo do menu passa da tela
            r = await pg.evaluate("""() => { const box = document.querySelector('.menu-box').getBoundingClientRect(); const cards = [...document.querySelectorAll('.card')].map(c => { const r = c.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; }); return {box: [Math.round(box.top), Math.round(box.bottom), innerHeight], cards}; }""")
            print(name, r, errors)
            await ctx.close()
        await b.close()
asyncio.run(main())
