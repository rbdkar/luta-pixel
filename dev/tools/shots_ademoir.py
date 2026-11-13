import os
"""Fotos do Ademoir em ação (raiz, armadura, super, domínio) e do menu com 13 lutadores."""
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
        await pg.screenshot(path=OUT + 'ad_menu.png')
        await pg.evaluate(HARNESS)
        await pg.evaluate(HOLD)
        await pg.evaluate("() => { window.__hold = false; T.setup('ademoir', 'pavio'); }")
        async def snap(name, js, clip=None):
            await pg.evaluate("() => { window.__hold = false; " + js + " window.__hold = true; }")
            await pg.wait_for_timeout(80)
            await pg.screenshot(path=OUT + name, clip=clip)
        # parado e andando
        await snap('ad_idle.png', "T.place(240, 300); T.run(30);")
        # raiz andando por baixo da terra
        await snap('ad_root1.png', "const f = Game.current.app.fight; f.p1.specialCooldown = 0; T.place(150, 290); T.run(2); T.inp('special', true); T.run(1); T.inp('special', false); T.run(22);")
        await snap('ad_root2.png', "T.run(6);")
        await snap('ad_root3.png', "T.run(11);")
        await snap('ad_root4.png', "T.run(4);")
        # armadura
        await snap('ad_armor.png', "const f = Game.current.app.fight; T.run(200); f.p1.specialCooldown = 0; f.p1.armorCd = 0; T.place(240, 300); T.run(2); T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false); T.run(40);")
        # super
        await snap('ad_super1.png', "const f = Game.current.app.fight; T.run(400); f.p1.armor = null; f.p1.meter = f.p1.maxMeter; T.place(220, 262); T.run(2); T.inp('super', true); T.run(1); T.inp('super', false); T.run(70);")
        await snap('ad_super2.png', "T.run(28);")
        # domínio, nos três turnos
        await snap('ad_dom1.png', "const f = Game.current.app.fight; T.run(300); f.p1.hp = 100; f.p2.hp = 100; f.p1.meter = f.p1.maxMeter; T.place(220, 290); T.run(2); T.inp('domain', true); T.run(1); T.inp('domain', false); T.run(150);")
        await snap('ad_dom2.png', "T.run(200);")
        await snap('ad_dom3.png', "T.run(200);")
        print('errors', errors[:6])
        await b.close()

asyncio.run(main())
