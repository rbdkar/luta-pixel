import os
import asyncio, sys
CHAR = sys.argv[1] if len(sys.argv) > 1 else 'hood'
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for name, vp, touch, mode in [('desk', {'width': 1280, 'height': 720}, False, 'arcade'), ('vs', {'width': 1280, 'height': 720}, False, 'versus'), ('phoneL', {'width': 844, 'height': 390}, True, 'arcade')]:
            ctx = await b.new_context(viewport=vp, has_touch=touch, is_mobile=touch, device_scale_factor=2 if touch else 1)
            pg = await ctx.new_page()
            errors = []
            pg.on('pageerror', lambda e: errors.append(str(e)))
            await pg.goto(URL)
            await pg.wait_for_timeout(900)
            await pg.evaluate("""([mode, CH]) => { const app = Game.current.app; app.menu.sel.char = CH; app.menu.sel.p2 = 'gelida'; app.menu.sel.mode = mode; app.menu.start(); app.vs.finish();
              for (let i = 0; i < 30; i++) app.frame(1/60); app.setPaused(true); }""", [mode, CHAR])
            await pg.wait_for_timeout(300)
            await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/pause_%s_%s.png' % (CHAR, name))
            r = await pg.evaluate("() => { const p = document.querySelector('#pause .panel').getBoundingClientRect(); const sc = document.querySelector('#pause'); return [Math.round(p.top), Math.round(p.bottom), innerHeight, sc.scrollHeight]; }")
            print(CHAR, name, r, errors)
            await ctx.close()
        await b.close()
asyncio.run(main())
