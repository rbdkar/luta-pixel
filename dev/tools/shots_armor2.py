import os
"""Fotos finais: forma de armadura em luta, o golpe dela, a Nova Floresta crescendo e o card do menu."""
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
        await pg.evaluate("() => { window.__hold = false; T.setup('ademoir', 'corvo'); }")
        async def snap(name, js):
            await pg.evaluate("() => { window.__hold = false; " + js + " window.__hold = true; }")
            await pg.wait_for_timeout(600)
            await pg.screenshot(path=OUT + name)
        # passa o LUTE! e o anúncio
        await snap('fin_0.png', "T.run(240); T.place(250, 300); T.run(30);")
        await snap('fin_1_cast.png', "const f = Game.current.app.fight; f.p1.specialCooldown = 0; f.p1.armorCd = 0; T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false); T.run(10);")
        await snap('fin_2_armor.png', "T.run(90);")
        await snap('fin_3_hit.png', "T.place(250, 272); T.run(2); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(14); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(4);")
        await snap('fin_4_dom1.png', "const f = Game.current.app.fight; T.run(200); f.p1.armor = null; f.p1.hp = 100; f.p2.hp = 100; f.p1.meter = f.p1.maxMeter; T.place(230, 300); T.run(2); T.inp('domain', true); T.run(1); T.inp('domain', false); T.run(130);")
        await snap('fin_5_dom3.png', "T.run(420);")
        print('errors', errors[:6])
        await b.close()

asyncio.run(main())
