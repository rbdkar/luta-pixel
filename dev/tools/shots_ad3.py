import os
"""Fotos do Ademoir novo no jogo: guarda, combo do cajado, a transformação quadro a quadro e a forma de armadura."""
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
        async def snap(name, js, clip={'x': 300, 'y': 300, 'width': 640, 'height': 330}):
            await pg.evaluate("() => { window.__hold = false; " + js + " window.__hold = true; }")
            await pg.wait_for_timeout(450)
            await pg.screenshot(path=OUT + name, clip=clip)
        await snap('n_00_stance.png', "T.run(240); T.place(250, 300); T.run(40);")
        await snap('n_01_jab.png', "T.place(250, 290); T.run(2); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(5);")
        await snap('n_02_cross.png', "T.run(5); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(8);")
        await snap('n_03_kick.png', "T.run(6); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(13);")
        await snap('n_04_kick2.png', "T.run(4);")
        await snap('n_05_root.png', "T.run(120); const f = Game.current.app.fight; f.p1.specialCooldown = 0; T.place(250, 330); T.run(2); T.inp('special', true); T.run(1); T.inp('special', false); T.run(14);")
        await snap('n_10_morph0.png', "T.run(150); const f = Game.current.app.fight; f.p1.specialCooldown = 0; f.p1.armorCd = 0; T.place(250, 330); T.run(2); T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false); T.run(4);")
        for k in range(1, 8):
            await snap('n_1%d_morph%d.png' % (k, k), "T.run(3);")
        await snap('n_20_armor.png', "T.run(40);")
        await snap('n_21_ajab.png', "T.place(250, 286); T.run(2); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(5);")
        await snap('n_22_across.png', "T.run(5); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(8);")
        await snap('n_23_akick.png', "T.run(6); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(14);")
        await snap('n_24_awalk.png', "T.run(60); T.inp('left', true); T.run(9);")
        print('errors', errors[:6])
        await b.close()

asyncio.run(main())
