import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        ctx = await b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=3, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        await pg.tap('#start-btn')
        await pg.wait_for_timeout(500)
        await pg.tap('#vs')
        await pg.wait_for_timeout(2300)
        await pg.evaluate("() => { const f = Game.current.app.fight; f.p2.controller = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){ return false; }, update(){} }; window.__sw = 0; Game.events.on('swing', () => window.__sw++); }")
        for btn in ['.tbtn-punch', '.tbtn-special', '.tbtn-super', '.tbtn-domain']:
            await pg.tap(btn)
            await pg.wait_for_timeout(400)
        r = await pg.evaluate("() => { const f = Game.current.app.fight; return {sw: window.__sw, p1: f.p1.state, cool: f.p1.specialCooldown, meter: f.p1.meter}; }")
        print(r)
        await b.close()
asyncio.run(main())
