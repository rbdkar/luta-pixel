import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for name, vp, touch in [('desk', {'width': 1280, 'height': 720}, False), ('phoneL', {'width': 844, 'height': 390}, True)]:
            ctx = await b.new_context(viewport=vp, has_touch=touch, is_mobile=touch, device_scale_factor=2 if touch else 1)
            pg = await ctx.new_page()
            errors = []
            pg.on('pageerror', lambda e: errors.append(str(e)))
            await pg.goto(URL); await pg.wait_for_timeout(1200)
            await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/menu12_%s.png' % name)
            # modo Equipes: escolher 2 e ver a faixa
            await pg.click('#row-mode [data-value=team]')
            await pg.wait_for_timeout(200)
            cards = await pg.query_selector_all('#roster .card')
            await cards[10].click(); await cards[11].click(); await cards[7].click()
            await pg.wait_for_timeout(300)
            await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/menu12_team_%s.png' % name)
            info = await pg.evaluate("() => ({ team: Game.current.app.menu.sel.team, row: Game.current.app.menu.row, scroll: document.querySelector('#menu').scrollHeight, h: innerHeight })")
            print(name, info, errors)
            await ctx.close()
        await b.close()
asyncio.run(main())
