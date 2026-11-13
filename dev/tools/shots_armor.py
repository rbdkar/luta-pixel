import os
"""Fotos da forma de armadura do Ademoir: virando armadura, parado, socando, apanhando e na Nova Floresta."""
import asyncio
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/'
HOLD = """() => { const app = Game.current.app; if (!window.__orig) { window.__orig = app.frame.bind(app);
  app.frame = (dt) => { if (!window.__hold) window.__orig(dt); }; } }"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS)
        await pg.evaluate(HOLD)
        await pg.evaluate("() => { window.__hold = false; T.setup('ademoir', 'kid'); }")
        async def snap(name, js, clip=None):
            await pg.evaluate("() => { window.__hold = false; " + js + " window.__hold = true; }")
            await pg.wait_for_timeout(80)
            await pg.screenshot(path=OUT + name, clip=clip)
        await snap('arm_0_base.png', "T.place(240, 300); T.run(30);")
        await snap('arm_1_cast.png', "const f = Game.current.app.fight; f.p1.specialCooldown = 0; f.p1.armorCd = 0; T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false); T.run(9);")
        await snap('arm_2_on.png', "T.run(40);")
        await snap('arm_3_jab.png', "T.place(240, 262); T.run(2); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(5);")
        await snap('arm_4_walk.png', "T.run(30); T.inp('left', true); T.run(14);")
        await snap('arm_5_dom.png', "T.inp('left', false); const f = Game.current.app.fight; T.run(30); f.p1.meter = f.p1.maxMeter; f.p1.armor = null; T.place(220, 290); T.run(2); T.inp('domain', true); T.run(1); T.inp('domain', false); T.run(170);")
        await snap('arm_6_dom3.png', "T.run(400);")
        print('errors', errors[:6])
        await b.close()

asyncio.run(main())
