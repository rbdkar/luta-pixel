import os
"""VS, luta (HUD), pausa e fim de luta no visual novo."""
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for tag, vp, touch in [('pc', {'width': 1280, 'height': 720}, False), ('cel', {'width': 844, 'height': 390}, True)]:
            ctx = await b.new_context(viewport=vp, has_touch=touch, is_mobile=touch, device_scale_factor=2 if touch else 1)
            pg = await ctx.new_page()
            errors = []
            pg.on('pageerror', lambda e: errors.append(str(e)))
            await pg.goto(URL); await pg.wait_for_timeout(1000)
            await pg.evaluate("() => { const m = Game.current.app.menu; m.sel.char = 'pierre'; m.sel.mode = 'arcade'; m.render(); m.start(); }")
            await pg.wait_for_timeout(700)
            await pg.screenshot(path=f'{OUT}/s_{tag}_vs.png')
            await pg.evaluate("() => { const app = Game.current.app; app.vs.finish(); for (let i = 0; i < 260; i++) app.frame(1/60); }")
            await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'{OUT}/s_{tag}_luta.png')
            await pg.evaluate("() => Game.current.app.setPaused(true)")
            await pg.wait_for_timeout(400)
            await pg.screenshot(path=f'{OUT}/s_{tag}_pausa.png')
            await pg.evaluate("() => { const app = Game.current.app; app.setPaused(false); app.showResult({ result: 'win', wins: [2, 0], winner: app.fight.p1, perfect: false, time: 31, stats: { maxCombo: 5, perfects: 1 } }); }")
            await pg.wait_for_timeout(500)
            await pg.screenshot(path=f'{OUT}/s_{tag}_fim.png')
            print(tag, 'erros', errors[:3])
            await ctx.close()
        await b.close()
asyncio.run(main())
