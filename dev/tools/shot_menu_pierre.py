import os
"""Menu com o Pierre escolhido: tela grande e celular deitado (toque)."""
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for name, vp, touch in [('menu_pierre.png', {'width': 1280, 'height': 720}, False), ('menu_pierre_cel.png', {'width': 844, 'height': 390}, True)]:
            ctx = await b.new_context(viewport=vp, has_touch=touch, is_mobile=touch, device_scale_factor=2 if touch else 1)
            pg = await ctx.new_page()
            errors = []
            pg.on('pageerror', lambda e: errors.append(str(e)))
            await pg.goto(URL); await pg.wait_for_timeout(1200)
            await pg.evaluate("() => { const m = Game.current.app.menu; if (m.select) m.select(Game.characterOrder.indexOf('pierre')); }")
            await pg.wait_for_timeout(400)
            await pg.screenshot(path=OUT + '/' + name)
            print(name, 'erros', errors[:3])
            await ctx.close()
        await b.close()
asyncio.run(main())
